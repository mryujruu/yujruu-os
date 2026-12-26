# ADR 0001 — Core IPC uses the user-session D-Bus

- **Status:** Accepted for the current Core implementation.
- **Decision date:** 2026-12-26.

## Context

Yujruu OS is a Linux-native desktop built on Wayland, Quickshell, systemd, and D-Bus. Core clients need one documented request/reply and event mechanism. Introducing separate ad-hoc sockets, HTTP endpoints, and per-feature IPC would create duplicate lifecycle, permission, and compatibility problems.

## Decision

Use the **user-session D-Bus** as the single Core IPC transport.

- Bus name: `org.yujruu.Core1`
- Object path: `/org/yujruu/Core1`
- Interface: `org.yujruu.Core1.Control`
- Contract version: `1`
- Payloads are bounded JSON strings for extensible structured responses.
- Event names are allowlisted and payloads are validated before publication.
- The Core daemon runs as the logged-in user, not as root.
- systemd user service activation owns process lifecycle.
- Privileged operations are not exposed through this user daemon. They require a separately reviewed authorization boundary.

## Consequences

- One transport is shared by Settings, shell components, and future Core clients.
- The D-Bus API has a stable name, object path, interface, version, and event catalog.
- The Python event bus is an in-process dispatcher, not a second IPC transport.
- CLI commands remain useful for diagnostics and manual administration, but are not a competing long-lived service protocol.
- D-Bus availability and Quickshell client integration must be validated on the target session.
