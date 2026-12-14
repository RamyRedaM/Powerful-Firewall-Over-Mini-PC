# Changelog

## 1.0.0-minipc (2026-12-14)
Mini PC edition, ported from the Raspberry Pi 5 edition 1.0.0 for an x86-64 mini PC with two 2.5G ports
(reference: origimagic C4 Air, Ryzen 5 3500U, 8 GB, 256 GB SSD).
- Gateway mode is the default: both built-in 2.5G ports, no USB adapter
- Installer for Debian 12/13 and Ubuntu Server 24.04 (amd64): AdGuard Home amd64 build (checksum verified),
  Realtek / AMD GPU firmware on Debian, frees port 53 from systemd-resolved on Ubuntu, turns off ufw / firewalld
- Port detection in the installer (the port cabled to the router today is suggested as WAN); `ff-cutover blink`
- Cutover hands the ports from ifupdown (Debian netinst) or netplan (Ubuntu) to NetworkManager, with the
  same 5-minute automatic rollback, now restoring ifupdown and netplan files too; cutover log file
- `ff-nic-tune` at boot: fq_codel, Energy Efficient Ethernet off, larger NIC rings
- Wi-Fi and Bluetooth radios switched off (`FF_DISABLE_RADIOS`)
- Health: CPU temperature from hwmon (k10temp / coretemp), CPU clock, LAN and WAN link speed with an alert
  below 1 Gbit/s; Raspberry Pi throttle flags removed
- Status screen on HDMI, DisplayPort or USB-C; text screen used on Ubuntu
- `FF_HOST_IP` replaces `FF_PI_IP` (still accepted, so Pi configs and backups restore)
- Enforcement test uses the mini PC port names and covers gateway mode fully (WAN-side exposure, DNS
  redirect, DoT, lockdown); performance test models 2.5G ports in gateway and single-port modes
- Documentation rewritten for the mini PC: hardware, BIOS, topology, cutover, kiosk, migration from the Pi

## Raspberry Pi 5 edition history

### 1.0.0 (2026-11-30)
First release (Raspberry Pi 5), GPL-3.0.
- Single-port and gateway topologies, guided two-phase install with automatic network rollback
- ff-policyd privileged daemon: validated, atomic nftables rules, rollback, fail-closed boot, per-device counters
- Policy engine with device / group / network precedence, temporary pauses and exceptions, emergency lockdown
- Schedules with overnight windows, multiple windows, date ranges and holidays (DST-safe)
- App / service profiles and content categories via AdGuard Home, Safe Search, allow and block lists
- Traffic analytics, DNS statistics, alerts, reports (CSV/JSON), audit log
- Admin dashboard with login, roles, TOTP, CSRF protection; screen kiosk
- Unit, API security and real-kernel enforcement tests
