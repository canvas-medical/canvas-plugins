//go:build linux

package main

// Outside the namespaces: the allowlisting proxy and the relays to the runner's services.

import (
	"fmt"
	"net"
	"os"
	"os/exec"
	"os/signal"
	"path/filepath"
	"strconv"
	"strings"
	"syscall"
	"time"
)

// Refusals log at Notice, to stdout alongside the runner's own output.
const tinyproxyConfigTemplate = `Listen 127.0.0.1
Port %d
Allow 127.0.0.1
Timeout 600
MaxClients 256
LogLevel Notice

Filter "%s"
FilterType fnmatch
FilterDefaultDeny Yes
FilterCaseSensitive Yes

ConnectPort 443
`

var tinyproxyStartTimeout = 10 * time.Second

// tinyproxyConfig listens on `port` and allows only the hosts in `allowlist`.
func tinyproxyConfig(port int, allowlist string) string {
	return fmt.Sprintf(tinyproxyConfigTemplate, port, allowlist)
}

// supervise runs `command` confined to the configuration in `state`, returns its exit status,
// and removes `state`.
func supervise(state string, command []string) (int, error) {
	defer os.RemoveAll(state)

	config, err := readConfig(state)
	if err != nil {
		return 0, err
	}
	tinyproxyPath, err := exec.LookPath("tinyproxy")
	if err != nil {
		return 0, fmt.Errorf("PLUGIN_RUNNER_EGRESS_ALLOWLIST is set but tinyproxy is missing")
	}
	self, err := os.Executable()
	if err != nil {
		return 0, err
	}

	conf, port, err := writeProxyFiles(state, config)
	if err != nil {
		return 0, err
	}

	signals := make(chan os.Signal, 4)
	signal.Notify(signals, forwardedSignals...)

	proxyCommand := exec.Command(tinyproxyPath, "-d", "-c", conf)
	proxyCommand.Stdout, proxyCommand.Stderr = os.Stdout, os.Stderr
	proxyCommand.SysProcAttr = &syscall.SysProcAttr{Pdeathsig: syscall.SIGKILL}
	tinyproxy, err := startChild(proxyCommand)
	if err != nil {
		return 0, fmt.Errorf("start tinyproxy: %w", err)
	}
	defer func() {
		if !tinyproxy.exited() {
			_ = tinyproxy.cmd.Process.Signal(syscall.SIGTERM)
			<-tinyproxy.done
		}
	}()

	if err := waitForListener(port, tinyproxy); err != nil {
		return 0, err
	}
	if err := serveRelays(state, config, port); err != nil {
		return 0, err
	}

	confinedCommand := exec.Command(self, append([]string{"confine", state, "--"}, command...)...)
	confinedCommand.Args[0] = "plugin-runner-egress"
	confinedCommand.Stdin, confinedCommand.Stdout, confinedCommand.Stderr = os.Stdin, os.Stdout, os.Stderr
	confinedCommand.SysProcAttr = confinedAttributes()
	confined, err := startChild(confinedCommand)
	if err != nil {
		return 0, fmt.Errorf("start the confined runner: %w", err)
	}
	return watch(confined, map[string]*child{"tinyproxy": tinyproxy}, signals, command[0]), nil
}

// writeProxyFiles writes tinyproxy's filter and configuration into the proxy directory, which
// is hidden from the runner, and returns the configuration's path and the port it listens on.
func writeProxyFiles(state string, config *Config) (string, int, error) {
	proxy := proxyDirectory(state)
	if err := os.Mkdir(proxy, 0o700); err != nil {
		return "", 0, err
	}
	allowlist := filepath.Join(proxy, "allowlist")
	if err := os.WriteFile(allowlist, []byte(strings.Join(config.Allowlist, "\n")+"\n"), 0o600); err != nil {
		return "", 0, err
	}
	port, err := freePort()
	if err != nil {
		return "", 0, err
	}
	conf := filepath.Join(proxy, "tinyproxy.conf")
	if err := os.WriteFile(conf, []byte(tinyproxyConfig(port, allowlist)), 0o600); err != nil {
		return "", 0, err
	}
	return conf, port, nil
}

// confinedAttributes start confine as PID 1 of new user, network, mount, and PID namespaces,
// as root inside them. Its uid and gid map to this process's, so files it creates keep their
// owner outside, and it dies with this process.
func confinedAttributes() *syscall.SysProcAttr {
	return &syscall.SysProcAttr{
		Cloneflags:  syscall.CLONE_NEWUSER | syscall.CLONE_NEWNET | syscall.CLONE_NEWNS | syscall.CLONE_NEWPID,
		UidMappings: []syscall.SysProcIDMap{{ContainerID: 0, HostID: os.Getuid(), Size: 1}},
		GidMappings: []syscall.SysProcIDMap{{ContainerID: 0, HostID: os.Getgid(), Size: 1}},
		Pdeathsig:   syscall.SIGKILL,
	}
}

// waitForListener waits until tinyproxy listens on `port`, read from the kernel's socket
// table. Connecting to check would log an error in tinyproxy for a client that sent nothing.
func waitForListener(port int, tinyproxy *child) error {
	listening := fmt.Sprintf(" 0100007F:%04X 00000000:0000 0A ", port)
	deadline := time.Now().Add(tinyproxyStartTimeout)
	for {
		table, err := os.ReadFile("/proc/net/tcp")
		if err != nil {
			return err
		}
		if strings.Contains(string(table), listening) {
			return nil
		}
		if tinyproxy.exited() {
			return fmt.Errorf("tinyproxy exited with %d on start", tinyproxy.status)
		}
		if time.Now().After(deadline) {
			return fmt.Errorf("tinyproxy did not listen on %d in %s", port, tinyproxyStartTimeout)
		}
		time.Sleep(50 * time.Millisecond)
	}
}

// serveRelays listens on the Unix sockets the relays inside connect to, and passes each on to
// tinyproxy or the forwarded service.
func serveRelays(state string, config *Config, proxyPort int) error {
	proxy, err := net.Listen("unix", proxySocket(state))
	if err != nil {
		return err
	}
	go serveStream(proxy, toTCP(net.JoinHostPort("127.0.0.1", strconv.Itoa(proxyPort))))

	for index, forward := range config.Forwards {
		path := forwardSocket(state, index)
		destination := net.JoinHostPort(forward.Host, strconv.Itoa(forward.Port))
		if forward.Protocol == "tcp" {
			listener, err := net.Listen("unix", path)
			if err != nil {
				return err
			}
			go serveStream(listener, toTCP(destination))
			continue
		}
		// IPv4, as the statsd client resolves it; `localhost` may list ::1 first.
		address, err := net.ResolveUDPAddr("udp4", destination)
		if err != nil {
			return err
		}
		send, err := toUDP(address)
		if err != nil {
			return err
		}
		listener, err := net.ListenPacket("unixgram", path)
		if err != nil {
			return err
		}
		go serveDatagrams(listener, send)
	}
	return nil
}

func freePort() (int, error) {
	listener, err := net.Listen("tcp4", "127.0.0.1:0")
	if err != nil {
		return 0, err
	}
	defer listener.Close()
	return listener.Addr().(*net.TCPAddr).Port, nil
}
