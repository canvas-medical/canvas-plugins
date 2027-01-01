import base64
import json
import logging
import pickle
import shutil
import signal
import sys
import threading
import time
from base64 import b64encode
from collections.abc import Callable, Iterator
from http import HTTPStatus
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, Mock, patch

import pytest
from django.core.exceptions import ImproperlyConfigured

import plugin_runner.plugin_runner as plugin_runner_module
import settings
from canvas_generated.messages.effects_pb2 import Effect, EffectType
from canvas_generated.messages.events_pb2 import EventRecipients
from canvas_generated.messages.plugins_pb2 import (
    GetEventTypePluginsRequest,
    GetRegisteredEventTypesRequest,
    ReloadPluginRequest,
    ReloadPluginsRequest,
    UnloadPluginRequest,
)
from canvas_sdk.agents.base import MAX_MODEL_CALLS
from canvas_sdk.agents.gateway import LLMGateway, ModelCallLimitReached
from canvas_sdk.agents.run_record import DEADLINE_MARGIN_SECONDS, RunDeadlineExceeded
from canvas_sdk.effects.payment_processor import (
    AddPaymentMethodResponse,
    CardTransaction,
    PaymentMethod,
    PaymentProcessorForm,
    PaymentProcessorMetadata,
    RemovePaymentMethodResponse,
)
from canvas_sdk.effects.simple_api import AcceptConnection, DenyConnection, Response
from canvas_sdk.events import Event, EventRequest, EventType
from canvas_sdk.utils import metrics
from plugin_runner.event_registry import NOT_READY, EventRegistry
from plugin_runner.plugin_runner import (
    ENVIRONMENT,
    EVENT_HANDLER_MAP,
    HANDLER_CALL_SECONDS,
    LOADED_PLUGINS,
    STARTUP_RETRY_LIMIT,
    SYNCHRONIZER_HAS_CONNECTED,
    PluginRunner,
    _load_plugin_handlers,
    handler_gateway,
    import_plugin,
    main,
    publish_message,
    rebuild_event_routes,
    reconcile_plugins,
    reload_plugin,
    remove_plugin,
    sandbox_plugin_handlers,
    synchronize_plugins,
    synchronize_plugins_and_report_errors,
)
from plugin_runner.sandbox import EvaluatedModules, Sandbox, SandboxMode, sandbox_from_module
from settings import CHANNEL_NAME, PLUGIN_DIRECTORY


@pytest.fixture
def plugin_runner() -> PluginRunner:
    """Fixture to initialize PluginRunner with mocks."""
    runner = PluginRunner()
    runner.statsd_client = MagicMock()  # type: ignore[attr-defined]
    return runner


