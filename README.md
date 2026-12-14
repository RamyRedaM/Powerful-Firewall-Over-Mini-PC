# Mini PC Family Firewall

A family network firewall for an **x86-64 mini PC with two 2.5 Gigabit Ethernet ports**, built and documented for the **origimagic C4 Air** (AMD Ryzen 5 3500U, 8 GB DDR4, 256 GB SSD, dual 2.5G LAN). It sits between your internet connection and your Wi-Fi, so every device in your home passes through it, and lets you, from a web dashboard:

- see every device on the network, who it belongs to, and how much it uses
- pause the internet for any device right now, or on a schedule (bedtime, homework time, school nights)
- block apps and services (TikTok, Roblox, YouTube, Steam and more) per device or per group
- filter content categories (adult, gambling, social media, games, streaming, dating) and force Safe Search
- block ads, trackers and smart-TV telemetry for the whole house with the block lists from the **EspHOLE** and **Smart PieHOLE** projects ([blocklists/](blocklists/README.md))
- watch live and historical traffic, DNS statistics, alerts and reports

A monitor on the mini PC (HDMI, DisplayPort or USB-C) shows a live health board: internet status, bandwidth, devices online, blocked lookups, CPU, temperature and the state of each service. The full dashboard is only available when you sign in from a browser on your home network.

