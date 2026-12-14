import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("ifupdown_strip", Path(__file__).resolve().parents[2] / "installer" / "ifupdown_strip.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

DEBIAN_NETINST = """# The loopback network interface
auto lo
iface lo inet loopback

source /etc/network/interfaces.d/*

# The primary network interface
allow-hotplug enp1s0
iface enp1s0 inet dhcp
# This is an autoconfigured IPv6 interface
iface enp1s0 inet6 auto

auto enp2s0 wlp3s0
iface enp2s0 inet static
    address 192.168.1.40/24
    gateway 192.168.1.1
iface wlp3s0 inet dhcp
"""


def test_only_our_ports_are_commented_out():
    out = mod.strip(DEBIAN_NETINST, {"enp1s0", "enp2s0"})
    live = [l for l in out.splitlines() if l.strip() and not l.lstrip().startswith("#")]
    assert live == ["auto lo", "iface lo inet loopback", "source /etc/network/interfaces.d/*", "auto wlp3s0",
                    "iface wlp3s0 inet dhcp"]
    assert "# ff-cutover:     address 192.168.1.40/24" in out


def test_untouched_when_names_absent():
    assert mod.strip(DEBIAN_NETINST, {"eno1"}) == DEBIAN_NETINST
