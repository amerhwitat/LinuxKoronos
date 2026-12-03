# GRUB2 graphical boot menu integration boundary

Date: 2026-12-03

The reference-style graphical GRUB2 menu is owned by the ChimeraIIOS ISO
builder, not by this repository's hosted Koronos adapter.

Canonical upstream files:
- `boot/iso/grub.cfg`: four primary targets (Live, Installer, Recovery,
  Diagnostics), with additional targets nested under Advanced.
- `boot/iso/aurora-theme.txt`: Aurora glass layout, existing wallpaper
  background, title/status labels, selected menu item and timeout bar.
- `build-chimera-iso.sh`: stages the theme and background and validates the
  theme path and primary menu entry before ISO mastering.

OctavianOS consumes these files through its vendored Chimera source tree.

LinuxKoronos currently builds a Debian-hosted adapter ISO and does not own the
freestanding Chimera/Jasper/Spit Fire GRUB boot chain. Copying the theme here
would imply a native bootloader integration that this repository does not
provide. Its hosted ISO should therefore retain its Debian boot flow until a
freestanding Koronos bootloader is implemented and accepted.

The native Live target also remains text-console-only until the Koronos
userspace process/VFS, graphics/input, compositor and session-manager path is
implemented. A graphical GRUB menu is not evidence of a graphical OS session.
