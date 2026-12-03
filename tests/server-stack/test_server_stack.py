import json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class TestServerStack(unittest.TestCase):
 def test_opt_in_and_packages(self):
  d=json.loads((ROOT/"services/server-stack/server-profiles.json").read_text()); self.assertFalse(d["defaults"]["installed"]); self.assertFalse(d["defaults"]["enabled"]); self.assertEqual(d["defaults"]["exposed_ports"],[]); self.assertIn("apache2",d["profiles"]["web"]["packages"]["debian"]); self.assertIn("postfix",d["profiles"]["mail"]["packages"]["debian"]); self.assertEqual(d["profiles"]["apache_james"]["catalog_project"],"james")

 def test_examples_are_loopback_only(self):
  base=ROOT/"services/server-stack/examples"
  httpd=(base/"httpd-vhost.conf.example").read_text()
  postfix=(base/"postfix-main.cf.example").read_text()
  dovecot=(base/"dovecot.conf.example").read_text()
  self.assertIn("Listen 127.0.0.1:8080",httpd)
  self.assertIn("inet_interfaces = loopback-only",postfix)
  self.assertIn("listen = 127.0.0.1, ::1",dovecot)
if __name__=="__main__": unittest.main()
