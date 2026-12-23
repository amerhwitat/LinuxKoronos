# LinuxKoronos boot and recovery UI reference implementation

The hosted image now includes a Koronos Aurora GRUB theme, 1024x768 SVGA-first graphics preference with 800x600 fallback, and an 8-second menu timeout configuration. A compact hosted recovery terminal is installed as /usr/local/sbin/koronos-rescue-ui and exposes status, ps/top/free, uname, mount/df, device-node, and safe command views.

Firmware flashing is disabled because no signed update/rollback backend is installed. The desktop command explicitly reports that a native compositor handoff is unavailable. Static contracts are validated in CI.

This is hosted Linux recovery UI integration. It does not prove a freestanding Koronos ring-3 recovery shell, and the generated live ISO's final GRUB theme rendering still requires build and BIOS/UEFI runtime validation.
