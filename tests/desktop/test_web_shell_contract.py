from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
JS = ROOT / "desktop" / "web-shell" / "shell.js"
CSS = ROOT / "desktop" / "web-shell" / "shell.css"

class DesktopContractTests(unittest.TestCase):
    def test_window_management_is_wired(self):
        source = JS.read_text(encoding="utf-8")
        self.assertIn("enableWindowMove(win, head)", source)
        self.assertIn("setPointerCapture", source)
        self.assertIn("pointercancel", source)

    def test_icon_accessibility_controls_are_present(self):
        source = JS.read_text(encoding="utf-8")
        self.assertIn('event.key==="+"', source)
        self.assertIn("setIconSize(iconSize", source)
        self.assertIn("function showProperties", source)

    def test_overflow_and_resizing_are_supported(self):
        source = CSS.read_text(encoding="utf-8")
        self.assertIn("#desktop{", source)
        self.assertIn("overflow:auto", source)
        self.assertIn(".window { resize: both", source)
        self.assertIn(".window .body", source)

if __name__ == "__main__":
    unittest.main()
