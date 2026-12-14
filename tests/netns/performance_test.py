#!/usr/bin/env python3
"""Performance sanity check: does putting the mini PC in the path slow the household down?

Builds the home network out of Linux network namespaces with 12 client devices
(3 laptops, 3 iPads, 4 phones, 2 IPTV boxes), loads the REAL Family Firewall
ruleset through the real ff-policyd, and compares the same measurements with
clients going straight to the router (baseline) and through the mini PC:

  * aggregate download / upload / both at once (12 parallel iperf3 flows)
  * IPTV quality (2 x 25 Mbit/s UDP 4K streams) while everyone else downloads
  * round-trip time idle and under full load
  * DNS answer time through the mini PC (cached and uncached)
  * raw forwarding cost of the ruleset (unshaped)

Topologies (--mode):
  gateway  ISP router -> mini PC WAN port (enp1s0) -> mini PC LAN port (enp2s0) -> home LAN
  single   mini PC on the home LAN with one port; clients use it as gateway, it forwards to the router

Link models (token bucket shapers, no extra delay available in this kernel):
  mini PC Ethernet ports: --port Mbit/s full duplex each (default 2500, the 2.5G ports)
  ISP line: --isp Mbit/s each way

    sudo python3 tests/netns/performance_test.py --mode gateway --isp 1000,2500 --out docs/perf-gateway.json
"""
import argparse
import json
import os
import shlex
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from backend.app.integrations import PolicydClient  # noqa: E402

CLIENTS = [("laptop1", 21), ("laptop2", 22), ("laptop3", 23), ("ipad1", 31), ("ipad2", 32), ("ipad3", 33),
           ("phone1", 41), ("phone2", 42), ("phone3", 43), ("phone4", 44), ("iptv1", 61), ("iptv2", 62)]
NS = [f"fp-{c}" for c, _ in CLIENTS] + ["fp-fw", "fp-rtr", "fp-inet"]
INET = "203.0.113.2"


def sh(cmd, ns=None, check=True, timeout=120):
    if ns:
        cmd = f"ip netns exec {ns} sh -c {shlex.quote(cmd)}"
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
    if check and r.returncode != 0:
        raise RuntimeError(f"{cmd}\n{r.stderr}")
    return r


def bg(cmd, ns):
    return subprocess.Popen(["ip", "netns", "exec", ns, "sh", "-c", cmd], stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL, text=True)


def nft_nat(ns, oif, match=""):
    Path("/tmp/fp-nat.nft").write_text(
        "table ip natonly {\n chain post {\n  type nat hook postrouting priority srcnat; policy accept;\n"
        f'  oifname "{oif}" {match}masquerade\n }}\n}}\n')
    sh("nft -f /tmp/fp-nat.nft", ns=ns)


def cleanup():
    for n in NS:
        sh(f"ip netns pids {n} | xargs -r kill -9", check=False)
    time.sleep(0.3)
    for n in NS:
        sh(f"ip netns del {n}", check=False)
    time.sleep(0.5)
    sh("ip link del fpbr0", check=False)


