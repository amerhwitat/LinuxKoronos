# VMware/QEMU runtime driver binding

## LinuxKoronos

The Linux-hosted image now has a boot-time guest hardware probe and early
module preload list. The probe runs from systemd in the installed target and
can be invoked explicitly by live, installer and recovery init flows:

```sh
python3 /usr/libexec/linuxkoronos/guest_hardware_probe.py --target live
python3 /usr/libexec/linuxkoronos/guest_hardware_probe.py --target installer
python3 /usr/libexec/linuxkoronos/guest_hardware_probe.py --target recovery
python3 /usr/libexec/linuxkoronos/guest_hardware_probe.py --target installed
```

It enumerates PCI IDs under sysfs, requests the matching in-kernel module with
modprobe, and records whether sysfs shows a bound driver. Initramfs module
preload covers the common VMware/QEMU NIC, display and storage modules before
userspace. The systemd unit repeats detection in the installed system.

The probe does not configure network addresses, mount disks, partition, format,
or write to storage. It only loads modules and writes a diagnostic JSON report
to /run. A missing device is normal; a detected device whose module cannot be
loaded is reported as a failure. The report is evidence of binding, not proof
of successful packet I/O, display modesetting, or disk persistence.

## Freestanding ChimeraIIOS and OctavianOS

The Linux module loader and Linux driver modules cannot be used by the
freestanding Koronos kernel. Their native boot targets need native PCI
enumeration, matching driver probe callbacks, DMA/interrupt/queue support and
device-class registration. Existing OctavianOS E1000 and legacy VirtIO-net
paths remain the only native packet-I/O evidence described by the driver
matrix. ChimeraIIOS VirtIO descriptors remain inventory-only. VMware SVGA,
VirtIO-GPU, VMXNET3 and native virtual block storage are not represented as
working freestanding drivers by this change.

This boundary is intentional: hardware discovery is not equivalent to a
working device driver.