@pytest.mark.parametrize("install_test_plugin", ["cross_plugin_thief"], indirect=True)
def test_import_plugin_rejects_foreign_package_handler(
    install_test_plugin: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """Test that a plugin cannot load a handler from a different plugin's package."""
    with caplog.at_level(logging.ERROR):
        result = import_plugin(install_test_plugin)

    assert result is False
    assert any("foreign package" in record.message for record in caplog.records)


def test_import_plugin_logs_missing_manifest_without_exception_info(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """A plugin directory without a manifest logs an error carrying no
    exception info, since no exception is active at that point.
    """
    plugin_path = tmp_path / "no_manifest_plugin"
    plugin_path.mkdir()

    with caplog.at_level(logging.ERROR):
        result = import_plugin(plugin_path)

    assert result is False
    [record] = [r for r in caplog.records if "missing CANVAS_MANIFEST.json" in r.message]
    assert record.levelno == logging.ERROR
    assert record.exc_info is None


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_reconcile_plugins_with_valid_plugin(
    install_test_plugin: Path, load_test_plugins: None
) -> None:
    """Test loading plugins with a valid plugin."""
    assert "example_plugin:example_plugin.handlers.my_handler:Handler" in LOADED_PLUGINS
    assert (
        LOADED_PLUGINS["example_plugin:example_plugin.handlers.my_handler:Handler"]["active"]
        is True
    )


@pytest.mark.parametrize("install_test_plugin", ["test_module_imports_plugin"], indirect=True)
def test_reconcile_plugins_with_imports_within_plugin_package(
    install_test_plugin: Path,
    plugin_runner: PluginRunner,
    load_test_plugins: None,
    db: None,
) -> None:
    """Test loading plugins with a valid plugin that imports other modules within the current plugin package."""
    assert (
        "test_module_imports_plugin:test_module_imports_plugin.handlers.my_handler:Handler"
        in LOADED_PLUGINS
    )
    assert (
        LOADED_PLUGINS[
            "test_module_imports_plugin:test_module_imports_plugin.handlers.my_handler:Handler"
        ]["active"]
        is True
    )

    result = list(plugin_runner.HandleEvent(EventRequest(type=EventType.UNKNOWN), None))

    assert len(result) == 1
    assert result[0].success is True
    assert len(result[0].effects) == 1
    assert result[0].effects[0].type == EffectType.LOG
    assert result[0].effects[0].payload == "Successfully imported!"


def test_environment_exposes_customer_identifier_and_time_zone() -> None:
    """The ENVIRONMENT dict passed to BaseHandler.__init__ as ``self.environment``
    must expose both the customer identifier and the installation time zone so
    plugin authors can render times in the instance's local zone.
    """
    from settings import CUSTOMER_IDENTIFIER, INSTALLATION_TIME_ZONE

    assert ENVIRONMENT["CUSTOMER_IDENTIFIER"] == CUSTOMER_IDENTIFIER
    assert ENVIRONMENT["INSTALLATION_TIME_ZONE"] == INSTALLATION_TIME_ZONE
    # INSTALLATION_TIME_ZONE should be a non-empty IANA name; we don't validate
    # against pytz/zoneinfo here because the env var is set externally and a
    # bad value would surface in plugins, not in the runner.
    assert isinstance(ENVIRONMENT["INSTALLATION_TIME_ZONE"], str)
    assert ENVIRONMENT["INSTALLATION_TIME_ZONE"]


def test_handle_event_with_unknown_event_type(plugin_runner: PluginRunner) -> None:
    """Test that HandleEvent does not raise when receiving an event type unknown to the proto."""
    unknown_event_type = (
        999999  # simulates a newer home-app sending an event the proto doesn't know
    )
    result = list(
        plugin_runner.HandleEvent(EventRequest(type=unknown_event_type), None)  # type: ignore[arg-type]
    )

    assert len(result) == 1
    assert result[0].success is True
    assert len(result[0].effects) == 0


def _handle_event_measure_calls(measure: Mock) -> list:
    """Return the calls to metrics.measure that time HandleEvent itself."""
    return [
        c
        for c in measure.call_args_list
        if (c.args[0] if c.args else c.kwargs["name"]).endswith("PluginRunner.HandleEvent")
    ]


def test_handle_event_is_not_timed_when_no_handler_responds(plugin_runner: PluginRunner) -> None:
    """An event no loaded handler responds to records no HandleEvent timing."""
    EVENT_HANDLER_MAP.clear()

    with patch("plugin_runner.plugin_runner.metrics.measure", wraps=metrics.measure) as measure:
        result = list(plugin_runner.HandleEvent(EventRequest(type=EventType.PATIENT_CREATED), None))

    assert result[0].success is True
    assert _handle_event_measure_calls(measure) == []
    EVENT_HANDLER_MAP.clear()


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_handle_event_is_timed_when_a_handler_responds(
    install_test_plugin: Path,
    plugin_runner: PluginRunner,
    load_test_plugins: None,
    db: None,
) -> None:
    """An event a loaded handler responds to records a HandleEvent timing tagged with the event."""
    with patch("plugin_runner.plugin_runner.metrics.measure", wraps=metrics.measure) as measure:
        list(plugin_runner.HandleEvent(EventRequest(type=EventType.UNKNOWN), None))

    calls = _handle_event_measure_calls(measure)
    assert len(calls) == 1
    assert calls[0].kwargs["extra_tags"] == {"event": "UNKNOWN"}


@pytest.mark.parametrize(
    "install_test_plugin",
    [
        "test_module_imports_outside_plugin_v1",
        "test_module_imports_outside_plugin_v2",
        "test_module_imports_outside_plugin_v3",
    ],
    indirect=True,
)
def test_import_plugin_with_imports_outside_plugin_package(
    install_test_plugin: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """Test loading plugins with an invalid plugin that imports other modules outside the current plugin package."""
    with caplog.at_level(logging.ERROR):
        import_plugin(install_test_plugin)

    assert any("Error importing module" in record.message for record in caplog.records), (
        "log.error() was not called with the expected message."
    )


@pytest.mark.parametrize(
    "install_test_plugin",
    [
        "test_module_forbidden_imports_plugin",
    ],
    indirect=True,
)
def test_import_plugin_with_forbidden_imports(
    install_test_plugin: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """Test loading plugins with an invalid plugin that imports forbidden modules."""
    with caplog.at_level(logging.ERROR):
        import_plugin(install_test_plugin)

    assert any("Error importing module" in record.message for record in caplog.records), (
        "log.error() was not called with the expected message."
    )


@pytest.mark.parametrize(
    "install_test_plugin",
    [
        "test_module_forbidden_imports_runtime_plugin",
    ],
    indirect=True,
)
def test_import_plugin_with_forbidden_imports_at_runtime(
    install_test_plugin: Path,
) -> None:
    """Test loading plugins with an invalid plugin that imports forbidden modules at runtime."""
    with pytest.raises(ImportError, match="is not an allowed import."):
        import_plugin(install_test_plugin)
        class_handler = LOADED_PLUGINS[
            "test_module_forbidden_imports_runtime_plugin:test_module_forbidden_imports_runtime_plugin.handlers.my_handler:Handler"
        ]["class"]
        class_handler(Event(EventRequest(type=EventType.UNKNOWN))).compute()


@pytest.mark.parametrize(
    "install_test_plugin",
    [
        "test_implicit_imports_plugin",
    ],
    indirect=True,
)
def test_plugin_that_implicitly_imports_allowed_modules(
    install_test_plugin: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """Test loading plugins with a plugin that implicitly imports allowed modules."""
    with caplog.at_level(logging.INFO):
        import_plugin(install_test_plugin)
        class_handler = LOADED_PLUGINS[
            "test_implicit_imports_plugin:test_implicit_imports_plugin.handlers.my_handler:Allowed"
        ]["class"]
        class_handler(Event(EventRequest(type=EventType.UNKNOWN))).compute()

    assert any("Hello, World!" in record.message for record in caplog.records), (
        "log.info() with Template.render() was not called."
    )


@pytest.mark.parametrize(
    "install_test_plugin",
    [
        "test_implicit_imports_plugin",
    ],
    indirect=True,
)
def test_plugin_that_implicitly_imports_forbidden_modules(
    install_test_plugin: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """Test loading plugins with an invalid plugin that implicitly imports forbidden modules."""
    with (
        caplog.at_level(logging.INFO),
        pytest.raises(ImportError, match="'os' is not an allowed import."),
    ):
        import_plugin(install_test_plugin)
        class_handler = LOADED_PLUGINS[
            "test_implicit_imports_plugin:test_implicit_imports_plugin.handlers.my_handler:Forbidden"
        ]["class"]
        class_handler(Event(EventRequest(type=EventType.UNKNOWN))).compute()

    assert any("os list dir" in record.message for record in caplog.records) is False, (
        "log.info() with os.listdir() was called."
    )


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_import_plugin_with_missing_manifest(
    install_test_plugin: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """Test that a plugin with a missing manifest file fails to load gracefully."""
    manifest_file = install_test_plugin / "CANVAS_MANIFEST.json"
    manifest_file.unlink()

    with caplog.at_level(logging.ERROR):
        result = import_plugin(install_test_plugin)

    assert result is False
    assert any("missing CANVAS_MANIFEST.json" in record.message for record in caplog.records), (
        "Expected log message about missing manifest was not found"
    )


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_import_plugin_logs_success_with_version_and_handler_count(
    install_test_plugin: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """Test that import_plugin emits a success log including version and handler count."""
    with caplog.at_level(logging.INFO):
        result = import_plugin(install_test_plugin)

    assert result is True

    success_messages = [
        record.message
        for record in caplog.records
        if "Successfully loaded plugin" in record.message
    ]
    assert len(success_messages) == 1, (
        f"Expected exactly one success log message, got: {success_messages}"
    )
    # example_plugin's manifest declares plugin_version 0.0.1 and one handler.
    assert "example_plugin" in success_messages[0]
    assert "0.0.1" in success_messages[0]
    assert "1/1 handlers loaded" in success_messages[0]


@pytest.mark.parametrize("install_test_plugin", ["cross_plugin_thief"], indirect=True)
def test_import_plugin_logs_warning_when_handler_fails(
    install_test_plugin: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """Test that import_plugin emits a warning log when at least one handler fails."""
    with caplog.at_level(logging.WARNING):
        result = import_plugin(install_test_plugin)

    assert result is False

    warning_messages = [
        record.message for record in caplog.records if "loaded with errors" in record.message
    ]
    assert len(warning_messages) == 1, (
        f"Expected exactly one warning log message, got: {warning_messages}"
    )
    # cross_plugin_thief declares one handler from a foreign package, so 0/1 should load.
    assert "cross_plugin_thief" in warning_messages[0]
    assert "0/1 handlers loaded successfully" in warning_messages[0]


def _manifest_handlers(path: Path) -> list[dict[str, Any]]:
    """Read the declared handlers from a plugin's manifest, as the runner does."""
    components = json.loads((path / "CANVAS_MANIFEST.json").read_text())["components"]
    return (
        components.get("protocols", [])
        + components.get("applications", [])
        + components.get("handlers", [])
    )


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_sandbox_plugin_handlers_returns_success_results(install_test_plugin: Path) -> None:
    """sandbox_plugin_handlers returns a success result, with its executed scope, per handler."""
    handlers = _manifest_handlers(install_test_plugin)

    results = sandbox_plugin_handlers(install_test_plugin.name, install_test_plugin, handlers)

    assert len(results) == len(handlers)
    assert all(r.error is None for r in results)
    assert all(r.scope is not None for r in results)
    assert all(r.name_and_class is not None for r in results)


@pytest.mark.parametrize(
    "install_test_plugin", ["test_module_forbidden_imports_plugin"], indirect=True
)
def test_sandbox_plugin_handlers_reports_forbidden_import(install_test_plugin: Path) -> None:
    """A forbidden module-level import surfaces as a reportable error result, and
    sandbox_plugin_handlers does not mutate global LOADED_PLUGINS.
    """
    before = set(LOADED_PLUGINS)
    handlers = _manifest_handlers(install_test_plugin)

    results = sandbox_plugin_handlers(install_test_plugin.name, install_test_plugin, handlers)

    failures = [r for r in results if r.error is not None]
    assert failures
    assert all(isinstance(r.error, ImportError) for r in failures)
    assert all(r.report for r in failures)
    assert all(r.scope is None for r in failures)
    # purely diagnostic: no runtime registration side effects
    assert set(LOADED_PLUGINS) == before


@pytest.mark.parametrize("install_test_plugin", ["cross_plugin_thief"], indirect=True)
def test_sandbox_plugin_handlers_flags_foreign_package_without_reporting(
    install_test_plugin: Path,
) -> None:
    """A handler declared from a foreign package is flagged as an error but not
    marked for Sentry reporting (developer fault, not a runtime fault).
    """
    handlers = _manifest_handlers(install_test_plugin)

    results = sandbox_plugin_handlers(install_test_plugin.name, install_test_plugin, handlers)

    foreign = [r for r in results if r.error is not None and not r.report]
    assert foreign
    assert all("foreign package" in str(r.error) for r in foreign)
    assert all(r.name_and_class is None for r in foreign)


@pytest.mark.parametrize("install_test_plugin", ["shared_module_handlers"], indirect=True)
def test_sandbox_plugin_handlers_executes_each_module_once(install_test_plugin: Path) -> None:
    """Handlers declared from the same module execute that module a single time.

    A plugin that groups N handlers into one module used to compile and execute
    that module N times, which dominates load time for handler-dense plugins.
    """
    handlers = _manifest_handlers(install_test_plugin)
    executed: list[str] = []

    def _counting_sandbox_from_module(
        base_path: Path,
        module_name: str,
        evaluated_modules: EvaluatedModules | None = None,
        mode: SandboxMode = SandboxMode.STRICT,
    ) -> Sandbox:
        executed.append(module_name)
        return sandbox_from_module(base_path, module_name, evaluated_modules, mode)

    with patch("plugin_runner.plugin_runner.sandbox_from_module", _counting_sandbox_from_module):
        results = sandbox_plugin_handlers(install_test_plugin.name, install_test_plugin, handlers)

    assert len(results) == len(handlers)
    assert all(r.error is None for r in results)

    # Four handlers, but only the two distinct modules they live in are executed.
    assert sorted(executed) == [
        "shared_module_handlers.handlers.grouped",
        "shared_module_handlers.handlers.solo",
    ]


@pytest.mark.parametrize("install_test_plugin", ["shared_module_handlers"], indirect=True)
def test_sandbox_plugin_handlers_shares_scope_within_a_module(install_test_plugin: Path) -> None:
    """Handlers from one module share that module's scope; separate modules do not.

    Sharing keeps module-level state single-instance, so two handlers in the same
    file see the same objects rather than one copy each.
    """
    handlers = _manifest_handlers(install_test_plugin)

    results = sandbox_plugin_handlers(install_test_plugin.name, install_test_plugin, handlers)

    scopes = {r.handler["class"].split(":")[0]: r.scope for r in results if r.scope is not None}
    grouped = [r.scope for r in results if "grouped:" in r.handler["class"]]
    solo = [r.scope for r in results if "solo:" in r.handler["class"]]

    assert len(grouped) == 3
    assert all(scope is grouped[0] for scope in grouped)
    assert len(solo) == 1
    assert solo[0] is not grouped[0]

    grouped_scope, solo_scope = grouped[0], solo[0]
    assert grouped_scope is not None
    assert solo_scope is not None

    # Each module's classes resolve out of its own shared scope.
    assert {"AlphaHandler", "BetaHandler", "GammaHandler"} <= set(grouped_scope)
    assert "SoloHandler" in solo_scope
    assert len(scopes) == 2


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_reconcile_plugins_keeps_existing_plugin_active(
    install_test_plugin: Path, load_test_plugins: None
) -> None:
    """Test reloading a plugin."""
    reconcile_plugins()

    assert "example_plugin:example_plugin.handlers.my_handler:Handler" in LOADED_PLUGINS
    assert (
        LOADED_PLUGINS["example_plugin:example_plugin.handlers.my_handler:Handler"]["active"]
        is True
    )


EXAMPLE_HANDLER_KEY = "example_plugin:example_plugin.handlers.my_handler:Handler"


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_reload_plugin_keeps_routes_registered_during_reload(
    install_test_plugin: Path, load_test_plugins: None
) -> None:
    """reload_plugin keeps the previous handlers routable until the new version
    has finished importing, so a reload never drops the plugin's routes.
    """
    events_before = {
        event for event, names in EVENT_HANDLER_MAP.items() if EXAMPLE_HANDLER_KEY in names
    }
    assert EXAMPLE_HANDLER_KEY in LOADED_PLUGINS
    assert events_before

    observed: dict[str, bool] = {}
    real_load = import_plugin

    def spy(path: Path) -> bool:
        # While the new version is importing, the old handler must still be routed.
        observed["still_routed"] = all(
            EXAMPLE_HANDLER_KEY in EVENT_HANDLER_MAP[event] for event in events_before
        )
        return real_load(path)

    with patch("plugin_runner.plugin_runner.import_plugin", side_effect=spy):
        reload_plugin(install_test_plugin)

    assert observed["still_routed"] is True
    assert EXAMPLE_HANDLER_KEY in LOADED_PLUGINS
    assert LOADED_PLUGINS[EXAMPLE_HANDLER_KEY]["active"] is True
    assert all(EXAMPLE_HANDLER_KEY in EVENT_HANDLER_MAP[event] for event in events_before)


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_reload_plugin_preserves_previous_version_on_import_error(
    install_test_plugin: Path, load_test_plugins: None
) -> None:
    """If the new version raises while importing, the previous version stays live
    and routed rather than being unloaded.
    """
    events_before = {
        event for event, names in EVENT_HANDLER_MAP.items() if EXAMPLE_HANDLER_KEY in names
    }
    assert EXAMPLE_HANDLER_KEY in LOADED_PLUGINS
    assert events_before

    with patch(
        "plugin_runner.plugin_runner.import_plugin",
        side_effect=RuntimeError("boom"),
    ):
        reload_plugin(install_test_plugin)

    assert EXAMPLE_HANDLER_KEY in LOADED_PLUGINS
    assert LOADED_PLUGINS[EXAMPLE_HANDLER_KEY]["active"] is True
    assert all(EXAMPLE_HANDLER_KEY in EVENT_HANDLER_MAP[event] for event in events_before)


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_reload_plugin_preserves_previous_version_when_load_reports_failure(
    install_test_plugin: Path, load_test_plugins: None
) -> None:
    """If the new version fails to load (returns False), the previous version
    stays live and routed rather than being unloaded.
    """
    events_before = {
        event for event, names in EVENT_HANDLER_MAP.items() if EXAMPLE_HANDLER_KEY in names
    }
    assert EXAMPLE_HANDLER_KEY in LOADED_PLUGINS
    assert events_before

    with patch("plugin_runner.plugin_runner.import_plugin", return_value=False):
        reload_plugin(install_test_plugin)

    assert EXAMPLE_HANDLER_KEY in LOADED_PLUGINS
    assert LOADED_PLUGINS[EXAMPLE_HANDLER_KEY]["active"] is True
    assert all(EXAMPLE_HANDLER_KEY in EVENT_HANDLER_MAP[event] for event in events_before)


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_reload_plugin_prunes_handlers_absent_from_new_version(
    install_test_plugin: Path, load_test_plugins: None
) -> None:
    """Handlers present in the previous version but absent from the new one are
    removed once the reload succeeds.
    """
    stale_key = "example_plugin:example_plugin.handlers.removed:Gone"
    LOADED_PLUGINS[stale_key] = {
        "active": True,
        "class": Mock(),
        "sandbox": {},
        "handler": {},
        "secrets": {},
        "namespace_config": None,
    }

    reload_plugin(install_test_plugin)

    assert EXAMPLE_HANDLER_KEY in LOADED_PLUGINS
    assert stale_key not in LOADED_PLUGINS


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_reload_plugin_routes_handlers_loaded_by_a_partial_load(
    install_test_plugin: Path, load_test_plugins: None
) -> None:
    """A load that reports failure can still have swapped new handlers into
    LOADED_PLUGINS, so the event map is rebuilt even on the failure path.

    import_plugin returns False when ANY declared handler fails, after
    having already registered the ones that succeeded. Those have to be routed.
    """
    new_key = "example_plugin:example_plugin.handlers.new_handler:NewHandler"
    real_load = import_plugin

    def partial_load(path: Path) -> bool:
        real_load(path)
        handler_class = Mock()
        handler_class.RESPONDS_TO = EventType.Name(EventType.PATIENT_CREATED)
        LOADED_PLUGINS[new_key] = {
            "active": True,
            "class": handler_class,
            "sandbox": {},
            "handler": {},
            "secrets": {},
            "namespace_config": None,
        }
        # One other handler failed to import, so the load reports failure.
        return False

    try:
        with patch("plugin_runner.plugin_runner.import_plugin", side_effect=partial_load):
            reload_plugin(install_test_plugin)

        assert new_key in LOADED_PLUGINS
        assert new_key in EVENT_HANDLER_MAP[EventType.Name(EventType.PATIENT_CREATED)]
        # The previous version's handlers keep their routes too.
        assert EXAMPLE_HANDLER_KEY in LOADED_PLUGINS
        assert LOADED_PLUGINS[EXAMPLE_HANDLER_KEY]["active"] is True
    finally:
        LOADED_PLUGINS.pop(new_key, None)


@pytest.mark.parametrize("install_test_plugin", ["test_module_imports_plugin"], indirect=True)
def test_reload_plugin_drops_stale_modules_before_reimport(
    install_test_plugin: Path, load_test_plugins: None
) -> None:
    """reload_plugin drops the plugin's already-imported modules from sys.modules
    before importing the new version, so the reload picks up the new code instead
    of reusing the stale (old) module objects.
    """
    name = "test_module_imports_plugin"
    stale_modules = {
        mod: module
        for mod, module in sys.modules.items()
        if mod == name or mod.startswith(f"{name}.")
    }
    assert stale_modules  # loading the plugin registered its modules in sys.modules

    dropped_before_import: dict[str, bool] = {}
    real_load = import_plugin

    def spy(path: Path) -> bool:
        # The stale module objects must already be gone when the new version imports.
        dropped_before_import["all_gone"] = all(mod not in sys.modules for mod in stale_modules)
        return real_load(path)

    with patch("plugin_runner.plugin_runner.import_plugin", side_effect=spy):
        reload_plugin(install_test_plugin)

    assert dropped_before_import["all_gone"] is True
    # The reload succeeded and the plugin's handlers are active again.
    assert any(
        handler_name.startswith(f"{name}:") and plugin["active"]
        for handler_name, plugin in LOADED_PLUGINS.items()
    )
    # The re-import registered fresh module objects rather than the stale ones.
    reimported = {
        mod: module
        for mod, module in sys.modules.items()
        if mod == name or mod.startswith(f"{name}.")
    }
    assert all(
        reimported[mod] is not stale_modules[mod] for mod in reimported if mod in stale_modules
    )


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_reconcile_plugins_drops_plugin_removed_from_disk(
    install_test_plugin: Path, load_test_plugins: None
) -> None:
    """Test removing a plugin."""
    assert "example_plugin:example_plugin.handlers.my_handler:Handler" in LOADED_PLUGINS
    shutil.rmtree(install_test_plugin)
    reconcile_plugins()
    assert "example_plugin:example_plugin.handlers.my_handler:Handler" not in LOADED_PLUGINS


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
@pytest.mark.parametrize("load_test_plugins", [None], indirect=True)
def test_reconcile_plugins_should_rebuild_event_routes(
    load_test_plugins: None, install_test_plugin: Path
) -> None:
    """Test that the event handler map is refreshed when loading plugins."""
    assert EVENT_HANDLER_MAP == {}
    reconcile_plugins()
    assert EventType.Name(EventType.UNKNOWN) in EVENT_HANDLER_MAP
    assert EVENT_HANDLER_MAP[EventType.Name(EventType.UNKNOWN)] == [
        "example_plugin:example_plugin.handlers.my_handler:Handler"
    ]


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
@pytest.mark.parametrize("load_test_plugins", [None], indirect=True)
def test_reload_plugin_should_rebuild_event_routes(
    load_test_plugins: None, install_test_plugin: Path
) -> None:
    """Test that the event handler map is refreshed when loading a specific plugin."""
    assert EVENT_HANDLER_MAP == {}
    reload_plugin(install_test_plugin)
    assert EventType.Name(EventType.UNKNOWN) in EVENT_HANDLER_MAP
    assert EVENT_HANDLER_MAP[EventType.Name(EventType.UNKNOWN)] == [
        "example_plugin:example_plugin.handlers.my_handler:Handler"
    ]


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_remove_plugin_should_drop_from_loaded_plugins(
    install_test_plugin: Path, load_test_plugins: None
) -> None:
    """Test that unloading a plugin successfully removes it from loaded plugins."""
    assert "example_plugin:example_plugin.handlers.my_handler:Handler" in LOADED_PLUGINS
    assert (
        LOADED_PLUGINS["example_plugin:example_plugin.handlers.my_handler:Handler"]["active"]
        is True
    )
    remove_plugin("example_plugin")
    assert "example_plugin:example_plugin.handlers.my_handler:Handler" not in LOADED_PLUGINS


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_remove_plugin_should_rebuild_event_routes(
    install_test_plugin: Path, load_test_plugins: None
) -> None:
    """Test that unloading a plugin should refresh event handler map."""

    class OtherPluginHandler:
        RESPONDS_TO = EventType.Name(EventType.UNKNOWN)

    LOADED_PLUGINS["other_example_plugin:example_plugin.handlers.my_handler:Handler"] = {
        "active": True,
        "class": OtherPluginHandler,
        "sandbox": None,
        "handler": None,
        "secrets": {},
    }

    remove_plugin("example_plugin")
    assert (
        "example_plugin:example_plugin.handlers.my_handler:Handler"
        not in EVENT_HANDLER_MAP[EventType.Name(EventType.UNKNOWN)]
    )

    assert len(EVENT_HANDLER_MAP[EventType.Name(EventType.UNKNOWN)]) == 1


@pytest.mark.parametrize("install_test_plugin", ["test_module_imports_plugin"], indirect=True)
def test_remove_plugin_should_clean_sys_modules(
    install_test_plugin: Path, load_test_plugins: None
) -> None:
    """Test that unloading a plugin removes its entries from sys.modules."""
    import sys

    # After loading, plugin modules should be in sys.modules (this plugin has
    # cross-module imports which register in sys.modules via __import__)
    plugin_modules_before = [m for m in sys.modules if m.startswith("test_module_imports_plugin")]
    assert len(plugin_modules_before) > 0

    remove_plugin("test_module_imports_plugin")

    # After unloading, plugin modules should be removed from sys.modules
    plugin_modules_after = [m for m in sys.modules if m.startswith("test_module_imports_plugin")]
    assert plugin_modules_after == []


@pytest.mark.parametrize("install_test_plugin", ["test_shared_modules_plugin"], indirect=True)
def test_remove_then_import_plugin_loads_cleanly(
    install_test_plugin: Path, load_test_plugins: None
) -> None:
    """Test that unloading then reloading a plugin works without stale sys.modules."""
    import sys

    handler_a = "test_shared_modules_plugin:test_shared_modules_plugin.handlers.handler_a:HandlerA"
    handler_b = "test_shared_modules_plugin:test_shared_modules_plugin.handlers.handler_b:HandlerB"

    assert handler_a in LOADED_PLUGINS
    assert handler_b in LOADED_PLUGINS

    remove_plugin("test_shared_modules_plugin")
    assert handler_a not in LOADED_PLUGINS
    assert not any(m.startswith("test_shared_modules_plugin") for m in sys.modules)

    # Reload should succeed without stale module interference
    assert import_plugin(install_test_plugin) is True
    assert handler_a in LOADED_PLUGINS
    assert handler_b in LOADED_PLUGINS


@pytest.mark.parametrize("install_test_plugin", ["test_shared_modules_plugin"], indirect=True)
def test_shared_modules_evaluated_once_per_load(
    install_test_plugin: Path,
) -> None:
    """Test that shared modules are only evaluated once when multiple handlers import them."""
    from unittest.mock import patch as mock_patch

    original_execute = Sandbox.execute
    execute_calls: list[str] = []

    def tracking_execute(self: Sandbox, globals: dict[str, Any] | None = None) -> dict:
        execute_calls.append(self.namespace)
        return original_execute(self, globals)

    with mock_patch.object(Sandbox, "execute", tracking_execute):
        reconcile_plugins()

    # The shared constants module should be sandbox-exec'd exactly once,
    # not once per handler that imports it.
    constants_executions = [
        c for c in execute_calls if c == "test_shared_modules_plugin.common_tools.constants"
    ]
    assert len(constants_executions) == 1


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_handle_plugin_event_returns_expected_result(
    install_test_plugin: Path,
    plugin_runner: PluginRunner,
    load_test_plugins: None,
    db: None,
) -> None:
    """Test that HandleEvent successfully calls the relevant plugins and returns the expected result."""
    event = EventRequest(type=EventType.UNKNOWN)

    result = list(plugin_runner.HandleEvent(event, None))

    assert len(result) == 1
    assert result[0].success is True
    assert len(result[0].effects) == 1
    assert result[0].effects[0].type == EffectType.LOG
    assert result[0].effects[0].payload == "Hello, world!"


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_handle_event_skips_plugins_outside_its_recipients(
    install_test_plugin: Path,
    plugin_runner: PluginRunner,
    load_test_plugins: None,
    db: None,
) -> None:
    """An event naming recipient plugins reaches no handler of a plugin it does not name."""
    event = EventRequest(
        type=EventType.UNKNOWN, recipients=EventRecipients(plugin_names=["another_plugin"])
    )

    result = list(plugin_runner.HandleEvent(event, None))

    assert len(result) == 1
    assert result[0].success is True
    assert list(result[0].effects) == []


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_handle_event_reaches_its_recipient_plugins(
    install_test_plugin: Path,
    plugin_runner: PluginRunner,
    load_test_plugins: None,
    db: None,
) -> None:
    """An event naming recipient plugins reaches the handlers of the plugins it names."""
    event = EventRequest(
        type=EventType.UNKNOWN,
        recipients=EventRecipients(plugin_names=["another_plugin", "example_plugin"]),
    )

    result = list(plugin_runner.HandleEvent(event, None))

    assert [effect.payload for effect in result[0].effects] == ["Hello, world!"]


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_handle_event_with_an_empty_audience_reaches_no_handler(
    install_test_plugin: Path,
    plugin_runner: PluginRunner,
    load_test_plugins: None,
    db: None,
) -> None:
    """An event whose recipients name no plugins reaches no handler."""
    event = EventRequest(type=EventType.UNKNOWN, recipients=EventRecipients())

    result = list(plugin_runner.HandleEvent(event, None))

    assert [effect.payload for effect in result[0].effects] == []


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_handle_plugin_event_emits_no_per_handler_log_lines(
    install_test_plugin: Path,
    plugin_runner: PluginRunner,
    load_test_plugins: None,
    db: None,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """A successful event produces no runner log line of its own.

    Per-handler timing and counts are carried by the ``plugins_timings``
    metric, and one line per handler per event is the single largest
    contributor to log volume across the fleet.
    """
    with caplog.at_level(logging.DEBUG, logger="plugin_runner_logger"):
        list(plugin_runner.HandleEvent(EventRequest(type=EventType.UNKNOWN), None))

    runner_messages = [
        record.message for record in caplog.records if record.name == "plugin_runner_logger"
    ]

    assert not [m for m in runner_messages if "compute() completed" in m], runner_messages
    assert not [m for m in runner_messages if "Responded to Event" in m], runner_messages


@pytest.mark.parametrize("install_test_plugin", ["test_none_compute"], indirect=True)
def test_handle_event_does_not_capture_exception_when_plugin_returns_none(
    install_test_plugin: Path,
    plugin_runner: PluginRunner,
    load_test_plugins: None,
    db: None,
) -> None:
    """A plugin returning None from compute() must not produce a Sentry exception.

    Regression test for KOALA-5365 / HOME-APP-RT8 (~256k events / 0 users
    impacted). Plugin authors sometimes forget to return their effects list;
    the runner used to iterate ``for effect in _effects`` against ``None`` and
    raise ``TypeError: 'NoneType' object is not iterable``, which the runner
    caught and reported to Sentry. The fix treats a ``None`` return as an
    empty effects list with a warning log instead.
    """
    event = EventRequest(type=EventType.UNKNOWN)

    with patch("plugin_runner.plugin_runner.sentry_sdk.capture_exception") as mock_capture:
        result = list(plugin_runner.HandleEvent(event, None))

    assert mock_capture.call_count == 0, (
        "compute() returning None should be handled gracefully, not reported "
        "to Sentry as an unhandled exception (KOALA-5365)"
    )
    assert len(result) == 1
    assert result[0].success is True
    assert len(result[0].effects) == 0


@pytest.mark.parametrize("install_test_plugin", ["test_record_usage"], indirect=True)
def test_handle_event_sends_only_usage_in_units_the_plugin_is_priced_in(
    install_test_plugin: Path,
    plugin_runner: PluginRunner,
    load_test_plugins: None,
    db: None,
) -> None:
    """Of a priced, an unpriced and a token record, home-app receives the priced one, attributed."""
    responses = list(plugin_runner.HandleEvent(EventRequest(type=EventType.UNKNOWN), None))
    effects = [effect for response in responses for effect in response.effects]

    assert [(e.plugin_name, json.loads(e.payload)["data"]) for e in effects] == [
        ("test_record_usage", {"unit": "visit", "key": "visit:1", "quantity": 1})
    ]


@pytest.mark.parametrize(
    "method_name, plugin_request, expected_message",
    [
        (
            "ReloadPlugins",
            ReloadPluginsRequest(),
            {"action": "reload"},
        ),
        (
            "ReloadPlugin",
            ReloadPluginRequest(plugin="test_plugin"),
            {"action": "reload", "plugin": "test_plugin"},
        ),
        (
            "UnloadPlugin",
            UnloadPluginRequest(plugin="test_plugin"),
            {"action": "unload", "plugin": "test_plugin"},
        ),
    ],
    ids=["reload_all", "reload", "unload"],
)
def test_plugin_runner_event_publishes_message(
    plugin_runner: PluginRunner,
    method_name: str,
    plugin_request: ReloadPluginRequest | ReloadPluginsRequest | UnloadPluginRequest,
    expected_message: dict,
) -> None:
    """Test plugin runner methods publish the expected message."""
    with patch(
        "plugin_runner.plugin_runner.publish_message", new_callable=Mock
    ) as mock_publish_message:
        method = getattr(plugin_runner, method_name)
        result = list(method(plugin_request, None))

        mock_publish_message.assert_called_once_with(message=expected_message)

    assert len(result) == 1
    assert result[0].success is True


def test_synchronize_plugins_calls_install_and_reconcile_plugins() -> None:
    """Test that synchronize_plugins calls install_plugins and reconcile_plugins."""
    with (
        patch("plugin_runner.plugin_runner.get_client", new_callable=MagicMock) as mock_get_client,
        patch(
            "plugin_runner.plugin_runner.install_plugins", new_callable=Mock
        ) as mock_install_plugins,
        patch(
            "plugin_runner.plugin_runner.reconcile_plugins", new_callable=Mock
        ) as mock_reconcile_plugins,
    ):
        mock_client = Mock()
        mock_pubsub = Mock()
        mock_get_client.return_value = (mock_client, mock_pubsub)
        mock_pubsub.get_message.return_value = {
            "type": "pmessage",
            "data": json.dumps({"action": "reload"}).encode(),
        }

        synchronize_plugins(run_once=True)

        mock_install_plugins.assert_called_once()
        mock_reconcile_plugins.assert_called_once()


def test_synchronize_plugins_installs_and_loads_enabled_plugin() -> None:
    """Test that synchronize_plugins installs a plugin before swapping it in.

    The install (slow download + namespace wait) must run before the in-memory
    reload so the running version keeps serving; reload_plugin then swaps it in
    atomically. The destructive remove_plugin must not be used on this path.
    """
    plugin_name = "my_enabled_plugin"

    manager = Mock()
    with (
        patch("plugin_runner.plugin_runner.get_client") as mock_get_client,
        patch("plugin_runner.plugin_runner.enabled_plugins") as mock_enabled_plugins,
        patch("plugin_runner.plugin_runner.install_plugin") as mock_install_plugin,
        patch("plugin_runner.plugin_runner.reload_plugin") as mock_reload_plugin,
        patch("plugin_runner.plugin_runner.remove_plugin") as mock_remove_plugin,
        patch("plugin_runner.plugin_runner.install_plugins") as mock_install_plugins,
        patch("plugin_runner.plugin_runner.reconcile_plugins") as mock_reconcile_plugins,
    ):
        mock_client = Mock()
        mock_pubsub = Mock()
        mock_get_client.return_value = (mock_client, mock_pubsub)
        mock_enabled_plugins.return_value = {plugin_name: {"version": "0.1.0"}}
        manager.attach_mock(mock_install_plugin, "install_plugin")
        manager.attach_mock(mock_reload_plugin, "reload_plugin")

        mock_pubsub.get_message.return_value = {
            "type": "pmessage",
            "data": json.dumps({"action": "reload", "plugin": plugin_name}).encode(),
        }

        synchronize_plugins(run_once=True)

        mock_install_plugin.assert_called_once_with(plugin_name, attributes={"version": "0.1.0"})

        expected_path = (Path(PLUGIN_DIRECTORY) / plugin_name).resolve()
        mock_reload_plugin.assert_called_once_with(expected_path)

        # The install must run before the in-memory swap so routes keep serving.
        assert [call[0] for call in manager.mock_calls] == ["install_plugin", "reload_plugin"]

        mock_remove_plugin.assert_not_called()
        mock_install_plugins.assert_not_called()
        mock_reconcile_plugins.assert_not_called()


def test_synchronize_plugins_uninstalls_and_unloads_disabled_plugin() -> None:
    """Test that synchronize_plugins uninstalls and unloads the given plugin if disabled."""
    plugin_name = "my_disabled_plugin"

    with (
        patch("plugin_runner.plugin_runner.get_client") as mock_get_client,
        patch("plugin_runner.plugin_runner.enabled_plugins") as mock_enabled_plugins,
        patch("plugin_runner.plugin_runner.uninstall_plugin") as mock_uninstall_plugin,
        patch("plugin_runner.plugin_runner.remove_plugin") as mock_remove_plugin,
        patch("plugin_runner.plugin_runner.install_plugins") as mock_install_plugins,
        patch("plugin_runner.plugin_runner.reconcile_plugins") as mock_reconcile_plugins,
    ):
        mock_client = Mock()
        mock_pubsub = Mock()
        mock_get_client.return_value = (mock_client, mock_pubsub)

        mock_enabled_plugins.return_value = {}

        mock_pubsub.get_message.return_value = {
            "type": "pmessage",
            "data": json.dumps({"action": "unload", "plugin": plugin_name}).encode(),
        }

        synchronize_plugins(run_once=True)

        mock_uninstall_plugin.assert_called_once_with(plugin_name)
        mock_remove_plugin.assert_called_once_with(plugin_name)

        mock_install_plugins.assert_not_called()
        mock_reconcile_plugins.assert_not_called()


class _RecordsUnpickling:
    """Sets a flag if it is ever unpickled."""

    unpickled = False

    def __reduce__(self) -> tuple[Callable[[], None], tuple[()]]:
        return (_mark_unpickled, ())


def _mark_unpickled() -> None:
    _RecordsUnpickling.unpickled = True


@pytest.mark.parametrize(
    "data",
    [
        pytest.param(pickle.dumps({"action": "reload", "x": _RecordsUnpickling()}), id="pickle"),
        pytest.param(b"not json", id="not_json"),
        pytest.param(b'["reload"]', id="not_an_object"),
        pytest.param(b'{"action": "reformat"}', id="unknown_action"),
        pytest.param(b'{"action": "reload", "plugin": 7}', id="plugin_not_a_string"),
    ],
)
def test_synchronize_plugins_ignores_messages_that_are_not_a_known_json_action(
    data: bytes,
) -> None:
    """Only a JSON object naming a known action does anything; nothing is ever unpickled."""
    _RecordsUnpickling.unpickled = False

    with (
        patch("plugin_runner.plugin_runner.get_client") as mock_get_client,
        patch("plugin_runner.plugin_runner.install_plugins") as mock_install_plugins,
        patch("plugin_runner.plugin_runner.reconcile_plugins") as mock_reconcile_plugins,
        patch("plugin_runner.plugin_runner.install_plugin") as mock_install_plugin,
        patch("plugin_runner.plugin_runner.uninstall_plugin") as mock_uninstall_plugin,
    ):
        mock_pubsub = Mock()
        mock_get_client.return_value = (Mock(), mock_pubsub)
        mock_pubsub.get_message.return_value = {"type": "pmessage", "data": data}

        synchronize_plugins(run_once=True)

    assert _RecordsUnpickling.unpickled is False
    mock_install_plugins.assert_not_called()
    mock_reconcile_plugins.assert_not_called()
    mock_install_plugin.assert_not_called()
    mock_uninstall_plugin.assert_not_called()


def test_publish_message_publishes_json() -> None:
    """Sync messages go out as JSON, the only format the listener reads."""
    with patch("plugin_runner.plugin_runner.get_client") as mock_get_client:
        mock_client = Mock()
        mock_get_client.return_value = (mock_client, Mock())

        publish_message({"action": "reload", "plugin": "my_plugin"})

    channel, payload = mock_client.publish.call_args.args
    assert channel == CHANNEL_NAME
    assert json.loads(payload) == {"action": "reload", "plugin": "my_plugin"}


# HOME-APP-11Y5 / KOALA-5359 — on container cold start in CI, redis DNS is
# briefly unresolvable and the synchronizer thread's `pubsub.psubscribe` raises
# a redis ConnectionError. The wrapping retry loop captured every exception to
# Sentry, producing tens of events per CI run (~10,000+ events/week).
# Earlier workflow-side fixes (#18970, #19041) removed restart-driven
# amplifiers, but the fundamental race remained on any cold-start path.
# These tests pin the suppress-during-startup-grace behavior.


@pytest.fixture
def _reset_synchronizer_state() -> Iterator[None]:
    """Module-level Event persists across tests; reset before/after each."""
    SYNCHRONIZER_HAS_CONNECTED.clear()
    yield
    SYNCHRONIZER_HAS_CONNECTED.clear()


def _stop_after(n: int) -> Callable[[], bool]:
    """Return a side_effect that lets the report-errors loop run `n` iterations
    before STOP_SYNCHRONIZER.is_set() trips. The loop calls is_set() once per
    iteration (the `while not STOP_SYNCHRONIZER.is_set():` check).
    """
    counter = {"i": 0}

    def _is_set() -> bool:
        counter["i"] += 1
        return counter["i"] > n

    return _is_set


def test_synchronize_plugins_and_report_errors_suppresses_sentry_during_startup_grace(
    _reset_synchronizer_state: None,
) -> None:
    """Connection errors before the synchronizer has ever connected should NOT
    be captured to Sentry — they're an expected race during container cold
    start, not a real error.
    """
    from redis.exceptions import ConnectionError as RedisConnectionError

    with (
        patch("plugin_runner.plugin_runner.synchronize_plugins") as mock_sync,
        patch("plugin_runner.plugin_runner.sentry_sdk.capture_exception") as mock_capture,
        patch("plugin_runner.plugin_runner.sleep"),
        patch.object(
            __import__(
                "plugin_runner.plugin_runner", fromlist=["STOP_SYNCHRONIZER"]
            ).STOP_SYNCHRONIZER,
            "is_set",
            side_effect=_stop_after(3),
        ),
    ):
        mock_sync.side_effect = RedisConnectionError(
            "Error -3 connecting to redis:6379. Temporary failure in name resolution."
        )

        synchronize_plugins_and_report_errors()

        # Three iterations all raised connection errors during startup grace.
        # None should have escalated to Sentry.
        mock_capture.assert_not_called()


def test_synchronize_plugins_and_report_errors_captures_after_grace_window_expires(
    _reset_synchronizer_state: None,
) -> None:
    """If redis is genuinely unreachable for longer than the grace window,
    escalate to Sentry — silence is wrong for a real prod misconfiguration.
    """
    from redis.exceptions import ConnectionError as RedisConnectionError

    with (
        patch("plugin_runner.plugin_runner.synchronize_plugins") as mock_sync,
        patch("plugin_runner.plugin_runner.sentry_sdk.capture_exception") as mock_capture,
        patch("plugin_runner.plugin_runner.sleep"),
        patch.object(
            __import__(
                "plugin_runner.plugin_runner", fromlist=["STOP_SYNCHRONIZER"]
            ).STOP_SYNCHRONIZER,
            "is_set",
            side_effect=_stop_after(STARTUP_RETRY_LIMIT + 2),
        ),
    ):
        mock_sync.side_effect = RedisConnectionError(
            "Error -3 connecting to redis:6379. Temporary failure in name resolution."
        )

        synchronize_plugins_and_report_errors()

        # Once the retry limit is exceeded we escalate — at least one Sentry
        # capture happens after grace expires.
        assert mock_capture.call_count >= 1


def test_synchronize_plugins_and_report_errors_captures_after_first_successful_connect(
    _reset_synchronizer_state: None,
) -> None:
    """A connection error AFTER the synchronizer has connected once is a real
    mid-run failure, not a startup race — it should always be captured.
    """
    from redis.exceptions import ConnectionError as RedisConnectionError

    # Simulate: first call connects successfully (sets the event), second call
    # raises a connection error.
    def _sync_side_effect(*args: Any, **kwargs: Any) -> None:
        if not SYNCHRONIZER_HAS_CONNECTED.is_set():
            SYNCHRONIZER_HAS_CONNECTED.set()
            return
        raise RedisConnectionError("redis disappeared mid-run")

    with (
        patch("plugin_runner.plugin_runner.synchronize_plugins", side_effect=_sync_side_effect),
        patch("plugin_runner.plugin_runner.sentry_sdk.capture_exception") as mock_capture,
        patch("plugin_runner.plugin_runner.sleep"),
        patch.object(
            __import__(
                "plugin_runner.plugin_runner", fromlist=["STOP_SYNCHRONIZER"]
            ).STOP_SYNCHRONIZER,
            "is_set",
            side_effect=_stop_after(2),
        ),
    ):
        synchronize_plugins_and_report_errors()

        mock_capture.assert_called_once()


def test_synchronize_plugins_and_report_errors_captures_non_connection_errors_immediately(
    _reset_synchronizer_state: None,
) -> None:
    """Non-connection exceptions (e.g. ValueError from bad config) are always
    captured, even during the startup window — they are not a startup race.
    """
    with (
        patch("plugin_runner.plugin_runner.synchronize_plugins") as mock_sync,
        patch("plugin_runner.plugin_runner.sentry_sdk.capture_exception") as mock_capture,
        patch("plugin_runner.plugin_runner.sleep"),
        patch.object(
            __import__(
                "plugin_runner.plugin_runner", fromlist=["STOP_SYNCHRONIZER"]
            ).STOP_SYNCHRONIZER,
            "is_set",
            side_effect=_stop_after(1),
        ),
    ):
        mock_sync.side_effect = ValueError("unexpected config shape")

        synchronize_plugins_and_report_errors()

        mock_capture.assert_called_once()


@pytest.mark.parametrize("install_test_plugin", ["test_module_imports_plugin"], indirect=True)
def test_changes_to_plugin_modules_should_be_reflected_after_reload(
    install_test_plugin: Path,
    load_test_plugins: None,
    plugin_runner: PluginRunner,
    db: None,
) -> None:
    """Test that changes to plugin modules are reflected after reloading the plugin."""
    event = EventRequest(type=EventType.UNKNOWN)

    result = list(plugin_runner.HandleEvent(event, None))

    assert len(result) == 1
    assert result[0].success is True
    assert len(result[0].effects) == 1
    assert result[0].effects[0].type == EffectType.LOG
    assert result[0].effects[0].payload == "Successfully imported!"

    NEW_CODE = """
def import_me() -> str:
    return "Successfully changed!"
"""
    file_path = install_test_plugin / "other_module" / "base.py"
    file_path.write_text(NEW_CODE, encoding="utf-8")

    # Reload the plugin
    reconcile_plugins()

    result = list(plugin_runner.HandleEvent(event, None))

    assert len(result) == 1
    assert result[0].success is True
    assert len(result[0].effects) == 1
    assert result[0].effects[0].type == EffectType.LOG
    assert result[0].effects[0].payload == "Successfully changed!"


@pytest.mark.parametrize(
    argnames="context,status_code",
    argvalues=[
        (
            {
                "plugin_name": "test_simple_api",
                "method": "GET",
                "path": "/route",
                "query_string": "",
                "body": b64encode(b"").decode(),
                "headers": {},
            },
            HTTPStatus.OK,
        ),
        (
            {
                "plugin_name": "test_simple_api",
                "method": "GET",
                "path": "/notfound",
                "query_string": "",
                "body": b64encode(b"").decode(),
                "headers": {},
            },
            HTTPStatus.NOT_FOUND,
        ),
        (
            {
                "plugin_name": "test_simple_api",
                "method": "GET",
                "path": "/error",
                "query_string": "",
                "body": b64encode(b"").decode(),
                "headers": {},
            },
            HTTPStatus.INTERNAL_SERVER_ERROR,
        ),
    ],
    ids=["success", "not found error", "multiple handlers error"],
)
@pytest.mark.parametrize("install_test_plugin", ["test_simple_api"], indirect=True)
def test_simple_api(
    install_test_plugin: Path,
    load_test_plugins: None,
    plugin_runner: PluginRunner,
    context: dict[str, Any],
    status_code: HTTPStatus,
    db: None,
) -> None:
    """Test that the PluginRunner returns responses to SimpleAPI request events."""
    event = EventRequest(
        type=EventType.SIMPLE_API_REQUEST,
        context=json.dumps(context),
    )

    result = list(plugin_runner.HandleEvent(event, None))

    expected_response = Response(status_code=status_code).apply().to_proto()
    if status_code == HTTPStatus.OK:
        expected_response.plugin_name = "test_simple_api"
        expected_response.handler_name = "canvas_sdk.handlers.simple_api.api.SimpleAPIBase.compute"

    assert result[0].effects == [expected_response]


def _compute_measure_tags(measure: Mock) -> list[dict[str, str]]:
    """Return the extra tags of the calls to metrics.measure that time a handler's compute()."""
    return [
        c.kwargs["extra_tags"]
        for c in measure.call_args_list
        if c.kwargs.get("name", "").endswith(".compute")
    ]


@pytest.mark.parametrize(
    argnames="path,route",
    argvalues=[("/route", "GET /route"), ("/items/abc123", "GET /items/<item_id>")],
    ids=["fixed path", "path parameter"],
)
@pytest.mark.parametrize("install_test_plugin", ["test_simple_api"], indirect=True)
def test_simple_api_timing_is_tagged_with_the_route_template(
    install_test_plugin: Path,
    load_test_plugins: None,
    plugin_runner: PluginRunner,
    db: None,
    path: str,
    route: str,
) -> None:
    """A SimpleAPI timing names the route as declared, even when the plugin claims otherwise."""
    context = {
        "plugin_name": "test_simple_api",
        "method": "GET",
        "path": path,
        "query_string": "",
        "body": b64encode(b"").decode(),
        "headers": {},
    }
    event = EventRequest(type=EventType.SIMPLE_API_REQUEST, context=json.dumps(context))

    with patch("plugin_runner.plugin_runner.metrics.measure", wraps=metrics.measure) as measure:
        list(plugin_runner.HandleEvent(event, None))

    assert _compute_measure_tags(measure) == [
        {"plugin": "test_simple_api", "event": "SIMPLE_API_REQUEST", "route": route}
    ]


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_timing_has_no_route_for_other_handlers(
    install_test_plugin: Path,
    plugin_runner: PluginRunner,
    load_test_plugins: None,
    db: None,
) -> None:
    """A handler that is not a SimpleAPI is timed with no route tag."""
    with patch("plugin_runner.plugin_runner.metrics.measure", wraps=metrics.measure) as measure:
        list(plugin_runner.HandleEvent(EventRequest(type=EventType.UNKNOWN), None))

    tags = _compute_measure_tags(measure)
    assert tags
    assert all("route" not in t for t in tags)


@pytest.mark.parametrize(
    argnames="context",
    argvalues=[
        (
            {
                "plugin_name": "test_simple_api",
                "channel_name": "test_channel",
                "headers": {},
            }
        ),
        (
            {
                "plugin_name": "unknown_plugin",
                "channel_name": "test_channel",
                "headers": {},
            }
        ),
        (
            {
                "plugin_name": "test_simple_api",
                "channel_name": "multi_handler",
                "headers": {},
            }
        ),
    ],
    ids=["success", "no handlers", "multiple handlers error"],
)
@pytest.mark.parametrize("install_test_plugin", ["test_simple_api"], indirect=True)
def test_simple_api_websocket(
    install_test_plugin: Path,
    load_test_plugins: None,
    plugin_runner: PluginRunner,
    context: dict[str, Any],
    db: None,
) -> None:
    """Test that the PluginRunner returns responses to  SimpleAPI Websocket events."""
    event = EventRequest(
        type=EventType.SIMPLE_API_WEBSOCKET_AUTHENTICATE,
        context=json.dumps(context),
    )

    result = list(plugin_runner.HandleEvent(event, None))

    is_success = (
        context["plugin_name"] == "test_simple_api" and context["channel_name"] != "multi_handler"
    )
    expected_response = (
        AcceptConnection().apply().to_proto() if is_success else DenyConnection().apply().to_proto()
    )
    if is_success:
        expected_response.plugin_name = "test_simple_api"
        expected_response.handler_name = (
            "canvas_sdk.handlers.simple_api.websocket.WebSocketAPI.compute"
        )

    assert result[0].effects == [expected_response]


@pytest.mark.parametrize(
    argnames="event_type, context, expected_responses",
    argvalues=[
        (
            EventType.REVENUE__PAYMENT_PROCESSOR__LIST,
            {},
            [
                PaymentProcessorMetadata(
                    identifier=base64.b64encode(
                        b"test_payment_processor.handlers.my_handler:CustomPaymentProcessor"
                    ).decode("utf-8"),
                    type=PaymentProcessorMetadata.PaymentProcessorType.CARD,
                ).apply()
            ],
        ),
        (
            EventType.REVENUE__PAYMENT_PROCESSOR__SELECTED,
            {
                "identifier": base64.b64encode(
                    b"test_payment_processor.handlers.my_handler:CustomPaymentProcessor"
                ).decode("utf-8"),
            },
            [
                PaymentProcessorForm(intent="pay", content="<form>Payment Form</form>\n").apply(),
                PaymentProcessorForm(
                    intent="add_card", content="<form>Add Card Form</form>\n"
                ).apply(),
            ],
        ),
        (
            EventType.REVENUE__PAYMENT_PROCESSOR__SELECTED,
            {
                "identifier": "unknown_processor",
            },
            [],
        ),
        (
            EventType.REVENUE__PAYMENT_PROCESSOR__CHARGE,
            {
                "identifier": base64.b64encode(
                    b"test_payment_processor.handlers.my_handler:CustomPaymentProcessor"
                ).decode("utf-8"),
                "amount": "1.23",
                "token": "tok_123",
            },
            [CardTransaction(success=True, transaction_id="txn_123", api_response={}).apply()],
        ),
        (
            EventType.REVENUE__PAYMENT_PROCESSOR__CHARGE,
            {
                "identifier": base64.b64encode(b"unknown_processor").decode("utf-8"),
                "amount": "1.23",
                "token": "tok_123",
            },
            [],
        ),
        (
            EventType.REVENUE__PAYMENT_PROCESSOR__PAYMENT_METHODS__LIST,
            {
                "identifier": base64.b64encode(
                    b"test_payment_processor.handlers.my_handler:CustomPaymentProcessor"
                ).decode("utf-8"),
                "patient": {
                    "id": "patient_1",
                },
            },
            [
                PaymentMethod(
                    payment_method_id="pm_1",
                    brand="Visa",
                    expiration_year=2025,
                    expiration_month=12,
                    card_holder_name="John Doe",
                    postal_code="12345",
                    card_last_four_digits="1234",
                ).apply(),
            ],
        ),
        (
            EventType.REVENUE__PAYMENT_PROCESSOR__PAYMENT_METHODS__LIST,
            {
                "identifier": base64.b64encode(b"unknown_processor").decode("utf-8"),
                "patient": {
                    "id": "patient_1",
                },
            },
            [],
        ),
        (
            EventType.REVENUE__PAYMENT_PROCESSOR__PAYMENT_METHODS__ADD,
            {
                "identifier": base64.b64encode(
                    b"test_payment_processor.handlers.my_handler:CustomPaymentProcessor"
                ).decode("utf-8"),
                "patient": {
                    "id": "patient_1",
                },
            },
            [AddPaymentMethodResponse(success=True).apply()],
        ),
        (
            EventType.REVENUE__PAYMENT_PROCESSOR__PAYMENT_METHODS__ADD,
            {
                "identifier": base64.b64encode(b"unknown_processor").decode("utf-8"),
                "patient": {
                    "id": "patient_1",
                },
            },
            [],
        ),
        (
            EventType.REVENUE__PAYMENT_PROCESSOR__PAYMENT_METHODS__REMOVE,
            {
                "identifier": base64.b64encode(
                    b"test_payment_processor.handlers.my_handler:CustomPaymentProcessor"
                ).decode("utf-8"),
                "patient": {
                    "id": "patient_1",
                },
            },
            [RemovePaymentMethodResponse(success=True).apply()],
        ),
        (
            EventType.REVENUE__PAYMENT_PROCESSOR__PAYMENT_METHODS__REMOVE,
            {
                "identifier": base64.b64encode(b"unknown_processor").decode("utf-8"),
                "patient": {
                    "id": "patient_1",
                },
            },
            [],
        ),
    ],
    ids=[
        "metadata-event",
        "selected-event",
        "select-event-unknown-processor",
        "charge-event",
        "charge-event-unknown-processor",
        "payment-methods-list-event",
        "payment-methods-list-event-unknown-processor",
        "add-payment-method-event",
        "add-payment-method-event-unknown-processor",
        "remove-payment-method-event",
        "remove-payment-method-event-unknown-processor",
    ],
)
@pytest.mark.parametrize("install_test_plugin", ["test_payment_processor"], indirect=True)
@patch("canvas_sdk.handlers.payment_processors.card.Patient", autospec=True)
def test_payment_processor(
    mock_patient_model: MagicMock,
    install_test_plugin: Path,
    load_test_plugins: None,
    plugin_runner: PluginRunner,
    event_type: EventType,
    context: dict[str, Any],
    expected_responses: list[Any],
    db: None,
) -> None:
    """Test that the PluginRunner returns responses to Payment Processor events."""
    event = EventRequest(
        type=event_type,
        context=json.dumps(context),
    )

    result = list(plugin_runner.HandleEvent(event, None))

    expected_effects = [
        Effect(
            type=expected_response.type,
            payload=expected_response.payload,
            plugin_name="test_payment_processor",
            handler_name="canvas_sdk.handlers.payment_processors.base.PaymentProcessor.compute",
        )
        for expected_response in expected_responses
    ]

    assert result[0].effects == expected_effects


@patch("plugin_runner.plugin_runner.reconcile_plugins")
@patch("plugin_runner.plugin_runner.install_plugins")
@patch("plugin_runner.plugin_runner.add_PluginRunnerServicer_to_server")
@patch("plugin_runner.plugin_runner.grpc")
def test_main_logs_sigterm_on_signal(
    mock_grpc: MagicMock,
    _mock_add_servicer: MagicMock,
    _mock_install: MagicMock,
    _mock_load: MagicMock,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Test that main() logs the signal name when terminated by SIGTERM."""
    from plugin_runner.plugin_runner import main

    mock_server = MagicMock()
    mock_grpc.server.return_value = mock_server

    # Simulate SIGTERM: when wait_for_termination is called, invoke the signal handler
    registered_handlers: dict[int, Any] = {}

    def capture_signal(signum: int, handler: Any) -> None:
        registered_handlers[signum] = handler

    def fake_wait() -> None:
        # Trigger the SIGTERM handler
        registered_handlers[signal.SIGTERM](signal.SIGTERM, None)

    mock_server.wait_for_termination.side_effect = fake_wait

    with (
        patch("plugin_runner.plugin_runner.signal.signal", side_effect=capture_signal),
        caplog.at_level(logging.INFO),
    ):
        main(specified_plugin_paths=[])

    assert any("Server shutting down (reason: SIGTERM)" in r.message for r in caplog.records)
    assert any("Server stopped" in r.message for r in caplog.records)


def _run_main_and_signal(
    mock_grpc: MagicMock,
    send_signals: Callable[[dict[int, Any], MagicMock], None],
) -> MagicMock:
    """Run main() with a fake server, calling send_signals while it waits for termination.

    The fake server's wait_for_termination returns once server.stop() is called, as the real
    one does. Returns the fake server.
    """
    from plugin_runner.plugin_runner import main

    mock_server = MagicMock()
    mock_grpc.server.return_value = mock_server
    stopped = threading.Event()
    mock_server.stop.side_effect = lambda grace: stopped.set()

    registered_handlers: dict[int, Any] = {}

    def capture_signal(signum: int, handler: Any) -> None:
        registered_handlers[signum] = handler

    def fake_wait() -> None:
        send_signals(registered_handlers, mock_server)
        assert stopped.wait(timeout=5), "server.stop() was never called"

    mock_server.wait_for_termination.side_effect = fake_wait

    with patch("plugin_runner.plugin_runner.signal.signal", side_effect=capture_signal):
        main(specified_plugin_paths=[])

    return mock_server


@patch("plugin_runner.plugin_runner.reconcile_plugins")
@patch("plugin_runner.plugin_runner.install_plugins")
@patch("plugin_runner.plugin_runner.add_PluginRunnerServicer_to_server")
@patch("plugin_runner.plugin_runner.grpc")
def test_main_keeps_serving_for_the_drain_window_after_sigterm(
    mock_grpc: MagicMock,
    _mock_add_servicer: MagicMock,
    _mock_install: MagicMock,
    _mock_load: MagicMock,
) -> None:
    """SIGTERM leaves the server answering calls for the drain window before it stops.

    Processes that call the runner (Celery, the web server) are drained by the same stop,
    so a runner that stopped at once would drop the plugin events their last work fires.
    """
    drain_seconds = 0.3
    signalled_at = 0.0

    def send_sigterm(handlers: dict[int, Any], server: MagicMock) -> None:
        nonlocal signalled_at
        signalled_at = time.monotonic()
        handlers[signal.SIGTERM](signal.SIGTERM, None)
        assert not server.stop.called, "the server stopped as soon as SIGTERM arrived"

    with patch.object(settings, "PLUGIN_RUNNER_SHUTDOWN_DRAIN_SECONDS", drain_seconds):
        server = _run_main_and_signal(mock_grpc, send_sigterm)

    assert time.monotonic() - signalled_at >= drain_seconds
    server.stop.assert_called_once_with(grace=0)


@patch("plugin_runner.plugin_runner.reconcile_plugins")
@patch("plugin_runner.plugin_runner.install_plugins")
@patch("plugin_runner.plugin_runner.add_PluginRunnerServicer_to_server")
@patch("plugin_runner.plugin_runner.grpc")
def test_main_stops_at_once_on_a_second_sigterm_during_the_drain(
    mock_grpc: MagicMock,
    _mock_add_servicer: MagicMock,
    _mock_install: MagicMock,
    _mock_load: MagicMock,
) -> None:
    """A second SIGTERM during the drain window stops the server without waiting it out."""

    def send_two_sigterms(handlers: dict[int, Any], server: MagicMock) -> None:
        handlers[signal.SIGTERM](signal.SIGTERM, None)
        handlers[signal.SIGTERM](signal.SIGTERM, None)
        assert server.stop.called, "the second SIGTERM did not stop the server"

    with patch.object(settings, "PLUGIN_RUNNER_SHUTDOWN_DRAIN_SECONDS", 60):
        server = _run_main_and_signal(mock_grpc, send_two_sigterms)

    server.stop.assert_called_once_with(grace=0)


@patch("plugin_runner.plugin_runner.reconcile_plugins")
@patch("plugin_runner.plugin_runner.install_plugins")
@patch("plugin_runner.plugin_runner.add_PluginRunnerServicer_to_server")
@patch("plugin_runner.plugin_runner.grpc")
def test_main_stops_at_once_on_sigint(
    mock_grpc: MagicMock,
    _mock_add_servicer: MagicMock,
    _mock_install: MagicMock,
    _mock_load: MagicMock,
) -> None:
    """SIGINT (Ctrl+C on `canvas run-plugins`) stops the server without a drain window."""

    def send_sigint(handlers: dict[int, Any], server: MagicMock) -> None:
        handlers[signal.SIGINT](signal.SIGINT, None)
        assert server.stop.called, "SIGINT did not stop the server"

    with patch.object(settings, "PLUGIN_RUNNER_SHUTDOWN_DRAIN_SECONDS", 60):
        server = _run_main_and_signal(mock_grpc, send_sigint)

    server.stop.assert_called_once_with(grace=0)


@patch("plugin_runner.plugin_runner.reconcile_plugins")
@patch("plugin_runner.plugin_runner.install_plugins")
@patch("plugin_runner.plugin_runner.add_PluginRunnerServicer_to_server")
@patch("plugin_runner.plugin_runner.grpc")
def test_main_logs_keyboard_interrupt(
    mock_grpc: MagicMock,
    _mock_add_servicer: MagicMock,
    _mock_install: MagicMock,
    _mock_load: MagicMock,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Test that main() logs SIGINT when terminated by KeyboardInterrupt."""
    from plugin_runner.plugin_runner import main

    mock_server = MagicMock()
    mock_grpc.server.return_value = mock_server
    mock_server.wait_for_termination.side_effect = KeyboardInterrupt

    with caplog.at_level(logging.INFO):
        main(specified_plugin_paths=[])

    assert any("Server shutting down (reason: SIGINT)" in r.message for r in caplog.records)
    assert any("Server stopped" in r.message for r in caplog.records)


@pytest.fixture
def event_registry(tmp_path: Path) -> Iterator[EventRegistry]:
    """Swap in an event registry that stamps a temporary file."""
    registry = EventRegistry((tmp_path / "event-registry").as_posix())
    with patch("plugin_runner.plugin_runner.EVENT_REGISTRY", registry):
        yield registry


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_get_registered_event_types_returns_loaded_event_types(
    install_test_plugin: Path,
    plugin_runner: PluginRunner,
    event_registry: EventRegistry,
    load_test_plugins: None,
) -> None:
    """GetRegisteredEventTypes returns the loaded event types with a ready version."""
    response = plugin_runner.GetRegisteredEventTypes(GetRegisteredEventTypesRequest(), None)

    assert EventType.Name(EventType.UNKNOWN) in response.event_types
    assert response.ready is True
    assert response.registry_version == event_registry.snapshot().version


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_get_event_type_plugins_returns_plugin_names_per_event_type(
    install_test_plugin: Path,
    plugin_runner: PluginRunner,
    event_registry: EventRegistry,
    load_test_plugins: None,
) -> None:
    """GetEventTypePlugins names the plugins handling each event type, with a ready version."""
    response = plugin_runner.GetEventTypePlugins(GetEventTypePluginsRequest(), None)

    assert {entry.event_type: list(entry.plugin_names) for entry in response.event_types} == {
        EventType.Name(EventType.UNKNOWN): ["example_plugin"]
    }
    assert response.ready is True
    assert response.registry_version == event_registry.snapshot().version


def test_get_event_type_plugins_not_ready_before_first_load(
    plugin_runner: PluginRunner, event_registry: EventRegistry
) -> None:
    """Before the first route build the runner reports not-ready and names no plugins."""
    response = plugin_runner.GetEventTypePlugins(GetEventTypePluginsRequest(), None)

    assert response.ready is False
    assert list(response.event_types) == []


def test_get_registered_event_types_not_ready_before_first_load(
    plugin_runner: PluginRunner, event_registry: EventRegistry
) -> None:
    """Before the first route build the runner reports not-ready, never an authoritative empty set."""
    response = plugin_runner.GetRegisteredEventTypes(GetRegisteredEventTypesRequest(), None)

    assert response.ready is False
    assert list(response.event_types) == []


def test_get_registered_event_types_excludes_event_types_only_seen_by_handle_event(
    plugin_runner: PluginRunner, event_registry: EventRegistry
) -> None:
    """HandleEvent's defaultdict reads leave empty map entries; they are not reported as handled."""
    LOADED_PLUGINS.clear()
    reconcile_plugins(specified_plugin_paths=[])

    list(plugin_runner.HandleEvent(EventRequest(type=EventType.PATIENT_CREATED), None))
    assert EventType.Name(EventType.PATIENT_CREATED) in EVENT_HANDLER_MAP

    response = plugin_runner.GetRegisteredEventTypes(GetRegisteredEventTypesRequest(), None)

    assert response.ready is True
    assert EventType.Name(EventType.PATIENT_CREATED) not in response.event_types
    EVENT_HANDLER_MAP.clear()


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_reload_plugin_publishes_new_registry_version(
    install_test_plugin: Path,
    event_registry: EventRegistry,
    load_test_plugins: None,
    tmp_path: Path,
) -> None:
    """Installing or reloading a plugin changes the stamp, so home-app refetches at once."""
    stamp_path = tmp_path / "event-registry"
    stamp_before = stamp_path.read_text()

    reload_plugin(install_test_plugin)

    snapshot = event_registry.snapshot()
    assert stamp_path.read_text() == snapshot.version != stamp_before
    assert EventType.Name(EventType.UNKNOWN) in snapshot.event_types


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_remove_plugin_publishes_new_registry_version(
    install_test_plugin: Path, event_registry: EventRegistry, load_test_plugins: None
) -> None:
    """Unloading a plugin republishes the registry without its event types."""
    remove_plugin("example_plugin")

    assert EventType.Name(EventType.UNKNOWN) not in event_registry.snapshot().event_types


def test_rebuild_event_routes_skips_unknown_responds_to_type(
    event_registry: EventRegistry, caplog: pytest.LogCaptureFixture
) -> None:
    """A RESPONDS_TO that is neither a string nor a list routes nothing and logs a warning."""

    class IntRespondsToHandler:
        RESPONDS_TO = 42

    LOADED_PLUGINS["bad:bad.handlers:Handler"] = {
        "active": True,
        "class": IntRespondsToHandler,
        "sandbox": None,
        "handler": None,
        "secrets": {},
    }

    try:
        with caplog.at_level(logging.WARNING):
            rebuild_event_routes()
    finally:
        del LOADED_PLUGINS["bad:bad.handlers:Handler"]

    assert "Unknown RESPONDS_TO type: <class 'int'>" in caplog.text
    assert all("bad:bad.handlers:Handler" not in names for names in EVENT_HANDLER_MAP.values())
    assert event_registry.snapshot().ready is True


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_registry_is_not_ready_while_a_reload_imports(
    install_test_plugin: Path,
    event_registry: EventRegistry,
    load_test_plugins: None,
    tmp_path: Path,
) -> None:
    """The stamp says not-ready from before the routes change until they are rebuilt."""
    stamp_path = tmp_path / "event-registry"
    observed: dict[str, str] = {}

    class StampObservingHandler:
        """Records the stamp at the moment rebuild_event_routes reads its routes."""

        @property
        def RESPONDS_TO(self) -> str:
            observed["stamp_during_rebuild"] = stamp_path.read_text()
            return EventType.Name(EventType.PATIENT_CREATED)

    LOADED_PLUGINS["observer:observer.handlers:Handler"] = {
        "active": True,
        "class": StampObservingHandler(),
        "sandbox": None,
        "handler": None,
        "secrets": {},
    }

    reload_plugin(install_test_plugin)

    assert observed["stamp_during_rebuild"] == NOT_READY
    assert stamp_path.read_text() == event_registry.snapshot().version


@patch("plugin_runner.plugin_runner.reconcile_plugins")
@patch("plugin_runner.plugin_runner.install_plugins")
@patch("plugin_runner.plugin_runner.add_PluginRunnerServicer_to_server")
@patch("plugin_runner.plugin_runner.grpc")
def test_main_marks_registry_not_ready_before_loading_and_on_shutdown(
    mock_grpc: MagicMock,
    _mock_add_servicer: MagicMock,
    _mock_install: MagicMock,
    mock_reconcile: MagicMock,
    event_registry: EventRegistry,
    tmp_path: Path,
) -> None:
    """A restarted runner overrides the previous process's stamp before it loads anything."""
    stamp_path = tmp_path / "event-registry"
    stamp_path.write_text("previous-process:7")
    observed: dict[str, str] = {}

    def fake_reconcile(_paths: list[str] | None) -> None:
        observed["stamp_during_load"] = stamp_path.read_text()

    mock_reconcile.side_effect = fake_reconcile
    mock_server = MagicMock()
    mock_grpc.server.return_value = mock_server
    mock_server.wait_for_termination.side_effect = KeyboardInterrupt

    main(specified_plugin_paths=[])

    assert observed["stamp_during_load"] == NOT_READY
    assert stamp_path.read_text() == NOT_READY
    assert event_registry.snapshot().ready is False


@pytest.mark.parametrize("configured", [False, True])
@patch("plugin_runner.plugin_runner.reconcile_plugins")
@patch("plugin_runner.plugin_runner.install_plugins")
@patch("plugin_runner.plugin_runner.add_PluginRunnerServicer_to_server")
@patch("plugin_runner.plugin_runner.grpc")
def test_main_serves_on_the_grpc_socket_when_configured(
    mock_grpc: MagicMock,
    _mock_add_servicer: MagicMock,
    _mock_install: MagicMock,
    _mock_reconcile: MagicMock,
    configured: bool,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """With a socket set, home-app's processes, which run as other users, can connect to it."""
    grpc_socket = tmp_path / "grpc.sock"
    monkeypatch.setattr(
        settings, "PLUGIN_RUNNER_GRPC_SOCKET", str(grpc_socket) if configured else None
    )

    def bind(address: str) -> int:
        if address.startswith("unix:"):
            Path(address.removeprefix("unix:")).touch(mode=0o600)
        return 1

    mock_server = MagicMock()
    mock_server.add_insecure_port.side_effect = bind
    mock_server.wait_for_termination.side_effect = KeyboardInterrupt
    mock_grpc.server.return_value = mock_server

    main(specified_plugin_paths=[])

    addresses = [call.args[0] for call in mock_server.add_insecure_port.call_args_list]
    if configured:
        assert addresses == ["127.0.0.1:50051", f"unix:{grpc_socket}"]
        assert grpc_socket.stat().st_mode & 0o777 == 0o666
    else:
        assert addresses == ["127.0.0.1:50051"]


@pytest.mark.parametrize("confined", [False, True])
@patch("plugin_runner.plugin_runner.reconcile_plugins")
@patch("plugin_runner.plugin_runner.install_plugins")
@patch("plugin_runner.plugin_runner.add_PluginRunnerServicer_to_server")
@patch("plugin_runner.plugin_runner.grpc")
def test_main_refuses_an_allowlist_without_confinement(
    mock_grpc: MagicMock,
    _mock_add_servicer: MagicMock,
    _mock_install: MagicMock,
    _mock_reconcile: MagicMock,
    confined: bool,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A runner started outside the egress launcher does not serve with its egress open."""
    monkeypatch.setattr(settings, "PLUGIN_RUNNER_EGRESS_ALLOWLIST", "example.com")
    if confined:
        monkeypatch.setenv("PLUGIN_RUNNER_EGRESS_CONFINED", "1")
    else:
        monkeypatch.delenv("PLUGIN_RUNNER_EGRESS_CONFINED", raising=False)
    mock_grpc.server.return_value.wait_for_termination.side_effect = KeyboardInterrupt

    if confined:
        main(specified_plugin_paths=[])
        mock_grpc.server.return_value.start.assert_called_once()
    else:
        with pytest.raises(ImproperlyConfigured, match="python -m plugin_runner.egress"):
            main(specified_plugin_paths=[])
        mock_grpc.server.assert_not_called()


@patch("plugin_runner.plugin_runner.reconcile_plugins")
@patch("plugin_runner.plugin_runner.install_plugins")
@patch("plugin_runner.plugin_runner.add_PluginRunnerServicer_to_server")
@patch("plugin_runner.plugin_runner.grpc")
def test_main_binds_the_port_only_once_plugins_are_loaded(
    mock_grpc: MagicMock,
    _mock_add_servicer: MagicMock,
    _mock_install: MagicMock,
    mock_reconcile: MagicMock,
) -> None:
    """The port refuses connections while plugins load, so a caller fails fast instead of hanging.

    A bound but unstarted gRPC server accepts TCP connections and never answers them, which
    leaves each caller waiting out its connect deadline.
    """
    from plugin_runner.plugin_runner import main

    calls: list[str] = []
    mock_server = MagicMock()
    mock_grpc.server.return_value = mock_server
    mock_server.add_insecure_port.side_effect = lambda _address: calls.append("bind")
    mock_server.start.side_effect = lambda: calls.append("start")
    mock_server.wait_for_termination.side_effect = KeyboardInterrupt
    mock_reconcile.side_effect = lambda _paths: calls.append("load")

    main(specified_plugin_paths=[])

    assert calls == ["load", "bind", "start"]
    mock_server.add_insecure_port.assert_called_once_with("127.0.0.1:50051")


@pytest.mark.parametrize(
    "install_test_plugin", ["test_strict_sandbox_fallback_plugin"], indirect=True
)
def test_load_plugin_handlers_falls_back_to_permissive_sandbox(
    install_test_plugin: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A listed plugin the strict sandbox rejects still loads, via the permissive fallback."""
    monkeypatch.setattr(plugin_runner_module, "is_allowlisted", lambda *_: True)
    handlers = _manifest_handlers(install_test_plugin)

    with patch.object(plugin_runner_module.sentry_sdk, "capture_message") as capture_message:
        results = sandbox_plugin_handlers(install_test_plugin.name, install_test_plugin, handlers)

    assert all(r.error is None for r in results)
    assert all(r.scope is not None for r in results)

    capture_message.assert_called_once()
    assert capture_message.call_args.kwargs["level"] == "fatal"
    assert install_test_plugin.name in capture_message.call_args.args[0]


@pytest.mark.parametrize(
    "install_test_plugin", ["test_strict_sandbox_fallback_plugin"], indirect=True
)
def test_strict_sandbox_alone_rejects_the_fallback_plugin(install_test_plugin: Path) -> None:
    """The fallback plugin is genuinely refused by the strict sandbox.

    Without this, the fallback test above would pass even if strict mode had quietly
    stopped enforcing anything.
    """
    handlers = _manifest_handlers(install_test_plugin)

    results = _load_plugin_handlers(
        install_test_plugin.name, install_test_plugin, handlers, None, SandboxMode.STRICT
    )

    assert [type(r.error) for r in results] == [AttributeError]
    assert "restricted method name" in str(results[0].error)


@pytest.mark.parametrize(
    "install_test_plugin", ["test_module_forbidden_imports_plugin"], indirect=True
)
def test_load_plugin_handlers_keeps_strict_results_when_fallback_does_not_help(
    install_test_plugin: Path,
) -> None:
    """A plugin that fails under both modes is left loaded strictly, with no Sentry report.

    The legacy rules are only worth applying where they actually recover a handler.
    """
    handlers = _manifest_handlers(install_test_plugin)

    with patch.object(plugin_runner_module.sentry_sdk, "capture_message") as capture_message:
        results = sandbox_plugin_handlers(install_test_plugin.name, install_test_plugin, handlers)

    failures = [r for r in results if r.error is not None]
    assert failures
    assert all(isinstance(r.error, ImportError) for r in failures)
    capture_message.assert_not_called()


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_load_plugin_handlers_does_not_retry_a_healthy_plugin(
    install_test_plugin: Path,
) -> None:
    """A plugin that loads strictly is never run through the permissive sandbox."""
    handlers = _manifest_handlers(install_test_plugin)

    with patch.object(
        plugin_runner_module,
        "_load_plugin_handlers",
        wraps=plugin_runner_module._load_plugin_handlers,
    ) as load:
        sandbox_plugin_handlers(install_test_plugin.name, install_test_plugin, handlers)

    assert [call.args[-1] for call in load.call_args_list] == [SandboxMode.STRICT]


@pytest.mark.parametrize(
    "install_test_plugin", ["test_strict_sandbox_fallback_plugin"], indirect=True
)
def test_load_plugin_handlers_records_the_mode_each_handler_loaded_under(
    install_test_plugin: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Results say which rule set loaded the handler, so callers can flag deprecated ones."""
    monkeypatch.setattr(plugin_runner_module, "is_allowlisted", lambda *_: True)
    handlers = _manifest_handlers(install_test_plugin)

    results = sandbox_plugin_handlers(install_test_plugin.name, install_test_plugin, handlers)

    assert [r.sandbox_mode for r in results] == [SandboxMode.LEGACY_PERMISSIVE]


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_load_plugin_handlers_records_strict_mode_for_a_healthy_plugin(
    install_test_plugin: Path,
) -> None:
    """A plugin that needs no fallback is recorded as having loaded strictly."""
    handlers = _manifest_handlers(install_test_plugin)

    results = sandbox_plugin_handlers(install_test_plugin.name, install_test_plugin, handlers)

    assert all(r.sandbox_mode is SandboxMode.STRICT for r in results)


@pytest.mark.parametrize("install_test_plugin", ["test_runtime_legacy_plugin"], indirect=True)
def test_strict_sandbox_loads_the_runtime_legacy_plugin_without_error(
    install_test_plugin: Path,
) -> None:
    """The pre-check is doing the work: strict mode loads this plugin perfectly happily.

    Without this, the test above would pass even if the plugin were being caught by the
    load-failure retry rather than by the static pre-check.
    """
    handlers = _manifest_handlers(install_test_plugin)

    results = _load_plugin_handlers(
        install_test_plugin.name, install_test_plugin, handlers, None, SandboxMode.STRICT
    )

    assert all(r.error is None for r in results)


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_load_plugin_handlers_keeps_a_clean_plugin_strict(install_test_plugin: Path) -> None:
    """A plugin with no dependency on the previous rules is not pushed onto them."""
    handlers = _manifest_handlers(install_test_plugin)

    with patch.object(plugin_runner_module.sentry_sdk, "capture_message") as capture_message:
        results = sandbox_plugin_handlers(install_test_plugin.name, install_test_plugin, handlers)

    assert all(r.sandbox_mode is SandboxMode.STRICT for r in results)
    capture_message.assert_not_called()


@pytest.mark.parametrize("install_test_plugin", ["test_runtime_legacy_plugin"], indirect=True)
def test_load_plugin_handlers_refuses_an_unlisted_legacy_plugin(
    install_test_plugin: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A plugin that needs the deprecated rules but is not allowlisted is refused.

    Nothing is executed, and the error names the constructs so the author can fix them.
    """
    monkeypatch.setattr(plugin_runner_module, "is_allowlisted", lambda *_: False)
    handlers = _manifest_handlers(install_test_plugin)

    results = sandbox_plugin_handlers(install_test_plugin.name, install_test_plugin, handlers)

    assert all(r.error is not None for r in results)
    assert all(r.scope is None for r in results)
    assert "not permitted under the current sandbox rules" in str(results[0].error)
    assert "import os" in str(results[0].error)


@pytest.mark.parametrize("install_test_plugin", ["test_runtime_legacy_plugin"], indirect=True)
def test_load_plugin_handlers_reports_a_legacy_plugins_constructs_without_the_key(
    install_test_plugin: Path,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Without the allowlist key, as for a developer running `canvas validate`, the plugin is
    reported against the current rules, naming its constructs, and nothing more.
    """
    monkeypatch.delenv("LEGACY_SANDBOX_ALLOWLIST_KEY", raising=False)
    handlers = _manifest_handlers(install_test_plugin)

    with caplog.at_level(logging.DEBUG):
        results = sandbox_plugin_handlers(install_test_plugin.name, install_test_plugin, handlers)

    assert all(r.error is not None for r in results)
    assert "not permitted under the current sandbox rules" in str(results[0].error)
    assert "import os" in str(results[0].error)

    reported = caplog.text + "".join(str(r.error) for r in results)

    for term in ("allowlist", "LEGACY_SANDBOX", "legacy-sandbox"):
        assert term.lower() not in reported.lower()


@pytest.mark.parametrize("install_test_plugin", ["test_runtime_legacy_plugin"], indirect=True)
def test_load_plugin_handlers_allows_a_listed_legacy_plugin(
    install_test_plugin: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An allowlisted plugin keeps loading under the deprecated rules."""
    monkeypatch.setattr(plugin_runner_module, "is_allowlisted", lambda *_: True)
    handlers = _manifest_handlers(install_test_plugin)

    with patch.object(plugin_runner_module.sentry_sdk, "capture_message") as capture_message:
        results = sandbox_plugin_handlers(install_test_plugin.name, install_test_plugin, handlers)

    assert all(r.error is None for r in results)
    assert [r.sandbox_mode for r in results] == [SandboxMode.LEGACY_PERMISSIVE]
    capture_message.assert_called_once()


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_the_allowlist_is_not_consulted_for_a_clean_plugin(
    install_test_plugin: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A plugin with no dependency on the deprecated rules never reaches the allowlist.

    That keeps the key from being required on instances whose plugins are all current.
    """

    def _fail(*_: object) -> bool:
        raise AssertionError("the allowlist was consulted for a clean plugin")

    monkeypatch.setattr(plugin_runner_module, "is_allowlisted", _fail)
    handlers = _manifest_handlers(install_test_plugin)

    results = sandbox_plugin_handlers(install_test_plugin.name, install_test_plugin, handlers)

    assert all(r.sandbox_mode is SandboxMode.STRICT for r in results)


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_a_plugin_listed_to_always_use_the_deprecated_rules_loads_under_them(
    install_test_plugin: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A listed plugin runs under the deprecated rules even though it loads cleanly.

    Its incompatibilities only surface when its code runs, so the load-time fallback
    would never reach them.
    """
    monkeypatch.setattr(plugin_runner_module, "is_always_legacy", lambda *_: True)
    handlers = _manifest_handlers(install_test_plugin)

    with patch.object(plugin_runner_module.sentry_sdk, "capture_message") as capture_message:
        results = sandbox_plugin_handlers(install_test_plugin.name, install_test_plugin, handlers)

    assert all(r.error is None for r in results)
    assert all(r.sandbox_mode is SandboxMode.LEGACY_PERMISSIVE for r in results)
    capture_message.assert_called_once()


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_an_unlisted_clean_plugin_stays_on_the_current_rules(
    install_test_plugin: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Without an entry on the always list a clean plugin keeps the current rules."""
    monkeypatch.setattr(plugin_runner_module, "is_always_legacy", lambda *_: False)
    handlers = _manifest_handlers(install_test_plugin)

    results = sandbox_plugin_handlers(install_test_plugin.name, install_test_plugin, handlers)

    assert all(r.sandbox_mode is SandboxMode.STRICT for r in results)


@pytest.mark.parametrize("install_test_plugin", ["test_runtime_legacy_plugin"], indirect=True)
def test_reloading_a_plugin_under_a_different_rule_set_starts_clean(
    install_test_plugin: Path,
) -> None:
    """A reload does not reuse modules published by the previous load.

    Modules are built for whichever rule set was in force when they were published, so
    carrying them across a reload resolves the plugin's imports against the wrong ones.
    """
    handlers = _manifest_handlers(install_test_plugin)

    _load_plugin_handlers(
        install_test_plugin.name, install_test_plugin, handlers, None, SandboxMode.STRICT
    )
    results = _load_plugin_handlers(
        install_test_plugin.name,
        install_test_plugin,
        handlers,
        None,
        SandboxMode.LEGACY_PERMISSIVE,
    )

    assert all(r.error is None for r in results)


@pytest.mark.parametrize(
    "install_test_plugin", ["test_strict_sandbox_fallback_plugin"], indirect=True
)
def test_an_unlisted_plugin_that_fails_to_load_is_not_retried(
    install_test_plugin: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Only a listed plugin gets the deprecated rules, whichever way it depends on them.

    A plugin that fails under the current rules at load time keeps its own errors rather
    than being loaded under the deprecated rules.
    """
    monkeypatch.setattr(plugin_runner_module, "is_allowlisted", lambda *_: False)
    handlers = _manifest_handlers(install_test_plugin)

    results = sandbox_plugin_handlers(install_test_plugin.name, install_test_plugin, handlers)

    assert all(r.error is not None for r in results)
    assert all(r.sandbox_mode is SandboxMode.STRICT for r in results)


@pytest.mark.parametrize(
    "install_test_plugin", ["test_strict_sandbox_fallback_plugin"], indirect=True
)
def test_a_failing_plugin_keeps_its_errors_when_the_allowlist_is_unreadable(
    install_test_plugin: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Without a key the plugin's own errors come back, not a configuration error."""
    monkeypatch.delenv("LEGACY_SANDBOX_ALLOWLIST_KEY", raising=False)
    handlers = _manifest_handlers(install_test_plugin)

    results = sandbox_plugin_handlers(install_test_plugin.name, install_test_plugin, handlers)

    assert [type(r.error) for r in results] == [AttributeError]


def test_sentry_release_is_the_runner_ref(monkeypatch: pytest.MonkeyPatch) -> None:
    """An image built from its runner ref reports that ref, not the public pin."""
    monkeypatch.setenv("CANVAS_PLUGINS_REPO_VERSION", "0.261.0")
    monkeypatch.setenv("CANVAS_PLUGINS_RUNNER_REF", "runner-ref-1")
    monkeypatch.setenv("CANVAS_PLUGINS_RUNNER_SOURCE", "private")

    assert plugin_runner_module.sentry_release() == "runner-ref-1"


def test_sentry_release_is_the_public_pin_for_a_public_build(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A public build runs the public pin, so it reports the pin even when a runner ref is set."""
    monkeypatch.setenv("CANVAS_PLUGINS_REPO_VERSION", "0.261.0")
    monkeypatch.setenv("CANVAS_PLUGINS_RUNNER_REF", "runner-ref-1")
    monkeypatch.setenv("CANVAS_PLUGINS_RUNNER_SOURCE", "public")

    assert plugin_runner_module.sentry_release() == "0.261.0"


def test_sentry_release_falls_back_to_the_public_pin(monkeypatch: pytest.MonkeyPatch) -> None:
    """Images that don't export a runner ref or source report the public pin."""
    monkeypatch.setenv("CANVAS_PLUGINS_REPO_VERSION", "0.261.0")
    monkeypatch.delenv("CANVAS_PLUGINS_RUNNER_REF", raising=False)
    monkeypatch.delenv("CANVAS_PLUGINS_RUNNER_SOURCE", raising=False)

    assert plugin_runner_module.sentry_release() == "0.261.0"


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_a_handler_never_receives_the_plugins_gateway_key(
    install_test_plugin: Path,
    plugin_runner: PluginRunner,
    load_test_plugins: None,
    db: None,
) -> None:
    """Only the runner builds the gateway from the key, for the plugin's agents."""
    handler_key = next(key for key in LOADED_PLUGINS if key.startswith("example_plugin:"))
    LOADED_PLUGINS[handler_key]["secrets"] = {"INFERENCE_GATEWAY_KEY": "k", "OTHER": "v"}
    handler_class = LOADED_PLUGINS[handler_key]["class"]
    seen: list[dict] = []
    original_init = handler_class.__init__

    def _init(self: Any, event: Any, secrets: Any = None, environment: Any = None) -> None:
        seen.append(dict(secrets or {}))
        original_init(self, event, secrets, environment)

    with patch.object(handler_class, "__init__", _init):
        list(plugin_runner.HandleEvent(EventRequest(type=EventType.UNKNOWN), None))

    assert seen and "INFERENCE_GATEWAY_KEY" not in seen[0]
    assert seen[0]["OTHER"] == "v"
    assert LOADED_PLUGINS[handler_key]["secrets"] == {"INFERENCE_GATEWAY_KEY": "k", "OTHER": "v"}


def _gateways_handlers_saw(plugin_runner: PluginRunner, secrets: dict[str, str]) -> list[object]:
    """Run one event through example_plugin with `secrets`, returning each handler's gateway."""
    handler_key = next(key for key in LOADED_PLUGINS if key.startswith("example_plugin:"))
    LOADED_PLUGINS[handler_key]["secrets"] = secrets
    handler_class = LOADED_PLUGINS[handler_key]["class"]
    seen: list[object] = []

    def _compute(self: Any) -> list:
        seen.append(self.gateway)
        return []

    with patch.object(handler_class, "compute", _compute):
        list(plugin_runner.HandleEvent(EventRequest(type=EventType.UNKNOWN), None))
    return seen


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_a_handler_gets_a_gateway_that_ends_with_its_call(
    install_test_plugin: Path,
    plugin_runner: PluginRunner,
    load_test_plugins: None,
    db: None,
) -> None:
    """A plugin Platform sent a gateway key gets a gateway, which makes no calls once the
    handler has returned.
    """
    seen = _gateways_handlers_saw(
        plugin_runner,
        {
            "INFERENCE_GATEWAY_URL": "https://inference-dev.canvasmedical.com",
            "INFERENCE_GATEWAY_KEY": "k",
        },
    )

    assert len(seen) == 1
    gateway = seen[0]
    assert isinstance(gateway, LLMGateway)
    with pytest.raises(ModelCallLimitReached):
        gateway.client()


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
def test_a_handler_without_a_usable_gateway_key_gets_no_gateway(
    install_test_plugin: Path,
    plugin_runner: PluginRunner,
    load_test_plugins: None,
    db: None,
) -> None:
    """A gateway URL with no key builds nothing, and neither does a key for a host that is
    not Canvas's gateway.
    """
    assert _gateways_handlers_saw(
        plugin_runner, {"INFERENCE_GATEWAY_URL": "https://inference-dev.canvasmedical.com"}
    ) == [None]
    assert _gateways_handlers_saw(
        plugin_runner,
        {"INFERENCE_GATEWAY_URL": "https://example.com", "INFERENCE_GATEWAY_KEY": "k"},
    ) == [None]


@pytest.mark.parametrize("install_test_plugin", ["example_plugin"], indirect=True)
@pytest.mark.parametrize(
    "own_gateway",
    [property(lambda self: "the handler's own"), "the handler's own"],
    ids=["property", "attribute"],
)
def test_a_handler_without_a_key_keeps_its_own_gateway(
    install_test_plugin: Path,
    plugin_runner: PluginRunner,
    load_test_plugins: None,
    db: None,
    own_gateway: property | str,
) -> None:
    """A plugin with no gateway key keeps a `gateway` its handler defines, and still runs."""
    handler_key = next(key for key in LOADED_PLUGINS if key.startswith("example_plugin:"))
    handler_class = LOADED_PLUGINS[handler_key]["class"]

    with patch.object(handler_class, "gateway", own_gateway, create=True):
        seen = _gateways_handlers_saw(plugin_runner, {})

    assert seen == ["the handler's own"]


GATEWAY_SECRETS = {
    "INFERENCE_GATEWAY_URL": "https://inference-dev.canvasmedical.com",
    "INFERENCE_GATEWAY_KEY": "k",
}


def test_a_handler_call_makes_at_most_an_agent_runs_model_calls() -> None:
    """One handler call is held to the ceiling an agent run is."""
    gateway, recorder = handler_gateway(GATEWAY_SECRETS, "example_plugin", None)
    assert gateway is not None and recorder is not None
    recorder.model_calls = MAX_MODEL_CALLS

    with pytest.raises(ModelCallLimitReached):
        gateway.client().messages.create(model="m", max_tokens=1, messages=[])


def test_a_handler_calls_model_time_ends_at_the_handler_ceiling() -> None:
    """With no gRPC deadline, a handler call's model calls stop at the handler ceiling."""
    _, recorder = handler_gateway(GATEWAY_SECRETS, "example_plugin", None)
    assert recorder is not None

    left = recorder.seconds_left()

    assert left is not None
    assert left > HANDLER_CALL_SECONDS - DEADLINE_MARGIN_SECONDS - 5
    assert left <= HANDLER_CALL_SECONDS - DEADLINE_MARGIN_SECONDS


def test_a_handler_call_with_a_short_grpc_deadline_makes_no_model_call() -> None:
    """A gRPC deadline shorter than the margin leaves no model time."""
    gateway, _ = handler_gateway(GATEWAY_SECRETS, "example_plugin", DEADLINE_MARGIN_SECONDS - 1)
    assert gateway is not None

    with pytest.raises(RunDeadlineExceeded):
        gateway.client().messages.create(model="m", max_tokens=1, messages=[])
