import json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class TestServerStack(unittest.TestCase):
 def test_opt_in_and_packages(self):
  d=json.loads((ROOT/"services/server-stack/server-profiles.json").read_text()); self.assertFalse(d["defaults"]["installed"]); self.assertFalse(d["defaults"]["enabled"]); self.assertEqual(d["defaults"]["exposed_ports"],[]); self.assertIn("apache2",d["profiles"]["web"]["packages"]["debian"]); self.assertIn("postfix",d["profiles"]["mail"]["packages"]["debian"]); self.assertEqual(d["profiles"]["apache_james"]["catalog_project"],"james")
if __name__=="__main__": unittest.main()
