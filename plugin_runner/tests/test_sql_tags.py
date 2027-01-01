"""Tests that the runner tags the queries a plugin's handlers and agents issue."""

import re
from collections.abc import Generator
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

import pytest
from django.db import connection
from django.db.backends.signals import connection_created

import settings
from canvas_generated.messages.plugins_pb2 import RunAgentRequest
from canvas_sdk.events import EventRequest, EventType
from canvas_sdk.utils.sql_tags import _sql_tags_wrapper, install_sql_tags
from plugin_runner.plugin_runner import LOADED_PLUGINS, PluginRunner, main

AGENT_ID = "test_agent_plugin.agents.echo_agent:EchoAgent"


@pytest.fixture
def statements(db: None) -> Generator[list[str], None, None]:
    """Each statement as it reaches the database, after the tags are added."""
    seen: list[str] = []

    def record(execute: Any, sql: str, params: Any, many: bool, context: Any) -> Any:
        seen.append(sql)
        return execute(sql, params, many, context)

    install_sql_tags(type(connection), connection)
    with connection.execute_wrapper(record):
        yield seen
    connection.execute_wrappers.remove(_sql_tags_wrapper)


def _query(statement: str) -> int:
    with connection.cursor() as cursor:
        cursor.execute(statement)
        return cursor.fetchone()[0]


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_a_handlers_queries_name_its_plugin(
    install_test_plugin: Path,
    load_test_plugins: None,
    statements: list[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Queries from deciding to respond and from responding share one execution id."""
    ((key, plugin),) = [item for item in LOADED_PLUGINS.items() if "example_plugin" in item[0]]
    _, path, classname = key.split(":")
    monkeypatch.setattr(plugin["class"], "accept_event", lambda self: _query("SELECT 1") == 1)
    monkeypatch.setattr(plugin["class"], "compute", lambda self: [][: _query("SELECT 2")])

    list(PluginRunner().HandleEvent(EventRequest(type=EventType.UNKNOWN), None))
    _query("SELECT 3")

    accept, compute, after = statements
    tags = (
        rf"/\*event='UNKNOWN',handler='{re.escape(path)}\.{classname}',"
        r"plugin='example_plugin',plugin_execution_id='([0-9a-f]{16})'\*/"
    )
    first, second = (
        re.fullmatch(f"SELECT 1 {tags}", accept),
        re.fullmatch(f"SELECT 2 {tags}", compute),
    )
    assert first and second
    assert first[1] == second[1]
    assert after == "SELECT 3"


@pytest.mark.parametrize("install_test_plugin", ["test_agent_plugin"], indirect=True)
def test_an_agents_queries_name_its_run(
    install_test_plugin: Path,
    load_test_plugins: None,
    statements: list[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Queries an agent issues carry its plugin, its class and the run's id."""
    plugin = LOADED_PLUGINS[f"test_agent_plugin:{AGENT_ID}"]
    plugin["secrets"] = {
        "INFERENCE_GATEWAY_URL": "https://inference-dev.canvasmedical.com",
        "INFERENCE_GATEWAY_KEY": "cnvs_sk_test_plugin",
    }
    monkeypatch.setattr(plugin["class"], "load_state", lambda self, key: _query("SELECT 1"))

    request = RunAgentRequest(
        agent_id=AGENT_ID, scope_key="s", run_id="run-1", plugin_name="test_agent_plugin"
    )
    list(PluginRunner().RunAgent(request, None))

    assert statements[0] == (
        "SELECT 1 /*agent='test_agent_plugin.agents.echo_agent.EchoAgent',"
        "plugin='test_agent_plugin',run_id='run-1'*/"
    )


@pytest.mark.parametrize("enabled", [False, True])
@patch("plugin_runner.plugin_runner.reconcile_plugins")
@patch("plugin_runner.plugin_runner.add_PluginRunnerServicer_to_server")
@patch("plugin_runner.plugin_runner.grpc")
def test_the_runner_tags_queries_only_when_told_to(
    mock_grpc: MagicMock,
    _mock_add_servicer: MagicMock,
    _mock_reconcile: MagicMock,
    monkeypatch: pytest.MonkeyPatch,
    enabled: bool,
) -> None:
    """SQL_COMMENTER_ENABLED, off by default, decides whether new connections get the wrapper."""
    monkeypatch.setattr(settings, "SQL_COMMENTER_ENABLED", enabled)
    mock_grpc.server.return_value.wait_for_termination.side_effect = KeyboardInterrupt

    try:
        main(specified_plugin_paths=[])
    finally:
        connected = connection_created.disconnect(install_sql_tags)

    assert connected is enabled
