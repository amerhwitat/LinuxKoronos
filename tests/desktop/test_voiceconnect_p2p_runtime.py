from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_voiceconnect_p2p_module_has_real_webrtc_negotiation():
    source = (ROOT / "desktop/web-shell/voiceconnect-p2p.js").read_text(encoding="utf-8")
    for token in ("RTCPeerConnection", "createOffer", "createAnswer", "setRemoteDescription",
                  "setLocalDescription", "createDataChannel", "getUserMedia", "iceGatheringState",
                  "window.CHIMERA_VOICECONNECT_ICE_SERVERS", "configuredIceServers()"):
        assert token in source
    assert "const peer = await ensurePeer(false);" in source
    assert "new WebSocket" in source
    assert "WSS for remote signaling" in source
    assert 'type: "join"' in source
    assert 'type: "offer"' in source and 'type: "answer"' in source


def test_voiceconnect_module_is_loaded_by_the_web_desktop():
    html = (ROOT / "desktop/web-shell/index.html").read_text(encoding="utf-8")
    shell = (ROOT / "desktop/web-shell/shell.js").read_text(encoding="utf-8")
    assert "voiceconnect-p2p.js" in html
    assert "VoiceConnectP2P.mount" in shell
    assert "voiceconnect-p2p" in shell
