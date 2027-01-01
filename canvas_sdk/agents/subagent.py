"""Sub-agent helpers — focused, parallel LLM calls within a parent agent's turn.

A sub-agent is a *role*, not a class. :class:`SubAgentSpec` captures the
parameters of one focused LLM call: a persona system prompt, a tool
subset (scoped from the parent's manifest-granted catalog), and a turn
budget. The parent invokes one or more sub-agents inside its own
``run()`` to delegate narrow sub-questions and synthesize the results.

Use cases worth fanning out for:

- **Pre-visit brief** — spawn focused sub-agents per chart-domain
  (recent labs, recent meds, recent visits, outstanding tasks) in
  parallel; parent assembles the brief. Each sub-agent has a tight
  context window scoped to its domain.
- **Multi-channel drafting** — patient message + chart note + team
  ping drafted in parallel by personas tuned for each audience.
- **Cohort comparison** — per-dimension reasoning across similar
  patients.

Sub-agents share the parent's ``ctx`` dict (patient_id, staff_id,
effects accumulator, note_id) so any write effects they originate flow
into the same dispatch queue. They have NO separate persistent state,
and no ``scope_key``; they run inside the parent's run, which is
serialized on its scope. A sub-agent's tool subset is intersected with the parent's
manifest-granted catalog (via :meth:`ToolRegistry.scope`), so a
sub-agent can never access tools the parent itself isn't allowed to
use. The manifest stays the security boundary.

Parallelism is via ``canvas_sdk.utils.http.ThreadPoolExecutor`` (the
sandbox-allowlisted re-export of :class:`concurrent.futures.ThreadPoolExecutor`).
Each worker thread runs in the parent's plugin database context (plugin,
custom-data namespace, access level), which is thread-local, and closes its
database connection when its sub-agent finishes. Anthropic's Python client is
thread-safe; list appends on the shared ``effects`` accumulator are atomic in
CPython.

If a sub-agent ever needs durable state, event-driven invocation, or
cross-plugin reuse, that's the signal to promote it to a full
:class:`AgentPlugin` subclass — those are agents, not roles.
"""

import logging
from collections.abc import Callable, Iterable
from contextvars import ContextVar
from dataclasses import dataclass, field
from typing import Any

from django.db import connections

from canvas_sdk.agents.gateway import GatewayError, LLMGateway
from canvas_sdk.agents.run_record import RunDeadlineExceeded, current_recorder
from canvas_sdk.agents.tool_loop import Effort, run_tool_loop, streams_reply
from canvas_sdk.agents.tool_registry import ToolRegistry
from canvas_sdk.clients.llms.libraries.llm_anthropic import LlmAnthropic
from canvas_sdk.clients.llms.structures.base_model_llm_json import BaseModelLlmJson
from canvas_sdk.utils.http import ThreadPoolExecutor
from canvas_sdk.utils.sql_tags import current_tags, query_tags
from canvas_sdk.v1.plugin_database_context import (
    get_access_level,
    get_current_plugin,
    get_current_schema,
    plugin_database_context,
)

log = logging.getLogger("plugin_runner_logger")

# The most sub-agents run_subagents runs at once.
MAX_PARALLEL = 8
# The category of tools that run sub-agents. A sub-agent is never given one, so a run fans
# out one level, which the plugin runner's database pool is sized for.
COMPOSITION_CATEGORY = "composition"


