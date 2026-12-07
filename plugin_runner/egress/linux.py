"""The Linux namespace, mount, and capability calls the confinement needs, through libc."""

import ctypes
import errno
import fcntl
import functools
import os
import platform
import signal
import socket
import struct
from collections.abc import Callable
from pathlib import Path
from typing import Any, NamedTuple

CLONE_NEWNS = 0x00020000
CLONE_NEWUSER = 0x10000000
CLONE_NEWPID = 0x20000000
CLONE_NEWNET = 0x40000000

MS_RDONLY = 0x1
MS_NOSUID = 0x2
MS_NODEV = 0x4
MS_NOEXEC = 0x8
MS_BIND = 0x1000
MS_REC = 0x4000
MS_PRIVATE = 0x40000

PR_SET_PDEATHSIG = 1
PR_SET_DUMPABLE = 4
PR_SET_SECCOMP = 22
PR_CAPBSET_DROP = 24
PR_SET_NO_NEW_PRIVS = 38

SECCOMP_MODE_FILTER = 2
SECCOMP_RET_ALLOW = 0x7FFF0000
SECCOMP_RET_ERRNO = 0x00050000

BPF_LD_W_ABS = 0x20
BPF_JEQ_K = 0x15
BPF_JGE_K = 0x35
BPF_AND_K = 0x54
BPF_RET_K = 0x06

# Offsets into the `seccomp_data` a filter reads: the syscall number, the architecture, and the
# low 32 bits of each 64-bit argument (the first word on both little-endian architectures).
SECCOMP_DATA_NR = 0
SECCOMP_DATA_ARCH = 4
SECCOMP_DATA_ARG0 = 16
SECCOMP_DATA_ARG1 = 24

AF_INET = 2
AF_INET6 = 10
AF_NETLINK = 16
SOCK_STREAM = 1
SOCK_TYPE_MASK = 0xF

SIOCGIFFLAGS = 0x8913
SIOCSIFFLAGS = 0x8914
IFF_UP = 0x1

_LINUX_CAPABILITY_VERSION_3 = 0x20080522


class _CapHeader(ctypes.Structure):
    _fields_ = [("version", ctypes.c_uint32), ("pid", ctypes.c_int)]


class _CapData(ctypes.Structure):
    _fields_ = [
        ("effective", ctypes.c_uint32),
        ("permitted", ctypes.c_uint32),
        ("inheritable", ctypes.c_uint32),
    ]


class _SockFilter(ctypes.Structure):
    _fields_ = [
        ("code", ctypes.c_uint16),
        ("jt", ctypes.c_uint8),
        ("jf", ctypes.c_uint8),
        ("k", ctypes.c_uint32),
    ]


class _SockFprog(ctypes.Structure):
    _fields_ = [("len", ctypes.c_ushort), ("filter", ctypes.POINTER(_SockFilter))]


class _Machine(NamedTuple):
    audit_arch: int
    socket: int
    socketpair: int
    io_uring_setup: int
    # Set in the syscall number of the x32 ABI, which shares the architecture value.
    x32_bit: int


_MACHINES: dict[str, _Machine] = {
    "x86_64": _Machine(0xC000003E, 41, 53, 425, 0x40000000),
    "aarch64": _Machine(0xC00000B7, 198, 199, 425, 0),
}

_SIGNATURES: dict[str, list[Any]] = {
    "unshare": [ctypes.c_int],
    "mount": [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_char_p, ctypes.c_ulong, ctypes.c_void_p],
    "prctl": [ctypes.c_int, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong],
    "capset": [ctypes.c_void_p, ctypes.c_void_p],
}


@functools.cache
def _function(name: str) -> Callable[..., int]:
    function = getattr(ctypes.CDLL(None, use_errno=True), name)
    function.argtypes = _SIGNATURES[name]
    function.restype = ctypes.c_int
    return function


def _call(name: str, *args: Any, what: str) -> None:
    if _function(name)(*args) != 0:
        code = ctypes.get_errno()
        raise OSError(code, f"{what}: {os.strerror(code)}")


def enter_namespaces() -> None:
    """Move this process into new user, network, and mount namespaces, as root inside them.

    Its children start in a new PID namespace, the first as its PID 1, so they cannot see or
    signal any process outside, all of which run as the same user. The process must be
    single-threaded. Its uid and gid map to 0 inside, so files it creates keep their owner
    outside. Mounts become private, so nothing mounted here shows outside.
    """
    uid, gid = os.getuid(), os.getgid()
    flags = CLONE_NEWUSER | CLONE_NEWNET | CLONE_NEWNS | CLONE_NEWPID
    _call("unshare", flags, what="unshare")
    Path("/proc/self/setgroups").write_text("deny")
    Path("/proc/self/uid_map").write_text(f"0 {uid} 1")
    Path("/proc/self/gid_map").write_text(f"0 {gid} 1")
    _call("mount", None, b"/", None, MS_REC | MS_PRIVATE, None, what="make mounts private")


def bind_mount(source: Path, target: Path) -> None:
    """Mount `source` over `target`."""
    _call("mount", bytes(source), bytes(target), None, MS_BIND, None, what=f"bind {target}")


def hide(directory: Path) -> None:
    """Mount an empty, read-only directory over `directory`."""
    flags = MS_RDONLY | MS_NOSUID | MS_NODEV | MS_NOEXEC
    _call("mount", b"tmpfs", bytes(directory), b"tmpfs", flags, None, what=f"hide {directory}")


