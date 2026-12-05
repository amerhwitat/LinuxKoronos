# Optional VoiceConnect P2P desktop client

LinuxKoronos is a hosted Linux process runtime, not a freestanding OS or desktop
environment. This package supplies an optional launcher for the real Electron/
WebRTC application maintained in amerhwitat/test.

The launcher pins upstream commit `476a846c24bd18084cc92b008035d1e03670b1ef`, fetches only `voiceconnect-p2p`,
installs npm lockfile dependencies and runs Electron. It requires Git, npm,
Node.js 24+, a graphical Linux session and network access on first launch.
Camera/microphone permissions remain user-controlled.

Copy `bin/voiceconnect-p2p` into a directory on PATH and install
`share/applications/voiceconnect-p2p.desktop` into the desktop applications
directory. This is a source bootstrap, not an offline binary package or
production-signed release.
