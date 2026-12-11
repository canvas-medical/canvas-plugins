package main

import (
	"os"
	"path/filepath"
	"reflect"
	"testing"
)

// Hosts sharing a port do not collide, and one host keeps one address.
func TestEachForwardedHostGetsItsOwnLoopbackAddress(t *testing.T) {
	forwards := []Forward{
		{"db.example.in", 5432, "tcp"},
		{"cache.example.in", 5432, "tcp"},
		{"db.example.in", 6379, "tcp"},
		{"localhost", 8125, "udp"},
		{"127.0.0.9", 9000, "tcp"},
	}
	want := []string{"127.0.0.2", "127.0.0.3", "127.0.0.2", "127.0.0.1", "127.0.0.9"}

	if got := insideAddresses(forwards); !reflect.DeepEqual(got, want) {
		t.Fatalf("got %v, want %v", got, want)
	}
}

// Addresses count every host seen before, loopback ones included, as the Python side did.
func TestLoopbackHostsCountTowardsLaterAddresses(t *testing.T) {
	forwards := []Forward{{"localhost", 8125, "udp"}, {"db.example.in", 5432, "tcp"}}

	if got := insideAddresses(forwards); !reflect.DeepEqual(got, []string{"127.0.0.1", "127.0.0.3"}) {
		t.Fatalf("got %v", got)
	}
}

// The configuration plugin_runner.egress.config writes reads back whole.
func TestReadsTheConfigurationPythonWrites(t *testing.T) {
	state := t.TempDir()
	data := `{"allowlist": ["api.example.com", "example.com"], "forwards": [` +
		`{"host": "db.example.in", "port": 5432, "protocol": "tcp"}, ` +
		`{"host": "localhost", "port": 8125, "protocol": "udp"}]}`
	if err := os.WriteFile(filepath.Join(state, "config.json"), []byte(data), 0o600); err != nil {
		t.Fatal(err)
	}

	config, err := readConfig(state)
	if err != nil {
		t.Fatal(err)
	}
	want := &Config{
		Allowlist: []string{"api.example.com", "example.com"},
		Forwards:  []Forward{{"db.example.in", 5432, "tcp"}, {"localhost", 8125, "udp"}},
	}
	if !reflect.DeepEqual(config, want) {
		t.Fatalf("got %+v", config)
	}
}

// A forward with a protocol no relay carries is refused, not skipped.
func TestRefusesAnUnknownProtocol(t *testing.T) {
	state := t.TempDir()
	data := `{"allowlist": [], "forwards": [{"host": "db", "port": 1, "protocol": "sctp"}]}`
	if err := os.WriteFile(filepath.Join(state, "config.json"), []byte(data), 0o600); err != nil {
		t.Fatal(err)
	}

	if _, err := readConfig(state); err == nil {
		t.Fatal("an sctp forward was accepted")
	}
}

// The command line is MODE STATE -- COMMAND, and anything else is refused.
func TestParsesTheCommandLine(t *testing.T) {
	mode, state, command, err := parseArgs([]string{"confine", "/state", "--", "runner", "--flag"})
	if err != nil || mode != "confine" || state != "/state" || !reflect.DeepEqual(command, []string{"runner", "--flag"}) {
		t.Fatalf("got %q %q %q %v", mode, state, command, err)
	}
	for _, args := range [][]string{
		{"confine", "/state", "runner"},
		{"confine", "/state", "--"},
		{"escape", "/state", "--", "runner"},
		{},
	} {
		if _, _, _, err := parseArgs(args); err == nil {
			t.Fatalf("accepted %q", args)
		}
	}
}
