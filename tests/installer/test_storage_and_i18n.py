from pathlib import Path
import importlib.util
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("storage_operations", ROOT / "tools/installer/storage_operations.py")
storage = importlib.util.module_from_spec(spec)
spec.loader.exec_module(storage)

def test_storage_operations_default_to_dry_run_and_require_explicit_confirmation():
    import argparse
    args = argparse.Namespace(operation="format", device="/dev/testdisk", number=2,
        start="1MiB", end="100%", filesystem="ext4", vg="", lv="", size="100%FREE",
        apply=False, confirm="")
    storage.resolve_disk = lambda _: {"path":"/dev/testdisk","serial":"TEST-ONLY","type":"disk","children":[{"path":"/dev/testdisk2","type":"part","mountpoints":[]}]}
    result = storage.execute(args)
    assert result["mode"] == "dry-run"
    assert result["destructive"] is True
    assert result["confirmation_phrase"] == "FORMAT /dev/testdisk2 AS EXT4 ON DISK SERIAL:TEST-ONLY"
    assert result["native_koronos_supported"] is False

def test_storage_adapter_refuses_mounted_disk():
    try:
        storage.assert_unmounted({"path":"/dev/testdisk","mountpoints":["/"],"children":[]})
    except ValueError as exc:
        assert "mounted" in str(exc)
    else:
        raise AssertionError("mounted disk was not rejected")

def test_storage_adapter_rejects_unknown_filesystem_and_untrusted_boundary():
    storage.resolve_disk = lambda _: {"path":"/dev/testdisk","serial":"TEST-ONLY","type":"disk","children":[]}
    try:
        storage.plan("format","/dev/testdisk",filesystem="vfs")
    except ValueError as exc:
        assert "unsupported filesystem" in str(exc)
    else:
        raise AssertionError("unknown filesystem accepted")
    try:
        storage.plan("create","/dev/testdisk",start="1; rm -rf /",end="100%")
    except ValueError as exc:
        assert "boundaries" in str(exc)
    else:
        raise AssertionError("invalid partition boundary accepted")


def test_lvm_plan_includes_explicit_logical_volume_filesystem():
    storage.resolve_disk = lambda _: {"path":"/dev/testdisk","serial":"TEST-ONLY","type":"disk","children":[{"path":"/dev/testdisk2","type":"part","mountpoints":[]}]}
    result = storage.plan("lvm","/dev/testdisk",number=2,vg="chimera_vg",lv="root",filesystem="ext4")
    assert result["command"] == ["pvcreate","/dev/testdisk2"]
    assert result["logical_volume"] == "/dev/chimera_vg/root"
    assert result["format_command"] == ["mkfs.ext4","-F","/dev/chimera_vg/root"]
    assert result["confirmation_phrase"] == "INITIALIZE LVM ON /dev/testdisk2 DISK SERIAL:TEST-ONLY"

def test_desktop_and_installer_expose_live_arabic_english_switch():
    aurora_js = ROOT / "desktop/aurora-shell/assets/i18n.js"
    if aurora_js.is_file():
        js = aurora_js.read_text(encoding="utf-8")
        html = (ROOT / "desktop/aurora-shell/index.html").read_text(encoding="utf-8")
        assert 'id = "tbLanguage"' in js
        assert 'localStorage.setItem("aurora.uiLanguage"' in js
        assert 'Alt+Shift+L' in js
        assert 'assets/i18n.js' in html
    else:
        js = (ROOT / "desktop/web-shell/i18n.js").read_text(encoding="utf-8")
        html = (ROOT / "desktop/web-shell/index.html").read_text(encoding="utf-8")
        assert "select.id='ui-language'" in js
        assert "localStorage.setItem('koronos.uiLanguage'" in js
        assert "Alt+Shift+L" in js
        assert 'src="i18n.js"' in html
    gui = json.loads((ROOT / "installer/gui/aurora-installer-ui.json").read_text(encoding="utf-8"))
    assert gui["language_support"]["available"] == ["en","ar"]
    assert gui["language_support"]["switchable_during_install"] is True
    builder_path = ROOT / "build-chimera-iso.sh"
    if builder_path.is_file():
        builder = builder_path.read_text(encoding="utf-8")
        assert 'storage_operations.py' in builder
        assert 'aurora-installer-ui.json' in builder
        installer = (ROOT / "installer/gui/aurora-installer.sh").read_text(encoding="utf-8")
        assert 'configure_storage_operations()' in installer
        assert 'storage_operations.py' in installer
    else:
        package = (ROOT / "tools/package-linux.sh").read_text(encoding="utf-8")
        assert 'locales/en.json' in package and 'locales/ar.json' in package
    assert 'CREATE PARTITION ON' in (ROOT / "tools/installer/storage_operations.py").read_text(encoding="utf-8")

def test_apply_refuses_disk_without_stable_identity_before_any_write():
    import argparse
    args = argparse.Namespace(operation="format", device="/dev/testdisk", number=2,
        start="1MiB", end="100%", filesystem="ext4", vg="", lv="", size="100%FREE",
        apply=True, confirm="FORMAT /dev/testdisk2 AS EXT4 ON DISK UNVERIFIED")
    storage.resolve_disk = lambda _: {"path":"/dev/testdisk","type":"disk","children":[{"path":"/dev/testdisk2","type":"part","mountpoints":[]}]}
    try:
        storage.execute(args)
    except PermissionError as exc:
        assert "stable serial or WWN identity" in str(exc)
    else:
        raise AssertionError("destructive operation accepted without stable disk identity")


def test_hosted_package_and_live_iso_stage_fonts_locales_and_voiceconnect_p2p():
    package = (ROOT / "tools/package-linux.sh").read_text(encoding="utf-8")
    workflow = (ROOT / ".github/workflows/hosted-runtime-live-iso.yml").read_text(encoding="utf-8")
    assert 'cp -a "$ROOT/desktop/web-shell/." "$STAGE/share/chimera/desktop-preview/"' in package
    assert "font-catalog.json" in package
    assert "locales/en.json" in package and "locales/ar.json" in package
    assert "fonts-noto-core" in workflow
    assert "fonts-hosny-amiri" in workflow
    assert "font-catalog.json" in workflow
    assert "locales/ar.json" in workflow
    assert "desktop-preview/voiceconnect-p2p.js" in workflow


def test_partition_path_uses_sata_and_nvme_device_conventions():
    assert storage.partition_path("/dev/sda", 2) == "/dev/sda2"
    assert storage.partition_path("/dev/nvme0n1", 2) == "/dev/nvme0n1p2"

if __name__ == "__main__":
    tests = [test_storage_operations_default_to_dry_run_and_require_explicit_confirmation,
             test_storage_adapter_refuses_mounted_disk,
             test_storage_adapter_rejects_unknown_filesystem_and_untrusted_boundary,
             test_lvm_plan_includes_explicit_logical_volume_filesystem,
             test_desktop_and_installer_expose_live_arabic_english_switch,
             test_apply_refuses_disk_without_stable_identity_before_any_write,
             test_hosted_package_and_live_iso_stage_fonts_locales_and_voiceconnect_p2p,
             test_partition_path_uses_sata_and_nvme_device_conventions]
    for test in tests: test()
    print(f"PASS: {len(tests)} storage/i18n tests")
