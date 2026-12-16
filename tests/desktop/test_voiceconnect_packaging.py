import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
DESKTOP = ROOT / "packaging/voiceconnect-p2p.desktop"
PACKAGE = (ROOT / "tools/package-linux.sh").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")

class VoiceConnectDesktopPackagingContract(unittest.TestCase):
    def test_desktop_entry_launches_optional_client_and_registers_scheme(self):
        data = DESKTOP.read_text(encoding="utf-8")
        self.assertIn("TryExec=voiceconnect", data)
        self.assertIn("Exec=koronos-host voiceconnect %u", data)
        self.assertIn("x-scheme-handler/voiceconnect-p2p;", data)
        self.assertIn("Terminal=false", data)

    def test_linux_package_stages_desktop_entry(self):
        self.assertIn('"$STAGE/share/applications"', PACKAGE)
        self.assertIn('"$ROOT/packaging/voiceconnect-p2p.desktop"', PACKAGE)

    def test_discovery_policy_is_opt_in_and_does_not_store_credentials(self):
        policy = json.loads((ROOT / "packaging/voiceconnect-discovery.json").read_text(encoding="utf-8"))
        self.assertEqual(policy["directory"]["url"], "")
        self.assertTrue(policy["directory"]["requires_explicit_user_action"])
        self.assertTrue(policy["directory"]["discoverable_rooms_only"])
        self.assertTrue(policy["directory"]["peer_publication_requires_opt_in"])
        self.assertFalse(policy["directory"]["peer_list_exposes_addresses"])
        self.assertFalse(policy["privacy"]["persist_bearer_token"])
        self.assertFalse(policy["network"]["open_proxy_discovery"])
        self.assertFalse(policy["network"]["free_vpn_harvesting"])

    def test_hosted_runtime_boundary_is_explicit(self):
        self.assertIn("does not bundle it or provide WebRTC/media transport", README)

if __name__ == "__main__":
    unittest.main()