def build(isp_mbit, port_mbit=2500, mode="gateway"):
    cleanup()
    for n in NS:
        sh(f"ip netns add {n}")
        sh("ip link set lo up", ns=n)
    sh("ip link add fpbr0 type bridge && ip link set fpbr0 up")

    def port(ns, ifname, addr, host):
        sh(f"ip link add {host} type veth peer name {ifname} netns {ns}")
        sh(f"ip link set {host} master fpbr0 up")
        sh(f"ip addr add {addr} dev {ifname} && ip link set {ifname} up", ns=ns)

    def shape(dev, ns=None):
        sh(f"tc qdisc add dev {dev} root tbf rate {port_mbit}mbit burst 512kb latency 20ms", ns=ns)

    for name, last in CLIENTS:
        port(f"fp-{name}", "eth0", f"192.168.1.{last}/24", f"fh{last}")
    port("fp-fw", "enp2s0", "192.168.1.53/24", "fhfw")
    port("fp-rtr", "eth0", "192.168.1.1/24", "fhrtr")
    # mini PC LAN port: shape transmit (inside) and receive (bridge port towards the mini PC)
    shape("enp2s0", "fp-fw")
    shape("fhfw")
    if mode == "gateway":
        # WAN port: its own cable to the ISP router (router LAN moved to 192.168.100.0/24 in real life)
        sh("ip link add enp1s0 type veth peer name lan2 netns fp-rtr", ns="fp-fw")
        sh("ip addr add 192.168.100.2/24 dev enp1s0 && ip link set enp1s0 up", ns="fp-fw")
        sh("ip addr add 192.168.100.1/24 dev lan2 && ip link set lan2 up", ns="fp-rtr")
        sh("ip route add default via 192.168.100.1", ns="fp-fw")
        shape("enp1s0", "fp-fw")
        shape("lan2", "fp-rtr")
    else:
        sh("ip route add default via 192.168.1.1", ns="fp-fw")
    # ISP line between router and "internet"
    sh("ip link add wan type veth peer name eth0 netns fp-inet", ns="fp-rtr")
    sh("ip addr add 203.0.113.1/24 dev wan && ip link set wan up", ns="fp-rtr")
    sh(f"ip addr add {INET}/24 dev eth0 && ip link set eth0 up && ip route add default via 203.0.113.1", ns="fp-inet")
    sh(f"tc qdisc add dev wan root tbf rate {isp_mbit}mbit burst 512kb latency 20ms", ns="fp-rtr")      # upload
    sh(f"tc qdisc add dev eth0 root tbf rate {isp_mbit}mbit burst 512kb latency 20ms", ns="fp-inet")    # download
    sh("sysctl -qw net.ipv4.ip_forward=1", ns="fp-rtr")
    nft_nat("fp-rtr", "wan")  # the ISP router does NAT, as at home
    for k in ("net.ipv4.ip_forward=1", "net.ipv4.conf.all.send_redirects=0", "net.ipv4.conf.enp2s0.send_redirects=0"):
        sh(f"sysctl -qw {k}", ns="fp-fw")
    for _, last in CLIENTS:
        sh(f"iperf3 -s -D -p {5200 + last}", ns="fp-inet")


def set_gateway(gw):
    for name, _ in CLIENTS:
        sh(f"ip route replace default via {gw}", ns=f"fp-{name}")


def iperf_all(seconds, mode, clients=None):
    """mode: down | up | both. Returns total Mbit/s and per-client list."""
    clients = clients or CLIENTS
    procs = []
    for name, last in clients:
        p = 5200 + last
        if mode == "both":
            flag = "-R" if last % 2 else ""
        else:
            flag = "-R" if mode == "down" else ""
        procs.append((name, bg(f"iperf3 -c {INET} -p {p} -t {seconds} -J {flag}", f"fp-{name}")))
    out = []
    for name, pr in procs:
        try:
            j = json.loads(pr.communicate(timeout=seconds + 30)[0])
            bps = j["end"]["sum_received"]["bits_per_second"]
        except Exception:
            bps = 0.0
        out.append((name, bps / 1e6))
    return round(sum(b for _, b in out), 1), out


def ping_stats(ns, target, count=40, interval=0.05):
    r = sh(f"ping -c {count} -i {interval} -W 1 {target}", ns=ns, check=False)
    rtts = [float(x.split("time=")[1].split()[0]) for x in r.stdout.splitlines() if "time=" in x]
    if not rtts:
        return {"loss": 100}
    rtts.sort()
    return {"avg_ms": round(statistics.mean(rtts), 3), "p95_ms": round(rtts[int(0.95 * (len(rtts) - 1))], 3),
            "max_ms": round(rtts[-1], 3), "loss": round(100 * (count - len(rtts)) / count, 1)}


def latency_all(target):
    res = [ping_stats(f"fp-{n}", target) for n, _ in CLIENTS]
    ok = [r for r in res if "avg_ms" in r]
    return {"avg_ms": round(statistics.mean(r["avg_ms"] for r in ok), 3),
            "p95_ms": round(max(r["p95_ms"] for r in ok), 3), "loss_pct": max(r.get("loss", 0) for r in res)}


def latency_under_load(seconds, gw_target):
    """Pings from a phone while the other 11 devices download at full speed."""
    loaders = [c for c in CLIENTS if c[0] != "phone1"]
    procs = [bg(f"iperf3 -c {INET} -p {5200 + last} -t {seconds} -R", f"fp-{n}") for n, last in loaders]
    time.sleep(1.5)
    p = ping_stats("fp-phone1", gw_target, count=int((seconds - 2) / 0.1), interval=0.1)
    for pr in procs:
        pr.wait(timeout=seconds + 30)
    return p


