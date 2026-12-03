from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_live_mount_manager_is_read_only_by_default_and_confined():
    source = (ROOT / "tools/storage/chimera-live-mounts.sh").read_text(encoding="utf-8")
    assert 'mode=${3:-ro}' in source
    assert 'case "$mode" in ro|rw)' in source
    assert 'case "$t" in /mnt/*|/media/*)' in source
    assert '[ ! -L "$t" ]' in source
    assert "direct child of /mnt or /media" in source
    assert 'mount -o loop,ro,nodev,nosuid,noexec' in source
    assert 'mount_device "$dev" "$target" ro' in source
    assert 'crypto_LUKS|LVM2_member|linux_raid_member' in source


def test_network_manager_supports_dhcp_and_static_ipv4_ipv6():
    source = (ROOT / "tools/network/chimera-netctl.sh").read_text(encoding="utf-8")
    for token in ("dhcp4", "dhcp6", "static4", "static6", "accept_ra", "ip -4 addr replace", "ip -6 addr replace"):
        assert token in source
    assert "udhcpc" in source
    assert "dhclient -6" in source
    assert "nmcli connection modify" in source
    assert "GENERAL.CONNECTION" in source and "GENERAL.TYPE" in source
    assert "Wi-Fi has no active connection profile" in source
    dhcp4 = source.split("dhcp4(){", 1)[1].split("dhcp6(){", 1)[0]
    dhcp6 = source.split("dhcp6(){", 1)[1].split("static(){", 1)[0]
    static = source.split("static(){", 1)[1].split('case "${1:-help}"', 1)[0]
    assert "ipv4.method auto" in dhcp4 and "ipv6.method auto" not in dhcp4
    assert "ipv6.method auto" in dhcp6 and "ipv4.method disabled" not in dhcp6
    assert "ipv6.method auto" not in static and "ipv4.method auto" not in static
    assert 'ipv4.method auto ipv6.method auto' in source
    assert "connection.autoconnect yes" in source
    assert "chimera-udhcpc-script.sh" in source


def test_hosted_package_and_live_iso_ship_network_and_mount_helpers():
    package = (ROOT / "tools/package-linux.sh").read_text(encoding="utf-8")
    workflow = (ROOT / ".github/workflows/hosted-runtime-live-iso.yml").read_text(encoding="utf-8")
    assert "chimera-netctl.sh" in package
    assert "chimera-live-mounts.sh" in package
    assert "chimera-live-mounts-watch.sh" in package
    assert "chimera-live-mounts-watch.service" in package
    assert "chimera-live-mounts.service" in package
    assert "rootfs/usr/lib/systemd/system/chimera-live-mounts.service" in package
    assert "rootfs/usr/lib/systemd/system/chimera-signaling.service" in package
    assert "signaling-server.mjs" in package
    assert "chimera-udhcpc-script.sh" in package
    assert "chimera-signaling.service" in package
    assert "multi-user.target.wants/chimera-signaling.service" in package
    assert "test -L config/includes.chroot/etc/systemd/system/multi-user.target.wants/chimera-signaling.service" in workflow
    assert "usr/local/bin/chimera-netctl" in workflow
    assert "usr/local/bin/chimera-live-mounts" in workflow
    assert "unsquashfs -cat" in workflow
    assert "multi-user.target.wants" in workflow
    assert "usr/lib/chimera/signaling/signaling-server.mjs" in workflow
    assert "chimera-signaling.service" in workflow
    assert "chimera-udhcpc-script.sh" in workflow
    assert "chimera-network-manager.desktop" in workflow
    wants = "config/includes.chroot/etc/systemd/system/multi-user.target.wants"
    assert workflow.index("mkdir -p " + wants) < workflow.index("chimera-live-mounts-watch.service " + wants)
    packages = (ROOT / "config/package-lists/linuxkoronos-network.list.chroot").read_text(encoding="utf-8")
    assert "network-manager" in packages and "network-manager-gnome" in packages
    assert "node-ws" in packages, "VoiceConnect signaling server needs the packaged ws runtime"
    desktop = (ROOT / "desktop/applications/chimera-network-manager.desktop").read_text(encoding="utf-8")
    assert "nm-connection-editor" in desktop


def test_hosted_live_media_uses_systemd_automount():
    unit = (ROOT / "packaging/systemd/chimera-live-mounts.service").read_text(encoding="utf-8")
    assert "ExecStart=/usr/local/bin/chimera-live-mounts auto" in unit
    assert "WantedBy=multi-user.target" in unit

def test_hotplug_watcher_rescans_on_block_signature_changes():
    watcher = (ROOT / "tools/storage/chimera-live-mounts-watch.sh").read_text(encoding="utf-8")
    assert "blkid" in watcher
    assert "while :" in watcher
    assert "sleep 5" in watcher
    assert '"$MOUNT_TOOL" auto' in watcher
    unit = (ROOT / "packaging/systemd/chimera-live-mounts-watch.service").read_text(encoding="utf-8")
    assert "CapabilityBoundingSet=CAP_SYS_ADMIN" in unit
    assert "ReadWritePaths=/mnt /media" in unit
