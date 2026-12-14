"""Mini PC health readers: Ryzen k10temp temperature, CPU clock, throttle placeholder."""
from backend.app import sysinfo


def _hwmon(tmp_path, idx, name, temps):
    d = tmp_path / f"hwmon{idx}"
    d.mkdir()
    (d / "name").write_text(name + "\n")
    for i, (label, milli) in enumerate(temps, 1):
        (d / f"temp{i}_input").write_text(f"{milli}\n")
        if label:
            (d / f"temp{i}_label").write_text(label + "\n")
    return d


def test_k10temp_tctl_preferred_over_nvme_and_acpi(tmp_path, monkeypatch):
    _hwmon(tmp_path, 0, "nvme", [("Composite", 38850)])
    _hwmon(tmp_path, 1, "acpitz", [("", 27800)])
    _hwmon(tmp_path, 2, "k10temp", [("Tctl", 47125)])
    monkeypatch.setattr(sysinfo, "HWMON", tmp_path)
    assert sysinfo.temperature() == 47.1


def test_intel_coretemp_package(tmp_path, monkeypatch):
    _hwmon(tmp_path, 0, "coretemp", [("Core 0", 41000), ("Package id 0", 44000)])
    monkeypatch.setattr(sysinfo, "HWMON", tmp_path)
    assert sysinfo._hwmon_cpu_temp() == 44.0


def test_no_sensor_returns_none_from_hwmon(tmp_path, monkeypatch):
    monkeypatch.setattr(sysinfo, "HWMON", tmp_path)
    assert sysinfo._hwmon_cpu_temp() is None


def test_cpu_clock(tmp_path, monkeypatch):
    for n, cur in ((0, 1400000), (1, 2100000)):
        d = tmp_path / f"cpu{n}" / "cpufreq"
        d.mkdir(parents=True)
        (d / "scaling_cur_freq").write_text(f"{cur}\n")
        (d / "cpuinfo_max_freq").write_text("3700000\n")
    monkeypatch.setattr(sysinfo, "CPUFREQ", tmp_path)
    assert sysinfo.cpu_clock() == {"available": True, "mhz": 1750, "max_mhz": 3700}


def test_throttled_kept_for_api_compatibility():
    assert sysinfo.throttled() == {"available": False, "flags": []}
    snap = sysinfo.snapshot()
    assert {"temp_c", "throttled", "clock", "cpu", "memory", "disk"} <= set(snap)
