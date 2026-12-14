#!/usr/bin/env bash
# Family Firewall preflight: READ-ONLY hardware and network report for the mini PC.
# Safe to run at any time. Changes nothing.
#   sudo ./installer/preflight.sh            (sudo only needed for SMART data and DHCP discovery)
set -uo pipefail

B=$'\033[1m'; G=$'\033[32m'; Y=$'\033[33m'; R=$'\033[31m'; N=$'\033[0m'
ok()   { printf "  ${G}OK${N}    %s\n" "$*"; }
warn() { printf "  ${Y}CHECK${N} %s\n" "$*"; WARN=$((WARN+1)); }
bad()  { printf "  ${R}FAIL${N}  %s\n" "$*"; FAIL=$((FAIL+1)); }
hdr()  { printf "\n${B}%s${N}\n" "$*"; }
WARN=0; FAIL=0
have() { command -v "$1" >/dev/null 2>&1; }
# physical Ethernet ports: have a PCI/USB device, are not wireless
eth_ports() {
  local d
  for d in /sys/class/net/*; do
    d=${d##*/}
    [[ -e /sys/class/net/$d/device && ! -e /sys/class/net/$d/wireless && ! -e /sys/class/net/$d/phy80211 ]] || continue
    [[ "$(cat /sys/class/net/$d/type 2>/dev/null)" == 1 ]] && echo "$d"
  done
}

hdr "System"
VENDOR=$(cat /sys/class/dmi/id/sys_vendor 2>/dev/null || echo "?")
PRODUCT=$(cat /sys/class/dmi/id/product_name 2>/dev/null || echo "?")
CPU=$(awk -F': ' '/^model name/{print $2; exit}' /proc/cpuinfo)
echo "  Machine:    $VENDOR $PRODUCT"
echo "  CPU:        ${CPU:-unknown} ($(nproc) threads)"
. /etc/os-release 2>/dev/null || true
echo "  OS:         ${PRETTY_NAME:-unknown}"
echo "  Kernel:     $(uname -r) ($(uname -m))"
[[ "$(uname -m)" == "x86_64" ]] && ok "64-bit x86 (amd64) OS" || bad "A 64-bit x86 OS (x86_64 / amd64) is required on the mini PC"
case "${ID:-}:${VERSION_ID:-0}" in
  debian:12*|debian:13*) ok "Debian ${VERSION_ID} (recommended)" ;;
  ubuntu:24.04*|ubuntu:26.04*) ok "Ubuntu ${VERSION_ID} (supported)" ;;
  *) warn "Tested on Debian 12/13 and Ubuntu Server 24.04. ${PRETTY_NAME:-This OS} may need manual steps" ;;
esac
[[ -d /sys/firmware/efi ]] && echo "  Firmware:   UEFI$(mokutil --sb-state 2>/dev/null | grep -q enabled && echo ', Secure Boot on')" || echo "  Firmware:   legacy BIOS"
MEM=$(awk '/MemTotal/{printf "%.1f", $2/1024/1024}' /proc/meminfo)
echo "  Memory:     ${MEM} GB"
awk '/MemTotal/{exit !($2 >= 3500000)}' /proc/meminfo && ok "Memory is enough (4 GB or more)" || warn "Less than 4 GB RAM"
echo "  Uptime:     $(uptime -p 2>/dev/null)"
TEMP=""
for h in /sys/class/hwmon/hwmon*; do
  case "$(cat "$h/name" 2>/dev/null)" in k10temp|zenpower|coretemp) TEMP=$(awk '{printf "%.1f", $1/1000}' "$h/temp1_input" 2>/dev/null); break ;; esac
done
[[ -z "$TEMP" ]] && TEMP=$(awk '{printf "%.1f", $1/1000}' /sys/class/thermal/thermal_zone0/temp 2>/dev/null)
echo "  CPU temp:   ${TEMP:-?} C"
if [[ -n "$TEMP" ]]; then
  awk -v t="$TEMP" 'BEGIN{exit !(t < 80)}' && ok "CPU temperature normal" || warn "CPU is hot at idle (${TEMP} C): check the fan and that the vents are clear"
fi
GOV=$(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor 2>/dev/null || echo "?")
DRV=$(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_driver 2>/dev/null || echo "?")
echo "  CPU clock:  driver=$DRV governor=$GOV"
if have timedatectl; then
  echo "  Timezone:   $(timedatectl show -p Timezone --value 2>/dev/null)"
  [[ "$(timedatectl show -p NTPSynchronized --value 2>/dev/null)" == "yes" ]] && ok "Clock synchronised" || warn "Clock not synchronised yet (schedules depend on it)"
