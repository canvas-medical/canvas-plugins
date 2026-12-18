import json
import os
import platform
import shutil
import socket
import subprocess
import sys
import tempfile
import textwrap
from collections.abc import Iterator
from pathlib import Path
from unittest.mock import MagicMock
from urllib.parse import urlsplit

import pytest
from django.core.exceptions import ImproperlyConfigured

import settings
from canvas_sdk.utils.http import OntologiesHttp, PharmacyHttp, ScienceHttp
from canvas_sdk.utils.pdf import PdfGenerator
from plugin_runner import installation
from plugin_runner.egress import __main__ as launcher
from plugin_runner.egress import config
from plugin_runner.egress.config import EgressConfig, Forward

POSTGRES = {"ENGINE": "django.db.backends.postgresql", "HOST": "db.example.in", "PORT": 21986}


@pytest.fixture
def socket_dir() -> Iterator[Path]:
    """A directory short enough for Unix socket paths, which `tmp_path` on macOS is not."""
    with tempfile.TemporaryDirectory(dir="/tmp") as directory:
        yield Path(directory)


@pytest.fixture
def confined(monkeypatch: pytest.MonkeyPatch) -> None:
    """An instance with an allowlist, Postgres, Redis, and the default endpoints."""
    monkeypatch.setattr(
        settings, "PLUGIN_RUNNER_EGRESS_ALLOWLIST", "api.example.com, *.Example.org"
    )
    monkeypatch.setattr(settings, "PLUGIN_RUNNER_GRPC_SOCKET", "/run/plugin-runner/grpc.sock")
    monkeypatch.setattr(settings, "DATABASES", {"default": POSTGRES})
    monkeypatch.setattr(settings, "REDIS_ENDPOINT", "rediss://cache.example.in:25107")
    monkeypatch.setattr(settings, "LOGSTASH_HOST", "https://logs.example.com")
    monkeypatch.setattr(settings, "LOGSTASH_PROTOCOL", "logger.logstash.HttpTransport")
    monkeypatch.setattr(settings, "SENTRY_DSN", "https://key@o1.ingest.sentry.io/2")
    for name in config.SDK_SERVICE_ENDPOINTS:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.delenv("STATSD_HOST", raising=False)
    monkeypatch.delenv("STATSD_PORT", raising=False)


def test_no_allowlist_means_no_confinement(monkeypatch: pytest.MonkeyPatch) -> None:
    """An instance without an allowlist runs the runner as it is."""
    monkeypatch.setattr(settings, "PLUGIN_RUNNER_EGRESS_ALLOWLIST", " , ")

    assert config.load() is None


def test_load_adds_the_runners_own_hosts_and_services(confined: None) -> None:
    """The instance's hosts are joined by what the runner itself reaches."""
    egress = config.load()

    assert egress is not None
    assert egress.allowlist == (
        "*.example.org",
        "api.example.com",
        f"{settings.MEDIA_S3_BUCKET_NAME}.s3.{settings.AWS_REGION}.amazonaws.com",
        "logs.example.com",
        "o1.ingest.sentry.io",
        "ontologies.canvasmedical.com",
        "pharmacy-2017071.canvasmedical.com",
        "science.canvasmedical.com",
        "web-to-pdf.canvasmedical.com",
    )
    assert egress.forwards == (
        Forward("db.example.in", 21986, "tcp"),
        Forward("cache.example.in", 25107, "tcp"),
        Forward("localhost", 8125, "udp"),
    )


@pytest.mark.parametrize(
    "entry", ["*", "*.com.", "example", "https://example.com", "example.com/path", "a.*.com"]
)
def test_allowlist_entries_must_be_hostnames(entry: str) -> None:
    """Anything tinyproxy would match more broadly than a hostname is refused."""
    with pytest.raises(ImproperlyConfigured, match="hostnames"):
        config.parse_allowlist(f"example.com {entry}")


