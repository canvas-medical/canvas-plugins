import json
from typing import Any

import pytest

from canvas_sdk.agents import AgentPlugin, AgentRunResult, AgentState, RunSubject, ToolRegistry
from canvas_sdk.agents.base import MAX_MODEL_CALLS
from canvas_sdk.agents.gateway import ModelCallLimitReached
from canvas_sdk.agents.grant import MAX_RUN_EFFECTS, TooManyEffects
from canvas_sdk.agents.run_record import RUN_TOOL_RESULT_CHARS, RunDeadlineExceeded
from canvas_sdk.agents.tool_registry import MAX_TOOL_RESULT_CHARS
from canvas_sdk.effects import Effect, EffectType
from canvas_sdk.effects.usage import RecordUsage
from canvas_sdk.test_utils.agents import (
    FakeGateway,
    prepare_agent,
    reply,
    run_agent,
    text,
    tool_use,
)

tools = ToolRegistry()


@tools.tool(
    name="log_patient",
    description="x",
    input_schema={"type": "object"},
    effect_types=("LOG",),
    categories=("demo",),
)
def _log_patient(arguments: dict[str, Any], *, ctx: dict[str, Any]) -> dict[str, Any]:
    ctx["effects"].append(Effect(type=EffectType.LOG, payload=json.dumps(ctx["patient_id"])))
    return {"ok": True}


@tools.tool(name="broken", description="x", input_schema={"type": "object"})
def _broken(arguments: dict[str, Any], *, ctx: dict[str, Any]) -> None:
    raise ValueError("no such record")


class _Agent(AgentPlugin):
    tools = tools
    hooks: list[str]

    def __init__(self) -> None:
        self.hooks = []

    def load_state(self, scope_key: str) -> AgentState:
        return AgentState()

    def run(self, state: AgentState, gateway: Any, trigger_payload: dict) -> AgentRunResult:
        result = self.run_tool_loop(
            gateway, system="s", messages=[{"role": "user", "content": "go"}]
        )
        # An effect no granted tool stages, which the platform drops.
        banner = Effect(type=EffectType.ADD_BANNER_ALERT, payload="{}")
        return AgentRunResult(state=state, effects=[*result.effects, banner])

    def save_state(self, scope_key: str, state: AgentState) -> None:
        return None

    def on_run_start(self, scope_key: str) -> None:
        self.hooks.append("start")

    def on_run_end(self, result: AgentRunResult) -> None:
        self.hooks.append("end")

    def on_run_error(self, exc: BaseException) -> None:
        self.hooks.append("error")


def test_a_reply_that_calls_a_tool_stops_for_it() -> None:
    """The stop reason follows the content unless a test says otherwise."""
    assert reply(tool_use("x")).stop_reason == "tool_use"
    assert reply(text("done")).stop_reason == "end_turn"
    assert reply(text("cut"), stop_reason="max_tokens").stop_reason == "max_tokens"


def test_the_fake_gateway_answers_in_order_and_keeps_each_request() -> None:
    """A test asserts on what the agent sent the model."""
    gateway = FakeGateway(reply(text("one")), reply(text("two")))
    client = gateway.client()

    first = client.messages.create(model="m", messages=[{"role": "user", "content": "a"}])
    second = client.messages.create(model="m", messages=[])

    assert [first.content, second.content] == [[text("one")], [text("two")]]
    assert gateway.requests[0]["messages"] == [{"role": "user", "content": "a"}]


def test_the_fake_gateway_raises_a_queued_exception() -> None:
    """An outage or refusal is queued like a reply."""
    gateway = FakeGateway(RuntimeError("outage"))

    with pytest.raises(RuntimeError, match="outage"):
        gateway.client().messages.create()


def test_the_fake_gateway_says_when_the_agent_called_more_than_queued() -> None:
    """A missing reply is a failed expectation, not a hang."""
    with pytest.raises(AssertionError, match="no reply queued for model call 1"):
        FakeGateway().client().messages.create()


