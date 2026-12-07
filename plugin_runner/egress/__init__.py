"""Confine the plugin runner's network to an allowlist of hosts.

When `PLUGIN_RUNNER_EGRESS_ALLOWLIST` is set, `python -m plugin_runner.egress -- COMMAND`
runs the runner in its own user, network, and mount namespaces, whose only interface is
loopback. Everything the runner reaches crosses the namespace boundary through a relay over
a Unix socket:

- HTTP and HTTPS go through tinyproxy outside, which allows the listed hosts plus the ones
  the runner itself needs (plugin packages, logs, errors, Canvas services) and refuses the
  rest. Inside, `HTTPS_PROXY` and `HTTP_PROXY` point at its relay.
- Postgres, Redis, and statsd each get their own relay. Inside, their hostnames resolve to
  those relays, so clients keep their configured names and TLS verification.
- home-app reaches the runner over gRPC on `PLUGIN_RUNNER_GRPC_SOCKET`, which the confinement
  binds and relays to the runner's loopback port.

There is no DNS inside and no route out, so a client that ignores the proxy settings
cannot connect anywhere. The runner runs without capabilities, in its own PID namespace,
so it cannot signal or trace tinyproxy and the relays, which run as the same user, and
tinyproxy's configuration and filter are hidden from it. The runner cannot create a Unix
socket that could reach one outside the namespace, only connected stream pairs, and the
process holding the relays is not traceable. A runner started outside the launcher refuses
to serve while the allowlist is set.

Modules: `config` (what may be reached), `supervisor` (outside), `confine` (inside),
`relay` (the relays), `process` (running a child), `linux` (the system calls).
"""
