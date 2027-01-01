import threading
from types import SimpleNamespace
from typing import Any

import pytest
from anthropic.types import TextBlock, ToolUseBlock
from pydantic import BaseModel

from canvas_sdk.agents import (
    Effort,
    SubAgentSpec,
    ToolRegistry,
    run_subagent,
    run_subagents,
    subagent,
)
from canvas_sdk.agents.gateway import GatewayError, count_model_call
from canvas_sdk.agents.run_record import RunDeadlineExceeded, RunRecorder, current_recorder
from canvas_sdk.agents.subagent import MAX_PARALLEL
from canvas_sdk.clients.llms.libraries.llm_anthropic import LlmAnthropic
from canvas_sdk.clients.llms.structures.base_model_llm_json import BaseModelLlmJson
from canvas_sdk.test_utils.agents import FakeGateway, reply, text, tool_use
from canvas_sdk.utils.sql_tags import current_tags, query_tags
from canvas_sdk.v1.plugin_database_context import (
    get_access_level,
    get_current_plugin,
    get_current_schema,
    plugin_database_context,
)


class _FakeMessages:
    """Answers a tool call on the first turn and ends on the second."""

    def __init__(self) -> None:
        self.calls = 0

    def create(self, **kwargs: Any) -> SimpleNamespace:
        count_model_call(kwargs)
        self.calls = self.calls + 1
        if self.calls == 1:
            return SimpleNamespace(
                stop_reason="tool_use",
                content=[ToolUseBlock(id="t1", name="read_chart", input={}, type="tool_use")],
            )
        return SimpleNamespace(
            stop_reason="end_turn", content=[TextBlock(text="done", type="text")]
        )


class _FakeGateway:
    model = "claude-test"

    def client(self) -> SimpleNamespace:
        return SimpleNamespace(messages=_FakeMessages())


def test_subagent_tools_run_in_the_parent_plugins_database_context() -> None:
    """Sub-agents run on worker threads, which must see the parent's plugin and namespace."""
    seen: list[tuple[str | None, str | None, str]] = []
    tools = ToolRegistry()

    @tools.tool(name="read_chart", description="x", input_schema={"type": "object"})
    def _read_chart(arguments: dict[str, Any], *, ctx: dict[str, Any]) -> dict[str, Any]:
        seen.append((get_current_plugin(), get_current_schema(), get_access_level()))
        return {}

    spec = SubAgentSpec(
        name="labs", system_prompt="x", allowed_tool_names=frozenset({"read_chart"})
    )
    with plugin_database_context("my_plugin", namespace="my_namespace", access_level="read_write"):
        results = run_subagents(
            [spec],
            "question",
            parent_tools=tools,
            parent_ctx={},
            gateway=_FakeGateway(),  # type: ignore[arg-type]
        )

    assert results == {"labs": "done"}
    assert seen == [("my_plugin", "my_namespace", "read_write")]


def test_subagent_queries_carry_the_parents_tags() -> None:
    """A sub-agent's queries, issued on a worker thread, name the same plugin and run."""
    seen: list[dict[str, str]] = []
    tools = ToolRegistry()

    @tools.tool(name="read_chart", description="x", input_schema={"type": "object"})
    def _read_chart(arguments: dict[str, Any], *, ctx: dict[str, Any]) -> dict[str, Any]:
        seen.append(current_tags())
        return {}

    spec = SubAgentSpec(
        name="labs", system_prompt="x", allowed_tool_names=frozenset({"read_chart"})
    )
    with query_tags(plugin="my_plugin", run_id="run-1"):
        run_subagents(
            [spec],
            "question",
            parent_tools=tools,
            parent_ctx={},
            gateway=_FakeGateway(),  # type: ignore[arg-type]
        )

    assert seen == [{"plugin": "my_plugin", "run_id": "run-1"}]


