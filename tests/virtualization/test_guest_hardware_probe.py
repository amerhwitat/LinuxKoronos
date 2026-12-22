import importlib.util
from pathlib import Path

MODULE = Path(__file__).parents[2] / "tools/virtualization/guest_hardware_probe.py"
spec = importlib.util.spec_from_file_location("guest_hardware_probe", MODULE)
probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)

def test_maps_supported_vmware_and_qemu_devices():
    assert probe.DEVICES[("15ad","07b0")] == ("nic","vmxnet3")
    assert probe.DEVICES[("15ad","0405")] == ("display","vmwgfx")
    assert probe.DEVICES[("1af4","1042")] == ("storage","virtio_blk")
    assert probe.DEVICES[("1b36","0010")] == ("storage","nvme")

def test_all_boot_targets_are_supported():
    assert {"live","installer","recovery","installed"} <= probe.TARGETS
    assert "auto" in probe.TARGETS

def test_probe_is_read_only_for_storage_and_network_configuration(tmp_path):
    report = probe.probe("recovery", tmp_path, True)
    assert report["safety"]["storage_writes"] is False
    assert report["safety"]["partitioning"] is False
    assert report["safety"]["formatting"] is False
    assert report["safety"]["network_configuration"] is False
    assert report["devices"] == []

def test_unknown_pci_devices_are_ignored(tmp_path):
    dev = tmp_path/"bus/pci/devices/0000:00:01.0"
    dev.mkdir(parents=True)
    (dev/"vendor").write_text("0xffff")
    (dev/"device").write_text("0xffff")
    assert probe.probe("live",tmp_path,True)["devices"] == []
