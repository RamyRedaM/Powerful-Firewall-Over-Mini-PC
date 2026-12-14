# Operations

## Services

```bash
sudo ff-status                         # one-screen summary
systemctl status ff-policyd ff-web AdGuardHome dnsmasq caddy ff-kiosk
journalctl -u ff-web -f                # dashboard / scheduler log
journalctl -u ff-policyd -f            # firewall apply log
sudo nft list table inet ff            # live ruleset
```

## Files

| Path | What |
|---|---|
| `/etc/family-firewall/firewall.env` | Settings chosen at install |
| `/var/lib/family-firewall/ff.db` | Database |
| `/var/lib/family-firewall/backups/` | Nightly and manual backups |
| `/var/lib/family-firewall/policyd/` | Desired state, current and last-good ruleset, counters |
| `/var/lib/family-firewall/dhcp-hosts` | DHCP reservations (managed) |
| `/etc/dnsmasq.d/family-firewall.conf` | DHCP settings |
| `/etc/caddy/Caddyfile` | HTTPS proxy |
| `/opt/AdGuardHome/` | AdGuard Home |

## Changing settings after install

Edit `/etc/family-firewall/firewall.env`, then re-run `sudo ./installer/install.sh` (keeps data). To change the mini PC's IP, also run `sudo ff-cutover ip` again.

## Measuring throughput (do this before relying on it)

On a wired computer behind the mini PC:

```bash
# on another machine outside (or use a public iperf3 server)
iperf3 -s
# on the client behind the mini PC
iperf3 -c <server> -t 30        # upload
iperf3 -c <server> -t 30 -R     # download
```

Watch the CPU temperature and clock during the test (`sudo ff-status`, or `watch -n1 sensors` after `sudo apt install lm-sensors`). Expected ballpark: in gateway mode the mini PC is not the limit; you should see your plan's full speed in each direction, also both at once. In single-port mode download + upload combined is capped by the one port. Check that both ports linked at 2.5 Gb/s (**System health > Network interfaces**, or `ethtool enp1s0`). Simulation results for 12 devices: [performance.md](performance.md). Your numbers depend on your ISP, cables, access point and traffic mix.

## Policy timing

- Changes from the dashboard are pushed immediately (typically under 1 second).
- Schedules are checked every 15 seconds.
- DNS-based blocks take effect when the device's DNS cache expires (AdGuard answers blocked names with a 10 second TTL); apps with open connections may keep working until they reconnect. Full-device blocks cut open connections immediately.

## Clock

Schedules need the correct time. The mini PC has a battery-backed real-time clock and synchronises over the internet (systemd-timesyncd). If the clock is not synchronised, the scheduler freezes at the last applied state and raises a critical alert instead of guessing.

## Disk usage

About 40 MB of database for 30 devices at default retention, plus AdGuard's query log (7 days, typically 50 to 200 MB). Alerts at 90% disk use.
