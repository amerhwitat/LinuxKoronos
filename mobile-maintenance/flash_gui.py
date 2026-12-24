#!/usr/bin/env python3
"""Authorized Android maintenance GUI. No security-control bypasses."""
import hashlib,json,re,shutil,subprocess,threading,queue
from pathlib import Path
import tkinter as tk
from tkinter import filedialog,messagebox,simpledialog,ttk

ROOT=Path(__file__).resolve().parent
TRUST=ROOT/"trust"/"approved-keys.json"
ALLOWED={"boot","vendor_boot","dtbo","recovery","system","vendor","product","super"}

def run(args):
    p=subprocess.run(args,capture_output=True,text=True,timeout=25,check=False)
    return p.returncode,(p.stdout or "")+"\n"+(p.stderr or "")
def sha(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for b in iter(lambda:f.read(1048576),b""): h.update(b)
    return h.hexdigest()
def child(base,name):
    p=(base/name).resolve()
    if base.resolve() not in p.parents: raise ValueError("Package path escapes its directory")
    return p
def var(out,key):
    m=re.search(r"(?im)^\s*(?:\(bootloader\)\s*)?"+re.escape(key)+r":\s*(\S+)",out)
    return m.group(1) if m else "unknown"

class App(tk.Tk):
    def __init__(self):
        super().__init__(); self.title("Koronos Mobile Maintenance")
        self.geometry("900x620"); self.minsize(760,520)
        self.device=None; self.devices=[]; self.manifest=None; self.package=None; self.verified=None
        self.ui_queue=queue.Queue()
        self.ui(); self.log("Ready. Connect an Android device; install platform-tools.")
        self.after(50,self._drain_ui_queue)
    def post_ui(self, callback):
        """Schedule a callable on Tk's main thread."""
        self.ui_queue.put(callback)
    def _drain_ui_queue(self):
        """Drain worker-thread messages and callbacks on Tk's main thread."""
        try:
            while True:
                item=self.ui_queue.get_nowait()
                try:
                    if callable(item):
                        item()
                    else:
                        self._log_now(item)
                except Exception as exc:
                    self._log_now("UI callback error: "+str(exc))
        except queue.Empty:
            pass
        self.after(50,self._drain_ui_queue)
    def ui(self):
        f=ttk.Frame(self,padding=14); f.pack(fill="both",expand=True)
        ttk.Label(f,text="Mobile Maintenance",font=("Segoe UI",20,"bold")).pack(anchor="w")
        ttk.Label(f,text="Device discovery • OEM-authorized updates • signed firmware only").pack(anchor="w",pady=(0,10))
        bar=ttk.Frame(f); bar.pack(fill="x")
        ttk.Button(bar,text="Refresh devices",command=self.refresh).pack(side="left")
        ttk.Button(bar,text="Select firmware manifest",command=self.select).pack(side="left",padx=8)
        self.dlabel=ttk.Label(f,text="Device: not detected"); self.dlabel.pack(anchor="w",pady=8)
        self.device_select=ttk.Combobox(f,state="readonly"); self.device_select.pack(fill="x"); self.device_select.bind("<<ComboboxSelected>>",self.choose_device)
        self.plabel=ttk.Label(f,text="Package: none"); self.plabel.pack(anchor="w")
        actions=ttk.Frame(f); actions.pack(fill="x",pady=10)
        ttk.Button(actions,text="Verify package",command=self.verify).pack(side="left")
        self.flashbtn=ttk.Button(actions,text="Flash verified package",command=self.flash,state="disabled"); self.flashbtn.pack(side="left",padx=8)
        ttk.Label(f,text="Verbose activity log").pack(anchor="w")
        logframe=ttk.Frame(f); logframe.pack(fill="both",expand=True)
        self.out=tk.Text(logframe,height=22,wrap="none",state="disabled")
        ybar=ttk.Scrollbar(logframe,orient="vertical",command=self.out.yview)
        xbar=ttk.Scrollbar(logframe,orient="horizontal",command=self.out.xview)
        self.out.configure(yscrollcommand=ybar.set,xscrollcommand=xbar.set)
        self.out.grid(row=0,column=0,sticky="nsew")
        ybar.grid(row=0,column=1,sticky="ns")
        xbar.grid(row=1,column=0,sticky="ew")
        logframe.rowconfigure(0,weight=1); logframe.columnconfigure(0,weight=1)
        ttk.Label(f,text="Back up contacts and app data with OEM/cloud tools first; raw flashing may erase data.").pack(anchor="w",pady=(8,0))
    def log(self,s):
        if threading.current_thread() is not threading.main_thread():
            self.ui_queue.put(str(s))
            return
        self._log_now(s)
    def _log_now(self,s):
        self.out.configure(state="normal"); self.out.insert("end",str(s).rstrip()+"\n"); self.out.see("end"); self.out.configure(state="disabled")
    def refresh(self):
        self.device=None; self.verified=None; self.flashbtn.configure(state="disabled"); found=[]
        if shutil.which("adb"):
            rc,out=run(["adb","devices","-l"]); self.log("adb devices -l\n"+out)
            for line in out.splitlines()[1:]:
                a=line.split()
                if len(a)>1 and a[1]=="device":
                    serial=a[0]
                    def prop(k):
                        try:return run(["adb","-s",serial,"shell","getprop",k])[1].strip().splitlines()[0]
                        except Exception:return "unknown"
                    found.append({"serial":serial,"mode":"adb","model":prop("ro.product.model"),"product":prop("ro.product.device"),"version":prop("ro.build.version.release")})
        if shutil.which("fastboot"):
            rc,out=run(["fastboot","devices"]); self.log("fastboot devices\n"+out)
            for line in out.splitlines():
                a=line.split()
                if a:
                    serial=a[0]
                    _,p=run(["fastboot","-s",serial,"getvar","product"])
                    _,u=run(["fastboot","-s",serial,"getvar","unlocked"])
                    found.append({"serial":serial,"mode":"fastboot","product":var(p,"product"),"unlocked":var(u,"unlocked")})
        self.devices=found
        self.device_select.configure(values=[d["serial"]+" ("+d["mode"]+") "+d.get("model",d.get("product","")) for d in found])
        if found:
            self.device_select.current(0); self.choose_device()
        else:
            self.device=None; self.dlabel.configure(text="Device: none")
        self.state()
    def choose_device(self,event=None):
        i=self.device_select.current()
        if 0 <= i < len(self.devices):
            self.device=self.devices[i]
            self.dlabel.configure(text="Device: "+json.dumps(self.device))
            self.log("Selected device; confirm serial and model on the physical device.")
        self.state()
    def select(self):
        p=filedialog.askopenfilename(filetypes=[("Firmware manifest","*.json")])
        if p:self.package=Path(p).resolve(); self.plabel.configure(text="Package: "+str(self.package)); self.verified=None; self.state()
    def verify(self):
        self.verified=None; self.state()
        try:
            if not self.package:raise ValueError("Select a firmware manifest")
            m=json.loads(self.package.read_text(encoding="utf-8"))
            if m.get("schema")!="KORONOS-OEM-FIRMWARE-1":raise ValueError("Unsupported firmware manifest schema")
            trust=json.loads(TRUST.read_text(encoding="utf-8"))
            keys={x.lower() for x in trust.get("approved_key_sha256",[]) if re.fullmatch(r"[0-9a-fA-F]{64}",x)}
            if not keys:raise ValueError("No OEM signing keys are pinned; flashing is disabled by default")
            checked=[]; seen=set(); base=self.package.parent
            for item in m.get("partitions",[]):
                part=item.get("partition","")
                if part not in ALLOWED:raise ValueError("Partition blocked by safety policy: "+part)
                if part in seen:raise ValueError("Duplicate partition entry: "+part)
                seen.add(part)
                img=child(base,item["image"]); sig=child(base,item["signature"]); key=child(base,item["public_key"])
                if not all(x.is_file() for x in (img,sig,key)):raise ValueError("Package is incomplete")
                if sha(img)!=item.get("sha256","").lower():raise ValueError("Image hash mismatch: "+part)
                if sha(key) not in keys:raise ValueError("OEM public key is not locally pinned")
                rc,out=run(["openssl","dgst","-sha256","-verify",str(key),"-signature",str(sig),str(img)])
                if rc or "Verified OK" not in out:raise ValueError("OEM signature invalid: "+part)
                checked.append({"partition":part,"image":str(img)})
            if not checked:raise ValueError("No flashable partitions in manifest")
            self.manifest=m; self.verified=checked
            self.log("VERIFIED: "+m["product"]+"; "+", ".join(x["partition"] for x in checked))
            self.state()
        except Exception as e:self.log("VERIFY FAILED: "+str(e)); messagebox.showerror("Verification failed",str(e))
    def state(self):
        ok=bool(self.device and self.device.get("mode")=="fastboot" and self.device.get("unlocked","").lower() in ("yes","true","1") and self.verified and self.device.get("product")==self.manifest.get("product"))
        self.flashbtn.configure(state="normal" if ok else "disabled")
        if self.verified and not ok:self.log("Flash disabled: exact product match and already-unlocked fastboot device are required.")
    def flash(self):
        if not self.verified:return
        # Revalidate package bytes and the live USB device immediately before writes.
        self.verify()
        if not self.verified:return
        try:
            rc,listed=run(["fastboot","devices"])
            if self.device["serial"] not in [line.split()[0] for line in listed.splitlines() if line.split()]:
                raise RuntimeError("Selected fastboot device is no longer connected")
            _,product_out=run(["fastboot","-s",self.device["serial"],"getvar","product"])
            _,unlock_out=run(["fastboot","-s",self.device["serial"],"getvar","unlocked"])
            if var(product_out,"product")!=self.manifest["product"] or var(unlock_out,"unlocked").lower() not in ("yes","true","1"):
                raise RuntimeError("Device product/unlock state changed; refusing to flash")
        except Exception as e:
            self.log("PRE-FLASH CHECK FAILED: "+str(e)); messagebox.showerror("Pre-flash check failed",str(e)); return
        serial=self.device["serial"]
        product=self.manifest["product"]
        plan=tuple(dict(item) for item in self.verified)
        if not messagebox.askyesno("Confirm","Flashing can erase data. Confirm OEM-authorized unlock and verified backup. Continue?"):return
        typed=simpledialog.askstring("Confirm device serial", "Type the complete device serial to authorize this flash:\\n"+serial, parent=self)
        if typed is None:return
        if typed.strip()!=serial:
            self.log("FLASH CANCELLED: typed serial did not match selected device.")
            messagebox.showwarning("Cancelled","Device serial did not match. Nothing was flashed.")
            return
        self.flashbtn.configure(state="disabled")
        self.log("Starting signed firmware plan for "+product+" on "+serial)
        def work():
            try:
                for x in plan:
                    self.log("fastboot -s "+serial+" flash "+x["partition"])
                    rc,out=run(["fastboot","-s",serial,"flash",x["partition"],x["image"]]); self.log(out)
                    if rc:raise RuntimeError("fastboot failed: "+x["partition"])
                self.log("Flash commands completed. Reboot and verify the device.")
                self.post_ui(lambda:messagebox.showinfo("Complete","Commands completed; verify boot and data on device."))
            except Exception as e:
                self.log("FLASH ERROR: "+str(e))
                self.post_ui(lambda message=str(e):messagebox.showerror("Flash error",message))
            finally:self.post_ui(self.refresh)
        threading.Thread(target=work,daemon=True).start()

if __name__=="__main__":App().mainloop()
