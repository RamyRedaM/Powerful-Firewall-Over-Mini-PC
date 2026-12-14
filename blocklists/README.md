# Block lists

The ad, tracker and bypass blocking of the Mini PC Family Firewall, merged from Ramy Reda's two earlier ad blockers:

- **EspHOLE** (ESP32-S3): https://github.com/RamyRedaM/EspHOLE-using-ESP32-only (`firmware/esphole_s3/config.h`)
- **Smart PieHOLE** (Raspberry Pi 5): https://github.com/RamyRedaM/Adaptive-Smart-PieHOLE-with-Full-Admin-control (`config/piehole.toml`, `piehole/services.py`)

| File | What it does | Applied by |
|---|---|---|
| [sources.json](sources.json) | The block lists AdGuard Home downloads and refreshes every 24 hours | `scripts/ff_adguard_setup.py` (installer and `sudo ff-blocklists sync`) |
| [allowlist.txt](allowlist.txt) | Domains the block lists must never block | ff-web, on every DNS filter sync |
| [bypass-canaries.txt](bypass-canaries.txt) | Answered with NXDOMAIN so Firefox turns off its own DNS-over-HTTPS and Apple devices turn off iCloud Private Relay | ff-web, on every DNS filter sync |

## The lists

| List | From | On by default |
|---|---|---|
| HaGeZi Multi PRO | EspHOLE, Smart PieHOLE | yes |
| StevenBlack unified hosts | EspHOLE, Smart PieHOLE | yes |
| AdAway hosts | Smart PieHOLE | yes |
| Peter Lowe's ad server list | Smart PieHOLE | yes |
| YouTube ad servers (kboghdady) | EspHOLE | yes (switch off if YouTube videos fail) |
| Smart TV ads (Perflyst) | EspHOLE | yes |
| HaGeZi encrypted DNS (DoH) | EspHOLE | yes |
| AdGuard DNS filter | Family Firewall | yes |
| HaGeZi DNS / VPN / TOR / proxy bypass | Family Firewall | yes |
| Phishing URL Blocklist | Family Firewall | yes |
| GoodbyeAds YouTube | EspHOLE (optional there too) | no |

**Format note.** EspHOLE uses HaGeZi's *wildcard domains* files, where each line also covers subdomains because EspHOLE's own matcher works that way. AdGuard Home treats a plain domain line as that exact name only, so this project uses HaGeZi's **Adblock** edition of the same lists (`||domain^`), which blocks subdomains in AdGuard Home. Hosts files (StevenBlack, AdAway, Peter Lowe) are used as they are, exactly as in Pi-hole.

## Changing them

```bash
sudo nano /opt/family-firewall/blocklists/sources.json   # "enabled": true / false, or add a list
sudo ff-blocklists sync                                  # apply to AdGuard Home
sudo ff-blocklists status                                # what is loaded, rule counts, last update
sudo ff-blocklists update                                # download every list again now
```

Or in the dashboard: **Content filtering > Ad and tracker block lists**: switch a list on or off, or **Update lists now**.

Copies in `/opt/family-firewall` are replaced when you upgrade. Keep local changes in the repository folder you install from (then re-run the installer), or use `/etc/family-firewall/allowlist.local.txt` for extra allowed domains.

## Not carried over

Smart PieHOLE's self-learning classifier (it scored unknown domains and auto-blocked likely ad domains) is not part of this firewall. AdGuard Home's maintained lists, refreshed daily, cover the same ground with fewer false positives; per-device app and category rules cover the parental side.
