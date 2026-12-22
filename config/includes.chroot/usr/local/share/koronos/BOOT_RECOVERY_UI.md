# Koronos boot and recovery UI

The LinuxKoronos hosted image installs the Aurora GRUB theme under
/usr/share/grub/themes/koronos and configures GRUB for a conservative 1024x768
SVGA-first mode with an 8-second menu timeout.

The recovery terminal is launched with:

    sudo /usr/local/sbin/koronos-rescue-ui

It provides status, process, memory, mount, device-node and basic command
views. The flash command is intentionally blocked because no signed firmware
update/rollback backend is installed. The desktop command does not pretend to
start a native compositor; it reports the missing handoff.

This is a hosted Linux recovery UI. It does not establish the native Koronos
ring-3 recovery terminal or native compositor acceptance.
