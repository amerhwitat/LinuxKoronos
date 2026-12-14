# ChimeraIIOS PR #409 integration boundary

This LinuxKoronos hosted-runtime snapshot references ChimeraIIOS candidate revision
`859cf24a83f35f0714f2657471d87f78bac8070d` (PR #409). The command runtime capability
catalogue and VoiceConnect JSON are imported as versioned contracts, not as proof that
their native implementations are present in this repository.

## Hosted-runtime boundary

LinuxKoronos is an unprivileged process running on the Linux kernel. Linux continues to
provide scheduling, virtual memory, filesystems, network sockets, device drivers, and
terminal services. The Chimera `kernel/core/native_net.cpp` and
`kernel/include/chimera/native_net.h` are freestanding Koronos kernel sources and are
not compiled or linked into `koronos-host`. The hosted adapter must use Linux socket
APIs and must not claim the native E1000/virtio driver or native DHCP/DNS gate.

The Chimera command capability catalogue is descriptive: it distinguishes native,
native-provider-required, compatibility-provider-required, and shell-builtin entries.
Its `native_binary` path and native count do not imply that LinuxKoronos ships the
Chimera multicall binary. This repository's own runtime and package manifest remain
authoritative for executable availability.

## VoiceConnect boundary

The imported VoiceConnect JSON defines transport and security expectations (explicit
connect, explicit peer approval, operator-provisioned signaling, TURN credentials
fetched at call setup, and no persistence of TURN credentials). It is a contract only.
It does not establish working ICE checks, TURN allocation/relay, media transport, or
cross-device acceptance in LinuxKoronos. Those require separate implementation and
external-network tests.

## Source provenance

- Canonical repository: `amerhwitat/ChimeraIIOS`
- Candidate revision: `859cf24a83f35f0714f2657471d87f78bac8070d`
- Upstream PR: https://github.com/amerhwitat/ChimeraIIOS/pull/409

The imported files are refreshed by `.github/workflows/sync-chimera-command-catalogue.yml`
using an explicit `upstream_ref`. Do not mark the source as canonical mainline until
ChimeraIIOS PR #409 is merged.