def iptv_quality(seconds):
    """Two IPTV boxes pull 25 Mbit/s UDP streams while the 10 other devices download flat out."""
    others = [c for c in CLIENTS if not c[0].startswith("iptv")]
    procs = [bg(f"iperf3 -c {INET} -p {5200 + last} -t {seconds} -R", f"fp-{n}") for n, last in others]
    tv = [bg(f"iperf3 -c {INET} -p {5200 + last} -t {seconds} -u -b 25M -R -J", f"fp-{n}")
          for n, last in CLIENTS if n.startswith("iptv")]
    res = []
    for t in tv:
        try:
            j = json.loads(t.communicate(timeout=seconds + 30)[0])["end"]["sum"]
            res.append({"mbps": round(j["bits_per_second"] / 1e6, 1), "loss_pct": round(j["lost_percent"], 2),
                        "jitter_ms": round(j["jitter_ms"], 3)})
        except Exception as exc:
            res.append({"error": str(exc)})
    for pr in procs:
        pr.wait(timeout=seconds + 30)
    return res


def dns_test(tmp):
    """dnsmasq on the mini PC stands in for AdGuard Home's cache; a fake upstream answers after 20 ms."""
    up = ("import socket,time\ns=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); s.bind(('0.0.0.0',53))\n"
          "while True:\n d,a=s.recvfrom(512); time.sleep(0.02)\n"
          " q=d[12:]; q=q[:q.index(b'\\x00')+5]\n r=d[:2]+b'\\x81\\x80'+d[4:6]+b'\\x00\\x01\\x00\\x00\\x00\\x00'+q+b'\\xc0\\x0c\\x00\\x01\\x00\\x01\\x00\\x00\\x01\\x2c\\x00\\x04\\xcb\\x00\\x71\\x02'\n"
          " s.sendto(r,a)")
    (tmp / "up.py").write_text(up)
    upstream = bg(f"python3 {tmp}/up.py", "fp-inet")
    cache = bg(f"dnsmasq -k --no-resolv --server={INET} --cache-size=10000 --listen-address=192.168.1.53 "
               f"--bind-interfaces --no-hosts --pid-file={tmp}/dm.pid --user=root", "fp-fw")
    time.sleep(1)
    uncached, cached = [], []
    for i in range(30):
        name = f"site{i}.example"
        for bucket in (uncached, cached):
            r = sh(f"dig +tries=1 +time=2 @{INET} {name} A", ns="fp-phone2", check=False)   # redirected to the mini PC
            for line in r.stdout.splitlines():
                if "Query time:" in line:
                    bucket.append(int(line.split(":")[1].split()[0]))
    upstream.kill(); cache.kill()
    med = lambda v: statistics.median(v) if v else None  # noqa: E731
    return {"uncached_median_ms": med(uncached), "cached_median_ms": med(cached), "samples": len(cached),
            "note": "Uncached includes a simulated 20 ms upstream resolver. dig reports whole milliseconds."}


def forwarding_cost(seconds, mode):
    """Remove all shapers and measure raw forwarding through the mini PC namespace: ruleset vs NAT only."""
    for dev, ns in (("enp2s0", "fp-fw"), ("enp1s0", "fp-fw"), ("fhfw", None), ("lan2", "fp-rtr"), ("wan", "fp-rtr"),
                    ("eth0", "fp-inet")):
        sh(f"tc qdisc del dev {dev} root", ns=ns, check=False)
    one = [CLIENTS[0]]
    with_rules = iperf_all(seconds, "down", one)[0]
    rules = sh("nft list ruleset", ns="fp-fw").stdout
    sh("nft flush ruleset", ns="fp-fw")
    if mode == "gateway":
        nft_nat("fp-fw", "enp1s0")
    else:
        nft_nat("fp-fw", "enp2s0", "ip daddr != 192.168.1.0/24 ")
    without = iperf_all(seconds, "down", one)[0]
    sh("nft flush ruleset", ns="fp-fw")
    Path("/tmp/fp-rules.nft").write_text(rules)
    sh("nft -f /tmp/fp-rules.nft", ns="fp-fw")
    return {"with_firewall_mbps": with_rules, "nat_only_mbps": without,
            "overhead_pct": round(100 * (without - with_rules) / without, 1) if without else None,
            "note": "Single flow, unshaped, on the test machine's CPU (not the mini PC)."}


