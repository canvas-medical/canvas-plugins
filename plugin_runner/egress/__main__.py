"""Run the plugin runner, confined to its egress allowlist when one is set.

    python -m plugin_runner.egress -- python -m plugin_runner.plugin_runner

With no allowlist the command replaces this process, unconfined. With one, this process
writes the allowlist to a state directory and is replaced by the `plugin-runner-egress`
supervisor, so no Python stays resident beside the runner.
"""

import os
import shutil
import sys
import tempfile
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

from plugin_runner.egress import config

BINARY = "plugin-runner-egress"


def main(argv: list[str]) -> int:
    """Run the command after `--`, confined when the allowlist is set."""
    if len(argv) < 2 or argv[0] != "--":
        raise SystemExit(__doc__)
    command = argv[1:]

    egress = config.load()
    if egress is None:
        os.execvp(command[0], command)

    binary = shutil.which(BINARY)
    if not binary:
        raise ImproperlyConfigured(
            f"PLUGIN_RUNNER_EGRESS_ALLOWLIST is set but {BINARY} is missing."
        )
    if not shutil.which("tinyproxy"):
        raise ImproperlyConfigured(
            "PLUGIN_RUNNER_EGRESS_ALLOWLIST is set but tinyproxy is missing."
        )

    # The supervisor removes the directory when the runner exits.
    state = Path(tempfile.mkdtemp(prefix="plugin-runner-egress-"))
    egress.write(state / "config.json")
    os.execv(binary, [BINARY, "supervise", str(state), "--", *command])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
