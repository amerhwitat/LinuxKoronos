# VoiceConnect P2P integration for LinuxKoronos

This integration brings the upstream VoiceConnect P2P application into the LinuxKoronos application surface while preserving a shared C++ core and platform-native lifecycle adapters.

## Included upstream surfaces

- Shared C++ engine and discovery/cache models from [VoiceConnect-P2P](https://github.com/amerhwitat/VoiceConnect-P2P).
- Contacts, LAN discovery, authenticated HTTPS room/peer directory UI, pending-approval state, text messaging and basic call controls where the platform frontend supports them.
- Original VoiceConnect orbital app mark, feature icon sprite and emoji avatar presets from the upstream assets.
- Platform packaging and launch integration; no third-party communication-app code or logos are copied.

## Platform integration

Desktop launcher: `packaging/voiceconnect-p2p.desktop`; executable contract: `voiceconnect %u`; MIME scheme: `voiceconnect-p2p:`. The package must ship the shared native C++ core, app icon and required runtime libraries; a `.desktop` entry alone is not proof of a native app binary.

## Capability boundaries

The current upstream implementation is not a production-complete replacement for Signal, Matrix/Element, Jami or Mumble. Group messaging/rooms, full end-to-end encrypted messaging, verified device identity, completed ICE connectivity checks and nomination, TURN allocation/relay traffic, video/screen sharing, attachments, push/background calling and moderation still require implementation and tests.

Discovery is not authentication: Internet peers stay pending until identity verification and explicit user approval. No auto-connect, auto-answer, silent recording or embedded shared TURN credentials are permitted.

## Acceptance gates

1. Build the OS package and verify app metadata, icon, launch URI and dependency closure.
2. Verify the native app starts and can discover LAN peers without a network service being preconfigured.
3. Verify authenticated room/peer directory fetch, token non-persistence, bounded JSON and pending approval.
4. Verify message and call state against real peer endpoints; do not treat signaling success as a connected call.
5. Verify ICE direct, TURN-only relay, IPv4 and IPv6 policy on two physical devices.
6. Verify audio focus, device changes, app suspend/resume, notification and shutdown lifecycle.
7. Complete security, privacy, accessibility, localization and rollback checks before production acceptance.

Status: Packaging contract scaffolded; launcher metadata exists, but a freestanding Koronos kernel/userspace implementation and runtime communications acceptance are not claimed.
