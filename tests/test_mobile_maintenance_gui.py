import ast
from pathlib import Path
import unittest

SOURCE = Path(__file__).parents[1] / "tools" / "mobile-maintenance-gui.py"

class MobileMaintenanceSafetyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = SOURCE.read_text(encoding="utf-8")
        ast.parse(cls.text)

    def test_partition_allowlist_is_narrow(self):
        self.assertIn('PARTITIONS = {"boot", "vendor_boot", "recovery"}', self.text)

    def test_requires_signature_and_oem_key(self):
        self.assertIn('"dgst", "-sha256", "-verify"', self.text)
        self.assertIn('"-signature"', self.text)

    def test_requires_exact_product_and_unlocked_state(self):
        self.assertIn('"getvar", "product"', self.text)
        self.assertIn('"getvar", "unlocked"', self.text)

    def test_requires_typed_confirmation(self):
        self.assertIn('self.confirmation.get() != "FLASH"', self.text)

    def test_never_invokes_unlock_or_verified_boot_bypass(self):
        self.assertNotIn('"flashing", "unlock"', self.text)
        self.assertNotIn('"oem", "unlock"', self.text)
        self.assertNotIn("fastboot --disable-verity", self.text)
        self.assertNotIn("fastboot --disable-verification", self.text)

if __name__ == "__main__":
    unittest.main()
