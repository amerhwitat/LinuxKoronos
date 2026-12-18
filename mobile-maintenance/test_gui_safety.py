#!/usr/bin/env python3
"""Regression checks for the mobile maintenance authorization boundary."""
from pathlib import Path
import ast
import unittest

ROOT = Path(__file__).resolve().parent
SOURCE = (ROOT / "flash_gui.py").read_text(encoding="utf-8")


class FlashGuiSafetyTests(unittest.TestCase):
    def test_gui_source_parses(self):
        ast.parse(SOURCE)

    def test_partition_allowlist_is_narrow(self):
        self.assertIn('ALLOWED={"boot","vendor_boot","dtbo","recovery","system","vendor","product","super"}', SOURCE)
        self.assertIn('if part not in ALLOWED', SOURCE)

    def test_signature_and_hash_are_required(self):
        self.assertIn('if sha(img)!=item.get("sha256","").lower()', SOURCE)
        self.assertIn('openssl", "dgst"', SOURCE.replace(",", ", "))

    def test_flash_requires_exact_product_and_unlocked_device(self):
        self.assertIn('self.device.get("mode")=="fastboot"', SOURCE)
        self.assertIn('self.device.get("unlocked","").lower() in ("yes","true","1")', SOURCE)
        self.assertIn('self.device.get("product")==self.manifest.get("product")', SOURCE)

    def test_live_device_state_is_rechecked_before_flash(self):
        self.assertIn('Selected fastboot device is no longer connected', SOURCE)
        self.assertIn('Device product/unlock state changed; refusing to flash', SOURCE)

    def test_no_security_bypass_commands(self):
        forbidden = ("fastboot flashing unlock", "fastboot oem unlock",
                     "fastboot erase frp", "disable-verity", "vbmeta --disable")
        for token in forbidden:
            self.assertNotIn(token, SOURCE.lower())


if __name__ == "__main__":
    unittest.main()