def test_the_fake_gateway_with_a_model_answers_from_the_same_queue() -> None:
    """A copy with another default model takes the next reply and keeps its request on the original."""
    gateway = FakeGateway(reply(text("one")), reply(text("two")))
    cheap = gateway.with_model("claude-haiku-4-5")

    first = cheap.client().messages.create(model=cheap.model, messages=[])
    second = gateway.client().messages.create(model=gateway.model, messages=[])

    assert [first.content, second.content] == [[text("one")], [text("two")]]
    assert [request["model"] for request in gateway.requests] == ["claude-haiku-4-5", "claude-test"]
    assert gateway.with_model(gateway.model) is gateway


def test_a_prepared_agent_has_its_grant_subject_and_run_id() -> None:
    """The same setup the plugin-runner does before load_state."""
    agent = prepare_agent(_Agent, allowed=["@demo"], subject=RunSubject(patient_id="p1"))

    assert agent.tools is not None
    assert [d["name"] for d in agent.tools.definitions()] == ["log_patient"]
    assert agent.tools_allowed == frozenset({"log_patient"})
    assert agent.subject.patient_id == "p1"
    assert agent.run_id


def test_a_run_reports_the_platform_view_of_what_it_did() -> None:
    """Kept and dropped effects, model calls, and tool calls, as the run record has them."""
    agent = prepare_agent(
        _Agent, allowed=["log_patient", "broken"], subject=RunSubject(patient_id="p1")
    )
    gateway = FakeGateway(
        reply(tool_use("log_patient"), tool_use("broken")),
        reply(text("done")),
    )

    run = run_agent(agent, gateway)

    assert [json.loads(effect.payload) for effect in run.effects] == ["p1"]
    assert [effect.type for effect in run.dropped] == [EffectType.ADD_BANNER_ALERT]
    assert run.model_calls == 2
    assert [(call.name, call.ok, call.error_type) for call in run.tool_calls] == [
        ("log_patient", True, ""),
        ("broken", False, "ValueError"),
    ]
    assert run.stop_reason == "end_turn"
    assert agent.hooks == ["start", "end"]  # type: ignore[attr-defined]


def test_an_error_in_the_run_reaches_the_test() -> None:
    """The platform would swallow it into success=False; a test needs to see it."""
    agent = prepare_agent(_Agent, allowed=["@demo"])

    with pytest.raises(AssertionError, match="no reply queued"):
        run_agent(agent, FakeGateway())

    assert agent.hooks == ["start", "error"]  # type: ignore[attr-defined]


def test_run_agent_holds_the_run_to_the_agents_model_call_ceiling() -> None:
    """A test sees the call_limit stop the platform would apply."""

    class _Capped(_Agent):
        max_model_calls = 1

    gateway = FakeGateway(reply(tool_use("broken")), reply(text("never sent")))

    run = run_agent(prepare_agent(_Capped, allowed=["broken"]), gateway)

    assert (run.model_calls, run.stop_reason) == (1, "call_limit")


@tools.tool(
    name="record_visit",
    description="x",
    input_schema={"type": "object"},
    effect_types=("RECORD_USAGE",),
)
def _record_visit(arguments: dict[str, Any], *, ctx: dict[str, Any]) -> dict[str, Any]:
    ctx["effects"].append(RecordUsage(unit="Visit", key="visit:1").apply())
    return {"ok": True}


@tools.tool(
    name="read_everything",
    description="x",
    input_schema={"type": "object"},
    max_result_chars=MAX_TOOL_RESULT_CHARS,
)
def _read_everything(arguments: dict[str, Any], *, ctx: dict[str, Any]) -> str:
    return "x" * MAX_TOOL_RESULT_CHARS


