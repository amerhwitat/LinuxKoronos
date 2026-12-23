# Disposable block-device persistence acceptance

This test is **never run automatically**. It writes one 4 KiB sentinel at the 1 MiB offset of a whole, unpartitioned, unmounted disk. Use only a fresh qcow2/VMDK explicitly created for testing.

The guest-side tool is installed at:

`/usr/libexec/linuxkoronos/disposable_block_acceptance.py`

1. Confirm the guest sees the intended disposable disk (for example `/dev/vda`) and no host disk is attached.
2. On the first boot, run:

   `KORONOS_DISPOSABLE_DISK=YES python3 /usr/libexec/linuxkoronos/disposable_block_acceptance.py --device /dev/vda --phase write --token <run-token>`

3. Reboot the same VM without replacing its qcow2/VMDK.
4. Run the same command with `--phase verify` and the exact same token.

The first invocation must emit `KORONOS_HWTEST BLOCK_RW=PASS`; the second must emit `KORONOS_HWTEST BLOCK_PERSIST=PASS`.

The utility refuses non-block devices, partitions, mounted disks, read-only disks, disks backing the root filesystem, and disks smaller than its test offset. It also requires the explicit `KORONOS_DISPOSABLE_DISK=YES` opt-in. Do not use this on a production disk or a disk containing data. The test verifies raw block persistence; it does not implement partitioning, filesystem creation, or installer rollback.
