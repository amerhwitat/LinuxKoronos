#!/usr/bin/env python3
"""Validate that the LinuxKoronos vendored native command manifest matches C dispatch."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "vendor/koronos/userspace/native-multicall-commands.txt"
SOURCE = ROOT / "vendor/koronos/userspace/chimera-cmd.c"

class NativeCommandManifestTests(unittest.TestCase):
    def test_all_manifest_names_have_dispatch(self):
        source = SOURCE.read_text(encoding="utf-8")
        names = [line.split("#", 1)[0].strip() for line in MANIFEST.read_text(encoding="utf-8").splitlines() if line.split("#", 1)[0].strip()]
        self.assertEqual(len(names), 50)
        for name in names:
            if name == "[":
                self.assertIn('!strcmp(cmd, "test") || !strcmp(cmd, "[")', source)
            else:
                self.assertIn('!strcmp(cmd, "' + name + '")', source, name)

if __name__ == "__main__":
    unittest.main()
