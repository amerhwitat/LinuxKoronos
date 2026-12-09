# Koronos Mobile Maintenance GUI

Build with `tools/build-mobile-maintenance-gui.sh` (Python 3, Tkinter, PyInstaller).
Runtime dependencies: Android SDK platform-tools (`adb`, `fastboot`) and OpenSSL.

Features:
- Detects ADB-authorized and fastboot-visible devices.
- Inspects Android properties / fastboot variables.
- Copies user-accessible shared storage folders to a selected backup directory.
- Requires a detached OEM signature and corresponding public key before allowing a flash.
- Checks exact fastboot product codename and reported unlocked state.
- Limits direct flash operations to boot, vendor_boot and recovery partitions.
- Requires explicit typed confirmation and a second destructive-action prompt.

Before upgrading, export contacts as a VCF file using the device's Contacts app and copy it to the backup location. Android app-private data and protected contacts databases are not read or copied by this utility.

Safety boundary: this utility does not build device firmware, discover arbitrary firmware images, unlock bootloaders, bypass OEM authorization, disable Verified Boot, bypass FRP/activation locks/MDM, or defeat signature checks. A successful fastboot command is not proof of a complete or bootable OS upgrade. Use only the exact firmware and signing key published by the device OEM for the identified product. Do not flash cross-device images.
