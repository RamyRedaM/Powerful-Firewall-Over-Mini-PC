#!/usr/bin/env python3
"""Configure AdGuard Home for Family Firewall through its own API.

First run: completes AdGuard Home's setup wizard (web UI on 127.0.0.1:3000,
DNS on port 53, an API account whose password lives in firewall.env).
Every run: sets upstream DNS, privacy-friendly retention, Safe Browsing and
the ad / tracker block lists from blocklists/sources.json (merged from the
EspHOLE and Smart PieHOLE projects). Safe to run again.

    ff_adguard_setup.py --config /etc/family-firewall/firewall.env            full setup
    ff_adguard_setup.py --config ... --lists-only                             only the block lists
    ff_adguard_setup.py --config ... --status                                 show loaded lists
    ff_adguard_setup.py --config ... --refresh                                download every list again
"""
import argparse
import base64
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backend.app import blocklists  # noqa: E402

UPSTREAMS = ["https://dns.quad9.net/dns-query", "https://cloudflare-dns.com/dns-query"]
BOOTSTRAP = ["9.9.9.9", "1.1.1.1", "149.112.112.112"]
def load_env(path):
    env = {}
    for line in open(path):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            env[k] = v.strip().strip('"')
    return env


def call(base, method, path, body=None, auth=None, timeout=15):
    # AdGuard Home 1.0 answers 415 to a JSON content type with an empty body: only send it with a body
    req = urllib.request.Request(f"{base}/control/{path}", method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Content-Type": "application/json"} if body is not None else {})
    if auth:
        req.add_header("Authorization", "Basic " + base64.b64encode(f"{auth[0]}:{auth[1]}".encode()).decode())
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read()
        try:
            return json.loads(raw) if raw else {}
        except ValueError:
            return {}


def configure_dns(base, auth):
    dns = call(base, "GET", "dns_info", auth=auth)
    dns.update({"upstream_dns": UPSTREAMS, "bootstrap_dns": BOOTSTRAP, "upstream_mode": "load_balance",
                "blocked_response_ttl": 10, "cache_size": 4194304, "cache_optimistic": True, "ratelimit": 0,
                "blocking_mode": "default", "dnssec_enabled": True})
    for k in ("default_local_ptr_upstreams",):
        dns.pop(k, None)
    call(base, "POST", "dns_config", dns, auth=auth)
    # Privacy-friendly defaults: 7 days of query log, 30 days of statistics
    try:
        call(base, "PUT", "querylog/config/update", {"enabled": True, "interval": 7 * 86400 * 1000,
                                                     "anonymize_client_ip": False, "ignored": []}, auth=auth)
        call(base, "PUT", "stats/config/update", {"enabled": True, "interval": 30 * 86400 * 1000, "ignored": []}, auth=auth)
    except urllib.error.HTTPError:
        print("    note: could not set log retention through the API; set it in AdGuard Home settings")
    call(base, "POST", "safebrowsing/enable", auth=auth)


def sync_lists(base, auth):
    """Add the enabled lists of blocklists/sources.json; switch configured lists on or off to match.
    Dashboard switches win: they are stored by ff-web and re-applied by it within 15 minutes."""
    src = blocklists.sources()
    have = {f["url"]: f for f in (call(base, "GET", "filtering/status", auth=auth).get("filters") or [])}
    for s in src["lists"]:
        cur = have.get(s["url"])
        try:
            if cur is None and s["enabled"]:
                print(f"    adding block list: {s['name']} (downloading)")
                call(base, "POST", "filtering/add_url", {"name": s["name"], "url": s["url"], "whitelist": False},
                     auth=auth, timeout=180)
            elif cur is not None and bool(cur.get("enabled")) != s["enabled"]:
                call(base, "POST", "filtering/set_url", {"url": s["url"], "whitelist": False, "data": {
                    "name": cur.get("name") or s["name"], "url": s["url"], "enabled": s["enabled"]}}, auth=auth, timeout=180)
                print(f"    {'switched on' if s['enabled'] else 'switched off'}: {s['name']}")
        except (urllib.error.HTTPError, urllib.error.URLError, OSError) as exc:
            print(f"    could not load {s['name']}: {exc}. It is retried by the dashboard every 15 minutes")
    call(base, "POST", "filtering/config", {"enabled": True, "interval": src["update_interval_hours"]}, auth=auth)
    n = sum(1 for s in src["lists"] if s["enabled"])
    print(f"    {n} block lists enabled (blocklists/sources.json), refreshed every {src['update_interval_hours']} h")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="/etc/family-firewall/firewall.env")
    ap.add_argument("--lists-only", action="store_true", help="only add / switch the block lists")
    ap.add_argument("--status", action="store_true", help="print the loaded block lists")
    ap.add_argument("--refresh", action="store_true", help="download every enabled list again now")
    a = ap.parse_args()
    env = load_env(a.config)
    base = env.get("FF_ADGUARD_URL", "http://127.0.0.1:3000").rstrip("/")
    user, pw = env.get("FF_ADGUARD_USER", "ffadmin"), env["FF_ADGUARD_PASS"]

    for _ in range(30):
        try:
            urllib.request.urlopen(base, timeout=2)
            break
        except urllib.error.HTTPError:
            break
        except Exception:
            time.sleep(1)

    try:
        call(base, "GET", "install/get_addresses")
        unconfigured = True
    except Exception:
        unconfigured = False
    if unconfigured:
        print("    completing AdGuard Home first-run setup")
        call(base, "POST", "install/configure", {
            "web": {"ip": "127.0.0.1", "port": 3000, "status": "", "can_autofix": False},
            "dns": {"ip": "0.0.0.0", "port": 53, "status": "", "can_autofix": False},
            "username": user, "password": pw})
        time.sleep(4)

    auth = (user, pw)
    try:
        call(base, "GET", "status", auth=auth)
    except urllib.error.HTTPError as exc:
        sys.exit(f"AdGuard Home rejected the API account ({exc.code}). If AdGuard was set up before, put its admin "
                 f"user/password into FF_ADGUARD_USER / FF_ADGUARD_PASS in {a.config} and run this again.")

    if a.status:
        st = call(base, "GET", "filtering/status", auth=auth)
        total = 0
        for f in st.get("filters") or []:
            total += f.get("rules_count", 0) if f.get("enabled") else 0
            print(f"  {'on ' if f.get('enabled') else 'off'} {f.get('rules_count', 0):>8} rules  "
                  f"{(f.get('last_updated') or 'never')[:16]}  {f.get('name')}")
        print(f"  total active rules: {total}, refreshed every {st.get('interval')} h")
        return
    if a.refresh:
        print("  downloading every enabled list again (can take a few minutes)...")
        r = call(base, "POST", "filtering/refresh", {"whitelist": False}, auth=auth, timeout=300)
        print(f"  done: {r.get('updated', 0)} list(s) changed")
        return
    if not a.lists_only:
        configure_dns(base, auth)
    sync_lists(base, auth)
    if not a.lists_only:
        print("    AdGuard Home configured (DNS on :53, UI on 127.0.0.1:3000)")


if __name__ == "__main__":
    main()
