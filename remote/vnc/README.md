# VNC server integration — LinuxKoronos

**State: integration contract committed for review; Linux framebuffer/input backend and daemon packaging are still required.**

LinuxKoronos should provide VNC through a user-session service connected to the active graphical session. A service must not assume that `/dev/fb0` is the current desktop: modern compositors may render through DRM/KMS or GPU buffers, and reading a raw framebuffer does not provide correct session capture or safe input injection.

## Required backend

- Prefer a compositor remote-desktop/capture API with explicit user consent.
- Provide a separate input-injection adapter governed by seat/session permissions.
- Support display resize, pixel format negotiation, multi-monitor selection, and optional clipboard with explicit consent.
- Never expose raw DRM/KMS or GPU device access directly to the network daemon.

## Protocol and security

- RFB 3.8 with Raw encoding baseline.
- Loopback-only listener by default.
- Remote listener requires TLS-protected RFB or SSH tunneling and explicit authentication. Never expose SecurityType None remotely.
- No automatic firewall opening, UPnP, or port forwarding.
- Bound client count, framebuffer size, message lengths, and authentication attempts. Do not store plaintext passwords or log clipboard content.

## Packaging boundary

The service must be installed disabled by default and started per graphical user session only after the capture and input providers report ready. A missing graphical backend must produce a clear inactive/blocked state, not a fake successful service. The adjacent manifest is metadata only; it is not an installed server.

## Acceptance

Build/package tests; RFB handshake and malformed-message tests; loopback and remote-auth negative tests; real compositor capture and input tests; lock/logout lifecycle; and a VNC viewer connection against a booted LinuxKoronos desktop.

## Automatic boot integration boundary

The target boot policy is: ring-3 PID 1 → display/framebuffer probe → visible loading artwork/progress → network and authentication readiness → optional SSH → Xorg/display session → selected desktop → compositor/session health marker → optional VNC. The `remote/session/graphical-startup.json` file is the machine-readable gate for this order.

A visible `koronos:/#` prompt is a terminal fallback, **not** desktop readiness. The native target must not report success until the display provider, input path, desktop process, and shell health checks pass. The preferred display request is SVGA 800×600 only when firmware and the selected driver confirm support; otherwise use the actual firmware-reported framebuffer mode.

Important current limitation: this repository contains the startup contract and artwork references, not a production native Xorg, SSH daemon, RFB daemon, compositor, or native service supervisor. The native kernel still needs process creation/exec/wait, VFS reads, display/framebuffer, keyboard/pointer, network, and service-health APIs before it can execute these steps. The host Aurora scripts are not proof of native Koronos execution. SSH and VNC remain disabled by default; VNC starts only after a real desktop session is ready and the user explicitly enables it.
