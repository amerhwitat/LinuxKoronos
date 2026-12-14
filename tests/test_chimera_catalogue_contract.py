#!/usr/bin/env python3
"""Validate imported Chimera contracts without claiming hosted native parity."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def main():
    capabilities = load("catalogs/commands/command-runtime-capabilities.json")
    assert capabilities["schema"] == "CHM-COMMAND-RUNTIME-CAPABILITIES-1"
    commands = capabilities["commands"]
    assert len(commands) == capabilities["command_count"]
    native = [item for item in commands if item["mode"] == "native"]
    assert len(native) == capabilities["native_command_count"]
    assert capabilities["native_command_count"] == 49
    assert "Catalog presence does not mean" in capabilities["policy"]

    voice = load("config/voiceconnect/chimera-voiceconnect.json")
    assert voice["$schema"] == "CHM-VOICECONNECT-1"
    assert voice["p2p_transport"] == "webrtc"
    assert voice["signaling"]["auto_connect"] is False
    assert voice["signaling"]["requires_explicit_connect"] is True
    assert voice["signaling"]["require_ticket"] is True
    assert voice["ice"]["turn_only_profile"]["ice_transport_policy"] == "relay"
    assert voice["ice"]["turn_only_profile"]["require_relay"] is True
    assert voice["security"]["persist_turn_credentials"] is False
    assert voice["security"]["require_explicit_peer_approval"] is True

    print(
        f"validated {len(commands)} descriptive Chimera command entries "
        "and the VoiceConnect explicit-connect/security contract"
    )


if __name__ == "__main__":
    main()
