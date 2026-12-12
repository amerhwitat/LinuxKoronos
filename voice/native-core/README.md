# Vendored VoiceConnect shared C++ core

Upstream: https://github.com/amerhwitat/VoiceConnect-P2P
Pinned source branch: `feat/mobile-apk-ipa-rebuild-20261213`
Pinned source commit: `f89e25dc655679f0d46b05a6d2ea834738abd096`

Contains JSON, discovery-cache, peer trust/revocation and group-room moderation policy modules. Build standalone with CMake 3.20+ and C++17:

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel
```

This is a vendored source target, not yet wired into the production OS shell, service manager, kernel, signaling transport or media pipeline. Fingerprint matching is not a cryptographic signature verification implementation.
