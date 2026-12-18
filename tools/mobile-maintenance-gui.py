#!/usr/bin/env python3
"""Koronos Mobile Maintenance — authorized ADB/Fastboot helper.

This tool does not unlock devices, bypass OEM authorization, disable Verified
Boot, defeat FRP, or create device firmware. It only flashes a user-supplied,
OEM-authorized image after target/product, bootloader and signature checks.
"""
from __future__ import annotations

import hashlib
import json
import os
import queue
import re
import shutil
import subprocess
import threading
import tkinter as tk
from datetime import datetime, timezone
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

PARTITIONS = {"boot", "vendor_boot", "recovery"}
ADB = shutil.which("adb")
FASTBOOT = shutil.which("fastboot")


def run(args: list[str], timeout: int = 30) -> tuple[int, str]:
    p = subprocess.run(args, text=True, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, timeout=timeout, check=False)
    return p.returncode, p.stdout.strip()


class MaintenanceApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Koronos Mobile Maintenance")
        self.geometry("820x650")
        self.minsize(680, 520)
        self.events: queue.Queue[str] = queue.Queue()
        self.image = tk.StringVar()
        self.signature = tk.StringVar()
        self.public_key = tk.StringVar()
        self.partition = tk.StringVar(value="boot")
        self.expected_product = tk.StringVar()
        self.confirmation = tk.StringVar()
        self.device = tk.StringVar()
        self._build()
        self.after(150, self._drain)
        self.refresh_devices()

    def _build(self) -> None:
        root = ttk.Frame(self, padding=14)
        root.pack(fill="both", expand=True)
        ttk.Label(root, text="Koronos Mobile Maintenance", font=("TkDefaultFont", 17, "bold")).pack(anchor="w")
        ttk.Label(root, text="Authorized ADB/Fastboot only • no lock, FRP, OEM-auth or Verified Boot bypass").pack(anchor="w", pady=(2, 12))
        row = ttk.Frame(root); row.pack(fill="x")
        ttk.Label(row, text="Connected device").pack(side="left")
        self.devices = ttk.Combobox(row, textvariable=self.device, state="readonly", width=48)
        self.devices.pack(side="left", padx=8)
        ttk.Button(row, text="Refresh", command=self.refresh_devices).pack(side="left")
        ttk.Button(row, text="Inspect", command=self.inspect_device).pack(side="left", padx=6)
        self.log = tk.Text(root, height=13, wrap="word", state="disabled")
        self.log.pack(fill="both", expand=True, pady=10)
        backup = ttk.LabelFrame(root, text="User-accessible backup", padding=10); backup.pack(fill="x", pady=5)
        ttk.Button(backup, text="Back up shared storage", command=self.backup_storage).pack(side="left")
        ttk.Button(backup, text="Restore shared storage", command=self.restore_storage).pack(side="left", padx=6)
        ttk.Button(backup, text="Back up installed apps (APK + inventory)", command=self.backup_apps).pack(side="left", padx=6)
        ttk.Button(backup, text="Restore APKs", command=self.restore_apps).pack(side="left", padx=6)
        ttk.Label(backup, text="Export Contacts to .vcf in the Contacts app before upgrading; private app data is not copied.").pack(side="left", padx=10)
        fw = ttk.LabelFrame(root, text="OEM-authorized image verification and flash", padding=10); fw.pack(fill="x", pady=5)
        self._file_row(fw, "Image", self.image, self.pick_image)
        self._file_row(fw, "Signature (.sig)", self.signature, self.pick_signature)
        self._file_row(fw, "OEM public key", self.public_key, self.pick_key)
        row = ttk.Frame(fw); row.pack(fill="x", pady=3)
        ttk.Label(row, text="Expected product").pack(side="left")
        ttk.Entry(row, textvariable=self.expected_product, width=24).pack(side="left", padx=6)
        ttk.Label(row, text="Partition").pack(side="left", padx=(12, 0))
        ttk.Combobox(row, textvariable=self.partition, values=sorted(PARTITIONS), state="readonly", width=18).pack(side="left", padx=6)
        row = ttk.Frame(fw); row.pack(fill="x", pady=3)
        ttk.Button(row, text="Verify image signature + device", command=self.verify).pack(side="left")
        ttk.Label(row, text='Type FLASH to enable the final action:').pack(side="left", padx=(12, 4))
        ttk.Entry(row, textvariable=self.confirmation, width=12).pack(side="left")
        ttk.Button(row, text="Flash verified image", command=self.flash).pack(side="left", padx=8)
        ttk.Label(root, text="Flashing is destructive. Use only firmware and keys published for the exact device by its OEM.").pack(anchor="w", pady=4)

    def _file_row(self, parent, label, var, action):
        row = ttk.Frame(parent); row.pack(fill="x", pady=2)
        ttk.Label(row, text=label, width=15).pack(side="left")
        ttk.Entry(row, textvariable=var).pack(side="left", fill="x", expand=True, padx=5)
        ttk.Button(row, text="Browse…", command=action).pack(side="left")

    def log_line(self, text: str) -> None:
        self.log.configure(state="normal"); self.log.insert("end", text + "\n")
        self.log.see("end"); self.log.configure(state="disabled")

    def _drain(self) -> None:
        while not self.events.empty(): self.log_line(self.events.get_nowait())
        self.after(150, self._drain)

    def background(self, fn) -> None:
        threading.Thread(target=fn, daemon=True).start()

    def refresh_devices(self) -> None:
        def work():
            found = []
            if ADB:
                code, out = run([ADB, "devices", "-l"])
                found += [f"ADB: {line.split()[0]}" for line in out.splitlines()[1:] if line.strip() and "\tdevice" in line]
            if FASTBOOT:
                code, out = run([FASTBOOT, "devices"])
                found += [f"FASTBOOT: {line.split()[0]}" for line in out.splitlines() if line.strip() and len(line.split()) >= 2]
            self.events.put("ADB/fastboot scan complete. Install platform-tools and authorize the device if missing.")
            self.after(0, lambda: self.devices.configure(values=found))
            if found: self.after(0, lambda: self.device.set(found[0]))
        self.background(work)

    def selected_serial(self) -> tuple[str, str]:
        value = self.device.get()
        if not value or ": " not in value: raise ValueError("Select a detected device first.")
        mode, serial = value.split(": ", 1)
        return mode, serial

    def inspect_device(self) -> None:
        def work():
            try:
                mode, serial = self.selected_serial()
                if mode == "ADB":
                    code, out = run([ADB, "-s", serial, "shell", "getprop"])
                else:
                    code, out = run([FASTBOOT, "-s", serial, "getvar", "all"])
                self.events.put(out if code == 0 else f"Inspection failed: {out}")
            except Exception as e: self.events.put(f"Inspection error: {e}")
        self.background(work)

    def backup_storage(self) -> None:
        try: mode, serial = self.selected_serial()
        except Exception as e: messagebox.showerror("Backup", str(e)); return
        if mode != "ADB": messagebox.showerror("Backup", "Boot Android normally and authorize ADB first."); return
        dest = filedialog.askdirectory(title="Choose backup destination")
        if not dest: return
        def work():
            target = Path(dest) / f"android-shared-{serial}"
            target.mkdir(parents=True, exist_ok=True)
            folders = {}
            for folder in ("DCIM", "Pictures", "Movies", "Music", "Documents", "Download"):
                code, out = run([ADB, "-s", serial, "pull", f"/sdcard/{folder}", str(target / folder)], 180)
                status = "copied" if code == 0 and (target / folder).is_dir() else "failed"
                folders[folder] = {"status": status, "detail": out}
                self.events.put(f"{folder}: {status}" if status == "copied" else f"{folder}: {out or 'not copied'}")
            manifest = {
                "schema": "KORONOS-ANDROID-SHARED-BACKUP-1",
                "created_utc": datetime.now(timezone.utc).isoformat(),
                "source_device_serial": serial,
                "scope": "shared media and documents only; contacts must be exported separately as VCF; app-private data is not included",
                "folders": folders
            }
            (target / "backup-manifest.json").write_text(json.dumps(manifest, indent=2) + "\\n", encoding="utf-8")
            self.events.put(f"Shared-storage backup finished: {target}. Restore can now validate this manifest. Contacts must be exported separately as VCF.")
        self.background(work)

    def restore_storage(self) -> None:
        """Restore selected shared folders without deleting other device files."""
        try:
            mode, serial = self.selected_serial()
        except Exception as e:
            messagebox.showerror("Storage restore", str(e)); return
        if mode != "ADB":
            messagebox.showerror("Storage restore", "Boot Android normally and authorize ADB first."); return
        selected = filedialog.askdirectory(title="Select a Koronos shared-storage backup folder")
        if not selected: return
        root = Path(selected).resolve()
        manifest_path = root / "backup-manifest.json"
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            if manifest.get("schema") != "KORONOS-ANDROID-SHARED-BACKUP-1":
                raise ValueError("Unsupported shared-storage backup manifest")
        except Exception as e:
            messagebox.showerror("Storage restore", f"Invalid backup: {e}"); return
        if not messagebox.askyesno("Restore shared storage", "Copy backed-up folders to /sdcard? Same-named files may be overwritten; other files are not deleted. Import Contacts VCF manually afterward. Continue?"):
            return
        allowed = ("DCIM", "Pictures", "Movies", "Music", "Documents", "Download")
        def work():
            for folder in allowed:
                meta = manifest.get("folders", {}).get(folder, {})
                source = (root / folder).resolve()
                if meta.get("status") != "copied" or root not in source.parents or not source.is_dir():
                    continue
                code, output = run([ADB, "-s", serial, "push", str(source), f"/sdcard/{folder}"], 300)
                self.events.put(f"{folder}: {'restored' if code == 0 else 'failed'} — {output}")
            self.events.put("Shared-storage restore pass finished. Import Contacts VCF manually in the Contacts app.")
        self.background(work)

    def backup_apps(self) -> None:
        """Back up third-party APK splits and an inventory; never claim app-private data."""
        try:
            mode, serial = self.selected_serial()
        except Exception as e:
            messagebox.showerror("App backup", str(e)); return
        if mode != "ADB":
            messagebox.showerror("App backup", "Boot Android normally and authorize ADB first."); return
        dest = filedialog.askdirectory(title="Choose app backup destination")
        if not dest: return

        def work():
            try:
                root = Path(dest) / f"koronos-app-backup-{serial}"
                apk_root = root / "apks"
                apk_root.mkdir(parents=True, exist_ok=True)
                code, output = run([ADB, "-s", serial, "shell", "pm", "list", "packages", "-3"])
                if code != 0:
                    raise RuntimeError(f"Could not enumerate user-installed packages: {output}")
                packages = sorted({line.strip().removeprefix("package:") for line in output.splitlines()
                                   if line.strip().startswith("package:")})
                entries = []
                for package in packages:
                    safe_package = re.sub(r"[^A-Za-z0-9._-]", "_", package)
                    package_dir = apk_root / safe_package
                    package_dir.mkdir(parents=True, exist_ok=True)
                    code, paths = run([ADB, "-s", serial, "shell", "pm", "path", package])
                    remote_paths = [line.split(":", 1)[1].strip() for line in paths.splitlines()
                                    if line.strip().startswith("package:")]
                    saved = []
                    errors = []
                    if code == 0:
                        for index, remote in enumerate(remote_paths):
                            filename = Path(remote).name or f"split-{index}.apk"
                            target = package_dir / filename
                            rc, result = run([ADB, "-s", serial, "pull", remote, str(target)], 300)
                            if rc == 0 and target.is_file():
                                saved.append(str(target.relative_to(root)).replace("\\", "/"))
                            else:
                                errors.append(result or f"pull failed: {remote}")
                    else:
                        errors.append(paths)
                    entries.append({"package": package, "apk_files": saved,
                                    "status": "complete" if saved and not errors else "partial" if saved else "failed",
                                    "errors": errors})
                    self.events.put(f"{package}: saved {len(saved)} APK file(s)")
                manifest = {
                    "schema": "KORONOS-ANDROID-APP-BACKUP-1",
                    "created_utc": datetime.now(timezone.utc).isoformat(),
                    "source_device_serial": serial,
                    "scope": "third-party APK packages and package inventory only; app-private data is not included",
                    "packages": entries
                }
                (root / "app-inventory.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
                self.events.put(f"App APK backup complete: {root}. Private app data is not included.")
            except Exception as e:
                self.events.put(f"App backup failed: {e}")
        self.background(work)

    def restore_apps(self) -> None:
        """Reinstall backed-up APKs without claiming restoration of private app data."""
        try:
            mode, serial = self.selected_serial()
        except Exception as e:
            messagebox.showerror("Restore apps", str(e)); return
        if mode != "ADB":
            messagebox.showerror("Restore apps", "Boot Android normally and authorize ADB first."); return
        selected = filedialog.askdirectory(title="Select a Koronos app backup folder")
        if not selected: return
        root = Path(selected).resolve()
        manifest_path = root / "app-inventory.json"
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            if manifest.get("schema") != "KORONOS-ANDROID-APP-BACKUP-1":
                raise ValueError("Unsupported app backup manifest")
        except Exception as e:
            messagebox.showerror("Restore apps", f"Invalid backup: {e}"); return
        if not messagebox.askyesno("Restore apps", "Reinstall backed-up third-party APKs? App-private data and login sessions are not restored. Continue?"):
            return

        def work():
            for item in manifest.get("packages", []):
                apk_paths = []
                for relative in item.get("apk_files", []):
                    candidate = (root / relative).resolve()
                    if root not in candidate.parents or not candidate.is_file() or candidate.suffix.lower() != ".apk":
                        self.events.put(f"{item.get('package', '?')}: unsafe or missing APK path; skipped")
                        apk_paths = []
                        break
                    apk_paths.append(str(candidate))
                if not apk_paths:
                    continue
                command = [ADB, "-s", serial, "install", "-r", apk_paths[0]] if len(apk_paths) == 1 else [ADB, "-s", serial, "install-multiple", "-r", *apk_paths]
                code, output = run(command, 300)
                self.events.put(f"{item.get('package', '?')}: {'installed' if code == 0 else 'failed'} — {output}")
            self.events.put("APK restore pass finished. Re-import exported contacts VCF in the Contacts app; private app data is not restored.")
        self.background(work)

    def pick_image(self): self.image.set(filedialog.askopenfilename(filetypes=[("Android images", "*.img"), ("All files", "*.*")]))
    def pick_signature(self): self.signature.set(filedialog.askopenfilename(filetypes=[("Signature", "*.sig"), ("All files", "*.*")]))
    def pick_key(self): self.public_key.set(filedialog.askopenfilename(filetypes=[("PEM public key", "*.pem"), ("All files", "*.*")]))

    def verify_inputs(self):
        image = Path(self.image.get()); sig = Path(self.signature.get()); key = Path(self.public_key.get())
        if not all(p.is_file() for p in (image, sig, key)): raise ValueError("Choose an image, its detached signature, and the OEM public key.")
        if self.partition.get() not in PARTITIONS: raise ValueError("Unsupported partition.")
        product = self.expected_product.get().strip()
        if not product: raise ValueError("Enter the exact expected device product codename.")
        openssl = shutil.which("openssl")
        if not openssl: raise ValueError("OpenSSL is required for signature verification.")
        code, out = run([openssl, "dgst", "-sha256", "-verify", str(key), "-signature", str(sig), str(image)])
        if code != 0 or "Verified OK" not in out: raise ValueError(f"OEM signature verification failed: {out}")
        hasher = hashlib.sha256()
        with image.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                hasher.update(chunk)
        digest = hasher.hexdigest()
        self.events.put(f"Signature verified. SHA-256: {digest}")
        return image, product

    def verify_device(self, serial: str, product: str) -> None:
        code, out = run([FASTBOOT, "-s", serial, "getvar", "product"])
        if code != 0 or product.lower() not in out.lower(): raise ValueError(f"Device product mismatch. Expected {product}; got {out}")
        code, unlocked = run([FASTBOOT, "-s", serial, "getvar", "unlocked"])
        if code != 0 or not re.search(r"unlocked\s*:\s*(yes|true|1)", unlocked, re.I):
            raise ValueError(f"Bootloader is not reported unlocked by fastboot: {unlocked}. Use the OEM's supported unlock process; this tool will not bypass it.")

    def verify(self) -> None:
        def work():
            try:
                image, product = self.verify_inputs()
                mode, serial = self.selected_serial()
                if mode != "FASTBOOT": raise ValueError("Reboot through the OEM-supported process into fastboot mode, then refresh devices.")
                self.verify_device(serial, product)
                self.events.put(f"Preflight passed for {serial}, product {product}, partition {self.partition.get()}.")
            except Exception as e: self.events.put(f"Preflight blocked: {e}")
        self.background(work)

    def flash(self) -> None:
        if self.confirmation.get() != "FLASH":
            messagebox.showwarning("Confirmation required", 'Type FLASH exactly after reviewing the verified target.')
            return
        if not messagebox.askyesno("Destructive operation", "Proceed only if the OEM authorizes this exact image and device. Continue?"):
            return
        def work():
            try:
                image, product = self.verify_inputs()
                mode, serial = self.selected_serial()
                if mode != "FASTBOOT": raise ValueError("Device is not in fastboot mode.")
                self.verify_device(serial, product)
                self.events.put("Preflight passed. Sending only the selected, signature-verified image…")
                code, out = run([FASTBOOT, "-s", serial, "flash", self.partition.get(), str(image)], 300)
                self.events.put(out or ("Flash command completed." if code == 0 else "Flash failed."))
                if code != 0: raise RuntimeError("fastboot returned a failure status.")
                self.events.put("Flash operation reported success. Reboot and verify the device manually.")
            except Exception as e: self.events.put(f"Flash blocked/failed: {e}")
        self.background(work)


if __name__ == "__main__":
    if not ADB and not FASTBOOT:
        print("Warning: install Android SDK platform-tools (adb and fastboot).")
    MaintenanceApp().mainloop()