This is the mini PC edition of [powerful-firewall-Over-Raspberry-pie-5](https://github.com/RamyRedaM/powerful-firewall-Over-Raspberry-pie-5). The dashboard, policy engine and firewall daemon are the same; the hardware layer, installer, network handling and defaults are rebuilt for the mini PC. What changed: [Coming from the Raspberry Pi edition](#15-coming-from-the-raspberry-pi-edition).

![Overview dashboard](docs/images/02-overview.png)

> Screenshots come from the built-in demo mode (simulated household data). Your dashboard shows your real devices.

---

## Contents

1. [How it works](#1-how-it-works)
2. [Downloads and shopping list](#2-downloads-and-shopping-list)
3. [Step-by-step installation](#3-step-by-step-installation)
4. [Step-by-step setup in the dashboard](#4-step-by-step-setup-in-the-dashboard)
5. [Running it day to day](#5-running-it-day-to-day)
6. [Dashboard tour](#6-dashboard-tour)
7. [The status screen](#7-the-status-screen)
8. [Everyday tasks](#8-everyday-tasks)
9. [What it can and cannot do](#9-what-it-can-and-cannot-do)
10. [Recovery and troubleshooting](#10-recovery-and-troubleshooting)
11. [Try it on any PC (demo mode)](#11-try-it-on-any-pc-demo-mode)
12. [Tests and performance](#12-tests-and-performance)
13. [Upgrade, backup, uninstall](#13-upgrade-backup-uninstall)
14. [Repository layout](#14-repository-layout)
15. [Coming from the Raspberry Pi edition](#15-coming-from-the-raspberry-pi-edition)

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

## 2. Downloads and shopping list

Everything you need, in the order you need it. Nothing else has to be downloaded by hand: the installer fetches the rest.

### 2.1 Hardware checklist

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

### 2.2 Files to download on your laptop (before you start)

| # | What | Where to get it | Why |
|---|---|---|---|
| 1 | **Debian 13 "netinst" ISO, amd64** (under 1 GB), and the `SHA256SUMS` file next to it | https://www.debian.org/distrib/netinst (choose **amd64**) | The operating system for the mini PC |
| 2 | **balenaEtcher** (Windows, macOS, Linux) or **Rufus** (Windows) | https://etcher.balena.io or https://rufus.ie | Writes the ISO to the USB stick |
| 3 | An **SSH client** | Built into Windows 10/11 (PowerShell / Terminal), macOS and Linux (`ssh`). Optional: PuTTY from https://www.putty.org | To type commands on the mini PC from your laptop |
| 4 | Optional: an **authenticator app** on your phone (Google Authenticator, Microsoft Authenticator, 1Password) | Your phone's app store | Two-step sign-in to the dashboard |

Alternative OS: **Ubuntu Server 24.04 LTS** (amd64) from https://ubuntu.com/download/server also works; the graphical status screen then falls back to the text version.

### 2.3 Downloaded on the mini PC (by you, then by the installer)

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

## 3. Step-by-step installation

The install has two phases. **Phase 1 (Steps 1 to 8) changes nothing on your home network** and can be done any time. **Phase 2 (Steps 9 to 11, the cutover)** switches your home over and takes about 20 minutes. Plan it for a quiet moment. Each step lists the actions, then what you should see.

### Step 1. Check the ISO you downloaded (laptop, 2 minutes)

On your laptop, in the folder with the ISO and `SHA256SUMS`:

```powershell
# Windows PowerShell
Get-FileHash .\debian-13*-amd64-netinst.iso -Algorithm SHA256
```
```bash
# macOS / Linux
shasum -a 256 debian-13*-amd64-netinst.iso
```

**You should see** the same long number as the matching line in `SHA256SUMS`. If not, download the ISO again.

### Step 2. Write the USB stick (laptop, 5 minutes)

1. Open **balenaEtcher** > **Flash from file** > pick the ISO > **Select target** > your USB stick > **Flash**.
   (Rufus: Device = the USB stick, Boot selection = the ISO, Partition scheme = **GPT**, Target = **UEFI**, Start, accept "Write in ISO image mode".)
2. Eject the stick.

### Step 3. BIOS settings (mini PC, 3 minutes)

1. Connect keyboard, monitor and power to the mini PC. Do not insert the USB stick yet.
2. Power on and tap **Del** (some models: **F7** or **F2**) until the BIOS opens.
3. Set **Restore on AC power loss** (may be called "Power on after power failure" or "AC Power Loss") to **Power On**.
4. Optional: set **Wake on LAN** to Disabled.
5. **Save and exit** (usually **F10**).

Details and other settings: [docs/hardware.md](docs/hardware.md#bios--uefi-settings-once-before-installing-linux).

### Step 4. Install Debian (mini PC, 20 to 30 minutes)

1. Plug **one** Ethernet cable from either mini PC port into your current router (the installer downloads packages).
2. Insert the USB stick, power on and tap **F7** (or the boot-menu key shown at start-up; some models use **F11** or **F12**). Pick the **USB stick** (the "UEFI:" entry).
3. Choose **Graphical install** and answer:

| Screen | Answer |
|---|---|
| Language / location / keyboard | Yours, for example English, United Arab Emirates, American English |
| Network interface | The port that has the cable (the one whose link is up). If asked for firmware, choose **Yes** |
| Hostname | `firewall` |
| Domain name | leave empty |
| Root password | leave **empty** (your user then gets `sudo`) |
| Full name / username / password | Your choice. This is the Linux login, separate from the dashboard. Write it down |
| Time zone | Yours, for example `Asia/Dubai` (Debian may ask for a region first) |
| Partitioning | **Guided - use entire disk** > the internal SSD > **All files in one partition** > **Finish** > **Yes** |
| Package manager mirror | A mirror near you (for the UAE: any nearby, or `deb.debian.org`) |
| Software selection | **Untick** "Debian desktop environment" and "GNOME". **Tick** "SSH server" and "standard system utilities" |

4. When it says **Installation complete**, remove the USB stick and press **Continue**. The mini PC reboots to a text login prompt.

**You should see** `firewall login:` on the monitor. Sign in with your username and password, then type `ip -4 addr` and note the address after `inet` on the Ethernet port (for example `192.168.1.40`).

> If this mini PC shipped with Windows, Step 4 erases it.

### Step 5. Connect from your laptop and update (5 to 10 minutes)

From your laptop (same network as the mini PC):

```bash
ssh youruser@192.168.1.40          # the address you noted in Step 4
sudo apt update && sudo apt full-upgrade -y
sudo reboot
```

Wait one minute, then connect again with the same `ssh` command.

> You can also do every step directly on the mini PC's keyboard and monitor instead of SSH.

### Step 6. Download this project onto the mini PC (1 minute)

```bash
sudo apt install -y git
git clone https://github.com/RamyRedaM/Powerful-Firewall-Over-Mini-PC.git minipc-family-firewall
cd minipc-family-firewall
```

**You should see** `Cloning into 'minipc-family-firewall'... done.` and `ls` shows `installer`, `backend`, `docs` and the other folders.

### Step 7. Run the preflight check (read-only, 1 minute)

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

Your port names, chip and speeds may differ; a port connected to a Gigabit router shows 1000 Mb/s, which is normal. **Fix anything marked FAIL** before continuing. A `CHECK` about IPv6 or the clock is fine at this stage.

### Step 8. Install the firewall (phase 1, safe, 5 to 10 minutes)

```bash
sudo ./installer/install.sh
```

The installer lists the Ethernet ports, marks the one cabled to your router today, and asks a few questions. **Press Enter to accept each default** in brackets unless you know you need something else:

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

| Question | What to answer |
|---|---|
| Topology | `gateway` if your Wi-Fi router or mesh has Access Point mode, otherwise `single` |
| WAN interface | The port that stays cabled to the ISP router (suggested: the one cabled today) |
| LAN interface | The other port. It will go to your access point |
| Static IP | Keep `192.168.1.53` unless your home already uses that address |
| LAN subnet / DHCP pool | Keep the defaults |
| Fail mode | `closed` for children's safety, `open` if internet must never stop |
| Status screen | `yes` if a monitor stays connected |

It then installs the packages and firmware, AdGuard Home, the firewall daemon, the dashboard, the 2.5G port tuning and the status screen, turns the unused Wi-Fi and Bluetooth radios off, and ends with:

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

Your answers are saved in `/etc/family-firewall/firewall.env` ([example with every setting explained](config/firewall.env.example)). The full log is in `/var/log/family-firewall-install.log`.

> **About the fail mode.** *Closed* means if the saved rules cannot be loaded at boot, managed devices get no internet until you fix it (children cannot get around a broken firewall, but the house is offline). *Open* keeps the internet up without restrictions. You can change it later in `firewall.env`.

Reboot once so the firmware and port tuning load cleanly: `sudo reboot`.

### Step 9. Cutover: prepare (phase 2 starts here)

**Do Steps 9 to 11 at the mini PC with its keyboard and monitor.** Addresses change during these steps, so SSH sessions drop.

Show the checklist and current status at any time:

```bash
sudo ff-cutover
```

**Gateway mode**

1. **Tell the two ports apart:**
   ```bash
   sudo ff-cutover blink
   ```
   The **WAN** port's lights flash for 10 seconds. Put a sticker "WAN" on it and "LAN" on the other.
2. **ISP router** (from a laptop on its Wi-Fi, admin page often http://192.168.1.1):
   - Change its **LAN IP address to 192.168.100.1**, subnet mask 255.255.255.0. Keep its **DHCP server on** (it will only serve the mini PC).
   - Turn **its Wi-Fi off** (2.4 GHz and 5 GHz).
   - Optional, recommended: turn **IPv6 on the LAN** off.
   - Save. The router restarts with its new address.
3. **Your Wi-Fi router or mesh:** switch it to **Access Point / bridge mode** (its DHCP turns off with it). Keep its Wi-Fi name and password so devices reconnect by themselves.

**Single-port mode**

1. ISP router admin page ready (often http://192.168.1.1). Nothing to change yet.

### Step 10. Cutover: switch over

**Gateway mode**

1. Give the mini PC its addresses:
   ```bash
   sudo ff-cutover ip
   ```
   Type `YES`. The LAN port gets **192.168.1.53**, the WAN port takes its address from the ISP router.
2. **Cables:** ISP router LAN port to the mini PC **WAN** port. Mini PC **LAN** port to the access point's uplink / LAN port.
3. **Confirm within 5 minutes**, otherwise the old settings come back by themselves:
   ```bash
   sudo ff-confirm-network
   ```
   You should see: `New network settings kept.`
4. Turn on DHCP for the home network:
   ```bash
   sudo ff-cutover dhcp
   ```
   Type `YES`. You should see: `DHCP running.`

**Single-port mode**

1. `sudo ff-cutover ip`, type `YES`. Reconnect with `ssh youruser@192.168.1.53` (or stay on the keyboard), then `sudo ff-confirm-network`.
2. On the ISP router: make sure nothing else uses 192.168.1.53, turn **off** its **DHCP server**, turn **off IPv6 on the LAN**. Save.
3. `sudo ff-cutover dhcp`, type `YES`.

### Step 11. Reconnect the devices and verify

1. On each phone, tablet and laptop, turn Wi-Fi **off and on** (TVs, consoles and IPTV boxes: restart them).
2. On one device, open the Wi-Fi details: **Router / Gateway** and **DNS** should both be **192.168.1.53**.
3. Open a website: it loads.
4. On the mini PC:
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
5. The status screen on the mini PC's monitor shows **Internet online** with green Firewall, DNS filter and DHCP dots.

**Undo the cutover at any time:** gateway mode: cable the access point back to the ISP router, put it back in router mode (or turn the ISP router's Wi-Fi on), then `sudo ff-cutover undo-dhcp`. Single-port mode: turn the router's DHCP back on, then `sudo ff-cutover undo-dhcp`. Full details: [docs/network-topology.md](docs/network-topology.md).

---

## 4. Step-by-step setup in the dashboard

Do these once, in this order. Every step shows the screen you will see.

### 4.1 Open the dashboard and sign in

On a phone or computer **connected to your home Wi-Fi**, open **https://192.168.1.53**.

The first time, the browser warns that the certificate is not trusted. That is expected: the mini PC made its own certificate. Choose *Advanced > Continue* (Chrome/Edge) or *Show details > visit this website* (Safari). To remove the warning for good, install the mini PC's certificate on your devices ([docs/security-model.md](docs/security-model.md#https-certificate)).

Sign in with:

| Username | Password |
|---|---|
| `admin` | `Firewall` |

![Sign in](docs/images/01-login.png)

### 4.2 Change the password (do this first)

The dashboard opens **Settings** and shows a banner on every page until you do this. Because the default password is published in this README, **nothing else can be saved until it is changed** (you can still look around). Fill in the current password (`Firewall`), then a new one with at least 10 characters and three of: lowercase, uppercase, digits, symbols. Click **Change password**.

![Change password](docs/images/26-change-password.png)

Optional, recommended: in the same page, **Two-step sign-in > Set up two-step sign-in**, scan the QR code with your authenticator app, type the 6-digit code and click **Turn on**.

![Settings](docs/images/12-settings.png)

### 4.3 Protect your own devices

1. Click **Devices** in the left menu. Every device that reconnected in Step 11 is listed.
2. Click **your own phone**, tick **Protected admin device**, click **Save identity**. Repeat for your laptop.

Protected devices can never be paused or filtered, so you cannot lock yourself out. Emergency lockdown requires at least one.

![Devices](docs/images/03-devices.png)

### 4.4 Add the people in your family

1. Click **People & groups** > **Add person**.
2. Type a name (for example `Omar`), pick a colour, click **Save**. Repeat for each family member.

![Add person](docs/images/20-add-person.png)

### 4.5 Give every device a name, an owner and a group

1. Still on **People & groups**, scroll to **Assign devices**.
2. For each device pick the **person** and the **group**: *Children*, *Adults*, *Guests* or *IoT*. Changes save straight away.
3. To rename a device, open it from **Devices**, edit **Friendly name** and **Type**, click **Save identity**.

![People and groups](docs/images/14-people-groups.png)

### 4.6 Reserve an address for each child's device

1. **Devices** > click the device > **Reserve an address** > keep the suggested address > **Reserve**.
2. On the child's phone, turn off the **private Wi-Fi address** for your network so it keeps one identity (iPhone: Settings > Wi-Fi > (i) > Private Wi-Fi Address: Off; Android: Wi-Fi > network > Privacy > Use device MAC). If the device then shows up twice, open the old entry and use **Merge into another record**.

![Reserve an address](docs/images/19-reserve-address.png)

The device page then shows the **Effective policy**: what applies right now and why, the next scheduled change, and **Verify now**, which checks that the live firewall and DNS filter really hold the rule.

![Device detail](docs/images/04-device-detail.png)

### 4.7 Decide what happens with unknown devices

**Settings > Rules and protection > New devices that nobody has confirmed**: *Allow internet, alert me* (default) or *Block internet until I confirm them*. Click **Save**.

### 4.8 Create your first schedule (for example, bedtime)

1. **Schedules** > **New schedule**.
2. Name `Bedtime`. Under **Time windows** click the days (Sun to Thu), set **From** 21:00 and **To** 07:00 (overnight windows are fine). **Save**.

![New schedule](docs/images/21-new-schedule.png)

A schedule does nothing on its own; the next step uses it.

### 4.9 Create an internet rule that uses the schedule

1. **Internet access** > **New internet rule**.
2. Rule name `Kids bedtime`. **Applies to**: *A group* > *Children*. **What it does**: *Block internet*. **When**: *Bedtime*. Click **Create rule**.

![New internet rule](docs/images/22-internet-rule.png)

### 4.10 Filter content

1. **Content filtering** > **New content rule**.
2. **Applies to**: *Whole network* (or *A group* > *Children*). Tick **Adult content**, **Malware and phishing**, **Gambling**. **When**: *Always*. Click **Create rule**.
3. Optional: **Add domain** to always allow a school site (for example `khanacademy.org`) for *Children*.

![New content rule](docs/images/23-content-rule.png)

### 4.11 Check the ad and tracker block lists

The lists from your EspHOLE and Smart PieHOLE ad blockers are loaded during installation and block ads and trackers for **every** device, children and adults alike.

1. **Content filtering** > scroll to **Ad and tracker block lists**.
2. Each list shows where it came from, how many domains it blocks and when it was last refreshed (every 24 hours). The total at the top should be several hundred thousand rules.
3. If something stops working (for example YouTube videos on one TV), switch **YouTube ad servers** off with its checkbox; the change applies within seconds. **Update lists now** downloads every list again.
4. **Never blocked by these lists** shows the allowlist (WhatsApp, Microsoft sign-in, UAE PASS, banks and ISPs). Your own app and domain rules still win for a child's device.

![Ad and tracker block lists](docs/images/27-blocklists.png)

### 4.12 Block apps and games (optional)

1. **App / service control** > **New app rule**.
2. Pick the device or group, tick the apps (for example *Roblox*, *Fortnite*, *TikTok*), choose **When** (always or a schedule), click **Create rule**. Each app shows how it is blocked and how reliable that is.

![App rule editor](docs/images/15-rule-editor.png)

### 4.13 Try a pause, then resume

1. **Overview** (or **Internet access**) > **Pause** on a child's device > pick *15 min* > **Pause now**.
2. On that device, a website no longer loads. Click **Resume** and it works again.

![Pause dialog](docs/images/16-pause-dialog.png)

### 4.14 Know where the emergency switch is

**Internet access** > **Turn lockdown on** takes every device offline except protected admin devices. It asks for confirmation first. Click **Turn lockdown off** to end it.

![Lockdown confirmation](docs/images/24-lockdown-confirm.png)

### 4.15 Add a second account (optional)

**Settings > Users > Add user**: a *Viewer* can see dashboards but cannot change rules; an *Admin* can do everything.

![Add user](docs/images/25-add-user.png)

### 4.16 Check system health

**System health** should show every service **OK**, both ports **up** with their speed (2.5 Gb/s to a 2.5G device, 1 Gb/s to a Gigabit router), and a normal CPU temperature.

![System health](docs/images/13-system-health.png)

Setup is complete. The **Overview** page is now your home screen:

![Overview](docs/images/02-overview.png)

---

## 5. Running it day to day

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

## 6. Dashboard tour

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

---

## 7. The status screen

The installer sets up a full-screen health board on the mini PC's monitor (no sign-in, read-only, served only to the mini PC itself). It shows internet status and uptime, live download and upload, devices online, devices paused, blocked lookups, data used today, CPU, temperature, SSD and RAM, and the state of the firewall, DNS filter and DHCP.

| 1024 x 600 | 800 x 480 |
|---|---|
| ![Kiosk 1024x600](docs/images/18-kiosk-1024x600.png) | ![Kiosk 800x480](docs/images/18-kiosk-800x480.png) |

**Monitors:** any HDMI or DisplayPort monitor, a USB-C monitor (DisplayPort Alt Mode, one cable), or a small 5 to 10 inch panel with an HDMI input. DisplayLink USB monitors are not supported. Resolution, rotation and the text-mode alternative: [docs/kiosk-screen.md](docs/kiosk-screen.md).

Paused device names are hidden on the screen by default (privacy); turn them on in **Settings**.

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

## 9. What it can and cannot do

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

## 10. Recovery and troubleshooting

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

## 11. Try it on any PC (demo mode)

Runs the real dashboard, policy engine and scheduler with simulated devices and traffic. Nothing touches your network.

```bash
git clone https://github.com/RamyRedaM/Powerful-Firewall-Over-Mini-PC.git && cd Powerful-Firewall-Over-Mini-PC
python3 -m venv .venv && . .venv/bin/activate
pip install -r backend/requirements.txt
FF_DEMO=1 FF_DB=/tmp/ff-demo.db FF_CONFIG=/nonexistent python -m backend.app.main
```

Open http://127.0.0.1:8080 and sign in with `admin` / `Firewall`. The status screen is at http://127.0.0.1:8080/kiosk.

---

## 12. Tests and performance

```bash
pip install -r requirements-dev.txt
python -m pytest                                                     # 96 tests: units, API security, every API route
sudo python3 tests/netns/enforcement_test.py                         # real-kernel enforcement, both modes
sudo python3 tests/netns/performance_test.py --mode gateway          # 12 simulated devices, 2.5G ports
python tests/ui/ui_audit.py http://127.0.0.1:8080                    # browser sweep of every page and dialog (demo mode)
```

**Full system audit:** [docs/AUDIT.md](docs/AUDIT.md) covers every function (79 API routes, 12 pages, policy engine, firewall daemon, DNS filter against a real AdGuard Home, installer and tools). It found 9 problems, all fixed in this release; the two most important were an installer stop with the current AdGuard Home and the default password being usable for changes.

The enforcement test builds a miniature home network out of Linux network namespaces, gives the firewall the mini PC's port names (`enp2s0` LAN, `enp1s0` WAN), and runs the real policy daemon: it checks that blocked devices really lose internet, other devices do not, DNS is redirected, DNS-over-TLS is refused, nothing on the mini PC is reachable from the WAN side, ports are blocked per device, lockdown spares admin devices, rules survive a restart, invalid updates leave the previous rules in force, fail-closed works, and unprivileged users cannot talk to the daemon. Latest results: [docs/testing.md](docs/testing.md), [docs/performance.md](docs/performance.md).

---

## 13. Upgrade, backup, uninstall

```bash
cd ~/minipc-family-firewall && git pull
sudo ff-backup                         # safety copy first
sudo ./installer/install.sh            # re-runs safely, keeps your config and data
```

- Backups: nightly at 03:00 to `/var/lib/family-firewall/backups`, plus **Settings > Backup and restore** and `sudo ff-backup` / `sudo ff-restore <file>`. See [docs/backup-restore.md](docs/backup-restore.md).
- Uninstall: put the network back first (router DHCP and Wi-Fi on, access point back to router mode), then `sudo ./installer/uninstall.sh` (add `--purge` to delete data and AdGuard Home).

---

## 14. Repository layout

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
  scripts/                  ff-recover, ff-status, ff-nic-tune, ff-blocklists, ff-reset-password, ff-backup, ff-restore, AdGuard setup, screenshots
  tests/                    unit, integration (API security, every route), netns (kernel enforcement, performance), ui (browser sweep)
  docs/                     architecture, topology, hardware, security, limitations, operations, recovery, backup, testing, API, AUDIT
```

API documentation is generated live at **https://192.168.1.53/api/docs** (OpenAPI, sign in first). See [docs/api.md](docs/api.md).

---

## 15. Coming from the Raspberry Pi edition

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
| Ad blocking | AdGuard starter lists | The EspHOLE and Smart PieHOLE lists, allowlist and bypass signals, switchable in the dashboard |
| Screen | micro-HDMI, DSI | HDMI, DisplayPort, USB-C |
| Config key for the LAN address | `FF_PI_IP` | `FF_HOST_IP` (`FF_PI_IP` still accepted) |

To move your devices, rules and history from a Pi, restore its backup on the mini PC: [docs/backup-restore.md](docs/backup-restore.md#moving-from-the-raspberry-pi-edition).

## License

Copyright (C) 2026 Ramy REDA.

This program is free software: you can redistribute it and/or modify it under the terms of the **GNU General Public License version 3** (GPL-3.0) as published by the Free Software Foundation. It is distributed WITHOUT ANY WARRANTY; see [LICENSE](LICENSE) for the full text.

Bundled third-party files keep their own licenses: Chart.js (MIT, `frontend/vendor/chart.js.LICENSE.md`) and the Manrope font (SIL Open Font License, `frontend/fonts/Manrope-OFL.txt`). AdGuard Home is downloaded at install time from its official releases (GPL-3.0).
