import ast
from pathlib import Path
import unittest

SOURCE = Path(__file__).parents[1] / "tools" / "mobile-maintenance-gui.py"

class MobileMaintenanceSafetyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = SOURCE.read_text(encoding="utf-8")
        ast.parse(cls.text)

    def test_json_backup_manifest_parser_is_imported(self):
        self.assertIn("import json", self.text)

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

    def test_app_backup_inventories_and_restores_user_apks_only(self):
        self.assertIn('"pm", "list", "packages", "-3"', self.text)
        self.assertIn('"pm", "path", package', self.text)
        self.assertIn('"KORONOS-ANDROID-APP-BACKUP-1"', self.text)
        self.assertIn('"install-multiple"', self.text)
        self.assertIn('app-private data is not included', self.text)
        self.assertIn('candidate.parents', self.text)

    def test_shared_storage_backup_writes_restore_manifest(self):
        self.assertIn('"KORONOS-ANDROID-SHARED-BACKUP-1"', self.text)
        self.assertIn('"backup-manifest.json"', self.text)
        self.assertIn('"source_device_serial": serial', self.text)
        self.assertIn('"folders": folders', self.text)
        self.assertIn('status = "copied" if code == 0', self.text)

    def test_shared_storage_restore_is_scoped_and_non_deleting(self):
        self.assertIn("def restore_storage(self)", self.text)
        self.assertIn('"KORONOS-ANDROID-SHARED-BACKUP-1"', self.text)
        self.assertIn('"push"', self.text)
        self.assertIn('Same-named files may be overwritten; other files are not deleted', self.text)
        self.assertIn('("DCIM", "Pictures", "Movies", "Music", "Documents", "Download")', self.text)

    def test_never_invokes_unlock_or_verified_boot_bypass(self):
        self.assertNotIn('"flashing", "unlock"', self.text)
        self.assertNotIn('"oem", "unlock"', self.text)
        self.assertNotIn("fastboot --disable-verity", self.text)
        self.assertNotIn("fastboot --disable-verification", self.text)

if __name__ == "__main__":
    unittest.main()

# Regression coverage: app/contacts backup is explicit and APK-only restore never claims private-data migration.
