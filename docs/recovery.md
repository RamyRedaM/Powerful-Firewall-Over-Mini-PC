# Recovery

Keep this page printed near the router.

## The internet is down for everyone

1. Look at the status screen: which indicator is red (Firewall, DNS filter, DHCP)?
2. Sign in at https://192.168.1.53 > System health. Try **Re-apply all rules**, then **Roll back to last good ruleset**.
3. If the dashboard does not open, on the mini PC (keyboard + screen, or `ssh youruser@192.168.1.53`):
   ```bash
   sudo ff-status
   sudo ff-recover open        # base rules, everyone online, no restrictions
   ```
   Then investigate with `journalctl -u ff-web -u ff-policyd -n 200`. Start the dashboard again with `sudo systemctl start ff-web`.
4. If DNS is the problem (`AdGuardHome` not active): `sudo systemctl restart AdGuardHome`.
5. If DHCP is the problem: `sudo systemctl restart dnsmasq`.

## The mini PC does not boot or is broken

**Gateway mode:** unplug the access point's cable from the mini PC's LAN port and plug it into a LAN port of the ISP router. Either switch the access point back to router mode, or turn the ISP router's Wi-Fi back on. Devices recover after reconnecting Wi-Fi.

**Single-port mode:** on the router, **turn its DHCP server back on**. Devices recover after reconnecting Wi-Fi.

Then fix the mini PC at leisure. If the screen stays black, check the BIOS boot order (the SSD first) and that the power brick's light is on.

## I locked myself out

- Forgot the dashboard password: `sudo ff-reset-password` (back to `Firewall`, two-step removed).
- Paused my own device: impossible if it is a protected admin device. Otherwise sign in from another device, or use `sudo ff-recover open`.
- Set `FF_MGMT_ACCESS=admins` and lost the admin device: keyboard on the mini PC, edit `/etc/family-firewall/firewall.env` to `FF_MGMT_ACCESS=lan`, `sudo systemctl restart ff-policyd`.

## Recovery commands

| Command | Effect |
|---|---|
| `sudo ff-recover open` | Base ruleset, internet for everyone, dashboard stopped |
| `sudo ff-recover closed` | Lockdown ruleset, no device gets internet, mini PC still reachable |
| `sudo ff-recover flush` | Removes the firewall table completely |
| `sudo ff-recover dhcp-off` | Stops the mini PC's DHCP (turn the router's back on) |
| `sudo ff-cutover undo-dhcp` | Same as above, from the cutover tool |
| `sudo /opt/family-firewall/installer/rollback-network.sh` | Restore the network settings saved before cutover |

## Tested failure behaviour

| Failure | Behaviour |
|---|---|
| Mini PC reboot / power cut | `ff-policyd` loads the saved policy before the network comes up; the scheduler converges within 15 s |
| Saved policy unreadable and no last-good | Fail mode: **closed** loads lockdown (clients offline, mini PC reachable); **open** loads base rules |
| Invalid rule update | Rejected before touching the kernel; previous rules stay |
| ff-web crash | systemd restarts it; kernel rules stay as last applied |
| ff-policyd crash | systemd restarts it; kernel rules stay loaded meanwhile |
| AdGuard Home down | DNS fails for clients (critical alert). `sudo systemctl restart AdGuardHome` |
| dnsmasq down | Existing leases keep working until they expire (12 h); critical alert |
| WAN cable unplugged | Alert "Internet connection lost"; status screen turns red |
| LAN cable unplugged | Everything behind the mini PC offline; status screen still shows status |
| A port drops or links at 100 Mb/s | Alert "port connected at only 100 Mb/s"; replace the cable; `sudo ff-status` shows both ports' speed |
| Second port missing after a kernel update | Internet down in gateway mode; `sudo ./installer/preflight.sh` shows the port and driver; on Debian reinstall `firmware-realtek` |
| SSD full | Alert at 90%; retention cleanup runs every 6 h |
| Database corrupted | Stop ff-web, move `ff.db` aside, start ff-web (fresh DB, default password), then `sudo ff-restore` the latest backup |
| Clock not synchronised | Scheduler freezes at last applied state and alerts |
