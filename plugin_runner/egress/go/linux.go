//go:build linux

package main

// The namespace, mount, and capability calls the confinement needs.

import (
	"errors"
	"fmt"
	"runtime"
	"syscall"
	"unsafe"
)

const (
	prCapbsetDrop          = 24
	prSetNoNewPrivs        = 38
	linuxCapabilityVersion = 0x20080522
	interfaceRequestSize   = 40
	interfaceFlagsOffset   = 16
)

// makeMountsPrivate keeps anything mounted inside from showing outside.
func makeMountsPrivate() error {
	return wrap("make mounts private", syscall.Mount("", "/", "", syscall.MS_REC|syscall.MS_PRIVATE, ""))
}

// bindMount mounts `source` over `target`.
func bindMount(source, target string) error {
	return wrap("bind "+target, syscall.Mount(source, target, "", syscall.MS_BIND, ""))
}

// hide mounts an empty, read-only directory over `directory`.
func hide(directory string) error {
	flags := uintptr(syscall.MS_RDONLY | syscall.MS_NOSUID | syscall.MS_NODEV | syscall.MS_NOEXEC)
	return wrap("hide "+directory, syscall.Mount("tmpfs", directory, "tmpfs", flags, ""))
}

// mountProc mounts a /proc that lists only this PID namespace's processes.
func mountProc() error {
	flags := uintptr(syscall.MS_NOSUID | syscall.MS_NODEV | syscall.MS_NOEXEC)
	return wrap("mount /proc", syscall.Mount("proc", "/proc", "proc", flags, ""))
}

// bringUpLoopback brings `lo` up if it is down, as Linux starts it; gVisor starts it up.
func bringUpLoopback() error {
	fd, err := syscall.Socket(syscall.AF_INET, syscall.SOCK_DGRAM|syscall.SOCK_CLOEXEC, 0)
	if err != nil {
		return wrap("bring up lo", err)
	}
	defer syscall.Close(fd)

	var request [interfaceRequestSize]byte
	copy(request[:], "lo")
	if err := ioctl(fd, syscall.SIOCGIFFLAGS, &request); err != nil {
		return wrap("read lo flags", err)
	}
	flags := (*uint16)(unsafe.Pointer(&request[interfaceFlagsOffset]))
	if *flags&syscall.IFF_UP != 0 {
		return nil
	}
	*flags |= syscall.IFF_UP
	return wrap("bring up lo", ioctl(fd, syscall.SIOCSIFFLAGS, &request))
}

func ioctl(fd int, request uintptr, data *[interfaceRequestSize]byte) error {
	_, _, errno := syscall.Syscall(syscall.SYS_IOCTL, uintptr(fd), request, uintptr(unsafe.Pointer(data)))
	if errno != 0 {
		return errno
	}
	return nil
}

// dropCapabilities gives up every capability, on every thread, for this process and anything
// it runs. Root inside the user namespace holds every capability over the new namespaces; with
// the bounding set empty, the runner, though uid 0 inside, execs with none.
//
// Capabilities belong to threads, and a Go process has several, so each call goes to all of
// them. That needs a binary built without cgo, which the build ensures; with cgo the calls
// fail with ENOTSUP rather than leave a thread privileged.
func dropCapabilities() error {
	for capability := uintptr(0); ; capability++ {
		_, _, errno := syscall.AllThreadsSyscall6(syscall.SYS_PRCTL, prCapbsetDrop, capability, 0, 0, 0, 0)
		if errno == syscall.EINVAL {
			break
		}
		if errno != 0 {
			return fmt.Errorf("drop capability %d from the bounding set: %w", capability, errno)
		}
	}

	header := struct {
		version uint32
		pid     int32
	}{version: linuxCapabilityVersion}
	var data [2]struct{ effective, permitted, inheritable uint32 }
	_, _, errno := syscall.AllThreadsSyscall6(
		syscall.SYS_CAPSET, uintptr(unsafe.Pointer(&header)), uintptr(unsafe.Pointer(&data)), 0, 0, 0, 0,
	)
	runtime.KeepAlive(&header)
	runtime.KeepAlive(&data)
	if errno != 0 {
		return fmt.Errorf("capset: %w", errno)
	}

	_, _, errno = syscall.AllThreadsSyscall6(syscall.SYS_PRCTL, prSetNoNewPrivs, 1, 0, 0, 0, 0)
	if errno != 0 {
		return fmt.Errorf("no_new_privs: %w", errno)
	}
	return nil
}

func wrap(what string, err error) error {
	if err == nil {
		return nil
	}
	var errno syscall.Errno
	if errors.As(err, &errno) {
		return fmt.Errorf("%s: %w", what, errno)
	}
	return fmt.Errorf("%s: %w", what, err)
}
