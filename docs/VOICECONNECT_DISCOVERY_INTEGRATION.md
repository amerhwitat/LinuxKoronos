# VoiceConnect discovery on LinuxKoronos

LinuxKoronos currently launches the separately packaged VoiceConnect client through the hosted Linux runtime. It does not embed or replace the VoiceConnect networking stack.

The package integration contract is recorded in `packaging/voiceconnect-discovery.json`:

- Directory URL is unset by default; operators provision an HTTPS endpoint.
- The user explicitly starts directory discovery and supplies a bearer token for that request.
- Redirects are rejected and bearer tokens are not persisted.
- Only explicitly discoverable rooms are listed.
- STUN/TURN servers are operator-configured; only authenticated TURN relays are accepted.
- IPv4 remains the default, with IPv6 fallback opt-in.
- No open-proxy harvesting or free-VPN scraping is enabled.

After the VoiceConnect native discovery client package is built and installed, the launcher can invoke that client. This config file alone does not implement or certify native Koronos networking, ICE, TURN, or media transport. The existing LinuxKoronos artifact remains a hosted Linux adapter, not a freestanding Koronos kernel.
