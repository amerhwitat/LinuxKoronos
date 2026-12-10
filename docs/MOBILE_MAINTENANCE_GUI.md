# Koronos Mobile Maintenance GUI

Build with `tools/build-mobile-maintenance-gui.sh` (Python 3, Tkinter, PyInstaller).
Runtime dependencies: Android SDK platform-tools (`adb`, `fastboot`) and OpenSSL.

Features:
- Detects ADB-authorized and fastboot-visible devices.
- Inspects Android properties / fastboot variables.
- Copies user-accessible shared storage folders to a selected backup directory.
- Backs up third-party package inventory and accessible APK/split-APK files; can reinstall those APKs later without claiming to restore app-private data or login sessions.
- Requires a detached OEM signature and corresponding public key before allowing a flash.
- Checks exact fastboot product codename and reported unlocked state.
- Limits direct flash operations to boot, vendor_boot and recovery partitions.
- Requires explicit typed confirmation and a second destructive-action prompt.

Before upgrading, export contacts as a VCF file using the device's Contacts app into shared storage (for example, Downloads), then run the shared-storage backup. Re-import the VCF manually after the upgrade. Android app-private data, protected contacts databases, and login sessions are not read or copied by this utility. APK reinstall is not equivalent to app-data migration.

Safety boundary: this utility does not build device firmware, discover arbitrary firmware images, unlock bootloaders, bypass OEM authorization, disable Verified Boot, bypass FRP/activation locks/MDM, or defeat signature checks. A successful fastboot command is not proof of a complete or bootable OS upgrade. Use only the exact firmware and signing key published by the device OEM for the identified product. Do not flash cross-device images.
