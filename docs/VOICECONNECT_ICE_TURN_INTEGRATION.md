# VoiceConnect ICE/TURN integration — LinuxKoronos

LinuxKoronos delegates networking, process isolation and device access to the running
Linux kernel. VoiceConnect remains a separately installed application; this repository
does not embed a second ICE stack or claim to provide audio/video media transport.

## Packaging

The package installs:
- `share/voiceconnect/voiceconnect.json`: fail-closed, credential-free profile.
- `share/applications/voiceconnect-p2p.desktop`: launcher for an independently
  installed `voiceconnect` executable.

The optional launcher is visible only when the VoiceConnect client is installed.
LinuxKoronos does not download or execute a binary from an unverified source.

## Runtime contract

1. Configure an operator-owned HTTPS rendezvous service and WSS signaling URL.
2. Obtain a short-lived bearer token from the desktop secret service or application
   session provider; do not put it in the JSON profile or environment dump.
3. Fetch single-use signaling tickets from `POST /v1/signaling-ticket`.
4. Fetch short-lived coturn credentials from `POST /v1/turn-credentials`.
5. Exchange SDP and ICE candidates over authenticated WSS.
6. Require trusted-peer approval and explicit user consent before media starts.
7. Keep TURN username/password in memory only; never store them in discovery cache,
   settings, logs, backups or crash reports.

## Current integration status

- [x] Credential-free configuration profile.
- [x] CMake installation rule for the profile and desktop launcher.
- [x] Launcher remains optional; the VoiceConnect executable is not bundled.
- [ ] Add a verified VoiceConnect Linux package as an explicit optional dependency.
- [ ] Wire a Linux Secret Service / keyring provider into the client.
- [ ] Test STUN, direct ICE, TURN-only relay, expiry and relay failover.
- [ ] Verify two peers on independent networks with real audio and packet-loss tests.

This profile does not configure a live relay. The administrator must provision coturn,
TLS certificates, public IP/firewall mapping, the rendezvous token and server-side
TURN shared secret in a secret manager.


## Canonical cross-OS contract reflected from ChimeraIIOS PR #409

Source revision: `amerhwitat/ChimeraIIOS@9e4adc4eb7b88fdd0196f81d30666f2c0ba779d2` (`fix/aurora-terminal-build-deps-20261213`). The shared contract is documented in [the upstream ICE/TURN integration specification](https://github.com/amerhwitat/ChimeraIIOS/blob/9e4adc4eb7b88fdd0196f81d30666f2c0ba779d2/docs/VOICECONNECT_ICE_TURN_INTEGRATION.md) and the [network bootstrap abstraction](NETWORK_BOOTSTRAP_ABSTRACTION.md).

This sync is documentation and configuration alignment only. It does not add ICE connectivity checks, candidate nomination, TURN Allocate/CreatePermission/ChannelBind/Refresh, relay packet transport, secure peer identity, or media handling to the LinuxKoronos host adapter. Those remain VoiceConnect client/service responsibilities and require separate two-device external-network and TURN-only acceptance.
