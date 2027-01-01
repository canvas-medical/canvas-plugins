package main

import (
	"bytes"
	"io"
	"net"
	"os"
	"path/filepath"
	"testing"
	"time"
)

// socketDir is short enough for Unix socket paths, which t.TempDir on macOS is not.
func socketDir(t *testing.T) string {
	t.Helper()
	directory, err := os.MkdirTemp("/tmp", "egress-test-")
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { os.RemoveAll(directory) })
	return directory
}

func listen(t *testing.T, network, address string) net.Listener {
	t.Helper()
	listener, err := net.Listen(network, address)
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { listener.Close() })
	return listener
}

// TCP in, Unix socket across, TCP out, and the reply comes back the same way.
func TestStreamRelayCarriesBothDirectionsAcrossAUnixSocket(t *testing.T) {
	upstream := listen(t, "tcp", "127.0.0.1:0")
	go func() {
		conn, err := upstream.Accept()
		if err != nil {
			return
		}
		request, _ := io.ReadAll(conn)
		conn.Write(append([]byte("echo:"), request...))
		conn.Close()
	}()

	crossing := filepath.Join(socketDir(t), "relay.sock")
	go serveStream(listen(t, "unix", crossing), toTCP(upstream.Addr().String()))
	inside := listen(t, "tcp", "127.0.0.1:0")
	go serveStream(inside, toUnix(crossing))

	conn, err := net.Dial("tcp", inside.Addr().String())
	if err != nil {
		t.Fatal(err)
	}
	conn.Write([]byte("hello"))
	conn.(*net.TCPConn).CloseWrite()
	conn.SetDeadline(time.Now().Add(5 * time.Second))
	reply, err := io.ReadAll(conn)
	if err != nil || string(reply) != "echo:hello" {
		t.Fatalf("reply %q, %v", reply, err)
	}
}

// A client that leaves before the upstream answers does not stop the request reaching it.
func TestStreamRelayKeepsRelayingAfterTheClientDisconnects(t *testing.T) {
	upstream := listen(t, "tcp", "127.0.0.1:0")
	received := make(chan []byte, 1)
	answered := make(chan error, 1)
	go func() {
		conn, err := upstream.Accept()
		if err != nil {
			return
		}
		request, _ := io.ReadAll(conn)
		received <- request
		time.Sleep(200 * time.Millisecond)
		_, err = conn.Write([]byte("late"))
		answered <- err
		conn.Close()
	}()
	inside := listen(t, "tcp", "127.0.0.1:0")
	go serveStream(inside, toTCP(upstream.Addr().String()))

	conn, err := net.Dial("tcp", inside.Addr().String())
	if err != nil {
		t.Fatal(err)
	}
	conn.Write([]byte("request"))
	conn.Close()

	select {
	case request := <-received:
		if string(request) != "request" {
			t.Fatalf("upstream got %q", request)
		}
	case <-time.After(5 * time.Second):
		t.Fatal("the request never reached the upstream")
	}
	select {
	case <-answered:
	case <-time.After(5 * time.Second):
		t.Fatal("the upstream never answered")
	}

	// The relay still serves new connections.
	go func() {
		conn, err := upstream.Accept()
		if err == nil {
			io.ReadAll(conn)
			conn.Write([]byte("again"))
			conn.Close()
		}
	}()
	second, err := net.Dial("tcp", inside.Addr().String())
	if err != nil {
		t.Fatal(err)
	}
	second.(*net.TCPConn).CloseWrite()
	second.SetDeadline(time.Now().Add(5 * time.Second))
	if reply, _ := io.ReadAll(second); string(reply) != "again" {
		t.Fatalf("second reply %q", reply)
	}
}

