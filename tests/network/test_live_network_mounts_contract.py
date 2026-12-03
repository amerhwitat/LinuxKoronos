from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_live_mount_manager_is_read_only_by_default_and_confined():
    source = (ROOT / "tools/storage/chimera-live-mounts.sh").read_text(encoding="utf-8")
    assert 'mode=${3:-ro}' in source
    assert 'case "$mode" in ro|rw)' in source
    assert 'case "$t" in /mnt/*|/media/*)' in source
    assert 'mount -o loop,ro,nodev,nosuid,noexec' in source
    assert 'mount_device "$dev" "$target" ro' in source
    assert 'crypto_LUKS|LVM2_member|linux_raid_member' in source


def test_network_manager_supports_dhcp_and_static_ipv4_ipv6():
    source = (ROOT / "tools/network/chimera-netctl.sh").read_text(encoding="utf-8")
    for token in ("dhcp4", "dhcp6", "static4", "static6", "accept_ra", "ip -4 addr replace", "ip -6 addr replace"):
        assert token in source
    assert "udhcpc" in source
    assert "dhclient -6" in source
