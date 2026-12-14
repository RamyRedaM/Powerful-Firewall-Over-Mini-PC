# Backup and restore

## What is backed up

Devices, people, groups, schedules, holidays, rules, overrides, app profiles, custom categories, allow/block lists, settings and user accounts (password hashes, never two-step secrets). Traffic history is not included.

## Automatic

Every night at 03:00 to `/var/lib/family-firewall/backups/ff-backup-YYYYMMDD-HHMMSS.json` (newest 30 kept). A backup is also saved automatically before every restore.

## Manual

- Dashboard: **Settings > Backup and restore > Download backup** (to your computer) or **Save backup on the mini PC**.
- Command line: `sudo ff-backup` (also copies `firewall.env` to the backup folder), or `sudo ff-backup /media/usb/` to copy to a USB stick.

Keep a copy off the mini PC.

## Restore

- Dashboard: **Settings > Restore from file**.
- Command line: `sudo ff-restore /path/ff-backup-....json`

Existing user accounts keep their current passwords; accounts that do not exist are recreated from the backup.

## Moving to a new SSD / mini PC

1. Install fresh (phase 1) with the same `firewall.env` (`sudo ./installer/install.sh --config firewall.env.bak`).
2. `sudo ff-restore` the latest backup.
3. Run the cutover steps.

## Moving from the Raspberry Pi edition

Your devices, people, groups, rules, schedules and history move across:

1. On the Pi: **Settings > Backup and restore > Download backup** (or `sudo ff-backup`).
2. Install the mini PC (phase 1) with a **new** `firewall.env` from the installer questions. Do not copy the Pi's `firewall.env`: the interface names differ (`eth0` on the Pi, `enp1s0` / `enp2s0` on the mini PC) and gateway mode is now the default. An old file still works (`FF_PI_IP` is read as `FF_HOST_IP`), but check `FF_LAN_IF`, `FF_WAN_IF` and `FF_MODE`.
3. On the mini PC: **Settings > Restore from file**, pick the Pi backup.
4. Power the Pi off, then run the cutover on the mini PC. Keep the same LAN address (192.168.1.53) and DHCP reservations keep working.

## Tested

The restore round trip is part of the automated tests (`tests/integration/test_api.py::test_backup_restore_roundtrip`).