def test_confinement_requires_the_grpc_socket(
    confined: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A confined runner that home-app cannot reach is refused at start."""
    monkeypatch.setattr(settings, "PLUGIN_RUNNER_GRPC_SOCKET", None)

    with pytest.raises(ImproperlyConfigured, match="PLUGIN_RUNNER_GRPC_SOCKET"):
        config.load()


def test_forwarded_services_cannot_take_the_proxy_port(
    confined: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A loopback service on the proxy's port would collide with it inside the namespace."""
    monkeypatch.setenv("STATSD_PORT", str(config.PROXY_PORT))

    with pytest.raises(ImproperlyConfigured, match="collides with the proxy"):
        config.load()


def test_forwarded_services_must_be_hostnames(
    confined: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An IP address cannot be pointed at a relay inside the namespace."""
    monkeypatch.setattr(settings, "DATABASES", {"default": {**POSTGRES, "HOST": "10.0.0.5"}})

    with pytest.raises(ImproperlyConfigured, match="must be a hostname"):
        config.load()


def test_logs_must_ship_over_http(confined: None, monkeypatch: pytest.MonkeyPatch) -> None:
    """A log transport the proxy cannot carry is refused at start."""
    monkeypatch.setattr(settings, "LOGSTASH_PROTOCOL", "logstash_async.transport.TcpTransport")

    with pytest.raises(ImproperlyConfigured, match="HTTP only"):
        config.load()


@pytest.mark.parametrize("override", [False, True])
def test_runner_hosts_cover_the_sdk_service_clients(
    confined: None, monkeypatch: pytest.MonkeyPatch, override: bool
) -> None:
    """Every Canvas service an SDK client calls is allowed, at its default or its override."""
    if override:
        for name in config.SDK_SERVICE_ENDPOINTS:
            monkeypatch.setenv(name, f"https://{name.lower().replace('_', '-')}.example.com")

    clients = [OntologiesHttp(), ScienceHttp(), PharmacyHttp(), PdfGenerator()]
    hosts = config.runner_hosts()

    for client in clients:
        assert urlsplit(client._http_client._base_url).hostname in hosts


def test_runner_hosts_cover_plugin_downloads_from_the_plugin_bucket_only(
    confined: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Plugin packages come from the plugin bucket's own host, and no other bucket's is allowed.

    The regional S3 host serves every bucket in the region, named in the path.
    """
    requested: list[str] = []

    def request(*, url: str, **_kwargs: object) -> MagicMock:
        requested.append(url)
        return MagicMock(content=b"package")

    monkeypatch.setattr(installation.requests, "request", request)

    with installation.download_plugin("plugin.tar.gz"):
        pass

    [url] = requested
    hosts = config.runner_hosts()
    assert urlsplit(url).hostname in hosts
    assert f"s3-{settings.AWS_REGION}.amazonaws.com" not in hosts
    assert f"s3.{settings.AWS_REGION}.amazonaws.com" not in hosts


def test_config_is_written_as_the_egress_binary_reads_it(tmp_path: Path) -> None:
    """The JSON matches what the Go binary's `readConfig` test reads."""
    egress = EgressConfig(
        allowlist=("api.example.com", "example.com"),
        forwards=(Forward("db.example.in", 5432, "tcp"), Forward("localhost", 8125, "udp")),
    )

    egress.write(tmp_path / "config.json")

    assert json.loads((tmp_path / "config.json").read_text()) == {
        "allowlist": ["api.example.com", "example.com"],
        "forwards": [
            {"host": "db.example.in", "port": 5432, "protocol": "tcp"},
            {"host": "localhost", "port": 8125, "protocol": "udp"},
        ],
    }


def test_no_allowlist_runs_the_command_as_it_is() -> None:
    """Without an allowlist the launcher becomes the command, with its output and status."""
    command = [sys.executable, "-c", "print('ran'); raise SystemExit(4)"]
    result = subprocess.run(
        [sys.executable, "-m", "plugin_runner.egress", "--", *command],
        env={**os.environ, "PLUGIN_RUNNER_EGRESS_ALLOWLIST": ""},
        capture_output=True,
        text=True,
        check=False,
    )

    assert (result.returncode, result.stdout) == (4, "ran\n")


def _can_confine() -> bool:
    if platform.system() != "Linux" or not shutil.which("tinyproxy"):
        return False
    if not shutil.which(launcher.BINARY):
        return False
    probe = subprocess.run(["unshare", "--user", "--net", "true"], capture_output=True, check=False)
    return probe.returncode == 0


PROBES = textwrap.dedent(
    """
    import os, socket, sys, urllib.request

    def attempt(name, action):
        try:
            action()
        except Exception as error:
            print(f"{name}: blocked {type(error).__name__}")
        else:
            print(f"{name}: allowed")

    def fetch(url):
        request = urllib.request.Request(url, headers={"User-Agent": "egress-test"})
        urllib.request.urlopen(request, timeout=15).read(1)

    def capabilities():
        status = dict(line.split(":", 1) for line in open("/proc/self/status"))
        if int(status["CapEff"], 16) or int(status["CapBnd"], 16):
            raise RuntimeError(status["CapEff"].strip() + " " + status["CapBnd"].strip())

    def forward():
        with socket.create_connection((sys.argv[1], int(sys.argv[2])), timeout=5) as sock:
            sock.sendall(b"through")

    def tunnel(port):
        with socket.create_connection(("127.0.0.1", 3128), timeout=15) as sock:
            sock.sendall(f"CONNECT example.com:{port} HTTP/1.1\\r\\nHost: example.com\\r\\n\\r\\n".encode())
            status = sock.recv(64).split(b"\\r\\n")[0]
        if b" 200 " not in status:
            raise ConnectionRefusedError(status.decode())

    # The state directory is in the arguments of confine, which is PID 1 here.
    arguments = open("/proc/1/cmdline").read().split("\\0")
    proxy_files = os.path.join(arguments[arguments.index("confine") + 1], "proxy")

    def find_tinyproxy():
        for entry in filter(str.isdigit, os.listdir("/proc")):
            if open(f"/proc/{entry}/comm").read().strip() == "tinyproxy":
                return
        raise LookupError("no tinyproxy in /proc")

    def append_to_filter():
        with open(os.path.join(proxy_files, "allowlist"), "a") as allowlist:
            allowlist.write("www.google.com\\n")

    attempt("tunnel to 443", lambda: tunnel(443))
    attempt("tunnel to 80", lambda: tunnel(80))
    attempt("see tinyproxy", find_tinyproxy)
    attempt("read filter", lambda: open(os.path.join(proxy_files, "allowlist")).read())
    attempt("append to filter", append_to_filter)
    print(f"parent: {os.getppid()}")
    attempt("allowlisted", lambda: fetch("https://example.com/"))
    attempt("other host", lambda: fetch("https://www.google.com/"))
    attempt("raw socket", lambda: socket.create_connection(("1.1.1.1", 443), timeout=5))
    attempt("dns", lambda: socket.getaddrinfo("example.com", 443))
    attempt("capabilities", capabilities)
    print(f"forward address: {socket.gethostbyname(sys.argv[1])}")
    attempt("forward", forward)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as metrics:
        metrics.sendto(b"metric:1|c", ("localhost", int(sys.argv[3])))
    """
)


def test_confined_command_reaches_only_the_allowlist(socket_dir: Path) -> None:
    """The whole launcher, end to end, against the internet and two local services.

    The forwarded service is addressed by this machine's hostname, which resolves outside to
    a non-loopback address, so inside it has to be mapped to its relay. CI sets
    `PLUGIN_RUNNER_EGRESS_TEST_REQUIRED`, so this fails there rather than skip.
    """
    hostname = socket.gethostname()
    unavailable = (
        f"needs Linux user namespaces, tinyproxy, and {launcher.BINARY}"
        if not _can_confine()
        else "needs a hostname that resolves to a non-loopback address"
        if socket.gethostbyname(hostname).startswith("127.")
        else None
    )
    if unavailable and os.getenv("PLUGIN_RUNNER_EGRESS_TEST_REQUIRED"):
        pytest.fail(unavailable)
    if unavailable:
        pytest.skip(unavailable)
    forward = socket.socket()
    forward.bind(("0.0.0.0", 0))
    forward.listen()
    forward.settimeout(30)
    metrics = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    metrics.bind(("127.0.0.1", 0))
    metrics.settimeout(30)
    forward_port, metrics_port = forward.getsockname()[1], metrics.getsockname()[1]

    env = {
        **os.environ,
        "PLUGIN_RUNNER_EGRESS_ALLOWLIST": "example.com",
        "PLUGIN_RUNNER_GRPC_SOCKET": str(socket_dir / "grpc.sock"),
        "REDIS_ENDPOINT": f"redis://{hostname}:{forward_port}",
        "STATSD_PORT": str(metrics_port),
    }
    command = [sys.executable, "-c", PROBES, hostname, str(forward_port), str(metrics_port)]
    result = subprocess.run(
        [sys.executable, "-m", "plugin_runner.egress", "--", *command],
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    outcomes = dict(line.split(": ", 1) for line in result.stdout.splitlines() if ": " in line)

    assert result.returncode == 0, result.stderr
    assert outcomes["tunnel to 443"] == "allowed"
    assert outcomes["tunnel to 80"].startswith("blocked")
    assert outcomes["see tinyproxy"].startswith("blocked")
    assert outcomes["read filter"].startswith("blocked")
    assert outcomes["append to filter"].startswith("blocked")
    assert outcomes["parent"] == "1"
    assert outcomes["allowlisted"] == "allowed"
    assert outcomes["other host"].startswith("blocked")
    assert outcomes["raw socket"].startswith("blocked")
    assert outcomes["dns"].startswith("blocked")
    assert outcomes["capabilities"] == "allowed"
    assert outcomes["forward address"] == "127.0.0.2"
    assert outcomes["forward"] == "allowed"
    assert forward.accept()[0].recv(16) == b"through"
    assert metrics.recv(64) == b"metric:1|c"
    assert 'Proxying refused on filtered domain "www.google.com"' in result.stdout


def test_launcher_requires_a_command() -> None:
    """Without `-- COMMAND` the launcher prints its usage."""
    with pytest.raises(SystemExit):
        launcher.main(["python"])


class Execed(Exception):
    """Raised in place of an exec, with its arguments."""


def _raise_execed(*args: object) -> None:
    raise Execed(*args)


def test_launcher_execs_the_command_without_an_allowlist(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """With no allowlist the command replaces the launcher."""
    monkeypatch.setattr(settings, "PLUGIN_RUNNER_EGRESS_ALLOWLIST", "")
    monkeypatch.setattr(os, "execvp", _raise_execed)

    with pytest.raises(Execed) as execed:
        launcher.main(["--", "runner", "--flag"])

    assert execed.value.args == ("runner", ["runner", "--flag"])


def test_launcher_execs_the_supervisor_with_an_allowlist(
    confined: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    """With an allowlist the supervisor replaces the launcher, given a state directory."""
    monkeypatch.setattr(shutil, "which", lambda name: f"/usr/local/bin/{name}")
    monkeypatch.setattr(os, "execv", _raise_execed)

    with pytest.raises(Execed) as execed:
        launcher.main(["--", "runner", "--flag"])

    binary, arguments = execed.value.args
    assert binary == "/usr/local/bin/plugin-runner-egress"
    assert arguments[:2] == ["plugin-runner-egress", "supervise"]
    assert arguments[3:] == ["--", "runner", "--flag"]
    state = Path(arguments[2])
    try:
        assert state.name.startswith("plugin-runner-egress-")
        written = json.loads((state / "config.json").read_text())
        egress = config.load()
        assert egress is not None
        assert written["allowlist"] == list(egress.allowlist)
    finally:
        shutil.rmtree(state)


@pytest.mark.parametrize("missing", ["plugin-runner-egress", "tinyproxy"])
def test_launcher_requires_the_supervisor_and_tinyproxy(
    confined: None, monkeypatch: pytest.MonkeyPatch, missing: str
) -> None:
    """A confined runner without its supervisor or proxy is refused at start."""
    monkeypatch.setattr(
        shutil, "which", lambda name: None if name == missing else f"/usr/local/bin/{name}"
    )
    monkeypatch.setattr(os, "execv", _raise_execed)

    with pytest.raises(ImproperlyConfigured, match=f"{missing} is missing"):
        launcher.main(["--", "runner"])
