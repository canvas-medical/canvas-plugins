//go:build linux

package main

// Inside the namespaces, as their PID 1: set them up, relay out of them, and run the runner.
// The runner is PID 2. The supervisor's tinyproxy files are hidden here, so nothing inside can
// change them.

import (
	"fmt"
	"net"
	"os"
	"os/signal"
	"path/filepath"
	"slices"
	"strconv"
	"strings"
	"syscall"
)

var proxyURL = fmt.Sprintf("http://127.0.0.1:%d", ProxyPort)

var proxyVariables = []string{"HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy"}

var bypassVariables = []string{"NO_PROXY", "no_proxy", "ALL_PROXY", "all_proxy"}

func confine(state string, command []string) (int, error) {
	config, err := readConfig(state)
	if err != nil {
		return 0, err
	}
	addresses := insideAddresses(config.Forwards)

	if err := makeMountsPrivate(); err != nil {
		return 0, err
	}
	if err := mapHostnames(filepath.Join(state, "hosts"), config.Forwards, addresses); err != nil {
		return 0, err
	}
	if err := bringUpLoopback(); err != nil {
		return 0, err
	}
	if err := hide(proxyDirectory(state)); err != nil {
		return 0, err
	}

	// Bound before capabilities go, in case a forwarded port is below 1024.
	proxy, err := net.Listen("tcp4", net.JoinHostPort("127.0.0.1", strconv.Itoa(ProxyPort)))
	if err != nil {
		return 0, err
	}
	streams := map[int]net.Listener{}
	datagrams := map[int]net.PacketConn{}
	for index, forward := range config.Forwards {
		address := net.JoinHostPort(addresses[index], strconv.Itoa(forward.Port))
		if forward.Protocol == "tcp" {
			streams[index], err = net.Listen("tcp4", address)
		} else {
			datagrams[index], err = net.ListenPacket("udp4", address)
		}
		if err != nil {
			return 0, err
		}
	}

	if err := mountProc(); err != nil {
		return 0, err
	}
	if err := dropCapabilities(); err != nil {
		return 0, err
	}

	go serveStream(proxy, toUnix(proxySocket(state)))
	for index, listener := range streams {
		go serveStream(listener, toUnix(forwardSocket(state, index)))
	}
	for index, listener := range datagrams {
		go serveDatagrams(listener, toUnixDatagrams(forwardSocket(state, index)))
	}

	return runAsInit(command, runnerEnvironment(os.Environ()))
}

// runnerEnvironment sends the runner's HTTP through the proxy, with no way to bypass it.
func runnerEnvironment(environ []string) []string {
	env := make([]string, 0, len(environ)+len(proxyVariables)+1)
	for _, entry := range environ {
		name, _, _ := strings.Cut(entry, "=")
		if !slices.Contains(bypassVariables, name) && !slices.Contains(proxyVariables, name) && name != ConfinedVariable {
			env = append(env, entry)
		}
	}
	for _, name := range proxyVariables {
		env = append(env, name+"="+proxyURL)
	}
	return append(env, ConfinedVariable+"=1")
}

// mapHostnames resolves each forwarded hostname to its relay, so clients keep their configured
// names, which keeps TLS hostname verification working. Nothing else resolves inside.
func mapHostnames(hosts string, forwards []Forward, addresses []string) error {
	entries := map[string]bool{}
	for index, forward := range forwards {
		if !forward.IsLoopback() {
			entries[fmt.Sprintf("%s %s\n", addresses[index], forward.Host)] = true
		}
	}
	sorted := make([]string, 0, len(entries))
	for entry := range entries {
		sorted = append(sorted, entry)
	}
	slices.Sort(sorted)

	existing, err := os.ReadFile("/etc/hosts")
	if err != nil {
		return err
	}
	content := strings.TrimRight(string(existing), "\n") + "\n" + strings.Join(sorted, "")
	if err := os.WriteFile(hosts, []byte(content), 0o644); err != nil {
		return err
	}
	return bindMount(hosts, "/etc/hosts")
}

// runAsInit runs `command` and returns its exit status. As PID 1 it also passes the
// supervisor's signals on, and reaps whatever the runner leaves orphaned.
func runAsInit(command []string, env []string) (int, error) {
	children := make(chan os.Signal, 16)
	signal.Notify(children, syscall.SIGCHLD)
	signals := make(chan os.Signal, 4)
	signal.Notify(signals, forwardedSignals...)

	path, err := lookPath(command[0], env)
	if err != nil {
		return 0, err
	}
	runner, err := os.StartProcess(path, command, &os.ProcAttr{
		Env:   env,
		Files: []*os.File{os.Stdin, os.Stdout, os.Stderr},
		Sys:   &syscall.SysProcAttr{Pdeathsig: syscall.SIGKILL},
	})
	if err != nil {
		return 0, fmt.Errorf("start %s: %w", command[0], err)
	}

	for {
		for {
			var status syscall.WaitStatus
			pid, err := syscall.Wait4(-1, &status, syscall.WNOHANG, nil)
			if err != nil || pid <= 0 {
				break
			}
			if pid == runner.Pid {
				return exitStatus(status), nil
			}
		}
		select {
		case <-children:
		case received := <-signals:
			_ = runner.Signal(received)
		}
	}
}

// lookPath finds `name` on the PATH of the environment it will run with.
func lookPath(name string, env []string) (string, error) {
	if strings.Contains(name, "/") {
		return name, nil
	}
	path := ""
	for _, entry := range env {
		if value, found := strings.CutPrefix(entry, "PATH="); found {
			path = value
		}
	}
	for _, directory := range filepath.SplitList(path) {
		candidate := filepath.Join(directory, name)
		if info, err := os.Stat(candidate); err == nil && !info.IsDir() && info.Mode()&0o111 != 0 {
			return candidate, nil
		}
	}
	return "", fmt.Errorf("%s: not found on PATH", name)
}