def test_subagent_model_and_tool_calls_land_in_the_runs_recorder() -> None:
    """The run record counts sub-agents' work, which happens on pool threads."""
    tools = ToolRegistry()

    @tools.tool(name="read_chart", description="x", input_schema={"type": "object"})
    def _read_chart(arguments: dict[str, Any], *, ctx: dict[str, Any]) -> dict[str, Any]:
        return {}

    specs = [
        SubAgentSpec(name=name, system_prompt="x", allowed_tool_names=frozenset({"read_chart"}))
        for name in ("labs", "meds")
    ]
    recorder = RunRecorder()
    token = current_recorder.set(recorder)
    try:
        run_subagents(
            specs,
            "question",
            parent_tools=tools,
            parent_ctx={},
            gateway=_FakeGateway(),  # type: ignore[arg-type]
        )
    finally:
        current_recorder.reset(token)

    assert recorder.model_calls == 4
    assert [(call.name, call.ok) for call in recorder.tool_calls] == [("read_chart", True)] * 2


class _FailingGateway:
    model = "claude-test"

    def __init__(self, error: Exception) -> None:
        self.error = error

    def client(self) -> SimpleNamespace:
        def create(**kwargs: Any) -> None:
            raise self.error

        return SimpleNamespace(messages=SimpleNamespace(create=create))


def test_a_subagents_gateway_error_is_raised_for_the_run_to_report() -> None:
    """An outage or refusal inside a sub-agent ends the run as LLM_UNAVAILABLE or LLM_REFUSED."""
    error = GatewayError(
        "The model call could not reach the gateway.", status_code=None, error_type="connection"
    )
    spec = SubAgentSpec(name="labs", system_prompt="x")

    with pytest.raises(GatewayError):
        run_subagents(
            [spec],
            "question",
            parent_tools=ToolRegistry(),
            parent_ctx={},
            gateway=_FailingGateway(error),  # type: ignore[arg-type]
        )


def test_any_other_subagent_failure_comes_back_as_its_result() -> None:
    """The parent decides what to do about a sub-agent that failed on its own."""
    spec = SubAgentSpec(name="labs", system_prompt="x")

    results = run_subagents(
        [spec],
        "question",
        parent_tools=ToolRegistry(),
        parent_ctx={},
        gateway=_FailingGateway(ValueError("bad prompt")),  # type: ignore[arg-type]
    )

    assert results == {"labs": "(sub-agent 'labs' failed: bad prompt)"}


def test_max_parallel_is_capped() -> None:
    """Each worker holds a database connection, so a fan-out cannot ask for unbounded threads."""
    running: list[int] = []
    peak: list[int] = [0]
    lock = threading.Lock()
    release = threading.Event()
    tools = ToolRegistry()

    @tools.tool(name="read_chart", description="x", input_schema={"type": "object"})
    def _read_chart(arguments: dict[str, Any], *, ctx: dict[str, Any]) -> dict[str, Any]:
        with lock:
            running.append(1)
            peak[0] = max(peak[0], len(running))
            # Held past the cap's worth of arrivals, so a larger pool would start more.
            if len(running) == MAX_PARALLEL:
                threading.Timer(0.3, release.set).start()
        release.wait(timeout=5)
        with lock:
            running.pop()
        return {}

    specs = [
        SubAgentSpec(name=f"s{i}", system_prompt="x", allowed_tool_names=frozenset({"read_chart"}))
        for i in range(MAX_PARALLEL + 4)
    ]
    run_subagents(
        specs,
        "question",
        parent_tools=tools,
        parent_ctx={},
        gateway=_FakeGateway(),  # type: ignore[arg-type]
        max_parallel=100,
    )

    assert peak[0] == MAX_PARALLEL


def test_a_subagent_reaches_only_the_tools_its_spec_allows() -> None:
    """A sub-agent's tools are its spec's subset of the parent's granted tools."""
    called: list[str] = []
    tools = ToolRegistry()
    for name in ("read_chart", "write_chart"):

        @tools.tool(name=name, description="x", input_schema={"type": "object"})
        def _tool(arguments: dict[str, Any], *, ctx: dict[str, Any], _name: str = name) -> dict:
            called.append(_name)
            return {}

    gateway = FakeGateway(reply(tool_use("write_chart")), reply(text("done")))
    spec = SubAgentSpec(
        name="labs", system_prompt="x", allowed_tool_names=frozenset({"read_chart"})
    )

    result = run_subagent(
        spec,
        "question",
        parent_tools=tools,
        parent_ctx={},
        gateway=gateway,  # type: ignore[arg-type]
    )

    assert result == "done"
    assert called == []
    assert [d["name"] for d in gateway.requests[0]["tools"]] == ["read_chart"]


