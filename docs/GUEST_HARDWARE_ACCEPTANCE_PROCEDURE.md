# LinuxKoronos guest hardware acceptance procedure

The guest acceptance command is `linuxkoronos-hw-acceptance`. Run it inside each target, separately for QEMU and VMware. It performs PCI driver-binding checks, sends real ICMP packets through the selected default-route NIC while checking TX/RX counters, and asks DRM/KMS to set a connected display connector to 800x600.

Example:

```sh
sudo linuxkoronos-hw-acceptance --target live
```

For block persistence, create a new disposable qcow2/VMDK and attach it as a secondary whole disk. Identify the disk carefully; never use the root disk or a disk containing data. Use a unique token:

```sh
sudo KORONOS_DISPOSABLE_DISK=YES python3 /usr/libexec/linuxkoronos/disposable_block_acceptance.py --device /dev/vdb --phase write --token <unique-run-token>
```

Reboot the same VM without replacing the disk, then run:

```sh
sudo KORONOS_DISPOSABLE_DISK=YES python3 /usr/libexec/linuxkoronos/disposable_block_acceptance.py --device /dev/vdb --phase verify --token <same-unique-run-token>
```

The verify phase emits both `BLOCK_RW=PASS` and `BLOCK_PERSIST=PASS` only when the sentinel written on the previous boot matches. Keep both boot logs with the hypervisor/version and target identity.

This LinuxKoronos acceptance agent tests the hosted Linux runtime. It is not evidence of native freestanding Koronos driver support. Run separately for Live, Recovery, Installer and Installed targets only where those boot images exist. A target not present in the ISO must be recorded as unavailable, not silently treated as Live.
