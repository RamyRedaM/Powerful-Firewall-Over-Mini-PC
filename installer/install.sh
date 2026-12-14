#!/usr/bin/env bash
# Family Firewall installer for an x86-64 mini PC (Debian 12/13 or Ubuntu Server 24.04, amd64).
#
# Phase 1 (this script) is SAFE: it installs software, writes configuration
# and starts the dashboard, but it does NOT change your IP address and does
# NOT start handing out DHCP. Your network keeps working as before.
# Phase 2 is `sudo ff-cutover`, which you run when you are ready.
#
#   sudo ./installer/install.sh                 interactive
#   sudo ./installer/install.sh --config my.env non-interactive, use this config
#   sudo ./installer/install.sh --no-kiosk      skip the status screen
#   sudo ./installer/install.sh --kiosk-tty     text status screen instead of the browser one
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PREFIX=/opt/family-firewall
ETC=/etc/family-firewall
VAR=/var/lib/family-firewall
CONF="$ETC/firewall.env"
LOG=/var/log/family-firewall-install.log
KIOSK=ask
GIVEN_CONFIG=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --config) GIVEN_CONFIG="$2"; shift 2 ;;
    --no-kiosk) KIOSK=no; shift ;;
    --kiosk) KIOSK=yes; shift ;;
    --kiosk-tty) KIOSK=tty; shift ;;
    -h|--help) sed -n '2,15p' "$0"; exit 0 ;;
    *) echo "Unknown option $1"; exit 2 ;;
  esac
done

B=$'\033[1m'; G=$'\033[32m'; Y=$'\033[33m'; R=$'\033[31m'; N=$'\033[0m'
step() { printf "\n${B}==> %s${N}\n" "$*"; }
info() { printf "    %s\n" "$*"; }
die()  { printf "${R}ERROR:${N} %s\n" "$*" >&2; exit 1; }
ask()  { local q="$1" d="$2" a; read -r -p "    $q [$d]: " a </dev/tty || true; echo "${a:-$d}"; }

[[ $EUID -eq 0 ]] || die "Run with sudo: sudo ./installer/install.sh"
[[ "$(uname -m)" == "x86_64" ]] || die "A 64-bit x86 OS (amd64) is required on the mini PC."
. /etc/os-release 2>/dev/null || true
OSID=${ID:-unknown}
exec > >(tee -a "$LOG") 2>&1
echo "Family Firewall install started $(date)"

step "1/10  Preflight (read-only)"
bash "$REPO/installer/preflight.sh" || true

# ------------------------------------------------------------------ config
step "2/10  Configuration"
mkdir -p "$ETC"
if [[ -n "$GIVEN_CONFIG" ]]; then
  install -m 0640 "$GIVEN_CONFIG" "$CONF"
  info "Using $GIVEN_CONFIG"
elif [[ -f "$CONF" ]]; then
  info "Keeping existing $CONF"