def test_a_subagent_cannot_widen_past_the_parents_grant() -> None:
    """A spec naming a tool the parent's scoped registry lacks gets nothing for it."""
    tools = ToolRegistry()

    @tools.tool(name="read_chart", description="x", input_schema={"type": "object"})
    def _read(arguments: dict[str, Any], *, ctx: dict[str, Any]) -> dict:
        return {}

    gateway = FakeGateway(reply(text("done")))
    spec = SubAgentSpec(
        name="labs",
        system_prompt="x",
        allowed_tool_names=frozenset({"read_chart", "delete_chart"}),
    )

    run_subagent(spec, "question", parent_tools=tools, parent_ctx={}, gateway=gateway)  # type: ignore[arg-type]

    assert [d["name"] for d in gateway.requests[0]["tools"]] == ["read_chart"]


def test_a_subagent_calls_the_model_its_spec_names() -> None:
    """A cheap extraction can run on a cheap model while the parent uses a stronger one."""
    gateway = FakeGateway(reply(text("Two values.")))
    spec = SubAgentSpec(name="extract", system_prompt="Extract.", model="claude-haiku-4-5")

    answer = run_subagent(
        spec,
        "Read it.",
        parent_tools=ToolRegistry(),
        parent_ctx={"effects": []},
        gateway=gateway,  # type: ignore[arg-type]
    )

    assert answer == "Two values."
    assert gateway.requests[0]["model"] == "claude-haiku-4-5"


class _Values(BaseModelLlmJson):
    values: list[str]


class _PlainValues(BaseModel):
    values: list[str]


def test_a_subagent_asks_for_the_schema_and_effort_its_spec_names() -> None:
    """A caller that parses the answer gets JSON of its schema's shape, at the effort it set."""
    gateway = FakeGateway(reply(text('{"values": ["a", "b"]}')))
    spec = SubAgentSpec(
        name="extract", system_prompt="Extract.", output_schema=_Values, effort=Effort.MEDIUM
    )

    answer = run_subagent(
        spec,
        "Read it.",
        parent_tools=ToolRegistry(),
        parent_ctx={"effects": []},
        gateway=gateway,  # type: ignore[arg-type]
    )

    assert _Values.model_validate_json(answer).values == ["a", "b"]
    assert gateway.requests[0]["output_config"] == {
        "effort": "medium",
        "format": LlmAnthropic.output_format(_Values),
    }


def test_a_spec_with_a_schema_structured_outputs_cannot_take_is_refused_when_built() -> None:
    """So a module-level spec fails at import, where canvas validate sees it, not mid-run."""
    with pytest.raises(ValueError, match="BaseModelLlmJson"):
        SubAgentSpec(
            name="extract",
            system_prompt="Extract.",
            output_schema=_PlainValues,  # type: ignore[arg-type]
        )


def test_a_spec_with_an_effort_the_api_does_not_have_is_refused_when_built() -> None:
    """Like a bad schema, a bad effort fails where the spec is defined."""
    with pytest.raises(ValueError, match="is not a valid Effort"):
        SubAgentSpec(name="extract", system_prompt="Extract.", effort="medum")  # type: ignore[arg-type]


def test_a_spec_given_an_effort_as_text_holds_it_as_an_effort() -> None:
    """So two specs written either way are the same spec."""
    spec = SubAgentSpec(name="extract", system_prompt="Extract.", effort="low")  # type: ignore[arg-type]

    assert spec.effort is Effort.LOW
    assert spec == SubAgentSpec(name="extract", system_prompt="Extract.", effort=Effort.LOW)


def test_specs_with_the_same_schema_are_equal_and_hash_alike() -> None:
    """Specs are frozen and may be kept in sets."""
    first = SubAgentSpec(name="extract", system_prompt="Extract.", output_schema=_Values)
    second = SubAgentSpec(name="extract", system_prompt="Extract.", output_schema=_Values)
    other = SubAgentSpec(name="extract", system_prompt="Extract.", effort=Effort.LOW)

    assert first == second
    assert hash(first) == hash(second)
    assert len({first, second}) == 1
    assert first != other