@dataclass(frozen=True)
class SubAgentSpec:
    """Configuration for one focused sub-agent invocation.

    Attributes:
        name: Identifier for logs and the keys of the
            :func:`run_subagents` result dict. Keep short and
            machine-friendly (e.g. ``"labs_trends"``).
        system_prompt: The persona prompt for this sub-agent. Should be
            narrow and specific — that's the whole point of fanning
            out. Avoid restating the parent's mission.
        allowed_tool_names: Tool names this sub-agent may use. MUST be
            a subset of the parent's manifest-granted catalog; names
            outside the parent's catalog are silently dropped at
            scope-time, as are ``@composition`` tools, so a sub-agent never
            runs sub-agents of its own. Keep tight — one of the wins of fan-out is
            that the model isn't distracted by tools it can't use here.
        max_turns: Cap on tool-use loop iterations. Default 4 — most
            domain-scoped sub-agents converge in 1-2 turns. Bump if
            the persona genuinely needs multi-step reasoning.
        max_tokens: Anthropic max_tokens per turn. Default 2048 —
            sub-agents return summaries, not essays.
        model: The model this sub-agent calls, and its tools' own model calls; the
            gateway's default when unset. A cheap model suits a narrow extraction, a
            stronger one a harder read. The gateway refuses a model the organization has
            not enabled.
        output_schema: A ``BaseModelLlmJson`` subclass the answer must match, for a
            caller that parses it rather than reading it: the final text is JSON of that
            shape. Checked when the spec is built, so a schema structured outputs cannot
            express fails at import rather than mid-run. The answer is still ``""`` when
            the loop stops before the model ends its turn, and :func:`run_subagents`
            reports a failed sub-agent as a ``"(sub-agent ... failed: ...)"`` string, so
            check for both before parsing.
        effort: How much the model thinks on each call, an :class:`Effort` such as
            ``Effort.MEDIUM``. Checked when the spec is built, like ``output_schema``.

        Both apply to the calls the sub-agent's own loop makes; a tool's own model
        calls, such as ``read_document``'s reader, do not get them.
    """

    name: str
    system_prompt: str
    allowed_tool_names: frozenset[str] = field(default_factory=frozenset)
    max_turns: int = 4
    max_tokens: int = 2048
    model: str | None = None
    output_schema: type[BaseModelLlmJson] | None = None
    effort: Effort | None = None

    def __post_init__(self) -> None:
        """Refuse an output schema or effort the API cannot take, before any call."""
        if self.output_schema is not None:
            LlmAnthropic.output_format(self.output_schema)
        if self.effort is not None:
            # Frozen, so the field is set directly: a plain "medium" is stored as its Effort.
            object.__setattr__(self, "effort", Effort(self.effort))


# How many sub-agents the current thread is inside; a pool thread is given its caller's.
_SUBAGENT_DEPTH: ContextVar[int] = ContextVar("subagent_depth", default=0)


def run_subagent(
    spec: SubAgentSpec,
    user_message: str,
    *,
    parent_tools: ToolRegistry,
    parent_ctx: dict[str, Any],
    gateway: LLMGateway,
) -> str:
    """Run one sub-agent's focused tool-use loop and return its final text.

    A :func:`run_tool_loop` with the spec's persona, tool subset, and limits, starting
    from ``user_message`` alone. Tool errors go back to the model as ``is_error``
    results so the sub-agent can recover; errors from the LLM call propagate to the
    caller.

    Args:
        spec: Persona, tool subset, and limits for this sub-agent.
        user_message: The question/task the parent is delegating. Sub-
            agents start fresh per call — they have no message history.
        parent_tools: The parent agent's tool registry. ``spec``'s
            tool subset is intersected against this via :meth:`ToolRegistry.scope`.
        parent_ctx: The parent's tool context (patient_id, staff_id,
            effects list, note_id, etc.). Shared — write effects from
            the sub-agent flow into the parent's accumulator.
        gateway: The parent's :class:`LLMGateway`. Reused as-is; the
            Anthropic client is thread-safe.

    Returns:
        The sub-agent's final text response, stripped. Empty string if
        the loop stops before the model ends its turn, or if the final
        turn produced no text.
    """
    # The worker pool is sized for one level, so a sub-agent's tool cannot start more.
    if _SUBAGENT_DEPTH.get() >= 1:
        raise ValueError("A sub-agent cannot run sub-agents of its own.")
    depth_token = _SUBAGENT_DEPTH.set(_SUBAGENT_DEPTH.get() + 1)
    # The sub-agent's text is for its parent, never streamed to the person waiting.
    token = streams_reply.set(False)
    try:
        result = run_tool_loop(
            gateway,
            tools=parent_tools.scope(
                name
                for name in spec.allowed_tool_names
                if COMPOSITION_CATEGORY not in parent_tools.categories_for(name)
            ),
            ctx=parent_ctx,
            system=spec.system_prompt,
            messages=[{"role": "user", "content": user_message}],
            max_turns=spec.max_turns,
            max_tokens=spec.max_tokens,
            model=spec.model,
            output_schema=spec.output_schema,
            effort=spec.effort,
        )
    finally:
        streams_reply.reset(token)
        _SUBAGENT_DEPTH.reset(depth_token)
    if result.stopped != "end_turn":
        log.warning(f"SubAgent[{spec.name}] stopped without finishing ({result.stopped})")
        return ""
    return result.text