def mount_proc() -> None:
    """Mount a `/proc` that lists only this PID namespace's processes; for its PID 1."""
    flags = MS_NOSUID | MS_NODEV | MS_NOEXEC
    _call("mount", b"proc", b"/proc", b"proc", flags, None, what="mount /proc")


def bring_up_loopback() -> None:
    """Bring up `lo` if it is down, as Linux starts it; gVisor starts it up."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        request = struct.pack("16sH14s", b"lo", 0, b"")
        flags = struct.unpack("16sH14s", fcntl.ioctl(sock, SIOCGIFFLAGS, request))[1]
        if not flags & IFF_UP:
            fcntl.ioctl(sock, SIOCSIFFLAGS, struct.pack("16sH14s", b"lo", flags | IFF_UP, b""))


def drop_capabilities() -> None:
    """Give up every capability, for this process and anything it runs.

    Root inside the user namespace holds every capability over the new namespaces. With the
    bounding set empty, the runner, though uid 0 inside, execs with none.
    """
    prctl = _function("prctl")
    cap = 0
    while prctl(PR_CAPBSET_DROP, cap, 0, 0, 0) == 0:
        cap += 1
    if ctypes.get_errno() != errno.EINVAL:
        raise OSError(ctypes.get_errno(), f"drop capability {cap} from the bounding set")

    header = _CapHeader(_LINUX_CAPABILITY_VERSION_3, 0)
    data = (_CapData * 2)()
    _call("capset", ctypes.addressof(header), ctypes.addressof(data), what="capset")
    _call("prctl", PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0, what="no_new_privs")


def forbid_unix_sockets() -> None:
    """Limit this process and its children to Unix stream pairs, with a seccomp filter.

    A Unix socket is a file, so it crosses network namespaces: with one, the runner could
    connect or send to any socket outside. `socket()` is allowed only for IPv4, IPv6, and
    netlink, which the namespace scopes and getaddrinfo uses; every other family, Unix and
    vsock among them, is refused. A `socketpair` is allowed only as a stream pair, for
    Python's own use: datagram ends, and raw ones, which Linux makes datagram, could be
    pointed at a path. `io_uring_setup` is refused because io_uring performs socket calls
    outside the filter, as are other architectures' syscall numbers. Every refusal fails
    with EPERM. Needs no-new-privileges, which `drop_capabilities` sets.
    """
    machine = platform.machine()
    if machine not in _MACHINES:
        # An unfiltered runner is the bypass, so an unknown machine never skips the filter.
        raise RuntimeError(f"no seccomp filter for {machine}")
    numbers = _MACHINES[machine]
    deny = SECCOMP_RET_ERRNO | errno.EPERM

    # Each step is (its label, opcode, operand, label if equal or at least, label otherwise); a
    # load or an AND has neither jump label and continues. "next" is the following step.
    steps: list[tuple[str | None, int, int, str, str]] = []

    def step(label: str | None, code: int, k: int, true: str = "", false: str = "") -> None:
        steps.append((label, code, k, true, false))

    step(None, BPF_LD_W_ABS, SECCOMP_DATA_ARCH)
    step(None, BPF_JEQ_K, numbers.audit_arch, "next", "deny")
    step(None, BPF_LD_W_ABS, SECCOMP_DATA_NR)
    if numbers.x32_bit:
        step(None, BPF_JGE_K, numbers.x32_bit, "deny", "next")
    step(None, BPF_JEQ_K, numbers.io_uring_setup, "deny", "next")
    step(None, BPF_JEQ_K, numbers.socket, "socket", "next")
    step(None, BPF_JEQ_K, numbers.socketpair, "socketpair", "allow")
    step("socket", BPF_LD_W_ABS, SECCOMP_DATA_ARG0)
    step(None, BPF_JEQ_K, AF_INET, "allow", "next")
    step(None, BPF_JEQ_K, AF_INET6, "allow", "next")
    step(None, BPF_JEQ_K, AF_NETLINK, "allow", "deny")
    step("socketpair", BPF_LD_W_ABS, SECCOMP_DATA_ARG1)
    step(None, BPF_AND_K, SOCK_TYPE_MASK)
    step(None, BPF_JEQ_K, SOCK_STREAM, "allow", "deny")
    step("deny", BPF_RET_K, deny)
    step("allow", BPF_RET_K, SECCOMP_RET_ALLOW)

    positions = {label: index for index, (label, *_rest) in enumerate(steps) if label}
    instructions = (_SockFilter * len(steps))()
    for index, (_label, code, k, true, false) in enumerate(steps):
        # A jump counts the steps to skip after the one that follows it.
        offsets = [
            0 if target == "next" else positions[target] - index - 1 if target else 0
            for target in (true, false)
        ]
        instructions[index] = _SockFilter(code, offsets[0], offsets[1], k)

    program = _SockFprog(len(steps), instructions)
    _call(
        "prctl",
        PR_SET_SECCOMP,
        SECCOMP_MODE_FILTER,
        ctypes.addressof(program),
        0,
        0,
        what="install seccomp filter",
    )


def make_undumpable() -> None:
    """Make this process non-dumpable, so its same-user neighbors cannot reach what it holds.

    The runner has this process's uid, so it could otherwise ptrace it, write its memory
    through `/proc`, or take its open sockets, and so reach everything this process can.
    """
    _call("prctl", PR_SET_DUMPABLE, 0, 0, 0, 0, what="make undumpable")


def die_with_parent() -> None:
    """Have the kernel kill this process when its parent exits; for `preexec_fn`."""
    _call("prctl", PR_SET_PDEATHSIG, signal.SIGKILL, 0, 0, 0, what="pdeathsig")
