# The status screen (kiosk)

The screen shows a read-only health board served at `http://127.0.0.1:8080/kiosk`. Its data endpoint answers only requests that come from the mini PC itself (not through the HTTPS proxy), so nobody on the network can read it without signing in.

It shows internet status and uptime, live download and upload, devices online and paused, blocked lookups, data used today, CPU, CPU temperature, SSD and RAM, and the state of the firewall, DNS filter and DHCP.

## Connect a display

The mini PC has HDMI, DisplayPort and USB-C video outputs. Any of them works:

- **HDMI or DisplayPort monitor:** plug it in.
- **USB-C monitor** (DisplayPort Alt Mode, most portable USB-C monitors): one USB-C cable carries picture and power. Use the USB-C port marked with a DisplayPort or video symbol.
- **Small panel** sold as a "USB screen" (5 to 10 inch, 800x480 / 1024x600 / 1280x800): HDMI for the picture, USB for power and touch.
- **DisplayLink monitors** (picture over a USB-A cable): not supported.

With more than one monitor connected, the kiosk uses all of them; keep one connected for the status screen.

## Resolution and rotation

Panels report their resolution and are detected automatically. If one is not, or you mount it in portrait, add a `video=` option to the kernel command line. Find the output name first:

```bash
ls /sys/class/drm/ | grep -E 'HDMI|DP'        # for example card1-HDMI-A-1, card1-DP-1
```

Then edit `/etc/default/grub`, add to `GRUB_CMDLINE_LINUX_DEFAULT` (example, 1024x600 rotated 90 degrees on HDMI):

```text
GRUB_CMDLINE_LINUX_DEFAULT="quiet video=HDMI-A-1:1024x600@60,rotate=90"
```

and run `sudo update-grub`, then reboot.

## Services

```bash
sudo systemctl status ff-kiosk           # browser kiosk (cage + Chromium, Debian)
sudo systemctl restart ff-kiosk
journalctl -u ff-kiosk -n 50
```

Text version (used automatically on Ubuntu, where Chromium is only available as a snap; also lighter):

```bash
sudo systemctl disable --now ff-kiosk
sudo systemctl enable --now ff-kiosk-tty
```

Turn the screen off at night (example: 23:00 to 07:00) with a root crontab. With the browser kiosk:

```text
0 23 * * * systemctl stop ff-kiosk
0 7 * * *  systemctl start ff-kiosk
```

Most monitors go to standby by themselves when the picture stops.

## Privacy

Paused device names are hidden by default. Show them with **Settings > Show paused device names on the mini PC's screen**.