// A relay with nothing on the other side ends the client's connection.
func TestStreamRelayClosesTheClientWhenTheUpstreamIsUnreachable(t *testing.T) {
	inside := listen(t, "tcp", "127.0.0.1:0")
	go serveStream(inside, toUnix(filepath.Join(socketDir(t), "missing.sock")))

	conn, err := net.Dial("tcp", inside.Addr().String())
	if err != nil {
		t.Fatal(err)
	}
	conn.SetDeadline(time.Now().Add(5 * time.Second))
	if reply, err := io.ReadAll(conn); err != nil || len(reply) != 0 {
		t.Fatalf("reply %q, %v", reply, err)
	}
}

// A large exchange arrives whole in both directions.
func TestStreamRelayCarriesMoreThanOneBuffer(t *testing.T) {
	payload := bytes.Repeat([]byte("0123456789abcdef"), copyBufferSize)
	upstream := listen(t, "tcp", "127.0.0.1:0")
	go func() {
		conn, err := upstream.Accept()
		if err != nil {
			return
		}
		request, _ := io.ReadAll(conn)
		conn.Write(request)
		conn.Close()
	}()
	crossing := filepath.Join(socketDir(t), "relay.sock")
	go serveStream(listen(t, "unix", crossing), toTCP(upstream.Addr().String()))
	inside := listen(t, "tcp", "127.0.0.1:0")
	go serveStream(inside, toUnix(crossing))

	conn, err := net.Dial("tcp", inside.Addr().String())
	if err != nil {
		t.Fatal(err)
	}
	conn.SetDeadline(time.Now().Add(10 * time.Second))
	go func() {
		conn.Write(payload)
		conn.(*net.TCPConn).CloseWrite()
	}()
	reply, err := io.ReadAll(conn)
	if err != nil || !bytes.Equal(reply, payload) {
		t.Fatalf("got %d bytes back of %d, %v", len(reply), len(payload), err)
	}
}

// UDP in, Unix datagram socket across, UDP out.
func TestDatagramRelayCarriesMetricsAcrossAUnixSocket(t *testing.T) {
	collector, err := net.ListenUDP("udp4", &net.UDPAddr{IP: net.IPv4(127, 0, 0, 1)})
	if err != nil {
		t.Fatal(err)
	}
	defer collector.Close()

	crossing := filepath.Join(socketDir(t), "metrics.sock")
	outside, err := net.ListenPacket("unixgram", crossing)
	if err != nil {
		t.Fatal(err)
	}
	defer outside.Close()
	send, err := toUDP(collector.LocalAddr().(*net.UDPAddr))
	if err != nil {
		t.Fatal(err)
	}
	go serveDatagrams(outside, send)

	inside, err := net.ListenPacket("udp4", "127.0.0.1:0")
	if err != nil {
		t.Fatal(err)
	}
	defer inside.Close()
	go serveDatagrams(inside, toUnixDatagrams(crossing))

	client, err := net.Dial("udp4", inside.LocalAddr().String())
	if err != nil {
		t.Fatal(err)
	}
	client.Write([]byte("runner.metric:1|c"))

	buffer := make([]byte, 64)
	collector.SetDeadline(time.Now().Add(5 * time.Second))
	size, _, err := collector.ReadFrom(buffer)
	if err != nil || string(buffer[:size]) != "runner.metric:1|c" {
		t.Fatalf("collector got %q, %v", buffer[:size], err)
	}
}

// A datagram sent while nothing listens is dropped, and the next one gets through once
// something does.
func TestDatagramRelayDropsWhileTheOtherSideIsMissing(t *testing.T) {
	crossing := filepath.Join(socketDir(t), "metrics.sock")
	send := toUnixDatagrams(crossing)
	send([]byte("dropped"))

	outside, err := net.ListenPacket("unixgram", crossing)
	if err != nil {
		t.Fatal(err)
	}
	defer outside.Close()
	send([]byte("delivered"))

	buffer := make([]byte, 64)
	outside.SetDeadline(time.Now().Add(5 * time.Second))
	size, _, err := outside.ReadFrom(buffer)
	if err != nil || string(buffer[:size]) != "delivered" {
		t.Fatalf("got %q, %v", buffer[:size], err)
	}
}
