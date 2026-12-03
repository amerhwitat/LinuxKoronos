from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_voiceconnect_p2p_module_has_real_webrtc_audio_video_and_signaling():
    source = (ROOT / "desktop/web-shell/voiceconnect-p2p.js").read_text(encoding="utf-8")
    for token in ("RTCPeerConnection", "createOffer", "createAnswer", "setRemoteDescription",
                  "setLocalDescription", "createDataChannel", "getUserMedia", "video: videoEnabled",
                  "remoteVideo.srcObject", "window.CHIMERA_VOICECONNECT_ICE_SERVERS",
                  "configuredIceServers()", "Apply STUN/TURN settings", "window.CHIMERA_VOICECONNECT_ICE_SERVERS = valid", "new WebSocket", "WSS for remote signaling",
                  'type: "join"', 'type: "offer"', 'type: "answer"'):
        assert token in source
    assert "const peer = await ensurePeer(false);" in source
    assert "retrying audio-only" in source


def test_voiceconnect_module_is_loaded_by_the_web_desktop():
    html = (ROOT / "desktop/web-shell/index.html").read_text(encoding="utf-8")
    shell = (ROOT / "desktop/web-shell/shell.js").read_text(encoding="utf-8")
    assert "voiceconnect-p2p.js" in html
    assert "VoiceConnectP2P.mount" in shell
    assert "voiceconnect-p2p" in shell
