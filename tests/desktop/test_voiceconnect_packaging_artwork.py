from pathlib import Path
import json
import unittest

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "voice/assets"
PACKAGE = (ROOT / "tools/package-linux.sh").read_text(encoding="utf-8")

class VoiceConnectArtworkPackagingContract(unittest.TestCase):
    def test_avatar_catalog_is_valid_and_nonempty(self):
        data = json.loads((ASSETS / "voiceconnect-avatars.json").read_text(encoding="utf-8"))
        self.assertEqual(data["schema"], "voiceconnect-avatar-presets/v1")
        self.assertGreaterEqual(len(data["presets"]), 12)

    def test_original_artwork_is_staged(self):
        for name in ("voiceconnect-app-icon.svg", "voiceconnect-feature-icons.svg"):
            self.assertTrue((ASSETS / name).is_file())
            self.assertIn(name, PACKAGE)
        self.assertIn("share/icons/hicolor/scalable/apps/voiceconnect.svg", PACKAGE)
        self.assertIn("share/voiceconnect/avatars.json", PACKAGE)

if __name__ == "__main__":
    unittest.main()
