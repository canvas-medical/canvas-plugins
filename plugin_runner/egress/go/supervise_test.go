//go:build linux

package main

import (
	"io"
	"net"
	"os"
	"os/exec"
	"slices"
	"strings"
	"syscall"
	"testing"
	"time"
)

func start(t *testing.T, name string, args ...string) *child {
	t.Helper()
	started, err := startChild(exec.Command(name, args...))
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() {
		if !started.exited() {
			started.cmd.Process.Kill()
			<-started.done
		}
	})
	return started
}

// Default deny, whole-host matching against the allowlist, and CONNECT to 443 only.
func TestTinyproxyAllowsOnlyListedHostsAndOnlyHTTPSTunnels(t *testing.T) {
	lines := strings.Split(tinyproxyConfig(4000, "/state/proxy/allowlist"), "\n")

	for _, want := range []string{
		"Port 4000",
		"Listen 127.0.0.1",
		`Filter "/state/proxy/allowlist"`,
		"FilterType fnmatch",
		"FilterDefaultDeny Yes",
		"ConnectPort 443",
	} {
		if !slices.Contains(lines, want) {
			t.Fatalf("missing %q", want)
		}
	}
	connectPorts := 0
	for _, line := range lines {
		if strings.HasPrefix(line, "ConnectPort") {
			connectPorts++
		}
	}
	if connectPorts != 1 {
		t.Fatalf("%d ConnectPort lines", connectPorts)
	}
}

// A proxy that dies before it listens fails the start instead of waiting it out.
func TestWaitForListenerReportsTinyproxyExitingOnStart(t *testing.T) {
	tinyproxy := start(t, "sh", "-c", "exit 2")
	<-tinyproxy.done
	port, _ := freePort()

	err := waitForListener(port, tinyproxy)
	if err == nil || !strings.Contains(err.Error(), "exited with 2") {
		t.Fatalf("got %v", err)
	}
}

// A proxy that neither listens nor exits fails the start after the timeout.
func TestWaitForListenerGivesUpOnATinyproxyThatNeverListens(t *testing.T) {
	saved := tinyproxyStartTimeout
	tinyproxyStartTimeout = 100 * time.Millisecond
	t.Cleanup(func() { tinyproxyStartTimeout = saved })
	tinyproxy := start(t, "sleep", "60")
	port, _ := freePort()

	err := waitForListener(port, tinyproxy)
	if err == nil || !strings.Contains(err.Error(), "did not listen") {
		t.Fatalf("got %v", err)
	}
}

// A proxy that listens ends the wait.
func TestWaitForListenerReturnsOnceTinyproxyListens(t *testing.T) {
	listener := listen(t, "tcp4", "127.0.0.1:0")
	tinyproxy := start(t, "sleep", "60")

	if err := waitForListener(listener.Addr().(*net.TCPAddr).Port, tinyproxy); err != nil {
		t.Fatal(err)
	}
}

// The supervisor exits the way the runner did.
func TestWatchReturnsTheRunnersExitStatus(t *testing.T) {
	runner := start(t, "sh", "-c", "exit 3")

	if status := watch(runner, nil, nil, "runner"); status != 3 {
		t.Fatalf("status %d", status)
	}
}

// Without the proxy the runner cannot work, so it is stopped rather than left running.
func TestWatchStopsTheRunnerWhenAWatchedProcessExits(t *testing.T) {
	proxy := start(t, "sh", "-c", "exit 0")
	runner := start(t, "sleep", "60")

	if status := watch(runner, map[string]*child{"proxy": proxy}, nil, "runner"); status != 1 {
		t.Fatalf("status %d", status)
	}
	if !runner.exited() {
		t.Fatal("the runner is still running")
	}
}

// A signal the supervisor receives reaches the runner, which exits the way a shell reports.
func TestWatchPassesSignalsToTheRunner(t *testing.T) {
	runner := start(t, "sleep", "60")
	signals := make(chan os.Signal, 1)
	signals <- syscall.SIGTERM

	if status := watch(runner, nil, signals, "runner"); status != 128+int(syscall.SIGTERM) {
		t.Fatalf("status %d", status)
	}
}

// tinyproxy's filter lists one host per line, and its configuration points at the filter.
func TestWriteProxyFilesWritesTheFilterAndConfiguration(t *testing.T) {
	state := socketDir(t)
	config := &Config{Allowlist: []string{"api.example.com", "example.com"}}

	conf, port, err := writeProxyFiles(state, config)
	if err != nil {
		t.Fatal(err)
	}

	allowlist, _ := os.ReadFile(state + "/proxy/allowlist")
	if string(allowlist) != "api.example.com\nexample.com\n" {
		t.Fatalf("allowlist %q", allowlist)
	}
	written, _ := os.ReadFile(conf)
	if string(written) != tinyproxyConfig(port, state+"/proxy/allowlist") {
		t.Fatalf("configuration %q", written)
	}
	if info, _ := os.Stat(state + "/proxy"); info.Mode().Perm() != 0o700 {
		t.Fatalf("proxy directory mode %v", info.Mode())
	}
}

// The proxy socket leads to tinyproxy, and each forward's socket to its service.
func TestServeRelaysLeadsEachSocketToItsDestination(t *testing.T) {
	state := socketDir(t)
	proxy := listen(t, "tcp4", "127.0.0.1:0")
	database := listen(t, "tcp4", "127.0.0.1:0")
	metrics, err := net.ListenPacket("udp4", "127.0.0.1:0")
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { metrics.Close() })
	config := &Config{Forwards: []Forward{
		{Host: "127.0.0.1", Port: database.Addr().(*net.TCPAddr).Port, Protocol: "tcp"},
		{Host: "localhost", Port: metrics.LocalAddr().(*net.UDPAddr).Port, Protocol: "udp"},
	}}

	if err := serveRelays(state, config, proxy.Addr().(*net.TCPAddr).Port); err != nil {
		t.Fatal(err)
	}

	for path, upstream := range map[string]net.Listener{
		proxySocket(state):      proxy,
		forwardSocket(state, 0): database,
	} {
		client, err := net.Dial("unix", path)
		if err != nil {
			t.Fatal(err)
		}
		client.Write([]byte(path))
		client.Close()
		accepted, err := upstream.Accept()
		if err != nil {
			t.Fatal(err)
		}
		received, _ := io.ReadAll(accepted)
		accepted.Close()
		if string(received) != path {
			t.Fatalf("%s carried %q", path, received)
		}
	}

	sender, err := net.Dial("unixgram", forwardSocket(state, 1))
	if err != nil {
		t.Fatal(err)
	}
	defer sender.Close()
	sender.Write([]byte("metric:1|c"))
	metrics.SetReadDeadline(time.Now().Add(5 * time.Second))
	buffer := make([]byte, 64)
	count, _, err := metrics.ReadFrom(buffer)
	if err != nil || string(buffer[:count]) != "metric:1|c" {
		t.Fatalf("metrics received %q, %v", buffer[:count], err)
	}
}
