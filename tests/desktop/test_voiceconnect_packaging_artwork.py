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

    def test_sliced_call_control_tiles_are_staged(self):
        """The 24 OCR-labelled call-control tiles ship with a verifiable manifest."""
        icons = ASSETS / "icons"
        manifest_path = icons / "manifest.json"
        self.assertTrue(manifest_path.is_file(), "run tools/assets/slice_voiceconnect_icons.py first")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["schema"], "CHIMERA-VOICECONNECT-ICON-MANIFEST-1")
        self.assertEqual(len(manifest["icons"]), 24)
        self.assertTrue(manifest["sources"][0]["sha256"])

        import hashlib
        from PIL import Image

        for entry in manifest["icons"]:
            path = icons / entry["png"]
            self.assertTrue(path.is_file(), f"missing tile {entry['png']}")
            self.assertEqual(
                hashlib.sha256(path.read_bytes()).hexdigest(),
                entry["png_sha256"],
                f"hash drift for {entry['png']}",
            )
            self.assertTrue(entry["label"].strip(), f"{entry['png']} has no label provenance")
            self.assertTrue(entry["ocr_raw"].strip(), f"{entry['png']} has no OCR provenance")
            with Image.open(path) as image:
                self.assertEqual(image.size, (120, 120), entry["png"])
                coverage = sum(
                    value * count
                    for value, count in enumerate(image.convert("RGBA").getchannel("A").histogram())
                ) / 255
                self.assertGreater(coverage, 4000, f"{entry['png']} is nearly empty")

        self.assertIn("share/voiceconnect/icons", PACKAGE)

if __name__ == "__main__":
    unittest.main()