else
  # physical Ethernet ports (PCI or USB device, not wireless)
  PORTS=()
  for d in /sys/class/net/*; do
    d=${d##*/}
    [[ -e /sys/class/net/$d/device && ! -e /sys/class/net/$d/wireless && ! -e /sys/class/net/$d/phy80211 ]] || continue
    [[ "$(cat /sys/class/net/$d/type 2>/dev/null)" == 1 ]] && PORTS+=("$d")
  done
  CUR_GW=$(ip -4 route show default | awk '{print $3; exit}')
  CUR_IF=$(ip -4 route show default | awk '{print $5; exit}')
  CUR_NET=$(ip -4 -o addr show dev "${CUR_IF:-lo}" 2>/dev/null | awk '{print $4; exit}')
  NET=$(python3 -c "import ipaddress,sys; print(ipaddress.ip_interface('${CUR_NET:-192.168.1.2/24}').network)")
  TZ_NOW=$(timedatectl show -p Timezone --value 2>/dev/null || echo "Asia/Dubai")
  info "Ethernet ports found:"
  for d in "${PORTS[@]}"; do
    info "  $d  $(cat /sys/class/net/$d/address)  link=$(cat /sys/class/net/$d/operstate)$( [[ "$d" == "$CUR_IF" ]] && echo '  <- cable to your router today')"
  done
  info "Current gateway: ${CUR_GW:-none} on ${CUR_IF:-?}, network ${NET}"
  OTHER=""; for d in "${PORTS[@]}"; do [[ "$d" != "${CUR_IF:-}" ]] && { OTHER=$d; break; }; done
  echo
  echo "    Topology:"
  echo "      gateway = mini PC between the ISP router and your Wi-Fi, both 2.5G ports used (strongest, recommended)"
  echo "      single  = one cable, mini PC on your existing LAN (when your Wi-Fi router has no access point mode)"
  DEFMODE=single; [[ ${#PORTS[@]} -ge 2 ]] && DEFMODE=gateway
  MODE=$(ask "Topology (gateway/single)" "$DEFMODE")
  if [[ "$MODE" == "gateway" ]]; then
    echo "    The port that is cabled to your router today is suggested as WAN (it stays on the ISP router)."
    echo "    The other port becomes LAN and goes to the access point. Check with: sudo ff-cutover blink"
    WAN_IF=$(ask "WAN interface (to the ISP router / ONT)" "${CUR_IF:-${PORTS[0]:-enp1s0}}")
    DEF_LAN=""; for d in "${PORTS[@]}"; do [[ "$d" != "$WAN_IF" ]] && { DEF_LAN=$d; break; }; done
    LAN_IF=$(ask "LAN interface (to the Wi-Fi access point / switch)" "${DEF_LAN:-enp2s0}")
    [[ "$LAN_IF" != "$WAN_IF" ]] || die "LAN and WAN must be two different ports"
  else
    LAN_IF=$(ask "LAN interface" "${CUR_IF:-${PORTS[0]:-enp1s0}}")
    WAN_IF=${OTHER:-enp2s0}
  fi
  HOST_IP=$(ask "Static IP for the mini PC on the LAN" "192.168.1.53")
  LAN_CIDR=$(ask "LAN subnet" "$NET")
  UP_GW=${CUR_GW:-192.168.1.1}
  [[ "$MODE" == "single" ]] && UP_GW=$(ask "Your ISP router's IP address" "$UP_GW")
  DS=$(python3 -c "import ipaddress; n=ipaddress.ip_network('$LAN_CIDR'); print(n.network_address+100)")
  DE=$(python3 -c "import ipaddress; n=ipaddress.ip_network('$LAN_CIDR'); print(n.network_address+220)")
  DHCP_START=$(ask "DHCP pool start" "$DS")
  DHCP_END=$(ask "DHCP pool end" "$DE")
  TZV=$(ask "Timezone for schedules" "$TZ_NOW")
  FAIL=$(ask "If rules fail to load at boot: closed (kids offline) or open (house online)" "closed")
  sed -e "s|^FF_MODE=.*|FF_MODE=$MODE|" -e "s|^FF_LAN_IF=.*|FF_LAN_IF=$LAN_IF|" -e "s|^FF_WAN_IF=.*|FF_WAN_IF=$WAN_IF|" \
      -e "s|^FF_HOST_IP=.*|FF_HOST_IP=$HOST_IP|" -e "s|^FF_LAN_CIDR=.*|FF_LAN_CIDR=$LAN_CIDR|" -e "s|^FF_UPSTREAM_GW=.*|FF_UPSTREAM_GW=$UP_GW|" \
      -e "s|^FF_DHCP_START=.*|FF_DHCP_START=$DHCP_START|" -e "s|^FF_DHCP_END=.*|FF_DHCP_END=$DHCP_END|" \
      -e "s|^FF_TZ=.*|FF_TZ=$TZV|" -e "s|^FF_FAIL_MODE=.*|FF_FAIL_MODE=$FAIL|" \
      "$REPO/config/firewall.env.example" > "$CONF"
fi
# generated secret for the AdGuard Home API account
if ! grep -qE '^FF_ADGUARD_PASS=.+' "$CONF"; then
  PASS=$(head -c 24 /dev/urandom | base64 | tr -dc 'A-Za-z0-9' | head -c 28)
  sed -i "s|^FF_ADGUARD_PASS=.*|FF_ADGUARD_PASS=$PASS|" "$CONF"
fi
set -a; . "$CONF"; set +a
python3 - <<PY || die "Configuration check failed. Fix $CONF and run again."
import ipaddress, sys
lan = ipaddress.ip_network("$FF_LAN_CIDR", strict=False)
for k, v in (("FF_HOST_IP", "$FF_HOST_IP"), ("FF_DHCP_START", "$FF_DHCP_START"), ("FF_DHCP_END", "$FF_DHCP_END")):
    if ipaddress.ip_address(v) not in lan: sys.exit(f"{k}={v} is outside {lan}")
s, e, pi = map(ipaddress.ip_address, ("$FF_DHCP_START", "$FF_DHCP_END", "$FF_HOST_IP"))
if s > e: sys.exit("DHCP start is after DHCP end")
if s <= pi <= e: sys.exit("The mini PC's static IP must be outside the DHCP pool")
if "$FF_MODE" == "single" and ipaddress.ip_address("$FF_UPSTREAM_GW") not in lan: sys.exit("Upstream router must be in the LAN subnet")
if "$FF_MODE" not in ("single", "gateway"): sys.exit("FF_MODE must be single or gateway")
print("    configuration OK")
PY
info "Mode $FF_MODE, LAN $FF_LAN_IF, mini PC $FF_HOST_IP, LAN $FF_LAN_CIDR, DHCP $FF_DHCP_START to $FF_DHCP_END, TZ $FF_TZ"
timedatectl set-timezone "$FF_TZ" 2>/dev/null || true

# ------------------------------------------------------------------ packages
step "3/10  Packages"
export DEBIAN_FRONTEND=noninteractive
apt-get update -q
apt-get install -y -q python3 python3-venv python3-pip nftables dnsmasq caddy curl ca-certificates iproute2 \
  ieee-data conntrack rsync smartmontools nmap network-manager ethtool pciutils rfkill
# NIC and GPU firmware: Realtek RTL8125 2.5G ports need rtl_nic/rtl8125*.fw, the Ryzen Vega GPU needs amdgpu
# firmware for the status screen. Debian ships them in "non-free-firmware"; Ubuntu in linux-firmware.
if [[ "$OSID" == debian ]]; then
  apt-get install -y -q firmware-realtek firmware-amd-graphics 2>/dev/null \
    || info "Could not install firmware-realtek / firmware-amd-graphics. Enable the non-free-firmware component in /etc/apt/sources.list and re-run"
fi
# Installing NetworkManager does not take over ports that ifupdown or netplan already manage;
# ff-cutover does that later, with automatic rollback.
# Other firewalls would fight over the rules
for f in ufw firewalld; do systemctl disable --now "$f" 2>/dev/null || true; done
# dnsmasq must not start until cutover (two DHCP servers on one LAN is a mess)
systemctl disable --now dnsmasq 2>/dev/null || true
# Debian's nftables.service flushes the whole ruleset at boot; ff-policyd owns the rules
systemctl disable --now nftables 2>/dev/null || true

if [[ "$KIOSK" == "ask" ]]; then
  K=$(ask "Install the status screen (kiosk) for a monitor on HDMI / DisplayPort / USB-C? (yes/no)" "yes"); [[ "$K" == y* ]] && KIOSK=yes || KIOSK=no
fi
if [[ "$KIOSK" == "yes" ]]; then
  apt-get install -y -q cage fonts-dejavu-core || die "Could not install cage"
  if [[ "$OSID" == ubuntu ]]; then
    # Ubuntu only ships Chromium as a snap, which does not run under a system kiosk user: use the text screen
    KIOSK=tty
    info "Ubuntu: using the text status screen (ff-kiosk-tty). For the graphical screen use Debian."
  else
    apt-get install -y -q chromium || die "Could not install Chromium"
  fi
fi

# ------------------------------------------------------------------ users & files
step "4/10  Users, folders and code"
id ffweb >/dev/null 2>&1 || useradd --system --home "$VAR" --shell /usr/sbin/nologin ffweb
mkdir -p "$PREFIX" "$VAR/backups"
rsync -a --delete --exclude '.git' --exclude 'venv' --exclude '__pycache__' --exclude 'docs/images' "$REPO/" "$PREFIX/"
chown -R root:root "$PREFIX"
chown ffweb:ffweb "$VAR" "$VAR/backups"; chmod 0751 "$VAR"; chmod 0700 "$VAR/backups"   # 0751: dnsmasq must reach dhcp-hosts
touch "$VAR/dhcp-hosts"; chown root:root "$VAR/dhcp-hosts"; chmod 0644 "$VAR/dhcp-hosts"
chown root:ffweb "$CONF"; chmod 0640 "$CONF"
python3 -m venv "$PREFIX/venv"
"$PREFIX/venv/bin/pip" install -q --upgrade pip
"$PREFIX/venv/bin/pip" install -q -r "$PREFIX/backend/requirements.txt"
for t in ff-recover ff-reset-password ff-backup ff-restore ff-status ff-cutover ff-confirm-network ff-nic-tune ff-blocklists; do
  ln -sf "$PREFIX/scripts/$t" "/usr/local/sbin/$t"; chmod 0755 "$PREFIX/scripts/$t"
done
ln -sf "$PREFIX/installer/configure-network.sh" /usr/local/sbin/ff-configure-network

# ------------------------------------------------------------------ kernel
step "5/10  Kernel settings (forwarding, no ICMP redirects)"
install -m 0644 "$PREFIX/network/sysctl/90-family-firewall.conf" /etc/sysctl.d/90-family-firewall.conf
modprobe nf_conntrack 2>/dev/null || true
sysctl -q --system || true
[[ "$FF_MODE" == "single" ]] && sysctl -q -w "net.ipv4.conf.${FF_LAN_IF}.send_redirects=0" || true
install -m 0644 "$PREFIX"/services/systemd/ff-nic-tune.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable ff-nic-tune.service >/dev/null 2>&1
systemctl restart ff-nic-tune.service || info "NIC tuning will apply at next boot"
if [[ "${FF_DISABLE_RADIOS:-1}" == "1" ]]; then
  rfkill block wlan 2>/dev/null; rfkill block bluetooth 2>/dev/null
  systemctl disable --now bluetooth 2>/dev/null || true
  info "Wi-Fi and Bluetooth radios turned off (FF_DISABLE_RADIOS=1)"
fi

# ------------------------------------------------------------------ AdGuard Home
step "6/10  AdGuard Home (DNS filtering)"
# Ubuntu: systemd-resolved listens on 127.0.0.53:53. AdGuard Home needs port 53, so turn the stub off
# (AdGuard Home's documented fix). The host keeps using the upstream DNS until cutover.
if systemctl is-active --quiet systemd-resolved; then
  mkdir -p /etc/systemd/resolved.conf.d
  printf '[Resolve]\nDNSStubListener=no\n' > /etc/systemd/resolved.conf.d/family-firewall.conf
  [[ -e /etc/resolv.conf.before-ff ]] || cp -P /etc/resolv.conf /etc/resolv.conf.before-ff
  ln -sf /run/systemd/resolve/resolv.conf /etc/resolv.conf
  systemctl restart systemd-resolved
  info "systemd-resolved stub listener turned off (port 53 is free for AdGuard Home)"
fi
if [[ ! -x /opt/AdGuardHome/AdGuardHome ]]; then
  TMP=$(mktemp -d)
  # Pinned to the version this project was tested with (FF_ADGUARD_VERSION=latest to follow upstream)
  AGV=${FF_ADGUARD_VERSION:-v1.0.2}
  if [[ "$AGV" == latest ]]; then BASE=https://github.com/AdguardTeam/AdGuardHome/releases/latest/download
  else BASE=https://github.com/AdguardTeam/AdGuardHome/releases/download/$AGV; fi
  info "AdGuard Home $AGV"
  curl -fsSL -o "$TMP/agh.tar.gz" "$BASE/AdGuardHome_linux_amd64.tar.gz" || die "Download of AdGuard Home failed"
  curl -fsSL -o "$TMP/checksums.txt" "$BASE/checksums.txt" || die "Download of AdGuard Home checksums failed"
  WANT=$(awk '/AdGuardHome_linux_amd64.tar.gz/{print $1}' "$TMP/checksums.txt")
  GOT=$(sha256sum "$TMP/agh.tar.gz" | awk '{print $1}')
  [[ -n "$WANT" && "$WANT" == "$GOT" ]] || die "AdGuard Home checksum mismatch (expected $WANT, got $GOT)"
  info "Checksum verified"
  tar -xzf "$TMP/agh.tar.gz" -C /opt
  rm -rf "$TMP"
  /opt/AdGuardHome/AdGuardHome -s install
else
  info "AdGuard Home already installed"
fi
systemctl enable --now AdGuardHome
"$PREFIX/venv/bin/python" "$PREFIX/scripts/ff_adguard_setup.py" --config "$CONF"

# ------------------------------------------------------------------ DHCP config (not started)
step "7/10  DHCP server configuration (stays OFF until ff-cutover)"
NETMASK=$(python3 -c "import ipaddress; print(ipaddress.ip_network('$FF_LAN_CIDR', strict=False).netmask)")
if [[ "$FF_MODE" == "single" ]]; then
  DIRECT="dhcp-option=tag:direct,option:router,$FF_UPSTREAM_GW\ndhcp-option=tag:direct,option:dns-server,$FF_UPSTREAM_GW"
else
  DIRECT="# (not available in gateway mode)"
fi
sed -e "s|@LAN_IF@|$FF_LAN_IF|g" -e "s|@DHCP_START@|$FF_DHCP_START|g" -e "s|@DHCP_END@|$FF_DHCP_END|g" \
    -e "s|@NETMASK@|$NETMASK|g" -e "s|@DHCP_LEASE@|${FF_DHCP_LEASE:-12h}|g" -e "s|@HOST_IP@|$FF_HOST_IP|g" \
    -e "s|@DOMAIN@|${FF_DOMAIN:-home.lan}|g" -e "s|@DIRECT_OPTIONS@|$DIRECT|" "$PREFIX/network/dnsmasq/family-firewall.conf.template" \
    > /etc/dnsmasq.d/family-firewall.conf
# Debian's dnsmasq service already reads /etc/dnsmasq.d (CONFIG_DIR in /etc/default/dnsmasq)
grep -qE '^\s*CONFIG_DIR=' /etc/default/dnsmasq 2>/dev/null || echo "CONFIG_DIR=/etc/dnsmasq.d,.dpkg-dist,.dpkg-old,.dpkg-new" >> /etc/default/dnsmasq
dnsmasq --test --conf-file=/etc/dnsmasq.d/family-firewall.conf >/dev/null 2>&1 && info "dnsmasq config OK" || die "dnsmasq config test failed"

# ------------------------------------------------------------------ web
step "8/10  Dashboard (Caddy HTTPS proxy)"
TEMPLATE=Caddyfile.https.template; [[ "${FF_HTTPS:-1}" == "0" ]] && TEMPLATE=Caddyfile.http.template
[[ -f /etc/caddy/Caddyfile && ! -f /etc/caddy/Caddyfile.before-ff ]] && cp /etc/caddy/Caddyfile /etc/caddy/Caddyfile.before-ff
sed "s|@HOST_IP@|$FF_HOST_IP|g" "$PREFIX/network/caddy/$TEMPLATE" > /etc/caddy/Caddyfile
caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile >/dev/null 2>&1 || die "Caddyfile is invalid"

# ------------------------------------------------------------------ services
step "9/10  Services"
install -m 0644 "$PREFIX"/services/systemd/ff-policyd.service "$PREFIX"/services/systemd/ff-web.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable --now ff-policyd
sleep 2
systemctl is-active --quiet ff-policyd || die "ff-policyd did not start: journalctl -u ff-policyd"
systemctl enable --now ff-web
systemctl enable caddy && systemctl restart caddy || info "Caddy will bind to $FF_HOST_IP after the IP change (ff-cutover)"
if [[ "$KIOSK" == "tty" ]]; then
  id ffkiosk >/dev/null 2>&1 || useradd --system --create-home --shell /usr/sbin/nologin -G video,tty ffkiosk
  install -m 0644 "$PREFIX"/services/systemd/ff-kiosk.service "$PREFIX"/services/systemd/ff-kiosk-tty.service /etc/systemd/system/
  systemctl daemon-reload
  systemctl disable getty@tty1.service 2>/dev/null || true
  systemctl enable ff-kiosk-tty.service
  systemctl restart ff-kiosk-tty.service || info "The screen starts after the next reboot"
fi
if [[ "$KIOSK" == "yes" ]]; then
  id ffkiosk >/dev/null 2>&1 || useradd --system --create-home --shell /usr/sbin/nologin -G video,render,input,tty ffkiosk
  BROWSER=$(command -v chromium)
  cat > /usr/local/bin/ff-kiosk-browser <<EOF
#!/bin/sh
exec $BROWSER --kiosk --noerrdialogs --disable-infobars --no-first-run --incognito --password-store=basic \\
  --disable-translate --disable-features=Translate,MediaRouter --check-for-update-interval=31536000 --ozone-platform=wayland "\$1"
EOF
  chmod 0755 /usr/local/bin/ff-kiosk-browser
  install -m 0644 "$PREFIX"/services/systemd/ff-kiosk.service "$PREFIX"/services/systemd/ff-kiosk-tty.service /etc/systemd/system/
  systemctl daemon-reload
  systemctl disable getty@tty1.service 2>/dev/null || true
  systemctl enable ff-kiosk.service
  systemctl restart ff-kiosk.service || info "The screen starts after the next reboot"
fi

# ------------------------------------------------------------------ done
step "10/10  Check"
for s in ff-policyd ff-web AdGuardHome; do
  systemctl is-active --quiet "$s" && printf "    ${G}running${N}  %s\n" "$s" || printf "    ${R}stopped${N}  %s\n" "$s"
done
curl -fsS -m 5 http://127.0.0.1:8080/login >/dev/null && info "Dashboard answers locally" || info "Dashboard not answering yet: journalctl -u ff-web"
nft list table inet ff >/dev/null 2>&1 && info "Firewall table loaded" || info "Firewall table NOT loaded: journalctl -u ff-policyd"

cat <<EOF

${G}${B}Phase 1 complete.${N} Your network has not been changed yet.

  Next: sudo ff-cutover
        It gives the mini PC its static address ($FF_HOST_IP on $FF_LAN_IF), turns on DHCP
        and walks you through the router changes (${FF_MODE} mode). Keep a keyboard and
        screen on the mini PC handy for this step.

  Then open https://$FF_HOST_IP and sign in with:  admin / Firewall
  (you will be asked to change it).

  Install log: $LOG
EOF