def run(isp, seconds, tmp):
    mode = ARGS.mode
    print(f"\n=== {mode} mode, ISP line {isp} Mbit/s, mini PC ports {ARGS.port} Mbit/s, 12 devices ===")
    build(isp, ARGS.port, mode)
    res = {"mode": mode, "isp_mbps": isp, "port_mbps": ARGS.port}
    # ---- baseline: straight to the router
    set_gateway("192.168.1.1")
    time.sleep(0.5)
    b = {"down": iperf_all(seconds, "down")[0], "up": iperf_all(seconds, "up")[0], "both": iperf_all(seconds, "both")[0],
         "latency_idle": latency_all(INET), "latency_loaded": latency_under_load(seconds, INET)}
    print("  baseline (no mini PC):", json.dumps(b))
    res["baseline"] = b
    # ---- through the mini PC with the real ruleset
    env_text = (f"FF_MODE={mode}\nFF_LAN_IF=enp2s0\nFF_WAN_IF=enp1s0\nFF_HOST_IP=192.168.1.53\n"
                "FF_LAN_CIDR=192.168.1.0/24\nFF_FAIL_MODE=closed\nFF_MGMT_ACCESS=lan\n")
    (tmp / "firewall.env").write_text(env_text)
    (tmp / "state").mkdir(exist_ok=True)
    for f in (tmp / "state").glob("*"):
        f.unlink()
    env = dict(os.environ, FF_CONFIG=str(tmp / "firewall.env"), FF_STATE_DIR=str(tmp / "state"),
               FF_POLICYD_SOCK=str(tmp / "p.sock"), FF_DHCP_HOSTS=str(tmp / "dh"), FF_NFT_BIN=shutil.which("nft"))
    pd = subprocess.Popen(["ip", "netns", "exec", "fp-fw", sys.executable, str(ROOT / "policyd/ff_policyd.py"), "serve"],
                          env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(50):
        if (tmp / "p.sock").exists():
            break
        time.sleep(0.1)
    time.sleep(0.3)
    cli = PolicydClient(tmp / "p.sock")
    state = {"protected": [{"ip": "192.168.1.21"}],
             "accounting": [{"ip": f"192.168.1.{last}"} for _, last in CLIENTS],
             "port_blocks": [{"ip": "192.168.1.41", "tag": "steam", "rules": [{"proto": "udp", "ports": "27015-27050"}]},
                             {"ip": "192.168.1.42", "tag": "vpn", "rules": [{"proto": "udp", "ports": "1194"}, {"proto": "udp", "ports": "51820"}]}],
             "blocked": [{"ip": "192.168.1.250"}]}
    assert cli.apply(state)["ok"]
    set_gateway("192.168.1.53")
    time.sleep(0.5)
    f = {"down": iperf_all(seconds, "down")[0], "up": iperf_all(seconds, "up")[0], "both": iperf_all(seconds, "both")[0],
         "latency_idle": latency_all(INET), "latency_loaded": latency_under_load(seconds, INET),
         "latency_to_minipc_idle": latency_all("192.168.1.53")}
    f["iptv"] = iptv_quality(seconds)
    f["counted_mb"] = round(sum(v for k, v in cli.counters()["counters"].items() if k[:3] in ("up ", "dn ")) / 1e6, 1)
    print("  through mini PC :", json.dumps(f))
    res["through_minipc"] = f
    if isp == max(ARGS.isp):
        res["dns"] = dns_test(tmp)
        print("  DNS             :", json.dumps(res["dns"]))
        res["forwarding_cost"] = forwarding_cost(seconds, mode)
        print("  ruleset cost    :", json.dumps(res["forwarding_cost"]))
    pd.terminate()
    return res


def main():
    global ARGS
    ap = argparse.ArgumentParser()
    ap.add_argument("--isp", default="1000,2500", type=lambda s: [int(x) for x in s.split(",")])
    ap.add_argument("--port", type=int, default=2500, help="mini PC port speed in Mbit/s (2.5G ports: 2500)")
    ap.add_argument("--mode", choices=("gateway", "single"), default="gateway")
    ap.add_argument("--seconds", type=int, default=8)
    ap.add_argument("--out", default="")
    ARGS = ap.parse_args()
    if os.geteuid() != 0:
        sys.exit("run as root")
    for tool in ("iperf3", "ping", "nft", "tc", "dig", "dnsmasq"):
        if not shutil.which(tool):
            sys.exit(f"missing tool: {tool}")
    tmp = Path(tempfile.mkdtemp(prefix="ff-perf-"))
    cpu = next((ln.split(":", 1)[1].strip() for ln in open("/proc/cpuinfo") if ln.startswith("model name")), "?")
    results = {"date": time.strftime("%Y-%m-%d %H:%M"), "cpu": os.cpu_count(), "cpu_model": cpu,
               "mode": ARGS.mode, "port_mbps": ARGS.port, "runs": []}
    try:
        for isp in ARGS.isp:
            results["runs"].append(run(isp, ARGS.seconds, tmp))
    finally:
        cleanup()
    if ARGS.out:
        Path(ARGS.out).write_text(json.dumps(results, indent=1))
    print("\nDone.")


if __name__ == "__main__":
    main()