fi

hdr "Storage"
ROOTDEV=$(findmnt -no SOURCE / 2>/dev/null)
echo "  Root:       $ROOTDEV ($(findmnt -no FSTYPE / 2>/dev/null))"
df -h / | awk 'NR==2{print "  Space:      "$4" free of "$2" ("$5" used)"}'
DISK=$(lsblk -no PKNAME "$ROOTDEV" 2>/dev/null | tail -1)
[[ -z "$DISK" ]] && DISK=$(lsblk -no PKNAME "$(readlink -f "$ROOTDEV")" 2>/dev/null | tail -1)
case "$DISK" in
  nvme*) ok "Installed on an NVMe SSD" ;;
  sd*)   [[ "$(cat /sys/block/$DISK/queue/rotational 2>/dev/null)" == 0 ]] && ok "Installed on a SATA SSD" || warn "Installed on a spinning disk or unknown drive" ;;
  mmcblk*) warn "Installed on eMMC / SD. The built-in SSD is strongly recommended for logs and the database" ;;
  *) warn "Could not identify the boot drive" ;;
esac
[[ -n "$DISK" ]] && echo "  Disk model: $(lsblk -dno MODEL,SIZE /dev/$DISK 2>/dev/null)"
if have smartctl && [[ $EUID -eq 0 && -n "$DISK" ]]; then
  smartctl -H /dev/$DISK 2>/dev/null | grep -iE "overall|result" | sed 's/^/  SMART:      /' || true
else
  echo "  SMART:      (install smartmontools and run with sudo to see drive health)"
fi

hdr "Network ports"
PORTS=$(eth_ports)
for IF in $PORTS; do
  D=$(basename "$(readlink -f /sys/class/net/$IF/device/driver 2>/dev/null)" 2>/dev/null)
  SPD=$(cat /sys/class/net/$IF/speed 2>/dev/null); [[ "$SPD" =~ ^[0-9]+$ && "$SPD" -gt 0 ]] || SPD="-"
  STATE=$(cat /sys/class/net/$IF/operstate 2>/dev/null)
  MAC=$(cat /sys/class/net/$IF/address 2>/dev/null)
  ADDR=$(ip -4 -o addr show dev "$IF" 2>/dev/null | awk '{print $4}' | paste -sd, -)
  CHIP=""
  if have lspci; then
    SLOT=$(basename "$(readlink -f /sys/class/net/$IF/device)")
    CHIP=$(lspci -s "$SLOT" 2>/dev/null | cut -d: -f3- | sed 's/^ *//')
  fi
  printf "  %-10s %-5s %5s Mb/s  driver=%-8s mac=%s  ipv4=%s\n" "$IF" "$STATE" "$SPD" "${D:-?}" "$MAC" "${ADDR:-none}"
  [[ -n "$CHIP" ]] && echo "             chip: $CHIP"
  case "$D" in
    r8169) ls /lib/firmware/rtl_nic/rtl8125* >/dev/null 2>&1 || ls /usr/lib/firmware/rtl_nic/rtl8125* >/dev/null 2>&1 \
             && ok "$IF: Realtek driver and firmware present" \
             || warn "$IF: Realtek RTL8125 firmware missing. Debian: sudo apt install firmware-realtek (non-free-firmware)" ;;
    igc)   ok "$IF: Intel I225/I226 driver (igc)" ;;
    "")    ;;
    *)     echo "             (driver $D)" ;;
  esac
  [[ "$STATE" == up && "$SPD" != "-" && "$SPD" -lt 1000 ]] && warn "$IF links at only $SPD Mb/s: use a Cat5e or Cat6 cable"
done
NIF=$(wc -w <<<"$PORTS")
if [[ $NIF -ge 2 ]]; then ok "$NIF Ethernet ports: gateway mode (recommended) is available"
elif [[ $NIF -eq 1 ]]; then warn "Only 1 Ethernet port found: single-port mode only. Check that the second port's driver loaded (dmesg | grep -i eth)"
else bad "No Ethernet port found"; fi
for W in /sys/class/net/*; do
  [[ -e $W/wireless || -e $W/phy80211 ]] && echo "  Wi-Fi:      ${W##*/} present. The firewall does not use it; the installer turns it off (FF_DISABLE_RADIOS)"
done

