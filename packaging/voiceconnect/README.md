# Optional VoiceConnect P2P desktop client

LinuxKoronos supplies a launcher/bootstrap for the independently maintained
native C++ VoiceConnect application in
[amerhwitat/VoiceConnect-P2P](https://github.com/amerhwitat/VoiceConnect-P2P).

The bootstrap pins source commit
`6957b067ef74c6b9807c8efb1222dedf1adcedae`, verifies the checkout origin and
exact commit, builds the native desktop application with CMake, runs its CTest
suite, and only then launches the resulting executable. It does not use npm,
Electron, an unpinned branch, or the unrelated `amerhwitat/test` repository.

The host needs Git, CMake 3.20+, a C++17 compiler, pkg-config, OpenGL development
libraries, and the GLFW build dependencies. CMake fetches the pinned upstream
libjuice and GLFW versions declared by VoiceConnect's CMake project. A first
build therefore needs network access to those upstream source repositories.

This is a source bootstrap, not an offline binary package or a production-signed
release. The VoiceConnect client still requires operator-provisioned rendezvous
and TURN services for internet connectivity. Camera/microphone permissions
remain user-controlled; credentials must not be committed to this repository.
