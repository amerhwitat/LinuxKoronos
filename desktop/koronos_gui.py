#!/usr/bin/env python3
"""Tk desktop front-end for the Linux-hosted Koronos process adapter."""
from __future__ import annotations
import json, os, queue, shlex, shutil, signal, subprocess, threading, tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

def locate_runtime() -> str:
    configured = os.environ.get("KORONOS_HOST")
    if configured: return configured
    found = shutil.which("koronos-host")
    if found: return found
    candidates = (Path(__file__).resolve().parents[1] / "build" / "koronos-host",
                  Path(__file__).resolve().parent.parent / "bin" / "koronos-host",
                  Path("/usr/local/bin/koronos-host"), Path("/usr/bin/koronos-host"))
    for candidate in candidates:
        if candidate.is_file() and os.access(candidate, os.X_OK): return str(candidate)
    return "koronos-host"

class KoronosDesktop(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("LinuxKoronos Runtime Console")
        self.geometry("800x600" if self.winfo_screenwidth() < 1024 or self.winfo_screenheight() < 768 else "860x620")
        self.minsize(680, 480)
        self.runtime = tk.StringVar(value=locate_runtime())
        self.command = tk.StringVar(value="/usr/bin/id -u")
        self.search_query = tk.StringVar()
        self.status = tk.StringVar(value="Ready — Linux remains the host operating system.")
        self._runner_events = queue.Queue()
        self._active_process = None
        self._runner_thread = None
        self._build()
        self.refresh()
        self.after(100, self._poll_runner_events)

    def _build(self):
        style = ttk.Style(self)
        if "clam" in style.theme_names(): style.theme_use("clam")
        root = ttk.Frame(self, padding=16)
        root.pack(fill="both", expand=True)
        ttk.Label(root, text="LinuxKoronos", font=("TkDefaultFont", 22, "bold")).pack(anchor="w")
        ttk.Label(root, text="Hosted runtime • process adapter • unprivileged by default").pack(anchor="w", pady=(0, 12))
        row = ttk.Frame(root); row.pack(fill="x", pady=(0, 10))
        ttk.Label(row, text="Runtime binary").pack(side="left")
        ttk.Entry(row, textvariable=self.runtime).pack(side="left", fill="x", expand=True, padx=8)
        ttk.Button(row, text="Refresh", command=self.refresh).pack(side="left")
        actions = ttk.Frame(root); actions.pack(fill="x", pady=(0, 10))
        ttk.Button(actions, text="Host information", command=lambda: self.show("info")).pack(side="left")
        ttk.Button(actions, text="Runtime profile", command=lambda: self.show("profile")).pack(side="left", padx=8)
        ttk.Button(actions, text="Read-only files", command=self.show_files).pack(side="left", padx=8)
        ttk.Button(actions, text="Clear output", command=self.clear).pack(side="right")
        search = ttk.Frame(root); search.pack(fill="x", pady=(0, 8))
        ttk.Label(search, text="Search home files").pack(side="left")
        query = ttk.Entry(search, textvariable=self.search_query); query.pack(side="left", fill="x", expand=True, padx=8)
        query.bind("<Return>", lambda _event: self.search_files())
        ttk.Button(search, text="Search", command=self.search_files).pack(side="right")
        self.output = tk.Text(root, wrap="word", height=18, font=("TkFixedFont", 10), state="disabled")
        self.output.pack(fill="both", expand=True)
        runner = ttk.LabelFrame(root, text="Run a local process through Koronos", padding=10)
        runner.pack(fill="x", pady=(12, 8))
        ttk.Label(runner, text="Executable and arguments (quoted arguments supported):").pack(anchor="w")
        entry = ttk.Entry(runner, textvariable=self.command); entry.pack(fill="x", pady=6)
        entry.bind("<Return>", lambda _event: self.run_process())
        controls = ttk.Frame(runner); controls.pack(fill="x")
        ttk.Button(controls, text="Run process", command=self.run_process).pack(side="right")
        self.stop_button = ttk.Button(controls, text="Stop process", command=self.stop_process, state="disabled")
        self.stop_button.pack(side="right", padx=8)
        ttk.Label(root, textvariable=self.status, foreground="#315b86").pack(anchor="w")

    def _append(self, text):
        self.output.configure(state="normal")
        self.output.insert("end", text.rstrip() + "\n\n")
        self.output.see("end"); self.output.configure(state="disabled")

    def clear(self):
        self.output.configure(state="normal"); self.output.delete("1.0", "end")
        self.output.configure(state="disabled")

    def _invoke(self, args, timeout=12):
        binary = self.runtime.get().strip()
        if not binary: raise ValueError("Select a koronos-host executable first.")
        return subprocess.run([binary, *args], capture_output=True, text=True, timeout=timeout, check=False)

    def show(self, command):
        try:
            result = self._invoke([command])
            body = result.stdout + result.stderr
            self._append(f"$ koronos-host {command}\n{body or '(no output)'}\nexit={result.returncode}")
            self.status.set(f"{command}: exit {result.returncode}")
        except (OSError, subprocess.SubprocessError, ValueError) as exc:
            messagebox.showerror("Koronos runtime error", str(exc)); self.status.set("Runtime command failed.")

    def _find_namespace_binary(self):
        candidates = [shutil.which("koronos-fs")]
        runtime = self.runtime.get().strip()
        if runtime:
            candidates.append(str(Path(runtime).resolve().parent / "koronos-fs"))
        candidates.extend(("/usr/local/bin/koronos-fs", "/usr/bin/koronos-fs"))
        return next((p for p in candidates if p and Path(p).is_file() and os.access(p, os.X_OK)), None)

    def search_files(self):
        query = self.search_query.get().strip()
        if not query:
            self.status.set("Enter a file or folder name to search.")
            return
        binary = self._find_namespace_binary()
        if not binary:
            self.status.set("Read-only file provider is not installed.")
            return
        try:
            result = subprocess.run([binary, "--root", str(Path.home()), "--query", query, "--limit", "100"],
                                    capture_output=True, text=True, timeout=20, check=False)
            if result.returncode:
                raise RuntimeError(result.stderr.strip() or f"search exited {result.returncode}")
            payload = json.loads(result.stdout)
            rows = payload.get("items", [])
            self._append("$ koronos-fs --query " + shlex.quote(query) + "\n" +
                         ("\n".join(f"{r.get('name')}  [{r.get('kind')}]  {r.get('id')}" for r in rows) or "No matches."))
            self.status.set(f"Read-only search: {len(rows)} match(es).")
        except (OSError, subprocess.SubprocessError, ValueError, RuntimeError) as exc:
            messagebox.showerror("Namespace search error", str(exc))
            self.status.set("Read-only search failed.")

    def show_files(self):
        binary = self._find_namespace_binary()
        if not binary:
            self.status.set("Read-only file provider is not installed.")
            self._append("koronos-fs is not installed; build/install the LinuxKoronos package first.")
            return
        try:
            result = subprocess.run([binary, "--root", str(Path.home()), "--limit", "128"],
                                    capture_output=True, text=True, timeout=12, check=False)
            body = result.stdout + result.stderr
            self._append("$ koronos-fs --root HOME --limit 128\n" +
                         (body or "(no output)") + f"\nexit={result.returncode}")
            self.status.set(f"Read-only namespace: exit {result.returncode}")
        except (OSError, subprocess.SubprocessError) as exc:
            messagebox.showerror("Namespace provider error", str(exc))
            self.status.set("Read-only namespace request failed.")

    def refresh(self):
        self.show("info"); self.show("profile")

    def run_process(self):
        if self._active_process is not None:
            self.status.set("A process is already running; stop it before starting another.")
            return
        try:
            argv = shlex.split(self.command.get())
            if not argv: raise ValueError("Enter an executable and optional arguments.")
            binary = self.runtime.get().strip()
            if not binary: raise ValueError("Select a koronos-host executable first.")
            command = [binary, "run", "--", *argv]
            process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                       text=True, encoding="utf-8", errors="replace",
                                       start_new_session=True)
            self._active_process = process
            self.stop_button.configure(state="normal")
            self.status.set(f"Running {argv[0]} — the desktop remains responsive.")
            self._append("$ " + shlex.join(command) + "\n[process started]")
            self._runner_thread = threading.Thread(
                target=self._collect_process, args=(process, argv), daemon=True)
            self._runner_thread.start()
        except (OSError, ValueError) as exc:
            self._active_process = None
            self.stop_button.configure(state="disabled")
            messagebox.showerror("Process launch failed", str(exc))
            self.status.set("Process launch failed.")

    def _collect_process(self, process, argv):
        try:
            stdout, stderr = process.communicate(timeout=60)
            self._runner_events.put(("finished", argv, stdout, stderr, process.returncode))
        except subprocess.TimeoutExpired:
            try:
                os.killpg(process.pid, signal.SIGTERM)
                stdout, stderr = process.communicate(timeout=3)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                stdout, stderr = process.communicate()
            except ProcessLookupError:
                stdout, stderr = process.communicate()
            self._runner_events.put(("timeout", argv, stdout, stderr, process.returncode))
        except Exception as exc:
            self._runner_events.put(("error", argv, str(exc), "", None))

    def _poll_runner_events(self):
        try:
            while True:
                kind, argv, stdout, stderr, code = self._runner_events.get_nowait()
                body = (stdout or "") + (stderr or "")
                self._append(body or "(no output)")
                if kind == "finished":
                    self.status.set(f"Process finished with exit status {code}.")
                elif kind == "timeout":
                    self.status.set("Process exceeded the 60-second limit and its process group was terminated.")
                else:
                    self.status.set("Process monitor failed: " + stdout)
                self._active_process = None
                self._runner_thread = None
                self.stop_button.configure(state="disabled")
        except queue.Empty:
            pass
        self.after(100, self._poll_runner_events)

    def stop_process(self):
        process = self._active_process
        if process is None or process.poll() is not None:
            self.status.set("No running process to stop.")
            return
        try:
            os.killpg(process.pid, signal.SIGTERM)
            self.status.set("Termination requested for the process group; waiting for cleanup.")
        except ProcessLookupError:
            self.status.set("The process has already exited.")
        except OSError as exc:
            messagebox.showerror("Stop process failed", str(exc))
            self.status.set("Could not stop the process.")

if __name__ == "__main__":
    KoronosDesktop().mainloop()
