#!/usr/bin/env python3
import importlib.util
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
MODULE = ROOT / "tools/virtualization/disposable_block_acceptance.py"
spec = importlib.util.spec_from_file_location("disposable_block_acceptance", MODULE)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

class PayloadTests(unittest.TestCase):
    def test_payload_is_fixed_size_and_deterministic(self):
        self.assertEqual(len(mod.payload("run-1")), mod.BLOCK_SIZE)
        self.assertEqual(mod.payload("run-1"), mod.payload("run-1"))

    def test_payload_changes_with_token(self):
        self.assertNotEqual(mod.payload("run-1"), mod.payload("run-2"))

if __name__ == "__main__":
    unittest.main()
