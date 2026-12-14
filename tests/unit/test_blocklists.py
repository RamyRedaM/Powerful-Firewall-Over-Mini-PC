"""Block lists merged from EspHOLE and Smart PieHOLE (blocklists/ folder)."""
import json
from pathlib import Path

from backend.app import blocklists as bl

ROOT = Path(__file__).resolve().parents[2]


def test_sources_file_is_valid_and_merged_from_both_projects():
    raw = json.loads((ROOT / "blocklists/sources.json").read_text())
    lists = raw["lists"]
    ids = [x["id"] for x in lists]
    assert len(ids) == len(set(ids))
    assert all(x["url"].startswith("https://") for x in lists)
    origins = {o for x in lists for o in x["from"]}
    assert {"EspHOLE", "Smart PieHOLE", "Family Firewall"} <= origins
    urls = {x["url"] for x in lists}
    # every list of both projects is present (HaGeZi in its AdGuard-friendly Adblock edition)
    for u in ("StevenBlack/hosts/master/hosts", "adaway.org/hosts.txt", "pgl.yoyo.org/adservers",
              "kboghdady/youTube_ads_4_pi-hole", "Perflyst/PiHoleBlocklist/master/SmartTV.txt",
              "hagezi/dns-blocklists/main/adblock/pro.txt", "hagezi/dns-blocklists/main/adblock/doh.txt",
              "GoodbyeAds-YouTube"):
        assert any(u in x for x in urls), u
    assert bl.sources()["update_interval_hours"] == 24


def test_allowlist_and_canaries_from_the_projects(tmp_path):
    allow = bl.allowlist(local=tmp_path / "none.txt")
    for d in ("whatsapp.net", "login.microsoftonline.com", "s.youtube.com", "uaepass.ae", "etisalat.ae"):
        assert d in allow
    assert bl.canaries() == ["use-application-dns.net", "mask.icloud.com", "mask-h2.icloud.com"]


def test_local_allowlist_is_merged_and_validated(tmp_path):
    loc = tmp_path / "allow.local.txt"
    loc.write_text("school.example.org  # homework\nNot A Domain!\n\nwhatsapp.net\n")
    allow = bl.allowlist(local=loc)
    assert "school.example.org" in allow and allow.count("whatsapp.net") == 1
    assert not any(" " in d or "!" in d for d in allow)


def test_overrides_switch_lists():
    want = {x["id"]: x["enabled"] for x in bl.desired({"youtube-ads": False, "goodbyeads-youtube": True})}
    assert want["youtube-ads"] is False and want["goodbyeads-youtube"] is True and want["stevenblack"] is True


def test_allowlist_never_beats_a_parents_block():
    rules = bl.base_rules({"192.168.1.60": {"whatsapp.net"}, "192.168.1.61": {"tiktok.com"},
                           "192.168.1.62": {"web.whatsapp.net"}})
    assert "@@||whatsapp.net^$client=~192.168.1.60|~192.168.1.62" in rules
    assert "@@||s.youtube.com^" in rules             # nobody blocks it: plain allow for everyone
    assert "||use-application-dns.net^$dnsrewrite=NXDOMAIN;;" in rules
    assert not any("$important" in r for r in rules if r.startswith("@@"))   # never overrides $important blocks


def test_service_domains_from_adguard_rules():
    sd = bl.service_domains([{"id": "whatsapp", "rules": ["||whatsapp.net^", "||whatsapp.com^", "||wa.me^"]},
                             {"id": "x", "rules": ["/regex/"]}])
    assert sd == {"whatsapp": ["whatsapp.net", "whatsapp.com", "wa.me"], "x": []}
