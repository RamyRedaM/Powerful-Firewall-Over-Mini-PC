"""Ad / tracker block lists, allowlist and bypass canaries (blocklists/ folder).

Merged from the EspHOLE and Smart PieHOLE projects. Used by:
  * scripts/ff_adguard_setup.py  (installer, `ff-blocklists sync`): adds the lists to AdGuard Home
  * runtime.sync_adguard         : allowlist and canary rules, on every DNS filter sync
  * runtime.sync_blocklists      : keeps AdGuard Home's lists matching sources.json + dashboard switches
  * the /api/blocklists endpoints
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DIR = ROOT / "blocklists"
LOCAL_ALLOW = Path("/etc/family-firewall/allowlist.local.txt")
DOMAIN_RE = re.compile(r"^(?=.{3,253}$)(?!-)[a-z0-9-]{1,63}(?:\.(?!-)[a-z0-9-]{1,63})+$")

_cache: dict[str, tuple[float, object]] = {}


def _read(path: Path, parse):
    try:
        mt = path.stat().st_mtime
    except OSError:
        return parse("")
    hit = _cache.get(str(path))
    if hit and hit[0] == mt:
        return hit[1]
    val = parse(path.read_text(encoding="utf-8"))
    _cache[str(path)] = (mt, val)
    return val


def parse_domains(text: str) -> list[str]:
    out = []
    for line in text.splitlines():
        d = line.split("#", 1)[0].strip().lower().rstrip(".")
        if d and DOMAIN_RE.match(d) and d not in out:
            out.append(d)
    return out


def sources(base: Path = DIR) -> dict:
    def parse(t):
        if not t:
            return {"update_interval_hours": 24, "lists": []}
        data = json.loads(t)
        seen, lists = set(), []
        for item in data.get("lists", []):
            if not all(k in item for k in ("id", "name", "url")) or item["id"] in seen:
                continue
            if not str(item["url"]).startswith("https://"):
                continue
            seen.add(item["id"])
            lists.append({"enabled": True, "from": [], "note": "", "format": "", **item})
        return {"update_interval_hours": int(data.get("update_interval_hours", 24)), "lists": lists}
    return _read(base / "sources.json", parse)


def allowlist(base: Path = DIR, local: Path = LOCAL_ALLOW) -> list[str]:
    out = list(_read(base / "allowlist.txt", parse_domains))
    for d in _read(local, parse_domains):
        if d not in out:
            out.append(d)
    return out


def canaries(base: Path = DIR) -> list[str]:
    return list(_read(base / "bypass-canaries.txt", parse_domains))


def desired(overrides: dict | None = None, base: Path = DIR) -> list[dict]:
    """sources.json with the dashboard's on/off switches applied."""
    overrides = overrides or {}
    return [{**s, "enabled": bool(overrides.get(s["id"], s["enabled"]))} for s in sources(base)["lists"]]


def covers(rule_domain: str, domain: str) -> bool:
    """True when blocking rule_domain (and its subdomains) touches domain or the other way round."""
    return domain == rule_domain or domain.endswith("." + rule_domain) or rule_domain.endswith("." + domain)


_RULE_DOM = re.compile(r"^\|\|([a-z0-9.-]+)\^")


def service_domains(services: list[dict]) -> dict[str, list[str]]:
    """AdGuard blocked-service id -> the domains its rules block (from /control/blocked_services/all)."""
    out = {}
    for s in services or []:
        doms = []
        for r in s.get("rules") or []:
            m = _RULE_DOM.match(r.lower())
            if m:
                doms.append(m.group(1))
        out[s.get("id")] = doms
    return out


def base_rules(blocked_by_device: dict[str, set[str]]) -> list[str]:
    """Allowlist and canary rules for AdGuard Home's custom rules.

    blocked_by_device maps a client IP to every domain the family's own rules block for it (domain rules,
    category domains and app/service domains). An allowlisted domain is excluded for those clients, so the
    allowlist only overrides the downloaded lists, never a parent's decision.
    """
    rules = ["! Block-list allowlist and bypass canaries (blocklists/ folder)"]
    for dom in allowlist():
        excl = sorted(ip for ip, doms in blocked_by_device.items() if any(covers(b, dom) for b in doms))
        rules.append(f"@@||{dom}^" + (f"$client={'|'.join('~' + ip for ip in excl)}" if excl else ""))
    for dom in canaries():
        rules.append(f"||{dom}^$dnsrewrite=NXDOMAIN;;")
    return rules
