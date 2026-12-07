package main

import (
	"fmt"
	"log"
	"os"
	"os/exec"
	"syscall"
)

// forwardedSignals are passed from the supervisor to confine, and from confine to the runner.
var forwardedSignals = []os.Signal{syscall.SIGTERM, syscall.SIGINT, syscall.SIGHUP}

// exitStatus is a shell's exit status for a wait status: 128 plus the signal for a child a
// signal ended.
func exitStatus(status syscall.WaitStatus) int {
	if status.Signaled() {
		return 128 + int(status.Signal())
	}
	return status.ExitStatus()
}

// child is a started process; `done` closes once it has exited, and `status` is then its
// exit status.
type child struct {
	cmd    *exec.Cmd
	done   chan struct{}
	status int
}

func startChild(cmd *exec.Cmd) (*child, error) {
	if err := cmd.Start(); err != nil {
		return nil, err
	}
	started := &child{cmd: cmd, done: make(chan struct{})}
	go func() {
		_ = cmd.Wait()
		started.status = exitStatus(cmd.ProcessState.Sys().(syscall.WaitStatus))
		close(started.done)
	}()
	return started, nil
}

func (c *child) exited() bool {
	select {
	case <-c.done:
		return true
	default:
		return false
	}
}

// watch passes `signals` to `runner` and returns its exit status. It kills `runner` and
// returns 1 when a process in `watched` exits first, since the runner cannot work without it.
func watch(runner *child, watched map[string]*child, signals <-chan os.Signal, name string) int {
	stopped := make(chan string, len(watched))
	for watchedName, process := range watched {
		go func() {
			<-process.done
			stopped <- fmt.Sprintf("%s exited with %d", watchedName, process.status)
		}()
	}
	for {
		select {
		case <-runner.done:
			return runner.status
		case received := <-signals:
			_ = runner.cmd.Process.Signal(received)
		case reason := <-stopped:
			if runner.exited() {
				return runner.status
			}
			log.Printf("%s; stopping %s", reason, name)
			_ = runner.cmd.Process.Kill()
			<-runner.done
			return 1
		}
	}
}