def test_a_subagent_past_the_runs_deadline_ends_the_run() -> None:
    """Running out of time in a sub-agent ends the run, as it would in the parent."""
    spec = SubAgentSpec(name="labs", system_prompt="x")

    with pytest.raises(RunDeadlineExceeded):
        run_subagents(
            [spec],
            "question",
            parent_tools=ToolRegistry(),
            parent_ctx={},
            gateway=_FailingGateway(RunDeadlineExceeded("out of time")),  # type: ignore[arg-type]
        )


def test_each_subagent_worker_closes_its_database_connections(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A pool thread's connection is closed when its sub-agent finishes, failing or not."""
    closed_on: list[str] = []
    monkeypatch.setattr(
        subagent.connections,
        "close_all",
        lambda: closed_on.append(threading.current_thread().name),
    )
    specs = [SubAgentSpec(name=name, system_prompt="x") for name in ("labs", "meds")]

    run_subagents(
        specs,
        "question",
        parent_tools=ToolRegistry(),
        parent_ctx={},
        gateway=_FailingGateway(ValueError("bad prompt")),  # type: ignore[arg-type]
    )

    assert len(closed_on) == 2
    assert threading.current_thread().name not in closed_on


def test_a_subagent_is_never_given_a_composition_tool() -> None:
    """A sub-agent cannot run sub-agents of its own, so a run fans out one level."""
    tools = ToolRegistry()

    @tools.tool(
        name="summarize",
        description="x",
        input_schema={"type": "object"},
        categories=("composition",),
    )
    def _summarize(arguments: dict[str, Any], *, ctx: dict[str, Any]) -> dict[str, Any]:
        return {}

    @tools.tool(name="read_chart", description="x", input_schema={"type": "object"})
    def _read_chart(arguments: dict[str, Any], *, ctx: dict[str, Any]) -> dict[str, Any]:
        return {}

    gateway = FakeGateway(reply(text("done")))
    spec = SubAgentSpec(
        name="labs", system_prompt="x", allowed_tool_names=frozenset({"summarize", "read_chart"})
    )

    run_subagent(
        spec,
        "question",
        parent_tools=tools,
        parent_ctx={},
        gateway=gateway,  # type: ignore[arg-type]
    )

    assert [tool["name"] for tool in gateway.requests[0]["tools"]] == ["read_chart"]


@pytest.mark.parametrize("through_pool", [False, True], ids=["direct", "parallel"])
def test_a_sub_agents_tool_cannot_start_more_sub_agents(through_pool: bool) -> None:
    """The pool is sized for one level, so a nested sub-agent fails without calling the model."""
    tools = ToolRegistry()
    nested = SubAgentSpec(name="nested", system_prompt="x")
    attempts: list[str] = []

    @tools.tool(name="nest", description="x", input_schema={"type": "object"})
    def _nest(arguments: dict[str, Any], *, ctx: dict[str, Any]) -> dict[str, Any]:
        attempts.append("nest")
        return run_subagents(
            [nested], "deeper", parent_tools=tools, parent_ctx=ctx, gateway=ctx["gateway"]
        )

    gateway = FakeGateway(reply(tool_use("nest")), reply(text("done")))
    spec = SubAgentSpec(name="outer", system_prompt="x", allowed_tool_names=frozenset({"nest"}))
    ctx: dict[str, Any] = {"effects": [], "gateway": gateway}

    stand_in: Any = gateway
    if through_pool:
        result = run_subagents([spec], "go", parent_tools=tools, parent_ctx=ctx, gateway=stand_in)[
            "outer"
        ]
    else:
        result = run_subagent(spec, "go", parent_tools=tools, parent_ctx=ctx, gateway=stand_in)

    assert result == "done"
    assert attempts == ["nest"]
    # The outer sub-agent's two calls; the nested one never called the model.
    assert len(gateway.requests) == 2
    tool_result = gateway.requests[1]["messages"][-1]["content"][0]
    assert "cannot run sub-agents" in str(tool_result["content"])