hdr "Display (for the status screen)"
CONNECTED=$(for c in /sys/class/drm/card*-*/status; do [[ "$(cat "$c" 2>/dev/null)" == connected ]] && basename "$(dirname "$c")"; done | sed 's/^card[0-9]*-//' | paste -sd' ' -)
[[ -n "$CONNECTED" ]] && ok "Screen connected on: $CONNECTED" || echo "  No screen connected now (HDMI, DisplayPort and USB-C all work; you can add one later)"
ls /sys/class/drm/ 2>/dev/null | grep -q '^card' && echo "  GPU driver: $(basename "$(readlink -f /sys/class/drm/card0/device/driver 2>/dev/null)" 2>/dev/null || echo '?')"

hdr "Routing and DNS"
DEF=$(ip -4 route show default 2>/dev/null | head -1)
echo "  Default route: ${DEF:-none}"
GW=$(awk '{print $3}' <<<"$DEF")
echo "  DNS servers:   $(grep -E '^nameserver' /etc/resolv.conf 2>/dev/null | awk '{print $2}' | paste -sd' ' -)"
FWD=$(sysctl -n net.ipv4.ip_forward 2>/dev/null)
[[ "$FWD" == "1" ]] && echo "  IPv4 forwarding: on (this box is routing)" || echo "  IPv4 forwarding: off (not routing yet)"
V6=$(ip -6 -o addr show scope global 2>/dev/null | awk '{print $2": "$4}' | paste -sd' ' -)
if [[ -n "$V6" ]]; then warn "Global IPv6 present ($V6). Your router hands out IPv6. In single-port mode you must turn IPv6 off on the router, or devices can bypass the firewall"
else ok "No global IPv6 on this host"; fi
if [[ -n "$GW" ]]; then
  if ping -c1 -W2 "$GW" >/dev/null 2>&1; then ok "Gateway $GW answers"; else warn "Gateway $GW does not answer ping"; fi
  echo "  Router mode:   $GW is the default gateway today, so it is acting as your router (NAT, probably DHCP)."
fi
if have nmap && [[ $EUID -eq 0 ]]; then
  echo "  DHCP servers on the LAN:"
  nmap --script broadcast-dhcp-discover 2>/dev/null | grep -E "Server Identifier|Router|Domain Name Server" | sed 's/^/    /'
else
  echo "  DHCP servers:  (sudo apt install nmap, then re-run with sudo to list DHCP servers on the LAN)"
fi
if ss -lun 2>/dev/null | grep -qE '127\.0\.0\.53(%lo)?:53\s'; then
  ok "systemd-resolved holds 127.0.0.53:53; the installer frees port 53 for AdGuard Home"
elif ss -lun 2>/dev/null | grep -qE ':53\s'; then
  warn "Something already listens on port 53: $(ss -lunp 2>/dev/null | awk '/:53 /{print $NF}' | head -1). Pi-hole or another DNS server must be removed first"
else ok "Port 53 is free"; fi
if ss -lun 2>/dev/null | grep -qE ':67\s'; then warn "Something already listens on DHCP port 67"; else ok "Port 67 is free"; fi

hdr "Internet"
if curl -s -m 5 -o /dev/null https://github.com; then ok "Internet reachable (needed for packages and AdGuard Home)"; else bad "Cannot reach the internet"; fi

hdr "Network management"
. "$(dirname "$(readlink -f "$0")")/netstack.sh" 2>/dev/null || true
FIRST=$(head -1 <<<"$PORTS")
if declare -f ff_netstack >/dev/null && [[ -n "$FIRST" ]]; then
  S=$(ff_netstack "$FIRST")
  case "$S" in
    networkmanager) ok "NetworkManager manages the ports" ;;
    ifupdown) ok "ifupdown manages the ports (Debian netinst). ff-cutover hands them to NetworkManager, with automatic rollback" ;;
    netplan) ok "netplan manages the ports (Ubuntu Server). ff-cutover hands them to NetworkManager, with automatic rollback" ;;
    *) warn "Could not tell which program manages $FIRST. The network step may need to be done by hand (docs/network-topology.md)" ;;
  esac
fi
systemctl is-active --quiet nftables && echo "  nftables.service is active (the installer disables it; Family Firewall loads its own rules)"
systemctl is-active --quiet ufw 2>/dev/null && warn "ufw is active. It conflicts with Family Firewall's rules; the installer turns it off"
systemctl is-active --quiet firewalld 2>/dev/null && warn "firewalld is active. It conflicts with Family Firewall's rules; the installer turns it off"

hdr "Summary"
echo "  $FAIL problem(s), $WARN item(s) to check."
[[ $FAIL -eq 0 ]] && echo "  You can run: sudo ./installer/install.sh" || echo "  Fix the problems above first."
exit 0
