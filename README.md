# Mini PC Family Firewall

A family network firewall for an **x86-64 mini PC with two 2.5 Gigabit Ethernet ports**, built and documented for the **origimagic C4 Air** (AMD Ryzen 5 3500U, 8 GB DDR4, 256 GB SSD, dual 2.5G LAN). It sits between your internet connection and your Wi-Fi, so every device in your home passes through it, and lets you, from a web dashboard:

- see every device on the network, who it belongs to, and how much it uses
- pause the internet for any device right now, or on a schedule (bedtime, homework time, school nights)
- block apps and services (TikTok, Roblox, YouTube, Steam and more) per device or per group
- filter content categories (adult, gambling, social media, games, streaming, dating) and force Safe Search
- watch live and historical traffic, DNS statistics, alerts and reports

A monitor on the mini PC (HDMI, DisplayPort or USB-C) shows a live health board: internet status, bandwidth, devices online, blocked lookups, CPU, temperature and the state of each service. The full dashboard is only available when you sign in from a browser on your home network.

This is the mini PC edition of [powerful-firewall-Over-Raspberry-pie-5](https://github.com/RamyRedaM/powerful-firewall-Over-Raspberry-pie-5). The dashboard, policy engine and firewall daemon are the same; the hardware layer, installer, network handling and defaults are rebuilt for the mini PC. What changed: [Coming from the Raspberry Pi edition](#14-coming-from-the-raspberry-pi-edition).

![Overview dashboard](docs/images/02-overview.png)

> Screenshots come from the built-in demo mode (simulated household data). Your dashboard shows your real devices.

---

## Contents

1. [How it works](#1-how-it-works)
2. [What you need](#2-what-you-need)
3. [Step-by-step installation](#3-step-by-step-installation)
4. [First sign-in and setup in the dashboard](#4-first-sign-in-and-setup-in-the-dashboard)
5. [Dashboard tour](#5-dashboard-tour)
6. [The status screen](#6-the-status-screen)
7. [Everyday tasks](#7-everyday-tasks)
8. [What it can and cannot do](#8-what-it-can-and-cannot-do)
9. [Recovery and troubleshooting](#9-recovery-and-troubleshooting)
10. [Try it on any PC (demo mode)](#10-try-it-on-any-pc-demo-mode)
11. [Tests and performance](#11-tests-and-performance)
12. [Upgrade, backup, uninstall](#12-upgrade-backup-uninstall)
13. [Repository layout](#13-repository-layout)
14. [Coming from the Raspberry Pi edition](#14-coming-from-the-raspberry-pi-edition)

---

## 1. How it works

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
- If your ISP router stays in front (usual in the UAE), its LAN moves to a different subnet (for example 192.168.100.0/24) and its own Wi-Fi is switched off.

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
| **AdGuard Home** | DNS filtering, per-device app and category blocking, Safe Search, query log | Maintained service lists and per-client settings with an API |
| **ff-web** (FastAPI, this repo) | Dashboard, API, policy engine, scheduler, statistics | One place for every decision |
| **Caddy** | HTTPS for the dashboard, LAN address only | Automatic local certificate |
| SQLite | Devices, rules, schedules, traffic history | Single appliance, zero maintenance |
| cage + Chromium | Full-screen status screen on the mini PC's monitor | Lightweight Wayland kiosk |
| **ff-nic-tune** (this repo) | 2.5G port tuning at boot: fq_codel, EEE off, ring sizes | Avoids known 2.5G link drops and latency spikes |

More detail: [docs/architecture.md](docs/architecture.md), [docs/network-topology.md](docs/network-topology.md), [docs/security-model.md](docs/security-model.md).

### Will it slow the internet down?

No. In a 12-device simulation (3 laptops, 3 iPads, 4 phones, 2 IPTV boxes) with the real ruleset and 2.5G port models, gateway mode delivered the same speed as going straight to the router in each direction and with download and upload at the same time, on 1 Gbit/s and 2.5 Gbit/s lines, with 0% loss on two 4K IPTV streams. The simulation ran on a cloud VM, not on the mini PC; the Ryzen 5 3500U has far more CPU than routing 2.5 Gbit/s with these rules needs. Full results and how to measure on your own box: [docs/performance.md](docs/performance.md).

---

## 2. What you need

**Hardware**
- The mini PC (or any x86-64 mini PC with two Ethernet ports; see [docs/hardware.md](docs/hardware.md))
- **Gateway mode (recommended):** a Wi-Fi router or mesh that supports **Access Point / bridge mode**, or a separate access point
- Two **Cat5e or Cat6** Ethernet cables
- A USB stick (4 GB or more) to install Linux
- For installation: a keyboard and a monitor on the mini PC (HDMI, DisplayPort or USB-C)
- Optional: a small monitor kept on the mini PC for the status screen
- Optional: a UPS. In gateway mode, no mini PC means no internet

**Access**
- Your ISP router's admin page and password
- A computer to SSH from (or work directly on the mini PC's keyboard and screen)

**Important:** the mini PC runs its own DNS server on port 53 and becomes your home router. Install on the mini PC alone, not on a computer you use for other things. Installing Linux **erases Windows** if the box came with it.

Full hardware notes, BIOS settings and network chip details: [docs/hardware.md](docs/hardware.md).

---

## 3. Step-by-step installation

The install has two phases. **Phase 1 changes nothing on your network** and can be done any time. **Phase 2 (cutover)** switches your home over and takes about 20 minutes. Plan it for a quiet moment.

### Step 1. BIOS settings

Connect keyboard and monitor, power on, and press **Del** (or **F7**) to enter the BIOS. Set **Restore on AC power loss = Power On**, so the house gets its internet back by itself after a power cut. Save and exit. Details: [docs/hardware.md](docs/hardware.md#bios--uefi-settings-once-before-installing-linux).

### Step 2. Install Debian

1. On your computer, download the **Debian 13 netinst** image for **amd64** from debian.org, and write it to the USB stick with **balenaEtcher** or **Rufus**.
2. Plug the USB stick into the mini PC, connect **one** Ethernet port to your router, power on and press **F7** (or the boot-menu key shown at start-up) to boot from USB.
3. In the installer:
   - Hostname: `firewall`
   - Root password: leave **empty** (your user gets `sudo`)
   - Your username and a strong password (your Linux login, separate from the dashboard)
   - Timezone: yours, for example `Asia/Dubai`
   - Partitioning: **Guided, use entire disk** (the 256 GB SSD)
   - Software selection: untick **Debian desktop environment** and **GNOME**, tick **SSH server** and **standard system utilities**
4. Remove the USB stick and reboot.

> Ubuntu Server 24.04 LTS also works (it uses netplan; the cutover handles that). The graphical status screen needs Debian; on Ubuntu the installer sets up the text version.

### Step 3. Connect and update

Find the mini PC's current address in your router's device list (or on its own screen: `ip -4 addr`), then from your computer:

```bash
ssh youruser@<address>
sudo apt update && sudo apt full-upgrade -y
sudo reboot
```

### Step 4. Get the code

```bash
sudo apt install -y git
git clone https://github.com/RamyRedaM/Powerful-Firewall-Over-Mini-PC.git minipc-family-firewall
cd minipc-family-firewall
```

### Step 5. Run the preflight check (read-only)

```bash
sudo ./installer/preflight.sh
```

It reports the CPU, OS, SSD, temperature, both Ethernet ports with their chip, driver and link speed, connected monitors, the current gateway, IPv6, whether ports 53 and 67 are free, which program manages the network, and internet access. Example:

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

(Your port names, chip and speeds may differ. A port connected to a Gigabit router shows 1000 Mb/s; that is normal.)

Fix anything marked FAIL before continuing.

### Step 6. Install (phase 1, safe)

```bash
sudo ./installer/install.sh
```

The installer lists the Ethernet ports, marks the one cabled to your router today, and asks a few questions. Press Enter to accept the defaults in brackets:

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
```

The port cabled to your router today becomes **WAN** (it stays on the ISP router), the other becomes **LAN**. It then installs the packages and firmware, AdGuard Home (download verified against the official checksum), the firewall daemon, the dashboard, the 2.5G port tuning and the status screen, turns the unused Wi-Fi and Bluetooth radios off, and ends with:

```text
Phase 1 complete. Your network has not been changed yet.
  Next: sudo ff-cutover
```

Your answers are stored in `/etc/family-firewall/firewall.env` ([example](config/firewall.env.example)).

> **About the fail mode.** *Closed* means if the saved rules cannot be loaded at boot, managed devices get no internet until you fix it (children cannot get around a broken firewall, but the house is offline). *Open* keeps the internet up without restrictions. You can change it later in `firewall.env`.

### Step 7. Cutover (phase 2, changes your network)

Do this step at the mini PC with its keyboard and monitor. Show the checklist and status at any time with:

```bash
sudo ff-cutover
```

**Gateway mode**

1. **Tell the ports apart.** `sudo ff-cutover blink` flashes the WAN port's lights for 10 seconds. Label the two ports.
2. **Prepare the ISP router** (admin page, often http://192.168.1.1):
   - Change its **LAN address to 192.168.100.1** (subnet 192.168.100.0/24) so it no longer clashes with your home network. Keep its DHCP **on**: it now only serves the mini PC.
   - Turn **its Wi-Fi off**.
   - Save. Its address is now 192.168.100.1.
3. **Prepare your Wi-Fi router or mesh:** switch it to **Access Point / bridge mode** (its DHCP turns off with it).
4. **Give the mini PC its addresses**
   ```bash
   sudo ff-cutover ip
   ```
   Type `YES`. The LAN port gets 192.168.1.53, the WAN port takes its address from the ISP router. If you are on SSH, the session drops.
5. **Cables:** ISP router LAN port to the mini PC's **WAN port**. The mini PC's **LAN port** to the access point's LAN/uplink port.
6. **Confirm within 5 minutes**, otherwise the old settings come back by themselves:
   ```bash
   sudo ff-confirm-network
   ```
7. **Turn on DHCP for your home**
   ```bash
   sudo ff-cutover dhcp
   ```
8. **Reconnect devices.** Turn Wi-Fi off and on on each phone, tablet and laptop (TVs and consoles: restart them). They now receive gateway and DNS 192.168.1.53 and appear on the Devices page.

**Single-port mode**

1. `sudo ff-cutover ip`, reconnect to `ssh youruser@192.168.1.53`, `sudo ff-confirm-network`
2. On the router: make sure nothing else uses 192.168.1.53, turn **off** its **DHCP server**, turn **off IPv6 on the LAN**. Save.
3. `sudo ff-cutover dhcp`, then reconnect devices.

**Undo:** turn the router's DHCP back on (and its Wi-Fi, and the access point back to router mode in gateway mode), then `sudo ff-cutover undo-dhcp`. Full details: [docs/network-topology.md](docs/network-topology.md).

### Step 8. Check

```bash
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

---

## 4. First sign-in and setup in the dashboard

### 4.1 Open the dashboard

On a phone or computer **connected to your home Wi-Fi**, open:

**https://192.168.1.53**

The first time, the browser warns that the certificate is not trusted. That is expected: the mini PC made its own certificate. Choose *Advanced > Continue* (Chrome/Edge) or *Show details > visit this website* (Safari). To remove the warning for good, install the mini PC's certificate on your devices ([docs/security-model.md](docs/security-model.md#https-certificate)).

![Sign in](docs/images/01-login.png)

Sign in with:

| Username | Password |
|---|---|
| `admin` | `Firewall` |

### 4.2 Change the password (do this first)

Until you change it, every page shows a banner, and the dashboard takes you to **Settings** after sign-in. Pick at least 10 characters with three of: lowercase, uppercase, digits, symbols. You can also turn on **two-step sign-in** (authenticator app) on the same page.

![Settings](docs/images/12-settings.png)

### 4.3 Protect your own devices

Open **Devices**, click your own phone and laptop, tick **Protected admin device** and save. Protected devices can never be paused or filtered, so you cannot lock yourself out. Emergency lockdown requires at least one.

### 4.4 Name devices, add people, set groups

1. **People & groups**: add each family member. Built-in groups are *Children, Adults, Guests, IoT*.
2. For each device: friendly name, type, person and group. The table at the bottom of *People & groups* lets you assign many devices quickly.

![People and groups](docs/images/14-people-groups.png)

### 4.5 Reserve addresses and handle private MACs

On each device page click **Reserve an address** so the device always gets the same IP. Phones use **private (randomized) Wi-Fi addresses** by default; the dashboard marks them. For your children's devices, turn off *Private Wi-Fi address* (iPhone: Settings > Wi-Fi > (i) > Private Wi-Fi Address: Off; Android: Wi-Fi > network > Privacy > Use device MAC) so the device keeps one identity. If a device shows up twice after its address changed, use **Merge** on its page.

![Device detail](docs/images/04-device-detail.png)

The **Effective policy** panel explains exactly what applies to the device right now and why, the next scheduled change, and the enforcement status: *Configured*, then *Applied*, then **Verify now** checks the live firewall and DNS filter actually hold the rule.

### 4.6 Decide what happens with unknown devices

**Settings > Rules and protection > New devices that nobody has confirmed**: *Allow internet, alert me* (default) or *Block internet until I confirm them*.

---

## 5. Dashboard tour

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
Category rules, the method and source behind each category, Safe Search, custom categories and per-device or per-group allow and block lists (for example, always allow `khanacademy.org` for Children).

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

---

## 6. The status screen

The installer sets up a full-screen health board on the mini PC's monitor (no sign-in, read-only, served only to the mini PC itself). It shows internet status and uptime, live download and upload, devices online, devices paused, blocked lookups, data used today, CPU, temperature, SSD and RAM, and the state of the firewall, DNS filter and DHCP.

| 1024 x 600 | 800 x 480 |
|---|---|
| ![Kiosk 1024x600](docs/images/18-kiosk-1024x600.png) | ![Kiosk 800x480](docs/images/18-kiosk-800x480.png) |

**Monitors:** any HDMI or DisplayPort monitor, a USB-C monitor (DisplayPort Alt Mode, one cable), or a small 5 to 10 inch panel with an HDMI input. DisplayLink USB monitors are not supported. Resolution, rotation and the text-mode alternative: [docs/kiosk-screen.md](docs/kiosk-screen.md).

Paused device names are hidden on the screen by default (privacy); turn them on in **Settings**.

---

## 7. Everyday tasks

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

## 8. What it can and cannot do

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

## 9. Recovery and troubleshooting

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

## 10. Try it on any PC (demo mode)

Runs the real dashboard, policy engine and scheduler with simulated devices and traffic. Nothing touches your network.

```bash
git clone https://github.com/RamyRedaM/Powerful-Firewall-Over-Mini-PC.git && cd Powerful-Firewall-Over-Mini-PC
python3 -m venv .venv && . .venv/bin/activate
pip install -r backend/requirements.txt
FF_DEMO=1 FF_DB=/tmp/ff-demo.db FF_CONFIG=/nonexistent python -m backend.app.main
```

Open http://127.0.0.1:8080 and sign in with `admin` / `Firewall`. The status screen is at http://127.0.0.1:8080/kiosk.

---

## 11. Tests and performance

```bash
pip install -r requirements-dev.txt
python -m pytest                                                     # unit + API security tests
sudo python3 tests/netns/enforcement_test.py                         # real-kernel enforcement, both modes
sudo python3 tests/netns/performance_test.py --mode gateway          # 12 simulated devices, 2.5G ports
```

The enforcement test builds a miniature home network out of Linux network namespaces, gives the firewall the mini PC's port names (`enp2s0` LAN, `enp1s0` WAN), and runs the real policy daemon: it checks that blocked devices really lose internet, other devices do not, DNS is redirected, DNS-over-TLS is refused, nothing on the mini PC is reachable from the WAN side, ports are blocked per device, lockdown spares admin devices, rules survive a restart, invalid updates leave the previous rules in force, fail-closed works, and unprivileged users cannot talk to the daemon. Latest results: [docs/testing.md](docs/testing.md), [docs/performance.md](docs/performance.md).

---

## 12. Upgrade, backup, uninstall

```bash
cd ~/minipc-family-firewall && git pull
sudo ff-backup                         # safety copy first
sudo ./installer/install.sh            # re-runs safely, keeps your config and data
```

- Backups: nightly at 03:00 to `/var/lib/family-firewall/backups`, plus **Settings > Backup and restore** and `sudo ff-backup` / `sudo ff-restore <file>`. See [docs/backup-restore.md](docs/backup-restore.md).
- Uninstall: put the network back first (router DHCP and Wi-Fi on, access point back to router mode), then `sudo ./installer/uninstall.sh` (add `--purge` to delete data and AdGuard Home).

---

## 13. Repository layout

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
  network/                  dnsmasq, Caddy and sysctl templates
  services/systemd/         ff-policyd, ff-web, ff-kiosk, ff-kiosk-tty, ff-nic-tune units
  migrations/               SQLite schema
  scripts/                  ff-recover, ff-status, ff-nic-tune, ff-reset-password, ff-backup, ff-restore, AdGuard setup, screenshots
  tests/                    unit, integration (API security), netns (real kernel enforcement and performance)
  docs/                     architecture, topology, hardware, security, limitations, operations, recovery, backup, testing, API
```

API documentation is generated live at **https://192.168.1.53/api/docs** (OpenAPI). See [docs/api.md](docs/api.md).

---

## 14. Coming from the Raspberry Pi edition

| | Raspberry Pi 5 edition | Mini PC edition |
|---|---|---|
| CPU / RAM | 4 x Cortex-A76 2.4 GHz, 8 GB | Ryzen 5 3500U, 4 cores / 8 threads up to 3.7 GHz, 8 GB |
| Ethernet | 1 x 1 GbE built in (+ USB 3 adapter for gateway mode) | **2 x 2.5 GbE built in** |
| Default topology | Single-port | **Gateway** |
| OS | Raspberry Pi OS Lite (arm64) | Debian 13 / 12 or Ubuntu Server 24.04 (amd64) |
| Network stack at install | NetworkManager | NetworkManager, ifupdown or netplan; the cutover hands the ports to NetworkManager with rollback |
| Interface names | `eth0`, `eth1` | Detected (`enp1s0`, `enp2s0`, ...), `ff-cutover blink` to identify |
| Temperature / throttling | `vcgencmd` | hwmon `k10temp` (Ryzen) CPU temperature, CPU clock |
| New health checks | | Port link speed per port (alert below 1 Gbit/s), CPU clock |
| Port tuning | fq_codel | fq_codel, Energy Efficient Ethernet off, larger rings (`ff-nic-tune`) |
| Spare radios | | Wi-Fi and Bluetooth switched off |
| Screen | micro-HDMI, DSI | HDMI, DisplayPort, USB-C |
| Config key for the LAN address | `FF_PI_IP` | `FF_HOST_IP` (`FF_PI_IP` still accepted) |

To move your devices, rules and history from a Pi, restore its backup on the mini PC: [docs/backup-restore.md](docs/backup-restore.md#moving-from-the-raspberry-pi-edition).

## License

Copyright (C) 2026 Ramy REDA.

This program is free software: you can redistribute it and/or modify it under the terms of the **GNU General Public License version 3** (GPL-3.0) as published by the Free Software Foundation. It is distributed WITHOUT ANY WARRANTY; see [LICENSE](LICENSE) for the full text.

Bundled third-party files keep their own licenses: Chart.js (MIT, `frontend/vendor/chart.js.LICENSE.md`) and the Manrope font (SIL Open Font License, `frontend/fonts/Manrope-OFL.txt`). AdGuard Home is downloaded at install time from its official releases (GPL-3.0).
