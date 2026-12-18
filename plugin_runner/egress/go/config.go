package main

import (
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"strings"
)

// ProxyPort is where the HTTP proxy listens inside the namespace.
const ProxyPort = 3128

// ConfinedVariable is set in the confined runner's environment.
const ConfinedVariable = "PLUGIN_RUNNER_EGRESS_CONFINED"

// Forward is a non-HTTP service the confined runner reaches through its own relay.
type Forward struct {
	Host     string `json:"host"`
	Port     int    `json:"port"`
	Protocol string `json:"protocol"`
}

// IsLoopback reports whether the service is on the container's own loopback.
func (f Forward) IsLoopback() bool {
	return f.Host == "localhost" || strings.HasPrefix(f.Host, "127.")
}

// Config is everything the confined runner may reach, as plugin_runner.egress.config wrote it.
type Config struct {
	Allowlist []string  `json:"allowlist"`
	Forwards  []Forward `json:"forwards"`
}

func readConfig(state string) (*Config, error) {
	data, err := os.ReadFile(filepath.Join(state, "config.json"))
	if err != nil {
		return nil, err
	}
	var config Config
	if err := json.Unmarshal(data, &config); err != nil {
		return nil, fmt.Errorf("read %s/config.json: %w", state, err)
	}
	for _, forward := range config.Forwards {
		if forward.Protocol != "tcp" && forward.Protocol != "udp" {
			return nil, fmt.Errorf("forward %s:%d has protocol %q", forward.Host, forward.Port, forward.Protocol)
		}
	}
	return &config, nil
}

// proxyDirectory holds tinyproxy's configuration and filter, hidden from the runner.
func proxyDirectory(state string) string { return filepath.Join(state, "proxy") }

// proxySocket carries HTTP proxy connections out of the namespace.
func proxySocket(state string) string { return filepath.Join(state, "proxy.sock") }

// forwardSocket carries forward `index` out of the namespace.
func forwardSocket(state string, index int) string {
	return filepath.Join(state, fmt.Sprintf("forward-%d.sock", index))
}

// insideAddresses gives the loopback address each forward listens on inside the namespace.
//
// Services on the container's loopback keep their address. Each other host gets its own,
// from 127.0.0.2 up, so services on different hosts but the same port do not collide.
func insideAddresses(forwards []Forward) []string {
	byHost := map[string]string{}
	addresses := make([]string, len(forwards))
	for i, forward := range forwards {
		address, seen := byHost[forward.Host]
		if !seen {
			switch {
			case forward.Host == "localhost":
				address = "127.0.0.1"
			case forward.IsLoopback():
				address = forward.Host
			default:
				address = fmt.Sprintf("127.0.0.%d", len(byHost)+2)
			}
			byHost[forward.Host] = address
		}
		addresses[i] = address
	}
	return addresses
}
