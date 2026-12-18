package main

// Relays that carry connections and datagrams across the network namespace boundary.
//
// A Unix socket is a file, so it reaches across network namespaces where TCP and UDP cannot.
// Inside the namespace a relay listens on a loopback address and passes everything to a Unix
// socket; outside, a relay listens on that Unix socket and passes everything to the real
// destination.

import (
	"errors"
	"io"
	"net"
	"sync"
	"time"
)

const acceptRetry = 10 * time.Millisecond

// copyBufferSize is small because a relay carries many short exchanges, and a copy between
// two kernel sockets (TCP to TCP, Unix to TCP) is spliced and uses no buffer at all.
const copyBufferSize = 16 << 10

// datagramSize holds the largest UDP payload, so no metric is cut short.
const datagramSize = 64 << 10

var copyBuffers = sync.Pool{New: func() any { buffer := make([]byte, copyBufferSize); return &buffer }}

// halfCloser is a stream connection whose sending side can be closed on its own.
type halfCloser interface {
	net.Conn
	CloseWrite() error
}

// Dialer opens the other side of a relayed connection.
type Dialer func() (net.Conn, error)

func toTCP(address string) Dialer {
	return func() (net.Conn, error) { return net.Dial("tcp", address) }
}

func toUnix(path string) Dialer {
	return func() (net.Conn, error) { return net.Dial("unix", path) }
}

// serveStream passes each connection accepted on `listener` to a new connection from `dial`,
// until the listener is closed.
func serveStream(listener net.Listener, dial Dialer) {
	for {
		client, err := listener.Accept()
		if err != nil {
			if errors.Is(err, net.ErrClosed) {
				return
			}
			// Out of descriptors, most likely: wait for connections to finish.
			time.Sleep(acceptRetry)
			continue
		}
		go relayStream(client, dial)
	}
}

func relayStream(client net.Conn, dial Dialer) {
	defer client.Close()
	upstream, err := dial()
	if err != nil {
		return
	}
	defer upstream.Close()

	done := make(chan struct{})
	go func() {
		pipe(upstream, client)
		close(done)
	}()
	pipe(client, upstream)
	<-done
}

// pipe copies until end of stream, then passes the end on; on a broken connection it closes
// both sides, which ends the copy running the other way.
func pipe(destination, source net.Conn) {
	buffer := copyBuffers.Get().(*[]byte)
	_, err := io.CopyBuffer(destination, source, *buffer)
	copyBuffers.Put(buffer)
	if err == nil {
		if half, ok := destination.(halfCloser); ok && half.CloseWrite() == nil {
			return
		}
	}
	destination.Close()
	source.Close()
}

// serveDatagrams sends each datagram received on `listener` on with `send`, until the
// listener is closed. Datagrams here are metrics, which are best effort, so a failed send
// drops that one.
func serveDatagrams(listener net.PacketConn, send func([]byte)) {
	buffer := make([]byte, datagramSize)
	for {
		size, _, err := listener.ReadFrom(buffer)
		if err != nil {
			if errors.Is(err, net.ErrClosed) {
				return
			}
			continue
		}
		send(buffer[:size])
	}
}

// toUDP sends datagrams to a UDP address from one unbound socket.
func toUDP(destination *net.UDPAddr) (func([]byte), error) {
	sender, err := net.ListenUDP("udp4", nil)
	if err != nil {
		return nil, err
	}
	return func(data []byte) { _, _ = sender.WriteToUDP(data, destination) }, nil
}

// toUnixDatagrams sends datagrams to a Unix datagram socket, connecting again after a failed
// send so a relay restarted on the other side is picked up.
func toUnixDatagrams(path string) func([]byte) {
	var sender *net.UnixConn
	address := &net.UnixAddr{Name: path, Net: "unixgram"}
	return func(data []byte) {
		if sender == nil {
			conn, err := net.DialUnix("unixgram", nil, address)
			if err != nil {
				return
			}
			sender = conn
		}
		if _, err := sender.Write(data); err != nil {
			sender.Close()
			sender = nil
		}
	}
}
