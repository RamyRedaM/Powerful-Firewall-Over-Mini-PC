# Hardware notes

## The reference box

| | |
|---|---|
| Model | origimagic C4 Air mini PC (or any similar x86-64 mini PC) |
| CPU | AMD Ryzen 5 3500U, 4 cores / 8 threads, up to 3.7 GHz, Radeon Vega 8 graphics |
| Memory | 8 GB DDR4 |
| Storage | 256 GB SSD |
| Network | **2 x 2.5 Gigabit Ethernet**, Wi-Fi 5, Bluetooth 5.0 |
| Display | HDMI, DisplayPort and USB-C (up to three 4K screens) |

### Why this box suits a home firewall

- **Two built-in 2.5G ports.** Gateway mode, the strongest topology, needs no extra adapter: one port to the ISP router, one to your Wi-Fi access point. Each port carries 2.5 Gbit/s in each direction, so a 1 Gbit/s or 2.5 Gbit/s internet plan runs at full speed in both directions at once.
- **Plenty of CPU.** Routing, NAT and the nftables ruleset for a dozen devices use a small fraction of four Zen+ cores. The dashboard, AdGuard Home and the kiosk browser fit easily alongside.
- **8 GB RAM.** The software uses about 1 to 1.5 GB including the kiosk browser. The rest is page cache.
- **256 GB SSD.** Many years of traffic history, DNS logs and nightly backups.
- **Normal monitor outputs.** Any HDMI, DisplayPort or USB-C monitor works for the status screen, including small 7 to 10 inch panels.
- **Its own power brick.** No under-voltage issues; the usual 12 V or 19 V barrel adapter is fine.

### Network port chips

Mini PCs with two 2.5G ports use one of these chips. The preflight script shows which one you have.

| Chip | Linux driver | Firmware | Notes |
|---|---|---|---|
| Realtek RTL8125B / BG | `r8169` (in the kernel) | `rtl_nic/rtl8125b-2.fw`, Debian package `firmware-realtek` | Most common. Works well with EEE off (the installer does this) |
| Intel I225-V rev 3 / I226-V | `igc` (in the kernel) | none needed | Older I225-V rev 1 and 2 had link-drop bugs at 2.5G; use 1G or a newer kernel if you see drops |

The installer installs the Realtek firmware on Debian and turns off Energy Efficient Ethernet on both ports (`FF_DISABLE_EEE=1`), which avoids the link drops and latency spikes reported on both chip families.

### The built-in Wi-Fi and Bluetooth

The firewall only uses the wired ports. A live Wi-Fi radio on the firewall is a way around it, so the installer turns Wi-Fi and Bluetooth off (`FF_DISABLE_RADIOS=1` in `firewall.env`). Your home Wi-Fi comes from your router or access point, as before.

## BIOS / UEFI settings (once, before installing Linux)

Press **Del** or **F7** while the mini PC starts (the key varies; it is shown briefly on screen).

| Setting | Set to | Why |
|---|---|---|
| Restore on AC power loss / Power on after power failure | **Power On** (or "Last state") | The house gets its internet back by itself after a power cut |
| Boot order | The internal SSD first after install | |
| Secure Boot | Either. Debian and Ubuntu boot with it on | |
| Wake on LAN | Off | Not needed |
| Fan profile (if offered) | Normal / Quiet | The box is mostly idle as a router |

If the box came with Windows, the Linux install replaces it. Copy anything you want to keep first.

## Cables

Use **Cat5e or Cat6** cables. A 2.5G port connected with an old 2-pair cable links at 100 Mbit/s; the dashboard raises an alert when either port links below 1 Gbit/s.

## Access point for gateway mode

Gateway mode needs your Wi-Fi to come from a device in **Access Point (bridge) mode**: most Wi-Fi routers and all mesh systems have this mode, or use a separate access point. If your access point or switch has a 2.5G port, connect it to the mini PC's LAN port to get the full 2.5 Gbit/s inside the house.

## Displays for the status screen

- **Any HDMI or DisplayPort monitor:** supported.
- **USB-C monitors with DisplayPort Alt Mode** (most portable USB-C monitors): supported, one cable for picture and power.
- **Small "USB screens"** (5 to 10 inch panels with an HDMI input and USB power/touch): supported. HDMI to the mini PC's HDMI, USB to any USB port.
- **DisplayLink USB monitors** (picture over a plain USB-A cable): not supported (needs a proprietary driver).

The graphical screen needs Debian (Chromium as a normal package). On Ubuntu the installer uses the text screen (`ff-kiosk-tty`).

## Power and placement

Put the mini PC next to the ISP router, on a UPS if you have one. In gateway mode a powered-off mini PC means no internet (fail-closed by design). Leave a few centimetres around the vents. A box like this mostly idles as a router and usually draws roughly 6 to 15 W; check yours with a plug-in power meter.

## Using a different mini PC

Any x86-64 mini PC with two Ethernet ports works the same way (Intel N100 / N150 boxes, other Ryzen models). The installer detects the port names. With a single Ethernet port, use single-port mode.