@pytest.mark.parametrize(("units", "kept"), [(["visit"], 1), ([], 0)])
def test_run_agent_keeps_usage_only_in_a_unit_the_manifest_prices(
    units: list[str], kept: int
) -> None:
    """The plugin runner drops a usage record in a unit catalog.pricing does not list."""
    agent = prepare_agent(_Agent, allowed=["record_visit"])
    gateway = FakeGateway(reply(tool_use("record_visit")), reply(text("done")))

    run = run_agent(agent, gateway, usage_units=units)

    usage = [effect for effect in run.effects if effect.type == EffectType.RECORD_USAGE]
    assert len(usage) == kept
    assert len(run.dropped) == 2 - kept  # the banner no granted tool stages, and the usage


def test_run_agent_stops_the_run_at_its_deadline() -> None:
    """A run with no time left makes no model call, as on the platform."""
    agent = prepare_agent(_Agent, allowed=["@demo"])
    gateway = FakeGateway(reply(text("never sent")))

    with pytest.raises(RunDeadlineExceeded):
        run_agent(agent, gateway, run_seconds=0)

    assert gateway.requests == []


def test_run_agent_caps_the_tool_results_a_run_sends_in_all() -> None:
    """The platform sends a run's model at most RUN_TOOL_RESULT_CHARS of tool results."""
    agent = prepare_agent(_Agent, allowed=["read_everything"])
    calls = [tool_use("read_everything", id=f"t{n}") for n in range(4)]
    gateway = FakeGateway(reply(*calls), reply(text("done")))

    run_agent(agent, gateway)

    results = gateway.requests[1]["messages"][-1]["content"]
    sent = sum(len(json.dumps(block["content"])) for block in results)
    assert sent < RUN_TOOL_RESULT_CHARS + 4 * 1_000


def test_run_agent_clamps_the_model_call_ceiling_as_the_platform_does() -> None:
    """An agent asking for more than MAX_MODEL_CALLS gets that many, as on the platform."""
    refused: list[int] = []

    class _Greedy(_Agent):
        max_model_calls = MAX_MODEL_CALLS + 50

        def run(self, state: AgentState, gateway: Any, trigger_payload: dict) -> AgentRunResult:
            client = gateway.client()
            for call in range(MAX_MODEL_CALLS + 1):
                try:
                    client.messages.create(model="m", max_tokens=1, messages=[])
                except ModelCallLimitReached:
                    refused.append(call)
            return AgentRunResult(state=state)

    gateway = FakeGateway(*[reply(text("x")) for _ in range(MAX_MODEL_CALLS + 1)])

    run = run_agent(prepare_agent(_Greedy), gateway)

    assert run.model_calls == MAX_MODEL_CALLS
    assert refused == [MAX_MODEL_CALLS]


def test_a_client_kept_past_run_agent_makes_no_call() -> None:
    """The run's recorder is closed at the end, as the runner closes it."""
    kept: list[Any] = []

    class _Keeper(_Agent):
        def run(self, state: AgentState, gateway: Any, trigger_payload: dict) -> AgentRunResult:
            kept.append(gateway)
            return AgentRunResult(state=state)

    run_agent(prepare_agent(_Keeper), FakeGateway())

    with pytest.raises(ModelCallLimitReached, match="has ended"):
        kept[0].client().messages.create(model="m", max_tokens=1, messages=[])


def test_run_agent_refuses_more_effects_than_one_run_may_return_before_saving_state() -> None:
    """The platform applies none of them, so the state that records them is not saved."""
    saved: list[str] = []

    class _Flood(_Agent):
        def run(self, state: AgentState, gateway: Any, trigger_payload: dict) -> AgentRunResult:
            log = Effect(type=EffectType.LOG, payload="{}")
            return AgentRunResult(state=state, effects=[log] * (MAX_RUN_EFFECTS + 1))

        def save_state(self, scope_key: str, state: AgentState) -> None:
            saved.append(scope_key)

    with pytest.raises(TooManyEffects):
        run_agent(prepare_agent(_Flood, allowed=["log_patient"]), FakeGateway())

    assert saved == []
