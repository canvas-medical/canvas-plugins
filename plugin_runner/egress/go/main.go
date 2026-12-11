// Command plugin-runner-egress runs the plugin runner confined to its egress allowlist.
//
//	plugin-runner-egress supervise STATE -- COMMAND...
//	plugin-runner-egress confine STATE -- COMMAND...
//
// `python -m plugin_runner.egress` loads the allowlist, writes it to STATE/config.json, and
// execs `supervise`, which runs outside the namespaces: it starts tinyproxy and the relays to
// the runner's services, then starts `confine` as PID 1 of new user, network, mount, and PID
// namespaces. `confine` sets the namespaces up, relays out of them, and runs COMMAND.
//
// Build it static and small: CGO_ENABLED=0 go build -trimpath -ldflags "-s -w".
package main

import (
	"fmt"
	"log"
	"os"
	"runtime"
	"runtime/debug"
)

const usage = "usage: plugin-runner-egress supervise|confine STATE -- COMMAND..."

func main() {
	// A relay needs one thread and a few buffers. The memory limit makes the collector work
	// harder before the heap grows, rather than letting it double between collections.
	runtime.GOMAXPROCS(1)
	debug.SetGCPercent(50)
	debug.SetMemoryLimit(8 << 20)

	// The kernel delivers a child's parent-death signal when the thread that started it exits,
	// so every child is started from this thread, which lives as long as the process.
	runtime.LockOSThread()

	log.SetFlags(0)
	log.SetPrefix("plugin-runner egress: ")

	mode, state, command, err := parseArgs(os.Args[1:])
	if err != nil {
		fmt.Fprintln(os.Stderr, usage)
		os.Exit(2)
	}

	var status int
	switch mode {
	case "supervise":
		status, err = supervise(state, command)
	case "confine":
		status, err = confine(state, command)
	}
	if err != nil {
		log.Print(err)
		os.Exit(1)
	}
	os.Exit(status)
}

// parseArgs splits `MODE STATE -- COMMAND...`.
func parseArgs(args []string) (mode, state string, command []string, err error) {
	if len(args) < 4 || args[2] != "--" || (args[0] != "supervise" && args[0] != "confine") {
		return "", "", nil, fmt.Errorf("bad arguments")
	}
	return args[0], args[1], args[3:], nil
}
