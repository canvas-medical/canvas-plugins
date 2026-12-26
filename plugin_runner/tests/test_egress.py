import asyncio
import contextlib
import ctypes
import gc
import os
import platform
import re
import shutil
import signal
import socket
import struct
import subprocess
import sys
import tempfile
import textwrap
import threading
import time
from collections.abc import Callable, Iterator
from pathlib import Path
from unittest.mock import MagicMock
from urllib.parse import urlsplit

import grpc
import pytest
from django.core.exceptions import ImproperlyConfigured

import settings
from canvas_sdk.utils.http import OntologiesHttp, PharmacyHttp, ScienceHttp
from canvas_sdk.utils.pdf import PdfGenerator
from plugin_runner import installation
from plugin_runner.egress import __main__ as launcher
from plugin_runner.egress import config, confine, linux, process, relay, supervisor
from plugin_runner.egress.config import EgressConfig, Forward
from plugin_runner.egress.confine import inside_addresses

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
    assert egress.grpc_socket == "/run/plugin-runner/grpc.sock"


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


def test_config_survives_the_trip_into_the_namespace(confined: None, tmp_path: Path) -> None:
    """The process inside reads back exactly what the supervisor wrote."""
    egress = config.load()
    assert egress is not None

    egress.write(tmp_path / "config.json")

    assert EgressConfig.read(tmp_path / "config.json") == egress


def test_each_forwarded_host_gets_its_own_loopback_address() -> None:
    """Hosts sharing a port do not collide, and one host keeps one address."""
    forwards = [
        Forward("db.example.in", 5432, "tcp"),
        Forward("cache.example.in", 5432, "tcp"),
        Forward("db.example.in", 6379, "tcp"),
        Forward("localhost", 8125, "udp"),
        Forward("127.0.0.9", 9000, "tcp"),
    ]

    assert inside_addresses(forwards) == [
        "127.0.0.2",
        "127.0.0.3",
        "127.0.0.2",
        "127.0.0.1",
        "127.0.0.9",
    ]


