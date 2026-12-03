import json, os, subprocess, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
CATALOG=ROOT/"apps/mail-clients.json"; ICON_MAP=ROOT/"desktop/applications/w2k-shell-icon-map.json"; SCRIPT=ROOT/"tools/mail/koronos-mail"
class MailClientTests(unittest.TestCase):
 def test_open_source_clients_have_packages_and_licenses(self):
  d=json.loads(CATALOG.read_text()); ids={x["id"] for x in d["clients"]}
  self.assertTrue({"thunderbird","evolution","geary","claws-mail","kmail"}<=ids)
  for a in d["clients"]:
   self.assertTrue(a["license"]); self.assertTrue(a["upstream"].startswith("https://"))
   self.assertTrue(all(a["packages"].get(x) for x in ("debian","fedora","arch")))
 def test_outlook_express_alias_is_explicit(self):
  p=json.loads(CATALOG.read_text())["profiles"]["outlook-express"]
  self.assertEqual(p["client"],"thunderbird"); self.assertIn("POP3",p["supported_protocols"])
  self.assertTrue(any("not Microsoft Outlook" in x for x in p["limitations"]))
 def test_list_and_dry_run(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td); cat=root/"catalog.json"; cat.write_text(CATALOG.read_text())
   marker=root/"apt-ran"; fake=root/"apt-get"; fake.write_text("#!/bin/sh\ntouch "+str(marker)+"\n"); fake.chmod(0o755)
   env=os.environ.copy(); env["KORONOS_MAIL_CATALOG"]=str(cat); env["PATH"]=td+os.pathsep+env.get("PATH","")
   r=subprocess.run(["bash",str(SCRIPT),"list"],env=env,capture_output=True,text=True); self.assertEqual(r.returncode,0,r.stderr); self.assertIn("thunderbird",r.stdout)
   r=subprocess.run(["bash",str(SCRIPT),"install","thunderbird","--dry-run"],env=env,capture_output=True,text=True); self.assertEqual(r.returncode,0,r.stderr); self.assertIn("apt-get install",r.stdout); self.assertFalse(marker.exists())
 def test_w2k_shell_icon_roles(self):
  d=json.loads(ICON_MAP.read_text()); roles={x["role"] for x in d["icons"]}
  self.assertTrue({"my-computer","my-documents","network-neighborhood","recycle-bin-empty","outlook-express","control-panel","notepad","shortcut"}<=roles)
  self.assertTrue(d["theme_fallback_order"])
if __name__=="__main__": unittest.main()
