#!/usr/bin/env bash
# Family Firewall network cutover (installed as /usr/local/sbin/ff-cutover).
# THESE STEPS CHANGE YOUR NETWORK. Run them in order, one at a time:
#
#   sudo ff-cutover            show the checklist and current status (read-only)
#   sudo ff-cutover ip         give the mini PC its static IP (auto-reverts in 5 min unless confirmed)
#   sudo ff-confirm-network    keep the new IP (run from the NEW address)
#   sudo ff-cutover dhcp       start the mini PC's DHCP server (after you turned the router's DHCP off)
#   sudo ff-cutover undo-dhcp  stop the mini PC's DHCP server again (turn the router's DHCP back on)
#   sudo ff-cutover blink      blink the lights of the WAN port for 10 s, to tell the two ports apart
set -euo pipefail
CONF=/etc/family-firewall/firewall.env
VAR=/var/lib/family-firewall
[[ $EUID -eq 0 ]] || { echo "Run with sudo"; exit 1; }
[[ -f $CONF ]] || { echo "Run installer/install.sh first"; exit 1; }
set -a; . "$CONF"; set +a
FF_HOST_IP=${FF_HOST_IP:-${FF_PI_IP:-}}
PREFIX_LEN=${FF_LAN_CIDR#*/}
HERE="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
. "$HERE/netstack.sh"
B=$'\033[1m'; G=$'\033[32m'; Y=$'\033[33m'; R=$'\033[31m'; N=$'\033[0m'

status() {
  echo "${B}Family Firewall cutover status (${FF_MODE} mode)${N}"
  local have_ip; have_ip=$(ip -4 -o addr show dev "$FF_LAN_IF" 2>/dev/null | grep -c " $FF_HOST_IP/" || true)
  [[ $have_ip -ge 1 ]] && echo "  ${G}done${N}     Mini PC has static IP $FF_HOST_IP on LAN port $FF_LAN_IF" \
                       || echo "  ${Y}todo${N}     Mini PC static IP $FF_HOST_IP on LAN port $FF_LAN_IF (sudo ff-cutover ip)"
  systemctl is-active --quiet ff-net-rollback.timer && echo "  ${R}PENDING${N}  IP change not confirmed yet: run sudo ff-confirm-network"
  if [[ $FF_MODE == gateway ]]; then
    local w; w=$(ip -4 -o addr show dev "$FF_WAN_IF" 2>/dev/null | awk '{print $4; exit}')
    [[ -n "$w" ]] && echo "  ${G}done${N}     WAN port $FF_WAN_IF has $w from the ISP router" \
                  || echo "  ${Y}todo${N}     WAN port $FF_WAN_IF has no address yet (cable to the ISP router?)"
  fi
  systemctl is-active --quiet dnsmasq && echo "  ${G}done${N}     Mini PC DHCP server running" || echo "  ${Y}todo${N}     Mini PC DHCP server (sudo ff-cutover dhcp)"
  systemctl is-active --quiet ff-policyd && echo "  ${G}done${N}     Firewall rules loaded" || echo "  ${R}down${N}     ff-policyd not running"
  echo "  info     $FF_LAN_IF is managed by: $(ff_netstack "$FF_LAN_IF")"
  echo
  if [[ $FF_MODE == single ]]; then cat <<TXT
${B}Checklist, single-port mode${N}
  1. Know your router's admin page (often http://$FF_UPSTREAM_GW) and its password.
  2. Give the mini PC its static IP:     sudo ff-cutover ip
     Reconnect with: ssh <user>@$FF_HOST_IP   then: sudo ff-confirm-network
  3. On the router: reserve or exclude $FF_HOST_IP, turn OFF the DHCP server, turn OFF IPv6 on the LAN
     (some routers call it "IPv6 LAN" / "RA" / "DHCPv6").
  4. Start the mini PC's DHCP server:    sudo ff-cutover dhcp
  5. Reconnect each device to Wi-Fi (or toggle Wi-Fi off and on). It now gets
     gateway + DNS = $FF_HOST_IP. Check the Devices page fills up.
  Undo at any time: turn the router's DHCP back on, then sudo ff-cutover undo-dhcp
TXT
  else cat <<TXT
${B}Checklist, gateway mode (recommended on the mini PC)${N}
  Tell the ports apart first: sudo ff-cutover blink   (the WAN port's lights flash for 10 s)
  1. Wi-Fi: switch your Wi-Fi router to Access Point (bridge) mode with its DHCP off, or use a
     separate access point / mesh in AP mode. If your ISP router is also your Wi-Fi, keep it as
     the internet side: change its LAN to a different subnet than $FF_LAN_CIDR
     (for example 192.168.100.0/24) and switch its Wi-Fi OFF.
  2. Give the mini PC its addresses:     sudo ff-cutover ip
     (LAN $FF_LAN_IF = $FF_HOST_IP fixed, WAN $FF_WAN_IF = automatic from the ISP router)
  3. Cables: ISP router / ONT -> WAN port ($FF_WAN_IF); LAN port ($FF_LAN_IF) -> access point or switch.
     Use Cat5e or Cat6 so both ports link at 2.5 Gbit/s.
  4. Start DHCP on the LAN:               sudo ff-cutover dhcp
  5. Reconnect devices. Check the Devices page fills up.
TXT
  fi
}

# Write the commands that change the network into one script and run it detached
# (systemd-run), so an SSH disconnect cannot interrupt it half-way.
write_ip_script() {
  local s="$1" stack="$2" wan="${3:-}"
  {
    echo '#!/bin/sh'
    echo 'exec >>/var/log/family-firewall-cutover.log 2>&1'
    echo 'echo "== ff-cutover ip $(date)"'
    ff_takeover_cmds "$stack" "$FF_LAN_IF" "$wan"
    echo "LAN_IF='$FF_LAN_IF'; WAN_IF='$FF_WAN_IF'; HOST='$FF_HOST_IP/$PREFIX_LEN'; UPGW='$FF_UPSTREAM_GW'; MODE='$FF_MODE'"
    cat <<'SH'
lc=$(nmcli -g GENERAL.CONNECTION device show "$LAN_IF" 2>/dev/null | head -1)
if [ -z "$lc" ]; then
  lc=ff-lan; nmcli con delete ff-lan >/dev/null 2>&1; nmcli con add type ethernet ifname "$LAN_IF" con-name ff-lan >/dev/null
fi
nmcli con mod "$lc" ipv4.method manual ipv4.addresses "$HOST" ipv4.dns 127.0.0.1 ipv4.ignore-auto-dns yes \
  ipv6.method disabled connection.autoconnect yes
if [ "$MODE" = single ]; then
  nmcli con mod "$lc" ipv4.gateway "$UPGW"
else
  nmcli con mod "$lc" ipv4.gateway "" ipv4.never-default yes
  wc=$(nmcli -g GENERAL.CONNECTION device show "$WAN_IF" 2>/dev/null | head -1)
  if [ -z "$wc" ]; then
    wc=ff-wan; nmcli con delete ff-wan >/dev/null 2>&1; nmcli con add type ethernet ifname "$WAN_IF" con-name ff-wan >/dev/null
  fi
  nmcli con mod "$wc" ipv4.method auto ipv4.ignore-auto-dns yes ipv4.dns 127.0.0.1 ipv6.method disabled \
    connection.autoconnect yes
  nmcli con up "$wc" || true
fi
nmcli con up "$lc"
sleep 3
systemctl restart caddy ff-web
echo "== done"
SH
  } > "$s"
  chmod 0700 "$s"
}

do_ip() {
  command -v nmcli >/dev/null || { echo "NetworkManager is not installed. Re-run installer/install.sh"; exit 1; }
  systemctl is-active --quiet NetworkManager || systemctl start NetworkManager
  local stack; stack=$(ff_netstack "$FF_LAN_IF")
  [[ "$stack" == unknown ]] && { echo "Cannot tell which program manages $FF_LAN_IF. Set the IP by hand (docs/network-topology.md)"; exit 1; }
  echo "${B}About to set LAN port $FF_LAN_IF to $FF_HOST_IP/$PREFIX_LEN.${N}"
  [[ $FF_MODE == gateway ]] && echo "  WAN port $FF_WAN_IF will get its address automatically (DHCP) from the ISP router."
  [[ "$stack" != networkmanager ]] && echo "  Today the ports are managed by ${stack}; they are handed over to NetworkManager (undone by the rollback)."
  echo "  If you are connected over SSH the session will drop. Reconnect to $FF_HOST_IP"
  echo "  and run ${B}sudo ff-confirm-network${N} within 5 minutes, or the old settings come back by themselves."
  read -r -p "  Type YES to continue: " a </dev/tty; [[ "$a" == "YES" ]] || { echo "Cancelled"; exit 0; }
  local bk; bk=$(ff_net_backup "$stack"); echo "  Network settings backed up to $bk"
  systemd-run --quiet --unit=ff-net-rollback --on-active=300 /opt/family-firewall/installer/rollback-network.sh
  local wan=""; [[ $FF_MODE == gateway ]] && wan="$FF_WAN_IF"
  mkdir -p /run/family-firewall
  write_ip_script /run/family-firewall/cutover-ip.sh "$stack" "$wan"
  systemd-run --quiet --unit="ff-cutover-ip-$(date +%s)" /bin/sh /run/family-firewall/cutover-ip.sh
  echo "  Applying. Reconnect to $FF_HOST_IP now (log: /var/log/family-firewall-cutover.log)."
}

case "${1:-status}" in
  status) status ;;
  ip) do_ip ;;
  blink)
    command -v ethtool >/dev/null || { echo "sudo apt install ethtool"; exit 1; }
    echo "Blinking WAN port $FF_WAN_IF for 10 s. The other port is LAN ($FF_LAN_IF)."
    ethtool -p "$FF_WAN_IF" 10 || echo "This port's driver does not support blinking. Unplug one cable and watch: sudo ff-cutover" ;;
  dhcp)
    echo "${B}Start the mini PC's DHCP server on $FF_LAN_IF ($FF_DHCP_START to $FF_DHCP_END)?${N}"
    echo "  Only do this after the router's DHCP server is OFF. Two DHCP servers on one network cause random failures."
    read -r -p "  Type YES to continue: " a </dev/tty; [[ "$a" == "YES" ]] || { echo "Cancelled"; exit 0; }
    systemctl enable --now dnsmasq
    sleep 1; systemctl is-active --quiet dnsmasq && echo "  ${G}DHCP running.${N} Reconnect devices to Wi-Fi to pick up the mini PC as gateway." || { echo "  dnsmasq failed: journalctl -u dnsmasq"; exit 1; } ;;
  undo-dhcp)
    systemctl disable --now dnsmasq; echo "  Mini PC DHCP stopped. Turn the router's DHCP server back on now." ;;
  *) sed -n '2,11p' "$0"; exit 2 ;;
esac
