# Installer integration boundary — LinuxKoronos

Date: 2026-12-03

The network-first native installer is implemented in the canonical ChimeraIIOS
source tree and vendored into OctavianOS. LinuxKoronos currently supplies a
Debian-hosted Koronos adapter ISO; it does not yet own a freestanding
Koronos/Jasper initramfs installer or native disk/boot mutation backend.

Canonical upstream workflow:
1. Passive firmware, CPU, PCI/USB, storage, graphics and NIC inventory.
2. First interactive configuration: select a detected NIC using its interface
   name, MAC address, link state/speed, bound driver and PCI vendor/device IDs;
   bring the link up; choose DHCP, static IPv4, DNS, route, hostname, or
   explicitly continue offline. The current initramfs helper supports DHCP,
   static IPv4 and offline mode; IPv6 configuration remains a planned capability.
3. Select and verify local ISO or HTTP/HTTPS/NFS package source.
4. Select Workstation, Server, Developer or Minimal edition.
5. Select architecture and compatibility profile.
6. Inspect disks and produce a read-only partition plan.
7. Select filesystems/encryption and optional RAID/LVM/ZFS.
8. Select signed native drivers/firmware, packages, desktop and server services.
9. Configure users, timezone, security, firewall and bootloader.
10. Review and explicitly confirm each destructive storage operation.
11. Install, verify filesystem/driver/network/boot state, then reboot.

Reference patterns:
- RHEL 9 Anaconda: select a detected interface, enable it, configure address,
  DNS and routes, set hostname, then select local/network source and verify
  repository metadata. The installer also models bridge/bond/VLAN interfaces.
- Windows Server Setup: choose language/keyboard, installation option/edition,
  license terms, target disk, install, administrator password, then initial
  server configuration. Server Core and Desktop Experience are distinct.
- The Chimera initramfs helper logs NIC MAC/link/driver/PCI identity and supports
  DHCP/static IPv4/offline selection; it does not install a replacement driver.

Sources:
- https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/interactively_installing_rhel_over_the_network/customizing-the-system-in-the-installer_rhel-installer
- https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/interactively_installing_rhel_over_the_network/using-network-based-repositories_rhel-installer
- https://learn.microsoft.com/en-us/windows-server/get-started/install-windows-server

Do not copy proprietary installer code, icons or artwork. Do not infer that
the upstream installer workflow is present in this hosted adapter. The
freestanding installer, network device drivers, partition writers, filesystem
creation, encryption, boot-entry installation, rollback and real installation
acceptance remain separate native implementation gates.

## Console-input handoff note

The upstream freestanding Koronos console is being hardened to configure the
8042 PS/2 controller's IRQ1 enable bit and keyboard scanning command explicitly,
then report PS/2/COM1 input availability at the native PID 1 handoff. Those
changes live in ChimeraIIOS and its OctavianOS vendored source tree. This
repository's current hosted-runtime image uses its Linux host console/input
stack; it does not yet contain or boot the freestanding Koronos kernel, so the
upstream IRQ implementation is not represented as a LinuxKoronos hardware fix.


## Bilingual UI and hosted storage adapter sync (December 2026)

The shared installer reference files now include English/Arabic locale selection metadata and a Linux-userspace storage helper at `tools/installer/storage_operations.py`. The helper is dry-run by default; create/delete/format/LVM operations require root, a selected whole disk from `lsblk`, an unmounted target and an exact operation/device confirmation. Supported host tools are checked before writes. FAT12/16/32, VFAT, exFAT, NTFS, ext4, XFS and Btrfs map to their corresponding mkfs utilities; QFS is gated behind an explicit qualification flag. VFAT is the filesystem identifier; “VFS” is not a specific disk format.

This is a source/reference sync only in LinuxKoronos. It is not yet wired to the LinuxKoronos build or its hosted installer runtime, and does not qualify native Koronos partition, LVM or filesystem drivers. The web desktop now has a persistent English/Arabic selector with RTL layout and Alt+Shift+L. The installer helper persists the selected language for subsequent wizard stages; the current Zenity dialog itself is not hot-swapped while open.

## Desktop language selector

The hosted Koronos web-shell now loads `desktop/web-shell/i18n.js`, which provides an English/Arabic selector in the top bar, persists the selected locale, switches document direction between LTR and RTL, and supports Alt+Shift+L. This is UI localization for the hosted preview shell; it does not certify Arabic coverage for the native Koronos compositor or native installer.

## Storage safety boundary

The Chimera hosted Linux installer adapter is the reference implementation for guarded partition and filesystem operations. VFS is a kernel filesystem abstraction, not a disk format. QFS is not offered by default; it is available only when a validated `mkfs.qfs` implementation is explicitly enabled. These hosted Linux operations are not native Koronos VFS/partition-driver support and must not be represented as such.
