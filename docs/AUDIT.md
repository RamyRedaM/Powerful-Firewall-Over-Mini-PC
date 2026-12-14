# Full system audit

Date: 14 December 2026. Scope: every function of the Mini PC Family Firewall: the 79 API routes, the 12 dashboard pages and their dialogs, the status screens, the policy engine, the firewall daemon, the DNS filter integration (including the new block lists from EspHOLE and Smart PieHOLE), the installer, cutover and recovery tools.

Environment: 2-core x86-64 cloud VM (kernel 6.18, nftables 1.0.9, no IPv6), Python 3.13, Google Chrome for the browser checks, and a **real AdGuard Home v1.0.2** (official release, checksum verified) for the DNS-filter checks. Not run on the mini PC hardware itself: see [What still needs the real hardware](#what-still-needs-the-real-hardware).

## Summary

| | |
|---|---|
| Problems found | **9** (2 high, 3 medium, 4 low) |
| Fixed in this release | **9 of 9** |
| Automated tests | 96 pytest (was 77), 48 real-kernel enforcement checks, 65-page/dialog browser sweep, real AdGuard Home checks |
| API routes covered by tests | **79 of 79** (was 28) |

## Findings

| # | Severity | Area | Problem | Fix |
|---|---|---|---|---|
| 1 | **High** | Installer / DNS filter | With the current AdGuard Home (v1.0.x), `ff_adguard_setup.py` stopped with **HTTP 415** at the Safe Browsing step: it sent a JSON content type with an empty body. Because the installer runs with `set -e`, a fresh install stopped at step 6/10. The Raspberry Pi edition has the same code. | Content type is only sent with a body (setup script and the dashboard's AdGuard client). Verified against AdGuard Home v1.0.2: setup completes |
| 2 | **High** | Sign-in | Until the default password was changed, anyone who signed in with the published `admin` / `Firewall` could change every rule (the dashboard only redirected to Settings; the server did not enforce it). A child on the Wi-Fi could do this between install and first sign-in. | The server now refuses every change except changing the password, setting up two-step sign-in and signing out, until the default password is changed. Test added |
| 3 | Medium | DNS filter | DNSSEC validation was never switched on: the setup sent `enable_dnssec`, but AdGuard Home's setting is `dnssec_enabled`. | Correct key; verified `dnssec_enabled: true` in AdGuard Home |
| 4 | Medium | Installer | The installer always downloaded AdGuard Home's *latest* release; a new major version (as with finding 1) can change its API and break installs without warning. | Pinned to the tested **v1.0.2**, still checksum-verified; `FF_ADGUARD_VERSION=latest` in `firewall.env` follows upstream |
| 5 | Medium | Reports / exports | Device names come from DHCP hostnames, which any device can choose. A device named like `=HYPERLINK(...)` was written as-is into the CSV exports, where Excel or LibreOffice runs it as a formula (CSV injection). | Cells starting with `= + - @`, tab or CR are prefixed with an apostrophe. Test added |
| 6 | Low | API docs | `/api/docs` and `/api/openapi.json` were readable on the LAN without signing in (the API layout only, no data). | Sign-in required (`/api/docs` redirects to the login page) |
| 7 | Low | Activity log | Five actions were not recorded in the admin activity log: deleting a domain rule (for example removing a parent's block), deleting a custom category, deleting a holiday, deleting a user (logged without the name) and saving a backup. | All recorded, with the old values |
| 8 | Low | API | `POST /api/custom-categories` returns the id as `custom:3`, but `DELETE` only accepted `3`. The dashboard worked around it; other API clients would fail. | `DELETE` accepts both forms |
| 9 | Low | Status screen | The kiosk page had no icon, so every load logged a 404 for `/favicon.ico`. | Icon added; `/favicon.ico` redirects to it |

### Found while adding the block lists (fixed before release)

- **A plain allowlist would re-open blocked apps.** Tested on the real AdGuard Home: an allowlist rule such as `@@||whatsapp.net^` overrides AdGuard's per-device *blocked services*, so a child whose parent blocked WhatsApp would have got it back. The allowlist is therefore scoped: for each allowlisted domain, the devices whose app, category or domain rules block it are excluded (`$client=~<ip>`). Verified: the child stays blocked, everyone else keeps the exception.
- **Format.** AdGuard Home treats a plain domain line as that exact name only, while EspHOLE's HaGeZi files are "wildcard" lists (each line also covers subdomains). The firewall uses HaGeZi's Adblock edition of the same lists, which AdGuard Home applies to subdomains.
- **Two list syncs at once** (the 15-minute job and a dashboard switch) could add the same list twice; a lock now serialises them.

## What was checked

### API (79 routes)

| Check | Result |
|---|---|
| Every route without a session | 401/403, except the login page, the status-screen page (its data stays local-only) and the favicon |
| Every state-changing route without the CSRF token | 403 |
| Every admin route as a viewer | 403 |
| Every route driven once with valid input, and its effect checked (`tests/integration/test_functions.py`, `test_api.py`) | 79 / 79 pass |
| Invalid input (bad MAC, IP outside the LAN, the mini PC's own IP, duplicate user, injection strings) | Rejected with 4xx |
| Protected admin device cannot be paused or blocked; last administrator cannot be deleted; own account cannot be deleted | Enforced |
| Login rate limit (5 failures / 5 minutes), scrypt password hashes, session idle 30 min / absolute 12 h, HttpOnly + SameSite=Strict cookie | Confirmed |
| Backups exclude two-step sign-in secrets; restore never overwrites an existing user's password | Confirmed |

### Dashboard (browser sweep, `tests/ui/ui_audit.py`)

12 pages, every device page, 16 dialogs, viewer view of all 12 pages, phone layout of all 12 pages, status screen: **65 checks, 0 JavaScript errors, 0 console errors, 0 server errors**. Viewers see no admin controls. No page scrolls sideways on a 390 px phone. All values are escaped by the page templating (no path for a device name to inject HTML).

### Policy engine

Precedence (protected > lockdown > device > group > whole network > unknown-device default), overrides beating rules within a level, block beating allow at equal priority, overnight and multi-window schedules, holidays, DST, expiry and next-change prediction: covered by the existing unit tests (all pass) and reviewed line by line. No defect found.

### Firewall daemon and kernel rules

48 / 48 real-kernel checks in network namespaces, with the firewall using the mini PC's port names, in single-port and gateway modes: blocking by IP and MAC, DNS redirect, DoT refused, nothing on the mini PC reachable from the WAN side, per-device ports, lockdown sparing admin devices, counters, restart persistence, atomic updates, rollback, fail-closed boot, unprivileged callers refused.

### DNS filter (real AdGuard Home v1.0.2)

Setup wizard, upstreams, DNSSEC, cache, log retention (7 days queries, 30 days statistics), Safe Browsing, adding / switching / refreshing lists, per-device clients with blocked services, custom rules, statistics and query log fields used by the dashboard: all verified against the real API. Rule behaviour checked with AdGuard Home's own `check_host`:

| Query | Device | Result |
|---|---|---|
| `ads.example.com` (on a block list) | any | Blocked by the list |
| `tracker.example.org` (hosts-format list) | any | Blocked by the list |
| `whatsapp.net` (on a list and allowlisted) | not restricted | Allowed (allowlist) |
| `whatsapp.net` | child with WhatsApp blocked | **Blocked** (allowlist excluded for that device) |
| `use-application-dns.net`, `mask.icloud.com` | any | NXDOMAIN (bypass signal) |
| `uaepass.ae` | any | Allowed (allowlist) |

### Installer, cutover and tools

`bash -n` and shellcheck on every script (style warnings only); cutover script generated and syntax-checked for NetworkManager, ifupdown and netplan in both modes; ifupdown hand-over unit tested; text status screen run against the demo service; `ff_adguard_setup.py` run end to end against AdGuard Home.

## What still needs the real hardware

These cannot be checked in a VM; run them on the mini PC after cutover (also listed in [testing.md](testing.md)):

1. `sudo python3 tests/netns/enforcement_test.py` (adds the IPv6 check; this VM has IPv6 disabled).
2. The installer itself on Debian 13 (it changes system services, so it was reviewed and its parts tested, not run end to end here).
3. Block-list downloads: this VM has no direct internet for AdGuard Home's own DNS, so lists were served locally for the tests. On the mini PC, `sudo ff-blocklists status` should show all 10 lists with rule counts after install. Three list hosts (adaway.org, pgl.yoyo.org, adguardteam.github.io) could not be reached from this VM at all; the same URLs are used by Smart PieHOLE and the firewall's earlier releases.
4. `iperf3` throughput through both 2.5G ports.

## Re-running the audit

```bash
pip install -r requirements-dev.txt playwright
python -m pytest                                                  # 96 tests, includes every API route
sudo python3 tests/netns/enforcement_test.py                      # kernel enforcement
FF_DEMO=1 FF_DB=/tmp/ff-ui.db FF_CONFIG=/nonexistent python -m backend.app.main &
python tests/ui/ui_audit.py http://127.0.0.1:8080                 # browser sweep (FF_CHROME=/path/to/chrome if needed)
```