def _in_database_context_of_this_thread(fn: Callable[..., str]) -> Callable[..., str]:
    """Wrap ``fn`` to run on a worker thread in the calling thread's plugin database context.

    The plugin, custom-data namespace, and access level are thread-local, so a worker
    thread would otherwise read and write without them. The run's recorder and the tags on
    its queries are context variables, which a pool thread does not inherit, so they are
    carried over the same way.
    The worker's database connection is closed when ``fn`` returns, since the pool's
    threads are not reused by anything that would close it.
    """
    plugin = get_current_plugin()
    namespace = get_current_schema()
    access_level = get_access_level()
    recorder = current_recorder.get()
    depth = _SUBAGENT_DEPTH.get()
    tags = current_tags()

    def run_in_context(*args: Any, **kwargs: Any) -> str:
        token = current_recorder.set(recorder)
        depth_token = _SUBAGENT_DEPTH.set(depth)
        try:
            with query_tags(**tags):
                if plugin is None:
                    return fn(*args, **kwargs)
                with plugin_database_context(
                    plugin, namespace=namespace, access_level=access_level
                ):
                    return fn(*args, **kwargs)
        finally:
            _SUBAGENT_DEPTH.reset(depth_token)
            current_recorder.reset(token)
            connections.close_all()

    return run_in_context


def run_subagents(
    specs: Iterable[SubAgentSpec],
    user_message: str,
    *,
    parent_tools: ToolRegistry,
    parent_ctx: dict[str, Any],
    gateway: LLMGateway,
    max_parallel: int = 4,
) -> dict[str, str]:
    """Run multiple sub-agents in parallel; return ``{spec.name: final_text}``.

    A failed sub-agent's entry is a string starting with
    ``"(sub-agent ... failed: ...)"`` rather than its result — the
    parent can decide whether to mention the failure or proceed with
    the rest. A gateway error (:class:`GatewayError`) or the run reaching
    its deadline is raised instead, so it ends the run the way it would in
    the parent. Order of the returned dict is insertion order of
    ``specs`` (regardless of completion order).

    Args:
        specs: Sub-agent configurations. ``spec.name`` must be unique
            within the call — duplicates clobber each other in the
            result dict.
        user_message: Shared delegation prompt. To give each sub-agent
            a different question, run them via :func:`run_subagent`
            directly or wrap them in a parent-side dispatch step.
        parent_tools: The parent agent's tool registry.
        parent_ctx: The parent's tool context. Shared across all
            sub-agents — write effects from any sub-agent land in the
            same accumulator.
        gateway: The parent's :class:`LLMGateway`.
        max_parallel: Upper bound on concurrent sub-agents, at most
            :data:`MAX_PARALLEL` (each worker thread holds its own database
            connection). Defaults to 4.

    Returns:
        Mapping of spec name to final text. Other failures are returned as
        diagnostic strings, not raised.
    """
    spec_list = list(specs)
    if not spec_list:
        return {}

    workers = min(len(spec_list), max(1, min(max_parallel, MAX_PARALLEL)))
    results: dict[str, str] = {spec.name: "" for spec in spec_list}
    in_parent_context = _in_database_context_of_this_thread(run_subagent)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        future_to_name = {
            pool.submit(
                in_parent_context,
                spec,
                user_message,
                parent_tools=parent_tools,
                parent_ctx=parent_ctx,
                gateway=gateway,
            ): spec.name
            for spec in spec_list
        }
        for future, name in future_to_name.items():
            try:
                results[name] = future.result()
            except (GatewayError, RunDeadlineExceeded):
                pool.shutdown(wait=False, cancel_futures=True)
                raise
            except Exception as exc:
                log.exception(f"SubAgent[{name}] failed")
                results[name] = f"(sub-agent {name!r} failed: {exc!s})"
    return results


__exports__ = ("SubAgentSpec", "run_subagent", "run_subagents")
