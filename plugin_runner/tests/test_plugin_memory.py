"""A plugin version that a reload or unload replaces must not stay in memory."""

import gc
import json
import logging
import shutil
import sys
import tracemalloc
import weakref
from collections.abc import Generator
from pathlib import Path
from types import ModuleType
from unittest.mock import Mock, patch

import pytest

from canvas_sdk.events import EventRequest, EventType
from plugin_runner.plugin_runner import (
    EVENT_HANDLER_MAP,
    LOADED_PLUGINS,
    PluginRunner,
    release_replaced_plugins,
    synchronize_plugins,
)
from settings import PLUGIN_DIRECTORY

PLUGIN_NAME = "reload_memory_plugin"
PLUGIN_PATH = Path(PLUGIN_DIRECTORY) / PLUGIN_NAME
MODULE_COUNT = 20
MODULE_BYTES = 200_000
LOAD_BYTES = MODULE_COUNT * MODULE_BYTES

HANDLER_SOURCE = """
from canvas_sdk.effects import Effect, EffectType
from canvas_sdk.events import EventType
from canvas_sdk.handlers import BaseHandler
{imports}

class Handler(BaseHandler):
    RESPONDS_TO = EventType.Name(EventType.UNKNOWN)

    def compute(self):
        return [Effect(type=EffectType.LOG, payload="{version}")]
"""


def write_plugin(version: str, handler_modules: tuple[str, ...] = ("main",)) -> None:
    """Write a version of a plugin whose modules each hold a large constant."""
    shutil.rmtree(PLUGIN_PATH, ignore_errors=True)
    PLUGIN_PATH.mkdir(parents=True)
    (PLUGIN_PATH / "__init__.py").write_text("")

    for index in range(MODULE_COUNT):
        (PLUGIN_PATH / f"part_{index}.py").write_text(
            f'DATA = "{index % 10}" * {MODULE_BYTES}\n\n\ndef read():\n    return DATA\n'
        )

    imports = "\n".join(
        f"from {PLUGIN_NAME}.part_{index} import read as read_{index}"
        for index in range(MODULE_COUNT)
    )

    for module in handler_modules:
        (PLUGIN_PATH / f"{module}.py").write_text(
            HANDLER_SOURCE.format(imports=imports, version=version)
        )

    manifest = {
        "sdk_version": "0.1.4",
        "plugin_version": version,
        "name": PLUGIN_NAME,
        "components": {
            "handlers": [
                {"class": f"{PLUGIN_NAME}.{module}:Handler", "description": ""}
                for module in handler_modules
            ]
        },
    }
    (PLUGIN_PATH / "CANVAS_MANIFEST.json").write_text(json.dumps(manifest))


def send(action: str, plugin: str | None = PLUGIN_NAME) -> None:
    """Have the runner act on one message from the sync channel."""
    pubsub = Mock()
    pubsub.get_message.return_value = {
        "type": "pmessage",
        "data": json.dumps({"action": action, "plugin": plugin}).encode(),
    }

    with (
        patch("plugin_runner.plugin_runner.get_client", return_value=(Mock(), pubsub)),
        patch(
            "plugin_runner.plugin_runner.enabled_plugins",
            return_value={PLUGIN_NAME: {"version": "1"}},
        ),
        patch("plugin_runner.plugin_runner.install_plugin"),
        patch("plugin_runner.plugin_runner.install_plugins"),
        patch("plugin_runner.plugin_runner.uninstall_plugin"),
    ):
        synchronize_plugins(run_once=True)


def loaded_module(name: str) -> weakref.ref[ModuleType]:
    """Return a weak reference to a module from the most recent load."""
    return weakref.ref(sys.modules[f"{PLUGIN_NAME}.{name}"])


def handled_by() -> list[str]:
    """Return the version each of the plugin's handlers reports for an event."""
    responses = list(PluginRunner().HandleEvent(EventRequest(type=EventType.UNKNOWN), None))

    return [effect.payload for response in responses for effect in response.effects]


@pytest.fixture(autouse=True)
def only_explicit_collection() -> Generator[None, None, None]:
    """Turn automatic collection off, so only the runner's own can free a version."""
    LOADED_PLUGINS.clear()
    EVENT_HANDLER_MAP.clear()
    gc.collect()
    gc.disable()

    try:
        yield
    finally:
        gc.enable()
        send("unload")
        shutil.rmtree(PLUGIN_PATH, ignore_errors=True)


@pytest.fixture
def no_log_records() -> Generator[None, None, None]:
    """Stop pytest's log capture from keeping a failed load's traceback, and so its modules."""
    logging.disable(logging.CRITICAL)

    try:
        yield
    finally:
        logging.disable(logging.NOTSET)


@pytest.mark.parametrize("plugin", [PLUGIN_NAME, None], ids=["one_plugin", "all_plugins"])
def test_repeated_reloads_keep_only_the_current_version(plugin: str | None, db: None) -> None:
    """Every reload serves the new version and frees the one it replaced."""
    write_plugin("0")
    tracemalloc.start()

    try:
        send("reload", plugin)
        baseline, _ = tracemalloc.get_traced_memory()
        assert baseline > LOAD_BYTES

        for version in range(1, 11):
            replaced = loaded_module("part_0")
            write_plugin(str(version))
            send("reload", plugin)

            assert handled_by() == [str(version)]
            assert replaced() is None

        current, _ = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()

    assert current - baseline < LOAD_BYTES


@pytest.mark.parametrize("plugin", [PLUGIN_NAME, None], ids=["one_plugin", "all_plugins"])
def test_reload_frees_a_handler_the_new_version_drops(plugin: str | None, db: None) -> None:
    """A handler that is gone from the new version is freed with the rest of the old one."""
    write_plugin("1", handler_modules=("main", "extra"))
    send("reload", plugin)
    dropped = weakref.ref(
        LOADED_PLUGINS[f"{PLUGIN_NAME}:{PLUGIN_NAME}.extra:Handler"]["class"],
    )

    write_plugin("2")
    send("reload", plugin)

    assert handled_by() == ["2"]
    assert dropped() is None


def test_repeated_failed_reloads_do_not_accumulate(no_log_records: None, db: None) -> None:
    """Each failed load is freed by the next one, and the serving version is kept."""
    write_plugin("1")
    send("reload")
    serving = loaded_module("part_0")

    write_plugin("2")
    (PLUGIN_PATH / "main.py").write_text(
        f"from {PLUGIN_NAME}.part_0 import read\n\nraise ValueError('does not load')\n"
    )
    send("reload")

    for _ in range(3):
        failed = loaded_module("part_0")
        assert failed() is not serving()

        send("reload")

        assert failed() is None
        assert serving() is not None
        assert handled_by() == ["1"]


def test_unload_frees_the_plugin(db: None) -> None:
    """An unloaded plugin leaves none of its modules in memory."""
    write_plugin("1")
    send("reload")
    unloaded = loaded_module("part_0")

    send("unload")

    assert handled_by() == []
    assert unloaded() is None


@pytest.mark.parametrize("has_trim", [True, False])
def test_freed_memory_goes_back_to_the_operating_system(has_trim: bool) -> None:
    """The C library is asked to return freed pages after collection, where it can."""
    calls = Mock()

    with (
        patch("plugin_runner.plugin_runner._malloc_trim", calls.trim if has_trim else None),
        patch("plugin_runner.plugin_runner.gc.collect", calls.collect),
    ):
        release_replaced_plugins()

    assert [call[0] for call in calls.mock_calls] == (
        ["collect", "trim"] if has_trim else ["collect"]
    )
