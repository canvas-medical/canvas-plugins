//go:build linux

package main

import (
	"os"
	"path/filepath"
	"slices"
	"testing"
)

// The runner's HTTP goes through the proxy, with no variable left that bypasses it.
func TestRunnerEnvironmentSendsHTTPThroughTheProxy(t *testing.T) {
	env := runnerEnvironment([]string{
		"PATH=/usr/bin", "NO_PROXY=*", "no_proxy=*", "ALL_PROXY=socks5://elsewhere",
		"HTTPS_PROXY=http://elsewhere", ConfinedVariable + "=0",
	})

	want := []string{
		"PATH=/usr/bin",
		"HTTP_PROXY=" + proxyURL, "HTTPS_PROXY=" + proxyURL,
		"http_proxy=" + proxyURL, "https_proxy=" + proxyURL,
		ConfinedVariable + "=1",
	}
	if !slices.Equal(env, want) {
		t.Fatalf("got %q", env)
	}
	if proxyURL != "http://127.0.0.1:3128" {
		t.Fatalf("proxy URL %s", proxyURL)
	}
}

// The runner is found on the PATH it runs with, and a path is taken as it is.
func TestLookPathUsesTheRunnersPath(t *testing.T) {
	directory := t.TempDir()
	runner := filepath.Join(directory, "runner")
	if err := os.WriteFile(runner, []byte("#!/bin/sh\n"), 0o755); err != nil {
		t.Fatal(err)
	}

	if found, err := lookPath("runner", []string{"PATH=/nowhere:" + directory}); err != nil || found != runner {
		t.Fatalf("got %q, %v", found, err)
	}
	if found, _ := lookPath("/bin/sh", nil); found != "/bin/sh" {
		t.Fatalf("got %q", found)
	}
	if _, err := lookPath("runner", []string{"PATH=/nowhere"}); err == nil {
		t.Fatal("found a runner that is not on the PATH")
	}
}
