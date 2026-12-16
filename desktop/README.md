# LinuxKoronos desktop console

The Tkinter desktop console provides a graphical front-end for the existing Linux-hosted runtime:

- Host information via koronos-host info.
- Runtime boundary/profile via koronos-host profile.
- Explicit local process launch via koronos-host run.
- Captured stdout/stderr and exit status.

It uses argument-vector process execution and never invokes a shell. The GUI does not elevate privileges, mount filesystems, write boot media, or pretend to be a freestanding Koronos kernel.

## Run from a checkout

    python3 desktop/koronos_gui.py

Set KORONOS_HOST=/path/to/koronos-host if the runtime binary is not on PATH.
Tkinter must be available in the host Python installation.

The Linux package installs the GUI at /usr/share/koronos/koronos_gui.py and a desktop entry under /usr/share/applications/.
