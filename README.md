<div align="center">

<img src="frontend/img/shield.svg" width="80" alt="">

# Mini PC Powerful Firewall

**Whole-home parental controls, ad blocking and network visibility on a small x86 box that you own.**<br>
No cloud account, no subscription, nothing to install on the children's devices.

[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-blue)](LICENSE)
![Platform](https://img.shields.io/badge/platform-Debian%2013%20%7C%20Ubuntu%2024.04%20(amd64)-informational)
![Network](https://img.shields.io/badge/network-2%20%C3%97%202.5%20GbE-success)
![Tests](https://img.shields.io/badge/tests-96%20passing-brightgreen)

[Quick start](#4-quick-start) &nbsp;·&nbsp; [Installation guide](#6-installation-guide) &nbsp;·&nbsp; [Dashboard setup](#7-first-time-setup-in-the-dashboard) &nbsp;·&nbsp; [FAQ](#12-faq) &nbsp;·&nbsp; [Troubleshooting](#11-troubleshooting-and-recovery)

</div>

![Overview dashboard](docs/images/02-overview.png)

<sub>Screenshots come from the built-in demo mode (simulated household). Your dashboard shows your real devices.</sub>

## Why this firewall

The mini PC sits between your internet connection and your Wi-Fi, so **every device in the home passes through it**: phones, tablets, laptops, TVs and game consoles, with nothing to install on them. From one web dashboard you can:

| | |
|---|---|
| **See everything** | Every device on the network, who it belongs to, whether it is online, and how much it uses |
| **Pause and schedule** | Stop the internet for one device, a child or the whole house right now, or on a schedule (bedtime, homework time, school nights) |
| **Block apps and games** | TikTok, Roblox, Fortnite, YouTube, Steam and more, per device or per group, each with an honest confidence level |
| **Filter content** | Adult, gambling, social media, games, streaming and dating categories, plus enforced Safe Search |
| **Block ads and trackers** | 10 curated block lists (HaGeZi, StevenBlack, AdAway and more) for the whole house, including smart-TV telemetry, from the [EspHOLE](https://github.com/RamyRedaM/EspHOLE-using-ESP32-only) and [Smart PieHOLE](https://github.com/RamyRedaM/Adaptive-Smart-PieHOLE-with-Full-Admin-control) projects |
| **Understand the traffic** | Live and historical bandwidth, DNS statistics, busy hours, alerts and exportable reports |
| **Stay in control** | A live status screen on the mini PC's monitor, an emergency lockdown switch, automatic backups, and one-command recovery |

### At a glance

| | |
|---|---|
| **Reference hardware** | origimagic C4 Air: AMD Ryzen 5 3500U, 8 GB DDR4, 256 GB SSD, 2 x 2.5 GbE. Other x86-64 mini PCs with two Ethernet ports should work ([docs/hardware.md](docs/hardware.md)) |
| **Operating system** | Debian 13 (recommended), Debian 12 or Ubuntu Server 24.04 LTS, 64-bit (amd64) |
| **Two setups** | Gateway mode (both ports, recommended) or single-port mode ([which one?](#which-setup-is-right-for-your-home)) |
| **Speed** | No measurable slowdown on 1 and 2.5 Gbit/s lines in gateway mode ([details](#will-it-slow-the-internet-down)) |
| **Installation time** | About 2 hours the first time. The internet is off for only 5 to 10 minutes |
| **Managed from** | Any browser on your home network: phone, tablet or computer |
| **Privacy** | Everything runs on the mini PC. No HTTPS decryption, no page contents recorded |
| **License** | GPL-3.0, free and open source |

---

## Contents

**Discover**

1. [Features](#1-features)
2. [How it works](#2-how-it-works)
3. [What it can and cannot do](#3-what-it-can-and-cannot-do)

**Install**

4. [Quick start (experienced users)](#4-quick-start)
5. [What you need](#5-what-you-need)
6. [Installation guide (step by step, for beginners)](#6-installation-guide)
7. [First-time setup in the dashboard](#7-first-time-setup-in-the-dashboard)

**Use and maintain**

8. [Everyday tasks](#8-everyday-tasks)
9. [Commands and file locations](#9-commands-and-file-locations)
10. [Upgrade, backup and uninstall](#10-upgrade-backup-and-uninstall)
11. [Troubleshooting and recovery](#11-troubleshooting-and-recovery)
12. [FAQ](#12-faq)

**Develop**

13. [For developers](#13-for-developers)
14. [Contributing and support](#14-contributing-and-support)

[License](#license)

---

## 1. Features

A guided tour of the dashboard. Every page works on a phone as well as on a computer.

### Overview
Status band (internet, live bandwidth, data used today, DNS blocks, restricted devices), the **household board** with every person's devices and their live state, upcoming schedule changes, alerts and mini PC health. Tap **Pause** on any tile.

### Devices
Search, filter (online, restricted, unconfirmed) and sort every device. Export to CSV.

![Devices](docs/images/03-devices.png)

### Internet access
Quick pause per device, active pauses and exceptions with countdown, recurring internet rules, and **Emergency lockdown** (everything offline except protected admin devices).

![Internet access](docs/images/05-internet-access.png)

Pausing asks how long (15 minutes to 4 hours, or until a time) and confirms when it ends:

![Pause dialog](docs/images/16-pause-dialog.png)

### App / service control
Each service profile shows **how it is enforced** (DNS service list, ports), a **confidence level** and known **side effects**. Profiles are editable, and you can add your own.

![App control](docs/images/06-app-control.png)

Creating a rule: pick device or group, what to block, when (always or a schedule), priority and an optional end date.

![Rule editor](docs/images/15-rule-editor.png)

### Content filtering
Category rules, the method and source behind each category, Safe Search, custom categories and per-device or per-group allow and block lists (for example, always allow `khanacademy.org` for Children). The **Ad and tracker block lists** panel switches the EspHOLE / Smart PieHOLE lists on and off and shows their rule counts.

![Content filtering](docs/images/07-content-filtering.png)

### Schedules
Weekly windows shown as a 7 x 24 grid. Overnight windows (21:00 to 07:00), several windows per day, start and end dates, and holidays.

![Schedules](docs/images/08-schedules.png)

### Traffic analytics
Totals for today, 7 and 30 days, usage over time, live bandwidth, per-device usage and share, busy hours heatmap, top requested and blocked domains.

![Traffic](docs/images/09-traffic.png)

### Alerts & events, Reports, System health

| | |
|---|---|
| ![Alerts](docs/images/10-alerts.png) | ![Reports](docs/images/11-reports.png) |

Alerts cover new or unknown devices, address conflicts, internet down/up, DNS or DHCP down, firewall apply failures, scheduler problems, low disk, high CPU temperature, **a 2.5G port linking below 1 Gbit/s** (bad cable) and IPv6 bypass risk. The admin activity log records every change with who, when, from where, old and new values. Reports export to CSV and JSON.

**System health** shows each service, the firewall rule counters, the mini PC's CPU, memory, SSD, CPU temperature and clock, and both ports (LAN and WAN) with their link speed.

![System health](docs/images/13-system-health.png)

### Works on phones

![Mobile](docs/images/17-mobile-overview.png)

### Status screen on the mini PC

The installer sets up a full-screen health board on the mini PC's monitor (no sign-in, read-only, served only to the mini PC itself). It shows internet status and uptime, live download and upload, devices online, devices paused, blocked lookups, data used today, CPU, temperature, SSD and RAM, and the state of the firewall, DNS filter and DHCP.

| 1024 x 600 | 800 x 480 |
|---|---|
| ![Kiosk 1024x600](docs/images/18-kiosk-1024x600.png) | ![Kiosk 800x480](docs/images/18-kiosk-800x480.png) |

**Monitors:** any HDMI or DisplayPort monitor, a USB-C monitor (DisplayPort Alt Mode, one cable), or a small 5 to 10 inch panel with an HDMI input. DisplayLink USB monitors are not supported. Resolution, rotation and the text-mode alternative: [docs/kiosk-screen.md](docs/kiosk-screen.md).

Paused device names are hidden on the screen by default (privacy); turn them on in **Settings**.

---

## 2. How it works

### Detailed schematic

![Detailed schematic: wiring, IP plan, services and traffic path](docs/images/schematic.svg)

What the schematic shows:
- **Wiring (gateway mode):** fibre ONT to the ISP router; ISP router LAN to the mini PC's **WAN port**; the mini PC's **LAN port** to your Wi-Fi router or mesh in Access Point mode; devices on Wi-Fi or on the access point's LAN ports. The status screen on HDMI, DisplayPort or USB-C.
- **Addresses:** ISP router 192.168.100.1, mini PC WAN 192.168.100.2 (DHCP), mini PC LAN 192.168.1.53, reservations .20 to .99, DHCP pool .100 to .220.
- **Inside the mini PC:** which service listens on which port, and which one is allowed to change the firewall.
- **Traffic path (numbered):** DHCP from the mini PC, DNS checked by AdGuard Home, data filtered and counted by nftables, then NAT out of the WAN port to the ISP router and the internet.

A device on Wi-Fi sends its traffic to its default gateway. To filter it, the mini PC must be in the path. Two topologies are supported:

### Gateway mode (default, strongest)

![Gateway topology](docs/images/topology-gateway.svg)

The mini PC uses **both 2.5G ports**: one faces the internet (WAN), the other faces your home (LAN). Your Wi-Fi router runs in **Access Point (bridge) mode**, or you use a mesh system or access point. There is no path around the mini PC.

- No extra hardware: the two ports are built in.
- Full speed: download and upload travel on different ports, each 2.5 Gbit/s full duplex, so the firewall is not the bottleneck on a 1 Gbit/s or 2.5 Gbit/s plan, even with both directions busy.
- If your ISP router stays in front (usual with fibre and cable providers), its LAN moves to a different subnet (for example 192.168.100.0/24) and its own Wi-Fi is switched off.

### Single-port mode (when your Wi-Fi router has no Access Point mode)

![Single-port topology](docs/images/topology-single.svg)

The mini PC keeps one cable to your router and gets the static IP **192.168.1.53**. You turn **off** the router's DHCP server and the mini PC hands out addresses instead, telling every device "your gateway and DNS server is 192.168.1.53".

- Limitation: someone who types a manual gateway (192.168.1.1) into their device's Wi-Fi settings can bypass it.
- Speed: one direction alone runs at full line speed; download + upload **combined** is limited by the one port (about 940 Mbit/s through a router's Gigabit LAN port).

### Software

![Architecture](docs/images/architecture.svg)

| Component | Role | Why this one |
|---|---|---|
| Debian 13 / 12 (amd64), or Ubuntu Server 24.04 | Base OS on the SSD | Long-term support, minimal server install |
| **nftables** | Firewall, NAT, DNS redirect, per-device counters | Kernel standard, atomic rule swaps |
| **ff-policyd** (this repo) | The only root component. Validates and applies rules | Keeps the web app unprivileged |
| **NetworkManager** | Static LAN address, DHCP on the WAN port | Scriptable, with automatic rollback at cutover |
| **dnsmasq** | DHCP server and address reservations | Mature, tiny, reloads reservations live |
| **AdGuard Home** v1.0.2 | DNS filtering, per-device app and category blocking, Safe Search, query log | Maintained service lists and per-client settings with an API |
| **Block lists** ([blocklists/](blocklists/README.md)) | 10 ad / tracker / bypass lists, allowlist and bypass signals merged from EspHOLE and Smart PieHOLE | Same lists you already run, refreshed daily, switchable from the dashboard |
| **ff-web** (FastAPI, this repo) | Dashboard, API, policy engine, scheduler, statistics | One place for every decision |
| **Caddy** | HTTPS for the dashboard, LAN address only | Automatic local certificate |
| SQLite | Devices, rules, schedules, traffic history | Single appliance, zero maintenance |
| cage + Chromium | Full-screen status screen on the mini PC's monitor | Lightweight Wayland kiosk |
| **ff-nic-tune** (this repo) | 2.5G port tuning at boot: fq_codel, EEE off, ring sizes | Avoids known 2.5G link drops and latency spikes |

More detail: [docs/architecture.md](docs/architecture.md), [docs/network-topology.md](docs/network-topology.md), [docs/security-model.md](docs/security-model.md).

### Will it slow the internet down?

No. In a 12-device simulation (3 laptops, 3 iPads, 4 phones, 2 IPTV boxes) with the real ruleset and 2.5G port models, gateway mode delivered the same speed as going straight to the router in each direction and with download and upload at the same time, on 1 Gbit/s and 2.5 Gbit/s lines, with 0% loss on two 4K IPTV streams. The simulation ran on a cloud VM, not on the mini PC; the Ryzen 5 3500U has far more CPU than routing 2.5 Gbit/s with these rules needs. Full results and how to measure on your own box: [docs/performance.md](docs/performance.md).

---

## 3. What it can and cannot do

Read [docs/limitations.md](docs/limitations.md). Short version:

| Feature | Enforcement | How |
|---|---|---|
| Pause / schedule a device's whole internet | **Full** (gateway mode), **strong** (single-port) | Firewall drops the device's IPv4 traffic by IP and MAC; IPv6 forwarding is dropped |
| Content categories | **Partial** | DNS: domain names only, not page contents |
| App / service blocking | **Partial** | DNS service lists + some ports. The app still opens; it cannot reach its servers. Shown with a confidence level |
| Encrypted DNS bypass | **Mostly closed** | Plain DNS redirected to the mini PC, DoT/DoQ (port 853) blocked, known DoH resolvers on a block list |
| VPNs, proxies, iCloud Private Relay | **Limited** | Known endpoints blocked by list and standard VPN ports; VPNs on port 443 cannot be reliably detected |
| Devices on mobile data or another network | **None** | Not passing through the mini PC |
| Per-device identity | **Good with reservations** | MAC + DHCP reservation + your confirmation; private MACs flagged |

The firewall does **not** decrypt HTTPS and does not capture page contents.

---

## 4. Quick start

For people comfortable with Linux and their router's admin page. **Everyone else: skip to the [installation guide](#6-installation-guide)**, which explains every screen.

On a fresh **Debian 13 amd64** minimal install (no desktop, SSH server ticked), with one port cabled to your current router:

```bash
sudo apt install -y git
git clone https://github.com/RamyRedaM/Powerful-Firewall-Over-Mini-PC.git minipc-family-firewall
cd minipc-family-firewall
sudo ./installer/preflight.sh      # read-only checks: ports, firmware, DNS, internet
sudo ./installer/install.sh        # phase 1: installs everything, your network is NOT changed
sudo reboot
```

Then, **at the mini PC's own keyboard and screen**, run the guided switch-over:

```bash
cd ~/minipc-family-firewall
sudo ff-cutover                    # checklist; then: blink, ip, (move one cable), ff-confirm-network, dhcp
```

The network change rolls itself back after 5 minutes unless you confirm it. When it is done, open **https://192.168.1.53** from any device at home and sign in with `admin` / `Firewall` (you must change it straight away). Continue with [first-time setup](#7-first-time-setup-in-the-dashboard).

---

## 5. What you need

Everything you need, in the order you need it. Nothing else has to be downloaded by hand: the installer fetches the rest.

### 5.1 Hardware checklist

| # | Item | Needed for | Notes |
|---|---|---|---|
| 1 | The mini PC (origimagic C4 Air or similar, two Ethernet ports) with its power brick | Everything | [docs/hardware.md](docs/hardware.md) |
| 2 | USB stick, 4 GB or larger | Installing Linux | It is erased |
| 3 | USB keyboard | Installation and the cutover | Any keyboard |
| 4 | Monitor + cable (HDMI, DisplayPort or USB-C) | Installation; later the status screen | Any monitor |
| 5 | 2 x Ethernet cables, **Cat5e or Cat6** | WAN and LAN ports | 2-pair cables limit the port to 100 Mbit/s |
| 6 | Wi-Fi router or mesh with **Access Point / bridge mode**, or a separate access point | Gateway mode | Check its manual for "AP mode" |
| 7 | A laptop or PC | Downloads, SSH, the dashboard | Windows, macOS or Linux |
| 8 | Optional: small UPS | Keeps the internet up during short power cuts | |
| 9 | Optional: small 5 to 10 inch monitor | Permanent status screen | HDMI input |

Also have at hand: your **ISP router's admin address and password** (often printed on its label).

### 5.2 Files to download on your laptop (before you start)

| # | What | Where to get it | Why |
|---|---|---|---|
| 1 | **Debian 13 "netinst" ISO, amd64** (under 1 GB), and the `SHA256SUMS` file next to it | https://www.debian.org/distrib/netinst (choose **amd64**) | The operating system for the mini PC |
| 2 | **balenaEtcher** (Windows, macOS, Linux) or **Rufus** (Windows) | https://etcher.balena.io or https://rufus.ie | Writes the ISO to the USB stick |
| 3 | An **SSH client** | Built into Windows 10/11 (PowerShell / Terminal), macOS and Linux (`ssh`). Optional: PuTTY from https://www.putty.org | To type commands on the mini PC from your laptop |
| 4 | Optional: an **authenticator app** on your phone (Google Authenticator, Microsoft Authenticator, 1Password) | Your phone's app store | Two-step sign-in to the dashboard |

Alternative OS: **Ubuntu Server 24.04 LTS** (amd64) from https://ubuntu.com/download/server also works; the graphical status screen then falls back to the text version.

### 5.3 Downloaded on the mini PC (by you, then by the installer)

The mini PC needs internet access during installation. In Step 6 you download **this project** onto the mini PC with `git clone` (or download the ZIP from GitHub: green **Code** button > **Download ZIP**). The installer then fetches everything else automatically:

| What | From | Checked how |
|---|---|---|
| Debian / Ubuntu packages: `nftables dnsmasq caddy python3 python3-venv python3-pip network-manager ethtool pciutils rfkill curl ca-certificates iproute2 ieee-data conntrack rsync smartmontools nmap` | Your OS package mirror | Signed by the OS (apt) |
| Network and graphics firmware (Debian): `firmware-realtek firmware-amd-graphics` | Debian `non-free-firmware` | Signed by Debian (apt) |
| Status screen: `cage chromium fonts-dejavu-core` | Debian package mirror | Signed by Debian (apt) |
| **AdGuard Home v1.0.2** `AdGuardHome_linux_amd64.tar.gz` + `checksums.txt` | github.com/AdguardTeam/AdGuardHome releases (pinned to the tested version; `FF_ADGUARD_VERSION` in `firewall.env`) | SHA-256 compared with the official checksum; install stops if it does not match |
| **Ad and tracker block lists** (HaGeZi Multi PRO, StevenBlack, AdAway, Peter Lowe, YouTube ads, Smart TV, HaGeZi DoH, AdGuard DNS filter, HaGeZi bypass, Phishing) | Each list's own site, listed in [blocklists/sources.json](blocklists/sources.json) | Downloaded by AdGuard Home over HTTPS, refreshed every 24 hours |
| Python packages `fastapi uvicorn python-multipart` ([backend/requirements.txt](backend/requirements.txt)) | PyPI, into `/opt/family-firewall/venv` | pip over HTTPS |

Chart.js, the dashboard font and the block-list catalog (`blocklists/`: list sources, allowlist, bypass signals) are already inside the repository. The lists themselves are fetched by AdGuard Home once it runs.

---

## 6. Installation guide

This guide assumes **no Linux or networking experience**. Every step says *why* you do it, *exactly* what to do, what you *should see*, and what to do *if it goes wrong*. Read a step to the end before you start it.

### 6.0 Before you start

#### How long it takes

| Phase | Steps | Time | Does it affect the family? |
|---|---|---|---|
| Preparation on your laptop | 1 to 2 | 15 minutes | No |
| Installing Linux and the firewall on the mini PC | 3 to 8 | 60 to 90 minutes | **No.** Your home network keeps working exactly as before |
| Switch-over (the "cutover") | 9 to 11 | 20 to 30 minutes | **Yes.** Internet is off for about 5 to 10 minutes. Do it when nobody needs it (for example late evening) |

You can stop after Step 8 and do the switch-over another day.

#### Which setup is right for your home?

Answer one question: **where does your Wi-Fi come from today?**

| Your home today | Use | What you need |
|---|---|---|
| The ISP router **and** a separate Wi-Fi router or mesh system (Deco, Eero, Orbi, ASUS, TP-Link...) | **Gateway mode** (recommended) | Your Wi-Fi router or mesh must have an **"Access Point"** (also called "AP" or "bridge") mode. Almost all do: search the internet for "*your model* access point mode" |
| **Only** the ISP router (it gives Wi-Fi to the whole house) | **Single-port mode**, or buy a Wi-Fi access point / mesh and use gateway mode | Single-port works with what you have, but a tech-savvy child can get around it (see [section 2](#2-how-it-works)) |

Write down your choice: you will be asked for it in Step 8.

#### Words used in this guide

| Word | What it means here |
|---|---|
| **ISP router** | The box your internet company (for example e&, du, BT, Orange or Comcast) installed. It connects your home to the internet |
| **Wi-Fi router / mesh** | A second box (or set of boxes) that makes the Wi-Fi in your home, if you have one |
| **Access Point (AP) mode** | A setting on a Wi-Fi router that makes it *only* provide Wi-Fi, and leave the "router" job (handing out addresses, deciding the way to the internet) to another device: here, the mini PC |
| **WAN port** | The mini PC's network port that faces the **internet** (cabled to the ISP router) |
| **LAN port** | The mini PC's network port that faces **your home** (cabled to your Wi-Fi) |
| **IP address** | A device's number on the network, like `192.168.1.53`. The mini PC will always have `192.168.1.53` |
| **DHCP** | The service that gives each phone and laptop its IP address when it joins the Wi-Fi. After the switch-over, the mini PC does this job |
| **Gateway** | The device a phone sends its internet traffic to. After the switch-over, that is the mini PC, which is how it can filter |
| **Terminal** | A window where you type commands. Every grey box in this guide that starts with a command is typed (or pasted) into a terminal |
| **SSH** | A way to open a terminal *on the mini PC* from your laptop, over the network, so you do not need to sit at the mini PC |
| **sudo** | Put in front of a command to run it as administrator. It asks for **your Linux password** (the one you create in Step 4) |
| **BIOS** | The settings screen built into the mini PC, before any operating system starts |
| **ISO** | The file that contains the Linux installer. You copy it onto a USB stick |

#### How to type the commands

- **Open a terminal on your laptop.** Windows 10/11: click Start, type `Terminal` (or `PowerShell`) and press Enter. macOS: press Cmd+Space, type `Terminal`, press Enter.
- **Copy and paste instead of typing.** Copy a line from this page, then paste it into the terminal: Windows Terminal: right-click or Ctrl+V. macOS: Cmd+V. On the mini PC's own keyboard you have to type it.
- **Text after `#` is an explanation.** You can paste it too; the computer ignores it.
- **Press Enter** after each command and wait until the prompt (the line ending in `$`) comes back before the next one.
- **Passwords are invisible.** When a command asks for a password, nothing appears on the screen while you type, not even dots. Type it and press Enter.
- **Upper and lower case matter.** `YES` is not `yes`.
- **Something looks wrong?** Do not keep going. Read "If it goes wrong" for that step, or [6.12 Common problems](#612-common-problems-during-installation).

---

### Step 1. Download and check the Linux installer (laptop, 10 minutes)

**Why:** you need the Debian installer on your laptop. Checking it makes sure the download is complete and genuine.

1. Download everything listed in [5.2 Files to download](#52-files-to-download-on-your-laptop-before-you-start): the **Debian 13 netinst ISO for amd64**, its **`SHA256SUMS`** file, and **balenaEtcher** (or Rufus).
2. Open a terminal in your Downloads folder:
   - Windows: open the Downloads folder in File Explorer, right-click an empty area, choose **Open in Terminal**.
   - macOS: open Terminal and type `cd ~/Downloads` then Enter.
3. Calculate the file's fingerprint:

   ```powershell
   # Windows PowerShell
   Get-FileHash .\debian-13*-amd64-netinst.iso -Algorithm SHA256
   ```
   ```bash
   # macOS
   shasum -a 256 debian-13*-amd64-netinst.iso
   ```

4. Open `SHA256SUMS` with Notepad (Windows) or TextEdit (macOS) and find the line that ends with your ISO's file name.

**You should see:** the long number (64 letters and digits) from step 3 is the same as the one in `SHA256SUMS`. Upper or lower case does not matter.

**If it goes wrong:** the numbers differ: delete the ISO and download it again. "Cannot find path": the terminal is not in the Downloads folder, or the file name is different; type `dir` (Windows) or `ls` (macOS) to see the files.

### Step 2. Write the USB stick (laptop, 5 minutes)

**Why:** the mini PC starts the Linux installer from this USB stick. **Everything on the stick is erased.**

1. Plug the USB stick into your laptop.
2. Open **balenaEtcher** > **Flash from file** > pick the ISO > **Select target** > tick your USB stick (check the size to be sure it is the stick, not another drive) > **Flash!** Windows may ask for permission: click **Yes**.
   *Rufus instead:* Device = the USB stick, Boot selection = **SELECT** > the ISO, Partition scheme = **GPT**, Target system = **UEFI**, click **START**, choose **Write in ISO Image mode**, confirm.
3. Wait for "Flash complete" (Etcher) or "READY" (Rufus), then eject the stick.

**If it goes wrong:** "Missing partition table" or a warning that the image is not bootable from Etcher: you can continue. Windows offers to "format the disk" afterwards: click **Cancel**, that is normal, the stick is fine.

### Step 3. BIOS settings on the mini PC (5 minutes)

**Why:** so the mini PC switches itself back on after a power cut. In gateway mode the whole house depends on it.

1. Connect the **keyboard**, the **monitor** and the **power adapter** to the mini PC. Do not insert the USB stick yet.
2. Press the power button and immediately **tap the Del key** about twice a second (on some models **F2** or **F7**; the right key is often shown at the bottom of the screen for a second). A blue or grey settings screen appears: that is the BIOS. If Windows starts instead, shut it down and try again, tapping faster.
3. Use the arrow keys (or the mouse) to find **Restore on AC Power Loss** (may also be called "AC Power Loss", "Power On after Power Failure" or "State After G3"). It is often in the **Advanced**, **Chipset** or **Power** menu. Set it to **Power On** (or "Last State").
4. Optional: set **Wake on LAN** to **Disabled**.
5. Press **F10** and confirm **Yes** to save and exit.

**If it goes wrong:** you cannot find the power-loss setting: skip it for now; everything else works. You will just have to press the power button after a power cut. More settings: [docs/hardware.md](docs/hardware.md#bios--uefi-settings-once-before-installing-linux).

### Step 4. Install Debian Linux on the mini PC (20 to 40 minutes)

**Why:** Debian is the operating system that runs the firewall. **This erases Windows** and everything else on the mini PC's SSD.

1. Plug **one Ethernet cable** from **either** mini PC port into a free port on your ISP router (or Wi-Fi router). The installer downloads files over it. Remember which mini PC port you used: it will become the **WAN** port later.
2. Insert the USB stick into the mini PC and switch it on, tapping **F7** (some models: **F11**, **F12** or **Esc**) to open the **boot menu**.
3. Choose the entry with your USB stick's name, starting with **UEFI:** (for example "UEFI: SanDisk"). Press Enter.
4. The Debian menu appears. Choose **Graphical install** and press Enter. The mouse works from now on.
5. Answer the screens. **Click Continue** after each one:

| Screen | What to do |
|---|---|
| Select a language | English (or your language) |
| Select your location | your country (choose **other** if it is not listed, then your continent and country) |
| Configure locales | United States - en_US.UTF-8 |
| Configure the keyboard | American English (or your keyboard) |
| Detect network hardware / "missing firmware" | If it asks about **Wi-Fi** firmware (names like `iwlwifi`): choose **No** and continue: the firewall does not use Wi-Fi. If it asks about **Ethernet** firmware (`rtl_nic`), choose **Yes** |
| Primary network interface | Choose the one that is plugged in. Names look like `enp1s0` and `enp2s0`. Not sure? Pick the first; if it says "No link", go Back and pick the other |
| Hostname | `firewall` |
| Domain name | leave **empty** |
| Root password (twice) | leave **both empty** and continue. This makes your own user the administrator (sudo) |
| Full name for the new user | your name |
| Username for your account | a short lowercase name, for example `alex`. **Write it down** |
| Password (twice) | a strong password. **Write it down.** This is your Linux login (separate from the dashboard password) |
| Configure the clock | your time zone (Debian may ask for the region first) |
| Partitioning method | **Guided - use entire disk** |
| Select disk to partition | the internal SSD (about 256 GB; names like `nvme0n1` or `sda`). **Not** the USB stick |
| Partitioning scheme | **All files in one partition** |
| Overview | **Finish partitioning and write changes to disk** |
| Write the changes to disks? | **Yes** (this is the moment Windows is erased) |
| Scan extra installation media? | **No** |
| Debian archive mirror country / mirror | your country, then the first mirror (or `deb.debian.org`) |
| HTTP proxy | leave **empty** |
| Popularity contest | your choice (No is fine) |
| **Software selection** | **Untick** "Debian desktop environment" and "GNOME". **Tick** "**SSH server**" and "standard system utilities". This matters: SSH is how you will connect from your laptop |
| Install GRUB / force EFI removable path | If asked: **Yes** to install GRUB to the primary drive; **No** to force the removable path |
| Installation complete | **remove the USB stick**, then click **Continue** |

6. The mini PC restarts into a black screen with white text ending in `firewall login:`.
7. Type your **username**, Enter, your **password** (invisible), Enter. You now see a prompt like `alex@firewall:~$`.
8. Find the mini PC's current address:

   ```bash
   hostname -I
   ```

   **You should see** one or two numbers such as `192.168.1.40`. Write down the first one that starts with `192.168.` or `10.`. You will use it in Step 5.

**If it goes wrong:**
- The boot menu does not show the USB stick: redo Step 2, or try another USB port (a blue USB 3 port).
- "No network interfaces detected" or "Network autoconfiguration failed": the cable is in a port whose driver needs firmware, or the cable is loose. Go back, try the other port, or choose "Do not configure the network at this time"; Step 5 explains how to fix it afterwards with `sudo apt update`.
- After the restart Windows starts again: the BIOS still boots the old disk. Enter the BIOS (Step 3) and put "debian" first in the **Boot** order.
- `hostname -I` prints nothing: the cable is unplugged or in the other port; move it, wait 30 seconds, type `sudo systemctl restart networking`, then `hostname -I` again.

### Step 5. Connect from your laptop and update (10 minutes)

**Why:** typing (pasting) commands from your laptop is easier than typing on the mini PC. Updating installs the latest security fixes.

1. On your laptop, which must be on the **same home network** (your normal Wi-Fi), open a terminal and connect. Replace `alex` with your username and the address with the one from Step 4:

   ```bash
   ssh alex@192.168.1.40
   ```

2. The first time it asks `Are you sure you want to continue connecting (yes/no/[fingerprint])?`. Type `yes` and press Enter.
3. Type your Linux password (invisible) and press Enter. The prompt changes to `alex@firewall:~$`: **every command you type now runs on the mini PC.**
4. Update the system:

   ```bash
   sudo apt update && sudo apt full-upgrade -y
   ```

   `sudo` asks for your password again. Many lines scroll past for a few minutes. **You should see** the prompt come back without the word `E:` (error) at the start of the last lines.
5. Restart the mini PC:

   ```bash
   sudo reboot
   ```

   Your SSH window says "Connection closed". That is expected. Wait one minute and run the same `ssh` command again.

**If it goes wrong:**
- `Connection timed out` / `No route to host`: the laptop is on a different network (for example a guest Wi-Fi), or the address changed. Check `hostname -I` again on the mini PC.
- `Permission denied`: wrong username or password (case matters). Try again.
- `alex is not in the sudoers file`: you set a root password in Step 4. Fix: type `su -`, enter the **root** password, type `usermod -aG sudo alex` (your username), `exit`, then log out (`exit`) and SSH in again.
- `E: Unable to locate package` or `Could not resolve`: the mini PC has no internet. Check its cable.

> You can also do every step directly on the mini PC's keyboard and monitor instead of SSH. Then you must type every command.

### Step 6. Download this project onto the mini PC (2 minutes)

**Why:** this copies the firewall software from GitHub onto the mini PC.

```bash
sudo apt install -y git
git clone https://github.com/RamyRedaM/Powerful-Firewall-Over-Mini-PC.git minipc-family-firewall
cd minipc-family-firewall
```

**You should see:** `Cloning into 'minipc-family-firewall'...` then `done.`, and your prompt now ends with `~/minipc-family-firewall$`. Type `ls`: you see folders such as `installer`, `backend`, `blocklists` and `docs`.

**If it goes wrong:** `fatal: unable to access`: no internet (check the cable), or a typing mistake in the address (paste it instead). Every later command must be run from this folder: if you log in again later, type `cd ~/minipc-family-firewall` first.

### Step 7. Run the preflight check (read-only, 1 minute)

**Why:** it checks the mini PC and your network and warns you about problems **before** anything is installed. It changes nothing.

```bash
sudo ./installer/preflight.sh
```

**You should see** a report with sections (System, Storage, Network ports, Display, Routing and DNS, Internet, Network management) and a summary. Each line starts with:
- **OK** (green): fine.
- **CHECK** (yellow): read it; most are information. A CHECK about **IPv6** or about the **clock** is normal at this stage.
- **FAIL** (red): must be fixed before Step 8.

Example:

```text
System
  Machine:    origimagic C4 Air
  CPU:        AMD Ryzen 5 3500U with Radeon Vega Mobile Gfx (8 threads)
  OK    64-bit x86 (amd64) OS
  OK    Debian 13 (recommended)
Storage
  OK    Installed on an NVMe SSD
Network ports
  enp1s0     up     1000 Mb/s  driver=r8169    mac=...  ipv4=192.168.1.40/24
             chip: Realtek Semiconductor Co., Ltd. RTL8125 2.5GbE Controller
  OK    enp1s0: Realtek driver and firmware present
  enp2s0     down      - Mb/s  driver=r8169    mac=...  ipv4=none
  OK    2 Ethernet ports: gateway mode (recommended) is available
Network management
  OK    ifupdown manages the ports (Debian netinst). ff-cutover hands them to NetworkManager, with automatic rollback
Summary
  0 problem(s), 1 item(s) to check.
```

How to read the **Network ports** part: the port with `up` and an `ipv4=` address is the one cabled to your router today (here `enp1s0`). The other shows `down`. A port connected to a Gigabit router shows `1000 Mb/s`; that is normal (2500 appears only when the other end is also 2.5G).

**If it goes wrong:**

| FAIL / CHECK says | Do this |
|---|---|
| "A 64-bit x86 OS is required" | You installed a 32-bit or ARM image. Redo Steps 1 to 4 with the **amd64** ISO |
| "Realtek RTL8125 firmware missing" | `sudo apt install firmware-realtek`, then `sudo reboot` and run the check again |
| "Only 1 Ethernet port found" | The second port's driver did not load. Same fix as above (firmware), then reboot |
| "Something already listens on port 53" | Another DNS program (Pi-hole, dnsmasq) is installed. This mini PC should only run the firewall: reinstall Debian (Step 4) with only the options listed |
| "Cannot reach the internet" | Check the cable and that `ping -c 3 debian.org` works |
| "links at only 100 Mb/s" | Replace the cable with a Cat5e or Cat6 one |

### Step 8. Install the firewall (phase 1, safe, 10 to 20 minutes)

**Why:** this installs and starts every part of the firewall. **It does not change your network yet:** the family keeps using the internet as before.

```bash
sudo ./installer/install.sh
```

The installer asks a few questions. The **suggested answer is in [brackets]: press Enter to accept it.** Only type something when your answer is different.

```text
==> 2/10  Configuration
    Ethernet ports found:
      enp1s0  a8:b8:e0:..  link=up  <- cable to your router today
      enp2s0  a8:b8:e0:..  link=down
    Topology (gateway/single) [gateway]:
    WAN interface (to the ISP router / ONT) [enp1s0]:
    LAN interface (to the Wi-Fi access point / switch) [enp2s0]:
    Static IP for the mini PC on the LAN [192.168.1.53]:
    LAN subnet [192.168.1.0/24]:
    DHCP pool start [192.168.1.100]:
    DHCP pool end [192.168.1.220]:
    Timezone for schedules [Asia/Dubai]:
    If rules fail to load at boot: closed (kids offline) or open (house online) [closed]:
...
    Install the status screen (kiosk) for a monitor on HDMI / DisplayPort / USB-C? (yes/no) [yes]:
```

| Question | What it means | What to answer |
|---|---|---|
| Topology | The setup you chose in [6.0](#which-setup-is-right-for-your-home) | Enter for `gateway`, or type `single` |
| WAN interface | The port that faces the internet | **Enter.** The installer suggests the port that is cabled to your router now: that cable simply stays where it is |
| LAN interface | The port that will go to your Wi-Fi | **Enter** (the other port) |
| Static IP for the mini PC | Its permanent address, where you open the dashboard | **Enter** (`192.168.1.53`) |
| LAN subnet, DHCP pool start / end | The range of addresses for your devices | **Enter** for each |
| Your ISP router's IP address (single-port mode only) | Where the mini PC sends internet traffic | **Enter** (the installer detects it, usually `192.168.1.1`) |
| Timezone | Used by bedtime schedules | **Enter** if correct, otherwise type it, for example `Europe/London`, `America/New_York` or `Asia/Dubai` |
| If rules fail to load at boot | What happens if the firewall rules cannot load after a restart | **Enter** for `closed` (safest for children: their devices stay offline until fixed). Type `open` if the internet must never stop |
| Status screen | Show a live status board on a monitor connected to the mini PC | `yes` if a monitor stays connected, otherwise `no` |

Then the installer works on its own for 10 to 20 minutes (downloading AdGuard Home and the 10 ad-blocking lists takes most of the time). Lines appear for each of its 10 stages. At the end:

```text
==> 6/10  AdGuard Home (DNS filtering)
    AdGuard Home v1.0.2
    Checksum verified
    adding block list: HaGeZi Multi PRO (ads, trackers, telemetry, scams) (downloading)
    adding block list: StevenBlack unified hosts (downloading)
    ...
    10 block lists enabled (blocklists/sources.json), refreshed every 24 h
...
==> 10/10  Check
    running  ff-policyd
    running  ff-web
    running  AdGuardHome

Phase 1 complete. Your network has not been changed yet.
  Next: sudo ff-cutover
```

**You should see** three `running` lines and "Phase 1 complete". Now restart once so the network firmware and port tuning load cleanly:

```bash
sudo reboot
```

Your answers are saved in `/etc/family-firewall/firewall.env` ([every setting explained](config/firewall.env.example)). The full log is in `/var/log/family-firewall-install.log`.

> **About the fail mode.** *Closed* means if the saved rules cannot be loaded at boot, managed devices get no internet until you fix it (children cannot get around a broken firewall, but the house is offline). *Open* keeps the internet up without restrictions. You can change it later in `firewall.env`.

**If it goes wrong:**
- It stops with `ERROR:` and a message: read the message; it says what to fix. Then run `sudo ./installer/install.sh` again: it is safe to re-run and keeps your answers.
- `could not load <list name>` during stage 6: that list's website did not answer. Not a problem: the firewall retries every 15 minutes.
- To see what happened: `sudo tail -50 /var/log/family-firewall-install.log`.
- `stopped` next to a service at the end: `sudo journalctl -u ff-web -n 50` (or `ff-policyd`, `AdGuardHome`) shows why.

**Stop here if you like.** Nothing in your home has changed yet. Continue with Step 9 when you have 30 quiet minutes.

### Step 9. Switch-over, part 1: prepare (phase 2 starts here)

**Why:** in this step you get your routers ready. **Do Steps 9 to 11 sitting at the mini PC, with its keyboard and monitor**, and keep your phone nearby. Addresses change during these steps, so an SSH session from your laptop would be cut.

Sign in at the mini PC's keyboard (username and password), go to the project folder, and show the checklist. You can run this at any time to see what is done and what is left:

```bash
cd ~/minipc-family-firewall
sudo ff-cutover
```

**Gateway mode** (see the picture: only one cable will move)

![Cables before and after the switch-over](docs/images/cabling-gateway.svg)

1. **Label the two ports of the mini PC.**

   ```bash
   sudo ff-cutover blink
   ```

   The lights of the **WAN** port flash for 10 seconds. Stick a label "WAN" on it and "LAN" on the other. The WAN port is the one that already has the cable to your router: leave that cable in.

2. **Switch your Wi-Fi router or mesh to Access Point mode.** Use its phone app or its web page (the address is on a sticker under the box). The setting is usually called **Operation Mode**, **Working Mode** or **Access Point mode** and is often under **Advanced** or **Administration**. Keep the same Wi-Fi name and password. The box restarts; after a minute your phones reconnect to the same Wi-Fi as before and still have internet (through the ISP router, for now).

3. **Change the ISP router.** Connect your laptop or phone to your **Wi-Fi router / mesh** Wi-Fi (not the ISP router's own Wi-Fi, which you are about to turn off). Open the ISP router's page (often http://192.168.1.1; the address and password are on its label) and:
   - Turn its **Wi-Fi off**, for both 2.4 GHz and 5 GHz (often under **Wireless** or **WLAN**).
   - Change its **LAN IP address** to **192.168.100.1** with subnet mask **255.255.255.0** (often under **LAN**, **Network** or **LAN Settings**). If it also shows a "DHCP start / end" range, set it to 192.168.100.100 to 192.168.100.200. Keep its **DHCP server on**.
   - Optional, recommended: turn **IPv6** on the LAN off.
   - Save. The ISP router restarts (2 to 5 minutes). Its page is now at http://192.168.100.1.

   During this restart the house has no internet for a few minutes. That is expected.

**Single-port mode**

1. Have your ISP router's admin page ready (often http://192.168.1.1; the address and password are on its label). Nothing to change yet.

**If it goes wrong:** `sudo ff-cutover blink` says the driver does not support blinking: unplug the cable from one port and run `sudo ff-cutover`: the port that shows no address is the one you unplugged. You cannot find Access Point mode on your Wi-Fi router: search the internet for "*model name* access point mode"; if it really has none, switch to single-port mode: open the settings file with `sudo nano /etc/family-firewall/firewall.env`, change `FF_MODE=gateway` to `FF_MODE=single` and set `FF_LAN_IF=` to the port that has the cable today (the one that blinked, for example `FF_LAN_IF=enp1s0`), save with Ctrl+O, Enter, Ctrl+X, then run `sudo ./installer/install.sh` again and continue with the single-port steps.

### Step 10. Switch-over, part 2: switch (10 minutes)

**Gateway mode**

1. **Give the mini PC its addresses.** At the mini PC:

   ```bash
   sudo ff-cutover ip
   ```

   Type `YES` (capital letters) and press Enter. The LAN port gets **192.168.1.53**, the WAN port asks the ISP router for an address.

2. **Move one cable.** Unplug the cable that goes from your **Wi-Fi router / mesh** to the **ISP router**, and plug that end into the mini PC's **LAN** port. (Cable B, from the ISP router to the mini PC's WAN port, stays where it is.)

3. **Confirm within 5 minutes.** This is a safety net: if you do not confirm, the mini PC puts its old network settings back by itself after 5 minutes.

   ```bash
   sudo ff-confirm-network
   ```

   **You should see:** `New network settings kept.`

4. **Start handing out addresses to the family's devices:**

   ```bash
   sudo ff-cutover dhcp
   ```

   Type `YES`. **You should see:** `DHCP running.`

**Single-port mode**

1. At the mini PC: `sudo ff-cutover ip`, type `YES`, then `sudo ff-confirm-network` (within 5 minutes).
2. On the ISP router's page: make sure no other device uses 192.168.1.53, turn **off** its **DHCP server**, turn **off IPv6 on the LAN**. Save.
3. At the mini PC: `sudo ff-cutover dhcp`, type `YES`.

**If it goes wrong:** you missed the 5 minutes: nothing is broken, the old settings came back. Start again at point 1. The WAN port gets no address (`sudo ff-cutover` says "WAN port has no address yet"): check cable B and that the ISP router has finished restarting and its DHCP is on, then run `sudo ff-cutover ip` again.

### Step 11. Reconnect the devices and check (10 minutes)

1. On each phone, tablet and laptop, turn Wi-Fi **off and on again**. TVs, game consoles and IPTV boxes: switch them off and on.
2. On one phone, open the Wi-Fi details of your network (iPhone: Settings > Wi-Fi > tap the (i) next to the network; Android: Settings > Wi-Fi > tap the network). **Router** (or Gateway) and **DNS** should both show **192.168.1.53**.
3. Open a website: it loads. Open https://192.168.1.53: the dashboard sign-in page appears (accept the certificate warning, see [7.1](#71-open-the-dashboard-and-sign-in)).
4. At the mini PC:

   ```bash
   sudo ff-cutover          # every line should say "done"
   sudo ff-status
   ```

   ```text
   ff-policyd     active
   ff-web         active
   AdGuardHome    active
   dnsmasq        active
   caddy          active
   ff-kiosk       active
   NetworkManager active

   Firewall table: loaded
   IPv4 forward:   1
   DHCP leases:    14
   CPU temperature: 46.9 C
   Port enp2s0     up, 2500 Mb/s
   Port enp1s0     up, 1000 Mb/s
   ```

   **You should see** every service `active`, "Firewall table: loaded", and a number of DHCP leases that grows as devices reconnect.
5. The status screen on the mini PC's monitor shows **Internet online** with green Firewall, DNS filter and DHCP dots.

**The installation is finished.** Continue with [section 7](#7-first-time-setup-in-the-dashboard) to set up the family's rules.

**Undo everything at any time** (for example if something important does not work and you need the internet back now):
- Gateway mode: move the Wi-Fi router / mesh cable back from the mini PC's LAN port to the ISP router, switch the Wi-Fi router back to **router** mode (or turn the ISP router's Wi-Fi back on), then at the mini PC `sudo ff-cutover undo-dhcp`.
- Single-port mode: turn the ISP router's DHCP back on, then `sudo ff-cutover undo-dhcp`.

Full details: [docs/network-topology.md](docs/network-topology.md).

### 6.12 Common problems during installation

| Problem | Most likely cause | Fix |
|---|---|---|
| A phone shows "Connected, no internet" after Step 11 | It kept its old address | Turn Wi-Fi off and on, or "Forget" the network and join again |
| Router / Gateway on a phone is still the old router (192.168.1.1) | The phone has not renewed its address, or another DHCP server is still on | Gateway mode: check the Wi-Fi router is in **Access Point** mode. Single-port mode: check the ISP router's DHCP is **off** |
| https://192.168.1.53 does not open | Your laptop is not on the home Wi-Fi, or got its address before Step 10 | Reconnect the laptop's Wi-Fi; check its gateway is 192.168.1.53 |
| Browser says "Your connection is not private" | The mini PC made its own certificate | Expected. Choose Advanced > Continue. To remove it for good: [docs/security-model.md](docs/security-model.md#https-certificate) |
| No internet for anyone after the switch-over | The WAN port has no address, or the rules did not load | At the mini PC: `sudo ff-cutover` shows which part is missing. Emergency: `sudo ff-recover open` |
| The TV / IPTV box stopped working | Some ISP TV boxes need the ISP router directly | Plug the TV box's cable into the ISP router (it is then outside the firewall) |
| Forgot the Linux password | | Boot the Debian USB stick, choose **Advanced options > Rescue mode**, or reinstall (Step 4) |
| Forgot the dashboard password | | At the mini PC: `sudo ff-reset-password` (back to `Firewall`) |
| The mini PC does not come back after a power cut | BIOS power-loss setting not set | Step 3 |

Still stuck: [docs/recovery.md](docs/recovery.md) has every recovery command. The file `/var/log/family-firewall-install.log` and the output of `sudo ff-cutover` and `sudo ff-status` show what each part is doing.

---

## 7. First-time setup in the dashboard

Do these once, in this order. Every step shows the screen you will see.

### 7.1 Open the dashboard and sign in

On a phone or computer **connected to your home Wi-Fi**, open **https://192.168.1.53**.

The first time, the browser warns that the certificate is not trusted. That is expected: the mini PC made its own certificate. Choose *Advanced > Continue* (Chrome/Edge) or *Show details > visit this website* (Safari). To remove the warning for good, install the mini PC's certificate on your devices ([docs/security-model.md](docs/security-model.md#https-certificate)).

Sign in with:

| Username | Password |
|---|---|
| `admin` | `Firewall` |

![Sign in](docs/images/01-login.png)

### 7.2 Change the password (do this first)

The dashboard opens **Settings** and shows a banner on every page until you do this. Because the default password is published in this README, **nothing else can be saved until it is changed** (you can still look around). Fill in the current password (`Firewall`), then a new one with at least 10 characters and three of: lowercase, uppercase, digits, symbols. Click **Change password**.

![Change password](docs/images/26-change-password.png)

Optional, recommended: in the same page, **Two-step sign-in > Set up two-step sign-in**, scan the QR code with your authenticator app, type the 6-digit code and click **Turn on**.

![Settings](docs/images/12-settings.png)

### 7.3 Protect your own devices

1. Click **Devices** in the left menu. Every device that reconnected in Step 11 is listed.
2. Click **your own phone**, tick **Protected admin device**, click **Save identity**. Repeat for your laptop.

Protected devices can never be paused or filtered, so you cannot lock yourself out. Emergency lockdown requires at least one.

![Devices](docs/images/03-devices.png)

### 7.4 Add the people in your family

1. Click **People & groups** > **Add person**.
2. Type a name (for example `Omar`), pick a colour, click **Save**. Repeat for each family member.

![Add person](docs/images/20-add-person.png)

### 7.5 Give every device a name, an owner and a group

1. Still on **People & groups**, scroll to **Assign devices**.
2. For each device pick the **person** and the **group**: *Children*, *Adults*, *Guests* or *IoT*. Changes save straight away.
3. To rename a device, open it from **Devices**, edit **Friendly name** and **Type**, click **Save identity**.

![People and groups](docs/images/14-people-groups.png)

### 7.6 Reserve an address for each child's device

1. **Devices** > click the device > **Reserve an address** > keep the suggested address > **Reserve**.
2. On the child's phone, turn off the **private Wi-Fi address** for your network so it keeps one identity (iPhone: Settings > Wi-Fi > (i) > Private Wi-Fi Address: Off; Android: Wi-Fi > network > Privacy > Use device MAC). If the device then shows up twice, open the old entry and use **Merge into another record**.

![Reserve an address](docs/images/19-reserve-address.png)

The device page then shows the **Effective policy**: what applies right now and why, the next scheduled change, and **Verify now**, which checks that the live firewall and DNS filter really hold the rule.

![Device detail](docs/images/04-device-detail.png)

### 7.7 Decide what happens with unknown devices

**Settings > Rules and protection > New devices that nobody has confirmed**: *Allow internet, alert me* (default) or *Block internet until I confirm them*. Click **Save**.

### 7.8 Create your first schedule (for example, bedtime)

1. **Schedules** > **New schedule**.
2. Name `Bedtime`. Under **Time windows** click the days (Sun to Thu), set **From** 21:00 and **To** 07:00 (overnight windows are fine). **Save**.

![New schedule](docs/images/21-new-schedule.png)

A schedule does nothing on its own; the next step uses it.

### 7.9 Create an internet rule that uses the schedule

1. **Internet access** > **New internet rule**.
2. Rule name `Kids bedtime`. **Applies to**: *A group* > *Children*. **What it does**: *Block internet*. **When**: *Bedtime*. Click **Create rule**.

![New internet rule](docs/images/22-internet-rule.png)

### 7.10 Filter content

1. **Content filtering** > **New content rule**.
2. **Applies to**: *Whole network* (or *A group* > *Children*). Tick **Adult content**, **Malware and phishing**, **Gambling**. **When**: *Always*. Click **Create rule**.
3. Optional: **Add domain** to always allow a school site (for example `khanacademy.org`) for *Children*.

![New content rule](docs/images/23-content-rule.png)

### 7.11 Check the ad and tracker block lists

The lists from the EspHOLE and Smart PieHOLE ad blockers are loaded during installation and block ads and trackers for **every** device, children and adults alike.

1. **Content filtering** > scroll to **Ad and tracker block lists**.
2. Each list shows where it came from, how many domains it blocks and when it was last refreshed (every 24 hours). The total at the top should be several hundred thousand rules.
3. If something stops working (for example YouTube videos on one TV), switch **YouTube ad servers** off with its checkbox; the change applies within seconds. **Update lists now** downloads every list again.
4. **Never blocked by these lists** shows the allowlist (WhatsApp, Microsoft sign-in, government sign-in services, banks and internet providers). Your own app and domain rules still win for a child's device.

![Ad and tracker block lists](docs/images/27-blocklists.png)

### 7.12 Block apps and games (optional)

1. **App / service control** > **New app rule**.
2. Pick the device or group, tick the apps (for example *Roblox*, *Fortnite*, *TikTok*), choose **When** (always or a schedule), click **Create rule**. Each app shows how it is blocked and how reliable that is.

![App rule editor](docs/images/15-rule-editor.png)

### 7.13 Try a pause, then resume

1. **Overview** (or **Internet access**) > **Pause** on a child's device > pick *15 min* > **Pause now**.
2. On that device, a website no longer loads. Click **Resume** and it works again.

![Pause dialog](docs/images/16-pause-dialog.png)

### 7.14 Know where the emergency switch is

**Internet access** > **Turn lockdown on** takes every device offline except protected admin devices. It asks for confirmation first. Click **Turn lockdown off** to end it.

![Lockdown confirmation](docs/images/24-lockdown-confirm.png)

### 7.15 Add a second account (optional)

**Settings > Users > Add user**: a *Viewer* can see dashboards but cannot change rules; an *Admin* can do everything.

![Add user](docs/images/25-add-user.png)

### 7.16 Check system health

**System health** should show every service **OK**, both ports **up** with their speed (2.5 Gb/s to a 2.5G device, 1 Gb/s to a Gigabit router), and a normal CPU temperature.

![System health](docs/images/13-system-health.png)

Setup is complete. The **Overview** page is now your home screen:

![Overview](docs/images/02-overview.png)

---

## 8. Everyday tasks

| I want to... | Do this |
|---|---|
| Stop a device's internet for dinner | Overview > tile > **Pause** > 45 min |
| Give one more hour tonight | Device page > **Allow for a while** > 1 h |
| Bedtime every night | Schedules > New schedule "Bedtime" (Sun to Thu 21:00 to 07:00) > Internet access > New internet rule > group Children, Block internet, When: Bedtime |
| No games on school nights | App / service control > New app rule > Block Roblox, Fortnite, PlayStation... > When: a Mon to Thu schedule |
| Block adult content for everyone | Content filtering > New content rule > Whole network > Adult content, Malware, Gambling |
| Unblock a school site | Content filtering > Add domain > Always allow > group Children |
| Take everything offline now | Internet access > **Turn lockdown on** |
| Add a viewer account for your partner | Settings > Users > Add user (viewer or admin) |
| ISP TV box stops working after cutover | Gateway mode: cable the TV box straight to the ISP router. Single-port mode: Devices > the TV box > tick **Send directly to the router** > Save, then restart the box |

Rules are evaluated in this order: **protected admin device** > **emergency lockdown** > **device** rules > **group** rules > **whole network** rules > unknown-device default. Inside one level, a temporary pause or exception beats a rule; among rules, higher priority wins and at equal priority **block beats allow**.

---

## 9. Commands and file locations

The firewall starts by itself at power-on; nothing has to be started by hand. These are the commands for checking and maintaining it (on the mini PC's keyboard, or `ssh youruser@192.168.1.53`).

| I want to... | Command |
|---|---|
| See if everything is running | `sudo ff-status` |
| See the cutover / network checklist | `sudo ff-cutover` |
| Restart the dashboard | `sudo systemctl restart ff-web` |
| Restart the firewall daemon (rules reload from disk) | `sudo systemctl restart ff-policyd` |
| Restart the DNS filter | `sudo systemctl restart AdGuardHome` |
| Restart DHCP | `sudo systemctl restart dnsmasq` |
| Restart the status screen | `sudo systemctl restart ff-kiosk` (text version: `ff-kiosk-tty`) |
| Read the logs of a service | `journalctl -u ff-web -n 100` (or `ff-policyd`, `AdGuardHome`, `dnsmasq`, `caddy`, `ff-kiosk`) |
| Follow logs live | `journalctl -u ff-web -u ff-policyd -f` |
| Show the live firewall rules | `sudo nft list table inet ff` |
| Show DHCP leases | `cat /var/lib/misc/dnsmasq.leases` |
| See the ad block lists, rule counts, last update | `sudo ff-blocklists status` |
| Apply edits to `blocklists/sources.json` or the allowlist | `sudo ff-blocklists sync` |
| Download every block list again now | `sudo ff-blocklists update` |
| Back up now | `sudo ff-backup` |
| Restore a backup | `sudo ff-restore /var/lib/family-firewall/backups/<file>.json` |
| Internet down, dashboard unreachable | `sudo ff-recover open` |
| Forgot the dashboard password | `sudo ff-reset-password` |
| Reboot the mini PC | `sudo reboot` (back online in about a minute) |
| Shut it down | `sudo poweroff` (gateway mode: the house is offline until it is back) |

| Where things live | Path |
|---|---|
| Your settings | `/etc/family-firewall/firewall.env` |
| Block-list catalog (sources, allowlist, bypass signals) | `/opt/family-firewall/blocklists/` ([blocklists/README.md](blocklists/README.md)) |
| Your own extra allowed domains | `/etc/family-firewall/allowlist.local.txt` (one per line, then `sudo ff-blocklists sync`) |
| Installed program | `/opt/family-firewall` |
| Database, backups, state | `/var/lib/family-firewall` |
| Install log | `/var/log/family-firewall-install.log` |
| Cutover log | `/var/log/family-firewall-cutover.log` |

| Web address (from home Wi-Fi) | What |
|---|---|
| https://192.168.1.53 | Dashboard |
| https://192.168.1.53/api/docs | API documentation |
| https://192.168.1.53:8443 | AdGuard Home's own page, for advanced troubleshooting (user `ffadmin`, password = `FF_ADGUARD_PASS` in `firewall.env`) |

To change a setting in `firewall.env` (for example the fail mode): edit it with `sudo nano /etc/family-firewall/firewall.env`, then run `sudo ./installer/install.sh` again from the project folder (it keeps your data). More: [docs/operations.md](docs/operations.md).

---

## 10. Upgrade, backup and uninstall

```bash
cd ~/minipc-family-firewall && git pull
sudo ff-backup                         # safety copy first
sudo ./installer/install.sh            # re-runs safely, keeps your config and data
```

- Backups: nightly at 03:00 to `/var/lib/family-firewall/backups`, plus **Settings > Backup and restore** and `sudo ff-backup` / `sudo ff-restore <file>`. See [docs/backup-restore.md](docs/backup-restore.md).
- Uninstall: put the network back first (router DHCP and Wi-Fi on, access point back to router mode), then `sudo ./installer/uninstall.sh` (add `--purge` to delete data and AdGuard Home).

---

## 11. Troubleshooting and recovery

Problems during installation are covered in [6.12 Common problems](#612-common-problems-during-installation). For a running system:

**The internet is down for everyone and the dashboard does not open.** On the mini PC (keyboard + screen, or SSH to 192.168.1.53):

```bash
sudo ff-recover open      # base rules, internet for everyone, no restrictions
sudo ff-status
```

**Locked out of the dashboard / forgot the password:**

```bash
sudo ff-reset-password    # admin back to "Firewall", two-step sign-in removed
```

**A port shows 100 Mb/s or keeps dropping:** replace the cable (Cat5e or Cat6), check `sudo ff-status`. EEE is already off; on Intel I225-V early revisions see [docs/hardware.md](docs/hardware.md#network-port-chips).

**The mini PC is dead and nobody has internet:**
- Gateway mode: plug the access point straight into the ISP router, switch the ISP router's Wi-Fi back on (or the access point back to router mode). Devices recover within minutes.
- Single-port mode: on the router, turn DHCP back on.

More: [docs/recovery.md](docs/recovery.md), [docs/operations.md](docs/operations.md).

---

## 12. FAQ

**Do I need a subscription or a cloud account?**
No. Everything runs on the mini PC in your home. It only goes online to download software updates and refresh the block lists.

**Do I need to install anything on my children's phones or tablets?**
No. The firewall works at the network level, so it covers every device that uses your home internet, including TVs, consoles and guests' devices.

**Will it slow down my internet?**
Not in gateway mode: download and upload use separate 2.5 Gbit/s ports. See [Will it slow the internet down?](#will-it-slow-the-internet-down).

**Can a determined child get around it?**
Some ways are closed (manual DNS, DNS over TLS, known DoH resolvers, known VPN and proxy endpoints) and the alerts tell you about new or unknown devices. Mobile data and VPNs that look like normal HTTPS traffic cannot be stopped by any home firewall. The honest list is in [section 3](#3-what-it-can-and-cannot-do).

**Can it read my family's messages or see which pages they read?**
No. It does not decrypt HTTPS. It sees which device talks to which domain name and how much data it uses, never page contents or messages.

**What happens if the mini PC breaks or the power goes off?**
In gateway mode the house is offline until the mini PC is back. Set the BIOS to power on after a power cut ([Step 3](#step-3-bios-settings-on-the-mini-pc-5-minutes)), consider a small UPS, and keep the [two-minute recovery steps](#11-troubleshooting-and-recovery) at hand.

**Does it work with my internet provider?**
Yes, if your provider's router has an Ethernet LAN port and lets you change its LAN address (gateway mode) or turn off its DHCP server (single-port mode). Some provider TV boxes must stay cabled to the provider's router.

**Does it support IPv6?**
Filtering is done on IPv4. Forwarded IPv6 traffic is dropped so devices cannot slip around the rules, and the dashboard warns you if IPv6 is still active on your router's LAN. Turning IPv6 off on the router's LAN is part of the switch-over.

**Can I manage it when I am away from home?**
Not directly, by design: the dashboard is only reachable from your home network. If you already run a VPN into your home, you can use the dashboard through it.

**Can I use different hardware?**
Any 64-bit x86 PC with two Ethernet ports should work; with one port you can use single-port mode. Run `sudo ./installer/preflight.sh`: it checks the machine before anything is installed. See [docs/hardware.md](docs/hardware.md).

**Where do the ad block lists come from, and can I change them?**
From well-known public lists, catalogued in [blocklists/sources.json](blocklists/sources.json). Switch them on and off in the dashboard, or edit the catalog ([blocklists/README.md](blocklists/README.md)).

---

## 13. For developers

### 13.1 Try it on any PC (demo mode)

Runs the real dashboard, policy engine and scheduler with simulated devices and traffic. Nothing touches your network.

```bash
git clone https://github.com/RamyRedaM/Powerful-Firewall-Over-Mini-PC.git && cd Powerful-Firewall-Over-Mini-PC
python3 -m venv .venv && . .venv/bin/activate
pip install -r backend/requirements.txt
FF_DEMO=1 FF_DB=/tmp/ff-demo.db FF_CONFIG=/nonexistent python -m backend.app.main
```

Open http://127.0.0.1:8080 and sign in with `admin` / `Firewall`. The status screen is at http://127.0.0.1:8080/kiosk.

### 13.2 Tests, audit and performance

```bash
pip install -r requirements-dev.txt
python -m pytest                                                     # 96 tests: units, API security, every API route
sudo python3 tests/netns/enforcement_test.py                         # real-kernel enforcement, both modes
sudo python3 tests/netns/performance_test.py --mode gateway          # 12 simulated devices, 2.5G ports
python tests/ui/ui_audit.py http://127.0.0.1:8080                    # browser sweep of every page and dialog (demo mode)
```

**Full system audit:** [docs/AUDIT.md](docs/AUDIT.md) covers every function (79 API routes, 12 pages, policy engine, firewall daemon, DNS filter against a real AdGuard Home, installer and tools). It found 9 problems, all fixed in this release; the two most important were an installer stop with the current AdGuard Home and the default password being usable for changes.

The enforcement test builds a miniature home network out of Linux network namespaces, gives the firewall the mini PC's port names (`enp2s0` LAN, `enp1s0` WAN), and runs the real policy daemon: it checks that blocked devices really lose internet, other devices do not, DNS is redirected, DNS-over-TLS is refused, nothing on the mini PC is reachable from the WAN side, ports are blocked per device, lockdown spares admin devices, rules survive a restart, invalid updates leave the previous rules in force, fail-closed works, and unprivileged users cannot talk to the daemon. Latest results: [docs/testing.md](docs/testing.md), [docs/performance.md](docs/performance.md).

### 13.3 Repository layout

```text
Powerful-Firewall-Over-Mini-PC/
  README.md                 this guide
  config/                   firewall.env.example (all settings, documented)
  installer/                preflight.sh, install.sh, configure-network.sh (ff-cutover), netstack.sh,
                            ifupdown_strip.py, rollback-network.sh, uninstall.sh
  policyd/                  ff_policyd.py (root daemon), nft_render.py (ruleset renderer)
  backend/app/              FastAPI app: auth, db, policy engine, scheduler, collectors, AdGuard sync, demo
  frontend/                 dashboard (HTML/CSS/JS, no build step), login, kiosk page, vendored Chart.js and font
  kiosk/                    text-mode status screen
  blocklists/               ad / tracker block lists, allowlist and bypass signals (from EspHOLE and Smart PieHOLE)
  network/                  dnsmasq, Caddy and sysctl templates
  services/systemd/         ff-policyd, ff-web, ff-kiosk, ff-kiosk-tty, ff-nic-tune units
  migrations/               SQLite schema
  scripts/                  make_diagrams.py (draws the docs/images diagrams), ff-recover, ff-status, ff-nic-tune, ff-blocklists, ff-reset-password, ff-backup, ff-restore, AdGuard setup, screenshots
  tests/                    unit, integration (API security, every route), netns (kernel enforcement, performance), ui (browser sweep)
  docs/                     architecture, topology, hardware, security, limitations, operations, recovery, backup, testing, API, AUDIT
```

API documentation is generated live at **https://192.168.1.53/api/docs** (OpenAPI, sign in first). See [docs/api.md](docs/api.md).

---

## 14. Contributing and support

- **Questions and problems:** open an issue on GitHub. Include what you did, what you expected, and the output of `sudo ff-status` and `sudo ff-cutover` (remove anything private).
- **Security problems:** please do not post them in a public issue. Contact the maintainer privately through GitHub first.
- **Pull requests:** welcome. Run `python -m pytest` and, for dashboard changes, the browser sweep in [13.2](#132-tests-audit-and-performance) before you submit. Keep the installer safe to re-run, and keep every network change reversible.
- **Release notes:** [CHANGELOG.md](CHANGELOG.md).

---

## License

Copyright (C) 2026 Ramy REDA.

This program is free software: you can redistribute it and/or modify it under the terms of the **GNU General Public License version 3** (GPL-3.0) as published by the Free Software Foundation. It is distributed WITHOUT ANY WARRANTY; see [LICENSE](LICENSE) for the full text.

Bundled third-party files keep their own licenses: Chart.js (MIT, `frontend/vendor/chart.js.LICENSE.md`) and the Manrope font (SIL Open Font License, `frontend/fonts/Manrope-OFL.txt`). AdGuard Home is downloaded at install time from its official releases (GPL-3.0).