def test_stream_relay_carries_both_directions_across_a_unix_socket(socket_dir: Path) -> None:
    """TCP in, Unix socket across, TCP out, and the reply comes back the same way."""

    async def scenario() -> bytes:
        async def echo(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
            writer.write(b"echo:" + await reader.read())
            await writer.drain()
            writer.close()

        upstream = await asyncio.start_server(echo, "127.0.0.1", 0)
        upstream_port = upstream.sockets[0].getsockname()[1]

        crossing = socket_dir / "relay.sock"
        outside = socket.socket(socket.AF_UNIX)
        outside.bind(str(crossing))
        outside.listen()
        await relay.serve_stream(outside, relay.to_tcp("127.0.0.1", upstream_port))

        inside = socket.socket()
        inside.bind(("127.0.0.1", 0))
        inside.listen()
        await relay.serve_stream(inside, relay.to_unix(crossing))

        reader, writer = await asyncio.open_connection(*inside.getsockname())
        writer.write(b"hello")
        writer.write_eof()
        return await reader.read()

    assert asyncio.run(scenario()) == b"echo:hello"


def test_stream_relay_keeps_relaying_after_the_client_disconnects() -> None:
    """A handler still waiting on the upstream survives garbage collection.

    The stream protocol drops its reference to a handler when the client's connection is lost,
    and the event loop holds tasks only weakly.
    """

    async def scenario() -> list[str]:
        loop = asyncio.get_running_loop()
        errors: list[str] = []
        loop.set_exception_handler(lambda _loop, context: errors.append(context["message"]))
        answered: asyncio.Future[None] = loop.create_future()

        async def slow(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
            await reader.read()
            await asyncio.sleep(0.2)
            writer.write(b"late")
            await writer.drain()
            writer.close()
            answered.set_result(None)

        upstream = await asyncio.start_server(slow, "127.0.0.1", 0)
        inside = socket.socket()
        inside.bind(("127.0.0.1", 0))
        inside.listen()
        await relay.serve_stream(inside, relay.to_tcp(*upstream.sockets[0].getsockname()[:2]))

        _, writer = await asyncio.open_connection(*inside.getsockname())
        writer.write(b"request")
        writer.close()
        await writer.wait_closed()
        await asyncio.sleep(0.05)
        gc.collect()
        await asyncio.wait_for(answered, 5)
        await asyncio.sleep(0.05)
        gc.collect()
        return errors

    assert asyncio.run(scenario()) == []


def test_stream_relay_closes_the_client_when_the_upstream_is_unreachable(
    socket_dir: Path,
) -> None:
    """A relay with nothing on the other side ends the client's connection."""

    async def scenario() -> bytes:
        inside = socket.socket()
        inside.bind(("127.0.0.1", 0))
        inside.listen()
        await relay.serve_stream(inside, relay.to_unix(socket_dir / "missing.sock"))

        reader, _ = await asyncio.open_connection(*inside.getsockname())
        return await asyncio.wait_for(reader.read(), 5)

    assert asyncio.run(scenario()) == b""


def test_datagram_relay_carries_metrics_across_a_unix_socket(socket_dir: Path) -> None:
    """UDP in, Unix datagram socket across, UDP out."""

    async def scenario() -> bytes:
        loop = asyncio.get_running_loop()
        received: asyncio.Future[bytes] = loop.create_future()

        class Collector(asyncio.DatagramProtocol):
            def datagram_received(self, data: bytes, addr: object) -> None:
                received.set_result(data)

        collector, _ = await loop.create_datagram_endpoint(Collector, local_addr=("127.0.0.1", 0))

        crossing = socket_dir / "metrics.sock"
        outside = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
        outside.bind(str(crossing))
        await relay.serve_datagrams(
            outside,
            socket.socket(socket.AF_INET, socket.SOCK_DGRAM),
            collector.get_extra_info("sockname"),
        )

        inside = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        inside.bind(("127.0.0.1", 0))
        await relay.serve_datagrams(
            inside, socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM), str(crossing)
        )

        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
            client.sendto(b"runner.metric:1|c", inside.getsockname())
        return await asyncio.wait_for(received, 5)

    assert asyncio.run(scenario()) == b"runner.metric:1|c"


linux_only = pytest.mark.skipif(sys.platform != "linux", reason="uses Linux process controls")


@linux_only
def test_run_child_returns_the_childs_exit_status() -> None:
    """The supervisor exits the way the runner did."""
    status = asyncio.run(process.run_child([sys.executable, "-c", "raise SystemExit(3)"]))

    assert status == 3


@linux_only
def test_run_child_stops_the_child_when_a_watched_process_exits() -> None:
    """Without the proxy the runner cannot work, so it is stopped rather than left running."""

    async def scenario() -> int:
        proxy = await asyncio.create_subprocess_exec(sys.executable, "-c", "pass")
        return await process.run_child(
            [sys.executable, "-c", "import time; time.sleep(60)"], watch={"proxy": proxy}
        )

    assert asyncio.run(scenario()) == 1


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
    probe = subprocess.run(["unshare", "--user", "--net", "true"], capture_output=True, check=False)
    return probe.returncode == 0


PROBES = textwrap.dedent(
    """
    import ctypes, os, socket, sys, urllib.request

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
    proxy_files = os.path.join(arguments[arguments.index("plugin_runner.egress.confine") + 1], "proxy")

    def find_tinyproxy():
        for entry in filter(str.isdigit, os.listdir("/proc")):
            if open(f"/proc/{entry}/comm").read().strip() == "tinyproxy":
                return
        raise LookupError("no tinyproxy in /proc")

    def append_to_filter():
        with open(os.path.join(proxy_files, "allowlist"), "a") as allowlist:
            allowlist.write("www.google.com\\n")

    libc = ctypes.CDLL(None, use_errno=True)

    def unix_stream():
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as sock:
            sock.connect(sys.argv[4])
            sock.sendall(b"stream")

    def unix_datagram():
        with socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM) as sock:
            sock.sendto(b"datagram", sys.argv[5])

    def ptrace_pid1():
        if libc.ptrace(16, 1, 0, 0) == 0:
            # The attach stops PID 1; wait for the stop, or the detach leaves it stopped.
            os.waitpid(1, 0x40000000)
            libc.ptrace(17, 1, 0, 0)
            return
        raise OSError(ctypes.get_errno(), "ptrace")

    def write_pid1_memory():
        open("/proc/1/mem", "r+b").close()

    def take_pid1_sockets():
        pidfd = libc.syscall(434, 1, 0)
        if pidfd < 0:
            raise OSError(ctypes.get_errno(), "pidfd_open")
        for descriptor in range(3, 64):
            if libc.syscall(438, pidfd, descriptor, 0) >= 0:
                return
        raise PermissionError("no descriptor taken")

    def unix_descriptors():
        # Reading a descriptor's family creates no socket, so the filter does not refuse it.
        held = []
        for name in os.listdir("/proc/self/fd"):
            try:
                sock = socket.socket(fileno=int(name))
            except OSError:
                continue
            if sock.family == socket.AF_UNIX:
                held.append(int(name))
            sock.detach()
        return held

    print(f"unix descriptors: {unix_descriptors()}")
    attempt("unix stream outside", unix_stream)
    attempt("unix datagram outside", unix_datagram)
    attempt("ptrace PID 1", ptrace_pid1)
    attempt("write PID 1 memory", write_pid1_memory)
    attempt("take PID 1 sockets", take_pid1_sockets)
    attempt("tunnel to 443", lambda: tunnel(443))
    attempt("tunnel to 80", lambda: tunnel(80))
    attempt("see tinyproxy", find_tinyproxy)
    attempt("read filter", lambda: open(os.path.join(proxy_files, "allowlist")).read())
    attempt("append to filter", append_to_filter)
    print(f"pid: {os.getpid()}")
    attempt("allowlisted", lambda: fetch("https://example.com/"))
    attempt("other host", lambda: fetch("https://www.google.com/"))
    attempt("raw socket", lambda: socket.create_connection(("1.1.1.1", 443), timeout=5))
    attempt("dns", lambda: socket.getaddrinfo("example.com", 443))
    attempt("capabilities", capabilities)
    print(f"forward address: {socket.gethostbyname(sys.argv[1])}")
    attempt("forward", forward)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as metrics:
        metrics.sendto(b"metric:1|c", ("localhost", int(sys.argv[3])))

    # home-app's connection arrives through the relay of the gRPC socket, as the runner's own.
    with socket.socket() as grpc_server:
        grpc_server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        grpc_server.bind(("127.0.0.1", 50051))
        grpc_server.listen()
        grpc_server.settimeout(30)
        try:
            connection, _ = grpc_server.accept()
        except TimeoutError:
            received = b"no connection"
        else:
            with connection:
                received = connection.recv(16)
                connection.sendall(b"runner")
    print(f"grpc: {received!r}")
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
        "needs Linux user namespaces and tinyproxy"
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
    stream_path, datagram_path = socket_dir / "outside-stream.sock", socket_dir / "outside.sock"
    outside_stream = relay.unix_listener(stream_path, socket.SOCK_STREAM)
    outside_datagram = relay.unix_listener(datagram_path, socket.SOCK_DGRAM)

    env = {
        **os.environ,
        "PLUGIN_RUNNER_EGRESS_ALLOWLIST": "example.com",
        "PLUGIN_RUNNER_GRPC_SOCKET": str(socket_dir / "grpc.sock"),
        "REDIS_ENDPOINT": f"redis://{hostname}:{forward_port}",
        "STATSD_PORT": str(metrics_port),
    }
    command = [
        sys.executable,
        "-c",
        PROBES,
        hostname,
        str(forward_port),
        str(metrics_port),
        str(stream_path),
        str(datagram_path),
    ]

    # Plays home-app: connects to the gRPC socket until the runner answers.
    answers: list[bytes] = []

    def call_grpc() -> None:
        deadline = time.monotonic() + 60
        while not answers and time.monotonic() < deadline:
            try:
                with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
                    client.settimeout(5)
                    client.connect(str(socket_dir / "grpc.sock"))
                    client.sendall(b"home-app")
                    if reply := client.recv(16):
                        answers.append(reply)
            except OSError:
                pass
            time.sleep(0.1)

    caller = threading.Thread(target=call_grpc)
    caller.start()
    result = subprocess.run(
        [sys.executable, "-m", "plugin_runner.egress", "--", *command],
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    caller.join(timeout=70)
    outcomes = dict(line.split(": ", 1) for line in result.stdout.splitlines() if ": " in line)

    assert result.returncode == 0, result.stderr
    # A Unix socket is a file that crosses network namespaces, so the runner gets none.
    assert outcomes["unix stream outside"] == "blocked PermissionError"
    assert outcomes["unix datagram outside"] == "blocked PermissionError"
    # The filter refuses creating a Unix socket, not using one, so none may be inherited: PID 1
    # holds an unconnected datagram one that could send to any path.
    assert outcomes["unix descriptors"] == "[]"
    outside_stream.settimeout(1)
    outside_datagram.settimeout(1)
    with pytest.raises(OSError):
        outside_stream.accept()
    with pytest.raises(OSError):
        outside_datagram.recv(16)
    # The runner shares its uid with the process that holds every relay, so PID 1 is untouchable.
    assert outcomes["ptrace PID 1"].startswith("blocked")
    assert outcomes["write PID 1 memory"].startswith("blocked")
    assert outcomes["take PID 1 sockets"].startswith("blocked")
    assert answers == [b"runner"]
    assert outcomes["grpc"] == "b'home-app'"
    assert outcomes["tunnel to 443"] == "allowed"
    assert outcomes["tunnel to 80"].startswith("blocked")
    assert outcomes["see tinyproxy"].startswith("blocked")
    assert outcomes["read filter"].startswith("blocked")
    assert outcomes["append to filter"].startswith("blocked")
    assert outcomes["pid"] == "2"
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


def _require_confinement() -> None:
    if _can_confine():
        return
    if os.getenv("PLUGIN_RUNNER_EGRESS_TEST_REQUIRED"):
        pytest.fail("needs Linux user namespaces and tinyproxy")
    pytest.skip("needs Linux user namespaces and tinyproxy")


# A gRPC server on the runner's loopback port (`config.RUNNER_PORT`). It starts late, as the
# runner does while it loads plugins, answers one call, and exits.
GRPC_RUNNER = textwrap.dedent(
    """
    import threading, time
    from concurrent.futures import ThreadPoolExecutor
    import grpc

    time.sleep(1)
    answered = threading.Event()

    def call(request, context):
        answered.set()
        return b"runner: " + request

    handler = grpc.method_handlers_generic_handler(
        "egress.Test", {"Call": grpc.unary_unary_rpc_method_handler(call)}
    )
    server = grpc.server(ThreadPoolExecutor(max_workers=2), handlers=[handler])
    server.add_insecure_port("127.0.0.1:50051")
    server.start()
    answered.wait(40)
    server.stop(grace=5).wait()
    """
)


def test_home_app_reaches_the_confined_runner_over_grpc_across_a_restart(
    socket_dir: Path,
) -> None:
    """home-app's call waits out the runner's start, and lands again after a relaunch.

    The relaunch finds the socket the first launch left behind, as after a container restart.
    """
    _require_confinement()
    path = socket_dir / "grpc.sock"
    env = {
        **os.environ,
        "PLUGIN_RUNNER_EGRESS_ALLOWLIST": "example.com",
        "PLUGIN_RUNNER_GRPC_SOCKET": str(path),
    }

    def call(replies: list[object]) -> None:
        try:
            with grpc.insecure_channel(f"unix:{path}") as channel:
                method = channel.unary_unary("/egress.Test/Call")
                replies.append(method(b"home-app", timeout=40, wait_for_ready=True))
        except grpc.RpcError as error:
            replies.append(error)

    for launch in ("first launch", "relaunch"):
        replies: list[object] = []
        # Called before the launcher starts, so the socket is missing or stale at first.
        caller = threading.Thread(target=call, args=(replies,))
        caller.start()
        result = subprocess.run(
            [sys.executable, "-m", "plugin_runner.egress", "--", sys.executable, "-c", GRPC_RUNNER],
            env=env,
            capture_output=True,
            text=True,
            timeout=90,
            check=False,
        )
        caller.join(timeout=50)

        assert replies == [b"runner: home-app"], (launch, replies, result.stderr)
        assert result.returncode == 0, (launch, result.stderr)


def _tinyproxies() -> set[int]:
    pids: set[int] = set()
    for entry in filter(str.isdigit, os.listdir("/proc")):
        with contextlib.suppress(OSError):
            if Path(f"/proc/{entry}/comm").read_text().strip() == "tinyproxy":
                pids.add(int(entry))
    return pids


def test_launcher_fails_without_running_the_command_when_the_grpc_socket_cannot_be_bound(
    socket_dir: Path,
) -> None:
    """A runner home-app cannot reach looks up while every event fails, so it never starts."""
    _require_confinement()
    before = _tinyproxies()
    env = {
        **os.environ,
        "PLUGIN_RUNNER_EGRESS_ALLOWLIST": "example.com",
        "PLUGIN_RUNNER_GRPC_SOCKET": str(socket_dir / "missing" / "grpc.sock"),
    }

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "plugin_runner.egress",
            "--",
            sys.executable,
            "-c",
            "print('runner started')",
        ],
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )

    assert result.returncode != 0
    assert "runner started" not in result.stdout
    assert "FileNotFoundError" in result.stderr
    # The supervisor stops its proxy on the way out, so nothing is left serving no runner.
    assert _tinyproxies() <= before


def test_launcher_requires_a_command() -> None:
    """Without `-- COMMAND` the launcher prints its usage."""
    with pytest.raises(SystemExit):
        launcher.main(["python"])


def test_launcher_execs_the_command_without_an_allowlist(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """With no allowlist the command replaces the launcher."""
    monkeypatch.setattr(settings, "PLUGIN_RUNNER_EGRESS_ALLOWLIST", "")

    class Execed(Exception):
        pass

    def execvp(file: str, args: list[str]) -> None:
        raise Execed(file, args)

    monkeypatch.setattr(os, "execvp", execvp)

    with pytest.raises(Execed) as execed:
        launcher.main(["--", "runner", "--flag"])

    assert execed.value.args == ("runner", ["runner", "--flag"])


def test_launcher_supervises_the_command_with_an_allowlist(
    confined: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    """With an allowlist the command runs under the supervisor, which gives its status."""
    calls: list[tuple[EgressConfig, list[str]]] = []

    def supervise(egress: EgressConfig, command: list[str]) -> int:
        calls.append((egress, command))
        return 5

    monkeypatch.setattr(supervisor, "supervise", supervise)

    assert launcher.main(["--", "runner"]) == 5
    assert calls == [(config.load(), ["runner"])]


def test_confine_requires_a_command() -> None:
    """Without `STATE -- COMMAND` the confined entry point prints its usage."""
    with pytest.raises(SystemExit):
        confine.main(["/state", "runner"])


@pytest.mark.parametrize("side", ["child", "parent"])
def test_confine_hides_the_proxy_and_drops_capabilities_before_the_runner_starts(
    side: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The runner starts in its own PID namespace, without capabilities or tinyproxy's files.

    The forked child becomes PID 1 of the new PID namespace; the parent only waits for it.
    """
    egress = EgressConfig(
        allowlist=("example.com",),
        forwards=(Forward("localhost", 8125, "udp"),),
        grpc_socket=str(tmp_path / "grpc.sock"),
    )
    egress.write(tmp_path / "config.json")
    steps: list[str] = []

    def step(name: str, result: object = None) -> Callable[..., object]:
        def record(*args: object, **_kwargs: object) -> object:
            steps.append(name if name != "hide" else f"hide {Path(str(args[0])).name}")
            return result

        return record

    for name in [
        "enter_namespaces",
        "bring_up_loopback",
        "hide",
        "die_with_parent",
        "mount_proc",
        "drop_capabilities",
        "make_undumpable",
    ]:
        monkeypatch.setattr(linux, name, step(name))
    monkeypatch.setattr(confine, "_map_hostnames", step("map_hostnames"))
    monkeypatch.setattr(confine, "_listener", step("listen", MagicMock()))
    monkeypatch.setattr(confine, "_grpc_listener", step("listen grpc", MagicMock()))
    monkeypatch.setattr(os, "fork", step("fork", 0 if side == "child" else 4321))
    monkeypatch.setattr(process, "wait_for_fork", step("wait for 4321", 7))

    async def run(*_args: object) -> int:
        steps.append("run the runner")
        return 9

    monkeypatch.setattr(confine, "_run", run)

    status = confine.main([str(tmp_path), "--", "runner"])

    setup = ["enter_namespaces", "map_hostnames", "bring_up_loopback", "hide proxy"]
    setup += ["listen", "listen", "listen grpc", "fork"]
    if side == "child":
        # /proc is mounted first, since its files change owner once the process is undumpable.
        inside = ["die_with_parent", "mount_proc", "drop_capabilities", "make_undumpable"]
        inside += ["run the runner"]
        assert (status, steps) == (9, setup + inside)
    else:
        assert (status, steps) == (7, [*setup, "wait for 4321"])


def test_tinyproxy_allows_only_listed_hosts_and_only_https_tunnels() -> None:
    """Default deny, whole-host matching against the allowlist, and CONNECT to 443 only."""
    lines = supervisor.tinyproxy_config(4000, Path("/state/proxy/allowlist")).splitlines()

    assert {
        "Port 4000",
        "Listen 127.0.0.1",
        'Filter "/state/proxy/allowlist"',
        "FilterType fnmatch",
        "FilterDefaultDeny Yes",
        "ConnectPort 443",
    } <= set(lines)
    assert [line for line in lines if line.startswith("ConnectPort")] == ["ConnectPort 443"]


@linux_only
@pytest.mark.parametrize("ending", ["exit", "signal"])
def test_wait_for_fork_passes_signals_on_and_returns_the_status(ending: str) -> None:
    """Outside the PID namespace, confine stops when its PID 1 does, and passes it SIGTERM."""
    handlers = {signum: signal.getsignal(signum) for signum in process.FORWARDED_SIGNALS}
    pid = os.fork()
    if pid == 0:
        if ending == "exit":
            os._exit(3)
        time.sleep(30)
        os._exit(0)

    try:
        if ending == "signal":
            threading.Timer(0.2, os.kill, (os.getpid(), signal.SIGTERM)).start()
        status = process.wait_for_fork(pid)
    finally:
        for signum, handler in handlers.items():
            signal.signal(signum, handler)

    assert status == (3 if ending == "exit" else 128 + signal.SIGTERM)


def test_confined_relays_lead_to_the_supervisors_sockets(
    socket_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Inside, the proxy and each forward relay to their sockets, and the runner gets the proxy."""
    egress = EgressConfig(
        allowlist=("example.com",),
        forwards=(Forward("db.example.in", 5432, "tcp"), Forward("localhost", 8125, "udp")),
        grpc_socket=str(socket_dir / "grpc.sock"),
    )
    monkeypatch.setenv("NO_PROXY", "*")
    monkeypatch.setenv("PLUGIN_RUNNER_GRPC_SOCKET", egress.grpc_socket)
    runs: list[tuple[list[str], dict[str, str], Callable[[], None]]] = []

    async def run_child(
        command: list[str], *, env: dict[str, str], preexec_fn: Callable[[], None]
    ) -> int:
        runs.append((command, env, preexec_fn))
        return 0

    monkeypatch.setattr(process, "run_child", run_child)
    runner = socket.socket()
    runner.bind(("127.0.0.1", 0))
    runner.listen()
    runner.settimeout(5)
    monkeypatch.setattr(confine, "RUNNER_PORT", runner.getsockname()[1])

    async def scenario() -> tuple[int, bytes, bytes]:
        loop = asyncio.get_running_loop()
        received: asyncio.Future[bytes] = loop.create_future()

        class Collector(asyncio.DatagramProtocol):
            def datagram_received(self, data: bytes, addr: object) -> None:
                received.set_result(data)

        outside = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
        outside.bind(str(egress.forward_socket(socket_dir, 1)))
        await loop.create_datagram_endpoint(Collector, sock=outside)

        proxy = confine._listener(socket.SOCK_STREAM, "127.0.0.1", 0)
        forwards = [
            confine._listener(confine._socket_kind(forward), "127.0.0.1", 0)
            for forward in egress.forwards
        ]
        grpc = relay.unix_listener(Path(egress.grpc_socket), socket.SOCK_STREAM)
        status = await confine._run(socket_dir, egress, proxy, forwards, grpc, ["runner"])

        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
            client.sendto(b"metric:1|c", forwards[1].getsockname())

        # home-app's connection to the gRPC socket arrives on the runner's loopback port.
        _, grpc_writer = await asyncio.open_unix_connection(egress.grpc_socket)
        grpc_writer.write(b"home-app")
        await grpc_writer.drain()
        arrived = await asyncio.get_running_loop().run_in_executor(
            None, lambda: runner.accept()[0].recv(16)
        )
        grpc_writer.close()
        return status, await asyncio.wait_for(received, 5), arrived

    assert asyncio.run(scenario()) == (0, b"metric:1|c", b"home-app")
    [(command, env, preexec_fn)] = runs
    assert command == ["runner"]
    assert env["HTTPS_PROXY"] == env["http_proxy"] == confine.PROXY_URL
    assert "NO_PROXY" not in env
    assert env[config.CONFINED_VARIABLE] == "1"
    # The runner cannot bind the socket, so it is not told where it is.
    assert "PLUGIN_RUNNER_GRPC_SOCKET" not in env
    assert preexec_fn is confine._confine_runner
    runner.close()


def test_confine_replaces_a_stale_grpc_socket_and_opens_it_to_every_user(
    socket_dir: Path,
) -> None:
    """home-app's processes run as other users, and a crashed launcher leaves its socket behind."""
    path = socket_dir / "grpc.sock"
    stale = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    stale.bind(str(path))
    stale.close()

    listener = confine._grpc_listener(str(path))

    assert listener.getsockname() == str(path)
    assert path.stat().st_mode & 0o777 == 0o666
    listener.close()


def test_confine_refuses_to_replace_a_file_that_is_not_a_socket(socket_dir: Path) -> None:
    """A misconfigured path is never deleted: the bind fails instead."""
    path = socket_dir / "grpc.sock"
    path.write_text("not a socket")

    with pytest.raises(OSError, match=re.escape(str(path))):
        confine._grpc_listener(str(path))

    assert path.read_text() == "not a socket"


def test_confine_names_the_grpc_socket_it_cannot_bind(socket_dir: Path) -> None:
    """An operator reading the launcher's error learns which path to fix."""
    path = socket_dir / "missing" / "grpc.sock"

    with pytest.raises(FileNotFoundError, match=re.escape(str(path))):
        confine._grpc_listener(str(path))


@linux_only
def test_unix_sockets_are_refused_while_tcp_and_stream_pairs_work() -> None:
    """The runner cannot reach a Unix socket outside, and still has what asyncio needs."""
    pid = os.fork()
    if pid == 0:
        failures = 0
        try:
            linux._call("prctl", linux.PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0, what="no_new_privs")
            linux.forbid_unix_sockets()

            def refused(action: Callable[[], object]) -> bool:
                try:
                    action()
                except PermissionError:
                    return True
                except OSError:
                    return False
                return False

            failures += not refused(lambda: socket.socket(socket.AF_UNIX, socket.SOCK_STREAM))
            failures += not refused(lambda: socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM))
            failures += not refused(lambda: socket.socketpair(socket.AF_UNIX, socket.SOCK_DGRAM))
            # Linux makes a raw Unix socket a datagram one, so a raw pair can be re-pointed.
            failures += not refused(lambda: socket.socketpair(socket.AF_UNIX, socket.SOCK_RAW))
            if sys.platform == "linux":  # the flags and families exist only there
                flagged = socket.SOCK_DGRAM | socket.SOCK_NONBLOCK | socket.SOCK_CLOEXEC
                failures += not refused(lambda: socket.socketpair(socket.AF_UNIX, flagged))
                # vsock reaches the host outside every network namespace.
                failures += not refused(lambda: socket.socket(socket.AF_VSOCK, socket.SOCK_STREAM))
                # getaddrinfo reads interfaces over netlink, which is per namespace.
                socket.socket(socket.AF_NETLINK, socket.SOCK_RAW).close()
            for pair in (
                socket.socket(socket.AF_INET),
                socket.socket(socket.AF_INET6),
                *socket.socketpair(),
            ):
                pair.close()
        except BaseException:
            failures = 255
        finally:
            os._exit(failures)

    _, status = os.waitpid(pid, 0)
    assert os.waitstatus_to_exitcode(status) == 0


def test_forbid_unix_sockets_refuses_an_architecture_it_has_no_numbers_for(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An unfiltered runner is the bypass, so an unknown machine fails before any filter is set."""
    monkeypatch.setattr(platform, "machine", lambda: "riscv64")

    def libc(name: str) -> Callable[..., int]:
        raise AssertionError(f"{name} called")

    monkeypatch.setattr(linux, "_function", libc)

    with pytest.raises(RuntimeError, match="riscv64"):
        linux.forbid_unix_sockets()


def test_a_runner_that_cannot_be_filtered_prints_why(
    monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str]
) -> None:
    """The log names the cause, which `subprocess` drops from the error it raises."""
    monkeypatch.setattr(platform, "machine", lambda: "riscv64")
    monkeypatch.setattr(linux, "die_with_parent", lambda: None)  # needs Linux

    with pytest.raises(subprocess.SubprocessError):
        asyncio.run(
            process.run_child([sys.executable, "-c", "pass"], preexec_fn=confine._confine_runner)
        )

    assert "RuntimeError: no seccomp filter for riscv64" in capfd.readouterr().err


# Seccomp verdicts and the kernel values the cases use (`linux/seccomp.h`, `linux/audit.h`,
# the x86_64 syscall table, and asm-generic `unistd.h` for aarch64).
ALLOW = 0x7FFF0000
EPERM = 0x00050001
X32_SYSCALL_BIT = 0x40000000
AF_INET, AF_UNIX, SOCK_STREAM, SOCK_SEQPACKET = 2, 1, 1, 5
AF_INET6, AF_NETLINK, AF_PACKET, AF_VSOCK = 10, 16, 17, 40

FILTER_CASES: dict[str, list[tuple[str, int, int, tuple[int, ...], int]]] = {
    # (case, architecture, syscall number, arguments, verdict)
    "x86_64": [
        ("read", 0xC000003E, 0, (), ALLOW),
        ("inet socket", 0xC000003E, 41, (AF_INET, SOCK_STREAM), ALLOW),
        ("inet6 socket", 0xC000003E, 41, (AF_INET6, SOCK_STREAM), ALLOW),
        ("netlink socket", 0xC000003E, 41, (AF_NETLINK, SOCK_STREAM), ALLOW),
        ("unix socket", 0xC000003E, 41, (AF_UNIX, SOCK_STREAM), EPERM),
        ("vsock socket", 0xC000003E, 41, (AF_VSOCK, SOCK_STREAM), EPERM),
        ("packet socket", 0xC000003E, 41, (AF_PACKET, SOCK_STREAM), EPERM),
        ("stream pair", 0xC000003E, 53, (AF_UNIX, SOCK_STREAM), ALLOW),
        ("seqpacket pair", 0xC000003E, 53, (AF_UNIX, SOCK_SEQPACKET), EPERM),
        ("io_uring_setup", 0xC000003E, 425, (), EPERM),
        ("x32 socket", 0xC000003E, X32_SYSCALL_BIT | 41, (AF_UNIX, SOCK_STREAM), EPERM),
        ("x32 read", 0xC000003E, X32_SYSCALL_BIT, (), EPERM),
        ("i386 socketcall", 0x40000003, 102, (), EPERM),
        ("i386 read", 0x40000003, 3, (), EPERM),
    ],
    "aarch64": [
        ("read", 0xC00000B7, 63, (), ALLOW),
        ("inet socket", 0xC00000B7, 198, (AF_INET, SOCK_STREAM), ALLOW),
        ("inet6 socket", 0xC00000B7, 198, (AF_INET6, SOCK_STREAM), ALLOW),
        ("netlink socket", 0xC00000B7, 198, (AF_NETLINK, SOCK_STREAM), ALLOW),
        ("unix socket", 0xC00000B7, 198, (AF_UNIX, SOCK_STREAM), EPERM),
        ("vsock socket", 0xC00000B7, 198, (AF_VSOCK, SOCK_STREAM), EPERM),
        ("packet socket", 0xC00000B7, 198, (AF_PACKET, SOCK_STREAM), EPERM),
        ("stream pair", 0xC00000B7, 199, (AF_UNIX, SOCK_STREAM), ALLOW),
        ("seqpacket pair", 0xC00000B7, 199, (AF_UNIX, SOCK_SEQPACKET), EPERM),
        ("io_uring_setup", 0xC00000B7, 425, (), EPERM),
        ("arm32 read", 0x40000028, 3, (), EPERM),
        # aarch64 has no x32 ABI, so the bit marks no other ABI there.
        ("number with the x32 bit", 0xC00000B7, X32_SYSCALL_BIT | 63, (), ALLOW),
    ],
}


def _captured_program(address: int) -> list[tuple[int, int, int, int]]:
    """Read a `struct sock_fprog` at `address`: a length, then a pointer to 8-byte filters."""
    length = ctypes.c_ushort.from_address(address).value
    pointer = ctypes.c_void_p.from_address(address + ctypes.sizeof(ctypes.c_void_p)).value
    assert pointer
    raw = ctypes.string_at(pointer, 8 * length)
    return [struct.unpack_from("=HBBI", raw, 8 * index) for index in range(length)]


def _verdict(
    program: list[tuple[int, int, int, int]], arch: int, nr: int, args: tuple[int, ...]
) -> int:
    """Run a classic BPF program over a `struct seccomp_data`, as the kernel does."""
    data = struct.pack("=iIQ6Q", nr, arch, 0, *args, *[0] * (6 - len(args)))
    accumulator, pc = 0, 0
    while True:
        assert pc < len(program), "the program runs off its end"
        code, jt, jf, k = program[pc]
        if code == 0x20:  # BPF_LD | BPF_W | BPF_ABS
            accumulator = struct.unpack_from("=I", data, k)[0]
        elif code == 0x54:  # BPF_ALU | BPF_AND | BPF_K
            accumulator &= k
        elif code == 0x15:  # BPF_JMP | BPF_JEQ | BPF_K
            pc += jt if accumulator == k else jf
        elif code == 0x35:  # BPF_JMP | BPF_JGE | BPF_K
            pc += jt if accumulator >= k else jf
        elif code == 0x06:  # BPF_RET | BPF_K
            return k
        else:
            raise AssertionError(f"unknown opcode {code:#x}")
        pc += 1


@pytest.mark.parametrize("machine", ["x86_64", "aarch64"])
def test_seccomp_filter_refuses_other_abis_and_io_uring_on_each_architecture(
    machine: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Each architecture's program, run without installing it, so x86_64's runs on any host.

    Another ABI (x32, i386, arm32) or io_uring would make socket calls the filter never sees.
    """
    monkeypatch.setattr(platform, "machine", lambda: machine)
    programs: list[list[tuple[int, int, int, int]]] = []

    def install(name: str, *args: int, what: str) -> None:
        # prctl(PR_SET_SECCOMP, SECCOMP_MODE_FILTER, &program)
        assert (name, args[0], args[1]) == ("prctl", 22, 2)
        programs.append(_captured_program(args[2]))

    monkeypatch.setattr(linux, "_call", install)

    linux.forbid_unix_sockets()

    [program] = programs
    assert program[-1][0] == 0x06
    for index, (code, jt, jf, _) in enumerate(program):
        if code in (0x15, 0x35):
            assert index + 1 + max(jt, jf) < len(program), f"jump at {index} leaves the program"
    verdicts = {
        case: _verdict(program, arch, nr, args) for case, arch, nr, args, _ in FILTER_CASES[machine]
    }
    assert verdicts == {case: verdict for case, *_, verdict in FILTER_CASES[machine]}


def test_supervise_requires_tinyproxy(monkeypatch: pytest.MonkeyPatch) -> None:
    """A confined runner without its proxy is refused at start."""
    monkeypatch.setattr(shutil, "which", lambda _: None)

    with pytest.raises(ImproperlyConfigured, match="tinyproxy is missing"):
        supervisor.supervise(
            EgressConfig(allowlist=("example.com",), forwards=(), grpc_socket="/grpc.sock"),
            ["runner"],
        )


FAKE_TINYPROXY = textwrap.dedent(
    """
    import re, socket, sys, time

    conf = open(sys.argv[sys.argv.index("-c") + 1]).read()
    port = int(re.search(r"^Port (\\d+)$", conf, re.M).group(1))
    listener = socket.socket()
    listener.bind(("127.0.0.1", port))
    listener.listen()
    time.sleep(60)
    """
)


@linux_only
def test_supervise_starts_the_proxy_and_relays_then_runs_the_confined_command(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The supervisor writes the state, waits for tinyproxy, relays, and returns the status."""
    fake = tmp_path / "tinyproxy"
    fake.write_text(f"#!{sys.executable}\n{FAKE_TINYPROXY}")
    fake.chmod(0o755)
    monkeypatch.setattr(shutil, "which", lambda _: str(fake))
    egress = EgressConfig(
        allowlist=("api.example.com", "example.com"),
        forwards=(Forward("db.example.in", 5432, "tcp"), Forward("localhost", 8125, "udp")),
        grpc_socket="/run/plugin-runner/grpc.sock",
    )
    seen: dict[str, object] = {}

    async def run_child(command: list[str], *, watch: dict[str, asyncio.subprocess.Process]) -> int:
        state = Path(command[3])
        seen["command"] = command
        seen["allowlist"] = (state / "proxy" / "allowlist").read_text()
        seen["tinyproxy.conf"] = (state / "proxy" / "tinyproxy.conf").read_text()
        seen["config"] = EgressConfig.read(state / "config.json")
        seen["sockets"] = sorted(path.name for path in state.glob("*.sock"))
        seen["tinyproxy running"] = watch["tinyproxy"].returncode is None
        return 6

    monkeypatch.setattr(process, "run_child", run_child)

    assert supervisor.supervise(egress, ["runner"]) == 6
    command = seen["command"]
    assert isinstance(command, list)
    assert command[:3] == [sys.executable, "-m", "plugin_runner.egress.confine"]
    assert command[4:] == ["--", "runner"]
    assert seen["allowlist"] == "api.example.com\nexample.com\n"
    assert f'Filter "{Path(command[3]) / "proxy" / "allowlist"}"' in str(seen["tinyproxy.conf"])
    assert seen["config"] == egress
    assert seen["sockets"] == ["forward-0.sock", "forward-1.sock", "proxy.sock"]
    assert seen["tinyproxy running"] is True


@linux_only
def test_supervisor_reports_tinyproxy_exiting_on_start() -> None:
    """A proxy that dies before it listens fails the start instead of waiting it out."""

    async def scenario() -> None:
        tinyproxy = await asyncio.create_subprocess_exec(
            sys.executable, "-c", "raise SystemExit(2)"
        )
        await tinyproxy.wait()
        await supervisor._wait_for_listener(supervisor._free_port(), tinyproxy)

    with pytest.raises(RuntimeError, match="exited with 2"):
        asyncio.run(scenario())


@linux_only
def test_supervisor_gives_up_on_a_tinyproxy_that_never_listens(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A proxy that neither listens nor exits fails the start after the timeout."""
    monkeypatch.setattr(supervisor, "TINYPROXY_START_SECONDS", -1)

    async def scenario() -> None:
        tinyproxy = await asyncio.create_subprocess_exec(
            sys.executable, "-c", "import time; time.sleep(60)"
        )
        try:
            await supervisor._wait_for_listener(supervisor._free_port(), tinyproxy)
        finally:
            tinyproxy.kill()
            await tinyproxy.wait()

    with pytest.raises(TimeoutError, match="did not listen"):
        asyncio.run(scenario())
