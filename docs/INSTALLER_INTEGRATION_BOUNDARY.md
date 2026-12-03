# Installer integration boundary — LinuxKoronos

Date: 2026-12-03

The network-first native installer is implemented in the canonical ChimeraIIOS
source tree and vendored into OctavianOS. LinuxKoronos currently supplies a
Debian-hosted Koronos adapter ISO; it does not yet own a freestanding
Koronos/Jasper initramfs installer or native disk/boot mutation backend.

Canonical upstream workflow:
1. Passive firmware, CPU, PCI/USB, storage, graphics and NIC inventory.
2. First interactive configuration: select NIC, bring link up, choose DHCP,
   static IPv4/IPv6, DNS, route, hostname, or explicitly continue offline.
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
- RHEL 9: network/hostname, network-based repositories, software selection.
- Windows Server: language/keyboard, edition, disk selection, installation,
  administrator account customization.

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
