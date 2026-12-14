"""Read mini PC health without root: CPU, RAM, disk, temperature, CPU clock, network ports.

Written for an x86-64 mini PC (AMD Ryzen, k10temp sensor), and falls back to
any hwmon / thermal zone sensor so it also works on Intel boxes and VMs."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import time
from pathlib import Path

HWMON = Path("/sys/class/hwmon")
CPUFREQ = Path("/sys/devices/system/cpu")
# CPU package sensors, best first. k10temp = AMD Ryzen, coretemp = Intel, zenpower = optional AMD driver
CPU_SENSORS = ("k10temp", "zenpower", "coretemp", "cpu_thermal", "acpitz")
IP = "/usr/sbin/ip" if os.path.exists("/usr/sbin/ip") else "/usr/bin/ip"

_prev_cpu: tuple[int, int] | None = None

def cpu_percent() -> float:
    global _prev_cpu
    try:
        f = Path("/proc/stat").read_text().splitlines()[0].split()[1:]
        vals = list(map(int, f))
        idle, total = vals[3] + vals[4], sum(vals)
    except Exception:
        return 0.0
    if _prev_cpu is None:
        _prev_cpu = (idle, total)
        return 0.0
    di, dt_ = idle - _prev_cpu[0], total - _prev_cpu[1]
    _prev_cpu = (idle, total)
    return round(100 * (1 - di / dt_), 1) if dt_ > 0 else 0.0


def memory() -> dict:
    info = {}
    try:
        for ln in Path("/proc/meminfo").read_text().splitlines():
            k, v = ln.split(":", 1)
            info[k] = int(v.split()[0]) * 1024
    except Exception:
        return {"total": 0, "used": 0, "percent": 0}
    total, avail = info.get("MemTotal", 0), info.get("MemAvailable", 0)
    return {"total": total, "used": total - avail, "percent": round(100 * (total - avail) / total, 1) if total else 0}


def disk(path="/") -> dict:
    u = shutil.disk_usage(path)
    return {"total": u.total, "used": u.used, "free": u.free, "percent": round(100 * u.used / u.total, 1)}


def _hwmon_cpu_temp() -> float | None:
    """CPU temperature from hwmon. On Ryzen, k10temp exposes Tctl (temp1), the value the CPU uses for its own fan
    and boost control. Tctl can carry a fixed offset on some desktop parts; mobile Ryzen (3500U) reports it without."""
    try:
        found = {}
        for d in HWMON.iterdir():
            try:
                name = (d / "name").read_text().strip()
            except Exception:
                continue
            if name in CPU_SENSORS and name not in found:
                found[name] = d
        for name in CPU_SENSORS:
            d = found.get(name)
            if not d:
                continue
            # prefer the input labelled Tctl / Package, else temp1
            inputs = sorted(d.glob("temp*_input"))
            best = None
            for inp in inputs:
                lab = d / inp.name.replace("_input", "_label")
                label = lab.read_text().strip() if lab.exists() else ""
                if label.startswith(("Tctl", "Tdie", "Package")):
                    best = inp
                    break
            best = best or (d / "temp1_input" if (d / "temp1_input").exists() else (inputs[0] if inputs else None))
            if best:
                return round(int(best.read_text()) / 1000, 1)
    except Exception:
        pass
    return None


def temperature() -> float | None:
    t = _hwmon_cpu_temp()
    if t is not None:
        return t
    try:
        for z in sorted(Path("/sys/class/thermal").glob("thermal_zone*")):
            if (z / "type").read_text().strip() in ("x86_pkg_temp", "acpitz", "cpu-thermal", "cpu_thermal"):
                return round(int((z / "temp").read_text()) / 1000, 1)
        return round(int(Path("/sys/class/thermal/thermal_zone0/temp").read_text()) / 1000, 1)
    except Exception:
        return None


def cpu_clock() -> dict:
    """Average current CPU clock against the maximum. A clock stuck far below maximum while the CPU is busy is the
    x86 sign of thermal or power throttling (there is no firmware throttle flag like the Raspberry Pi's)."""
    cur, mx = [], []
    try:
        for c in CPUFREQ.glob("cpu[0-9]*/cpufreq"):
            try:
                cur.append(int((c / "scaling_cur_freq").read_text()))
                mx.append(int((c / "cpuinfo_max_freq").read_text()))
            except Exception:
                continue
    except Exception:
        pass
    if not cur:
        return {"available": False}
    return {"available": True, "mhz": round(sum(cur) / len(cur) / 1000), "max_mhz": round(max(mx) / 1000) if mx else None}


def throttled() -> dict:
    """Kept for API compatibility with the Raspberry Pi edition. x86 CPUs expose no throttle flags to userspace."""
    return {"available": False, "flags": []}


def uptime() -> float:
    try:
        return float(Path("/proc/uptime").read_text().split()[0])
    except Exception:
        return 0.0


def load_avg() -> list[float]:
    try:
        return [round(x, 2) for x in os.getloadavg()]
    except OSError:
        return [0, 0, 0]


def neighbors(dev: str) -> list[dict]:
    try:
        out = subprocess.run([IP, "-j", "neigh", "show", "dev", dev], capture_output=True, text=True, timeout=3).stdout
        return json.loads(out or "[]")
    except Exception:
        return []


def global_ipv6(dev: str) -> list[str]:
    try:
        out = subprocess.run([IP, "-j", "-6", "addr", "show", "dev", dev, "scope", "global"],
                             capture_output=True, text=True, timeout=3).stdout
        data = json.loads(out or "[]")
        return [a["local"] for i in data for a in i.get("addr_info", [])]
    except Exception:
        return []


def iface(dev: str) -> dict:
    base = Path("/sys/class/net") / dev
    def rd(p):
        try:
            return (base / p).read_text().strip()
        except Exception:
            return None
    speed = rd("speed")
    return {"name": dev, "present": base.exists(), "operstate": rd("operstate"),
            "speed_mbps": int(speed) if speed and speed.lstrip("-").isdigit() and int(speed) > 0 else None,
            "mac": rd("address"), "rx_bytes": int(rd("statistics/rx_bytes") or 0),
            "tx_bytes": int(rd("statistics/tx_bytes") or 0), "rx_dropped": int(rd("statistics/rx_dropped") or 0)}


def snapshot() -> dict:
    return {"ts": time.time(), "cpu": cpu_percent(), "memory": memory(), "disk": disk(), "temp_c": temperature(),
            "throttled": throttled(), "clock": cpu_clock(), "uptime": uptime(), "load": load_avg()}
