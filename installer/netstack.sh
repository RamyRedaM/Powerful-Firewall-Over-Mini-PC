#!/usr/bin/env bash
# Network-stack helpers for the mini PC. Sourced by configure-network.sh (ff-cutover)
# and rollback-network.sh. Not meant to be run on its own.
#
# The cutover drives the network with NetworkManager (nmcli), but a fresh mini PC
# install usually starts with something else in charge of the wired ports:
#   Debian 12/13 netinst (no desktop)   -> ifupdown   (/etc/network/interfaces)
#   Ubuntu Server 24.04                 -> netplan + systemd-networkd (/etc/netplan/*.yaml)
#   Debian/Ubuntu with a desktop        -> NetworkManager already
# Phase 1 only INSTALLS NetworkManager (it leaves ports that ifupdown or netplan own
# alone). `ff-cutover ip` hands the ports over to NetworkManager, and the automatic
# rollback hands them back, so an unconfirmed change always undoes itself.

FF_VAR=${FF_VAR:-/var/lib/family-firewall}

# Which stack owns the wired ports today: networkmanager | ifupdown | netplan | unknown
ff_netstack() {
  local dev="${1:-}"
  if [[ -n "$dev" ]] && systemctl is-active --quiet NetworkManager; then
    local st; st=$(nmcli -g GENERAL.STATE device show "$dev" 2>/dev/null)
    [[ -n "$st" && "$st" != *unmanaged* ]] && { echo networkmanager; return; }
  fi
  if compgen -G "/etc/netplan/*.yaml" >/dev/null && ! grep -qs 'renderer: *NetworkManager' /etc/netplan/*.yaml; then
    echo netplan; return
  fi
  if grep -qsE "^\s*(auto|allow-hotplug|iface)\s+(en|eth)" /etc/network/interfaces /etc/network/interfaces.d/* 2>/dev/null; then
    echo ifupdown; return
  fi
  systemctl is-active --quiet NetworkManager && { echo networkmanager; return; }
  echo unknown
}

# Save everything the takeover touches. Prints the backup folder.
ff_net_backup() {
  local d="$FF_VAR/network-backup-$(date +%Y%m%d-%H%M%S)"
  mkdir -p "$d/nm" "$d/netplan" "$d/ifupdown"
  cp -a /etc/NetworkManager/system-connections/. "$d/nm/" 2>/dev/null || true
  cp -a /etc/netplan/. "$d/netplan/" 2>/dev/null || true
  cp -a /etc/network/interfaces "$d/ifupdown/" 2>/dev/null || true
  [[ -d /etc/network/interfaces.d ]] && cp -a /etc/network/interfaces.d "$d/ifupdown/" 2>/dev/null || true
  echo "$1" > "$d/stack"
  ln -sfn "$d" "$FF_VAR/network-backup-latest"
  echo "$d"
}

# Shell commands (one string) that move the wired ports to NetworkManager.
# They run inside the detached cutover unit, so an SSH drop cannot stop them half-way.
ff_takeover_cmds() {
  local stack="$1" lan="$2" wan="${3:-}"
  case "$stack" in
    networkmanager) echo "true" ;;
    ifupdown)
      # keep loopback and anything else; comment out only the stanzas for our ports
      cat <<EOF
ifdown --force $lan $wan 2>/dev/null || true
python3 /opt/family-firewall/installer/ifupdown_strip.py /etc/network/interfaces $lan $wan
mkdir -p /etc/network/ff-disabled
for f in /etc/network/interfaces.d/*; do [ -f "\$f" ] && grep -qE "(iface|auto|allow-hotplug)\s+($lan|${wan:-__none__})\b" "\$f" && mv "\$f" /etc/network/ff-disabled/; done
ip addr flush dev $lan 2>/dev/null || true
mkdir -p /etc/NetworkManager/conf.d
printf '[ifupdown]\nmanaged=false\n' > /etc/NetworkManager/conf.d/90-family-firewall.conf
systemctl restart NetworkManager; sleep 3; nmcli device set $lan managed yes 2>/dev/null || true
EOF
      if [[ -n "$wan" ]]; then echo "nmcli device set $wan managed yes 2>/dev/null || true"; fi ;;
    netplan)
      cat <<EOF
mkdir -p /etc/netplan/ff-disabled
for f in /etc/netplan/*.yaml; do [ -f "\$f" ] && mv "\$f" /etc/netplan/ff-disabled/; done
# stop cloud-init (Ubuntu Server) from writing its own netplan file back at the next boot
[ -d /etc/cloud/cloud.cfg.d ] && printf 'network: {config: disabled}\n' > /etc/cloud/cloud.cfg.d/99-family-firewall-network.cfg
printf 'network:\n  version: 2\n  renderer: NetworkManager\n' > /etc/netplan/01-family-firewall.yaml
chmod 600 /etc/netplan/01-family-firewall.yaml
netplan generate
systemctl restart systemd-networkd 2>/dev/null || true
ip addr flush dev $lan 2>/dev/null || true
systemctl restart NetworkManager; sleep 3; nmcli device set $lan managed yes 2>/dev/null || true
EOF
      if [[ -n "$wan" ]]; then echo "nmcli device set $wan managed yes 2>/dev/null || true"; fi ;;
    *) echo "false" ;;
  esac
}

# Undo a takeover from a backup folder (used by the automatic rollback and the uninstaller).
ff_net_restore() {
  local b="$1" stack
  stack=$(cat "$b/stack" 2>/dev/null || echo networkmanager)
  rm -f /etc/NetworkManager/system-connections/*.nmconnection
  cp -a "$b/nm"/. /etc/NetworkManager/system-connections/ 2>/dev/null || true
  chmod 600 /etc/NetworkManager/system-connections/* 2>/dev/null || true
  case "$stack" in
    ifupdown)
      cp -a "$b/ifupdown/interfaces" /etc/network/interfaces 2>/dev/null || true
      [[ -d /etc/network/ff-disabled ]] && { mv /etc/network/ff-disabled/* /etc/network/interfaces.d/ 2>/dev/null; rmdir /etc/network/ff-disabled 2>/dev/null; }
      rm -f /etc/NetworkManager/conf.d/90-family-firewall.conf
      systemctl restart NetworkManager 2>/dev/null || true
      ifup -a 2>/dev/null || systemctl restart networking 2>/dev/null || true ;;
    netplan)
      rm -f /etc/netplan/01-family-firewall.yaml /etc/cloud/cloud.cfg.d/99-family-firewall-network.cfg
      [[ -d /etc/netplan/ff-disabled ]] && { mv /etc/netplan/ff-disabled/*.yaml /etc/netplan/ 2>/dev/null; rmdir /etc/netplan/ff-disabled 2>/dev/null; }
      cp -a "$b/netplan"/. /etc/netplan/ 2>/dev/null || true
      rm -rf /etc/netplan/ff-disabled
      netplan apply 2>/dev/null || true ;;
    *)
      nmcli con reload 2>/dev/null || true
      for c in $(nmcli -g NAME con show 2>/dev/null); do nmcli con up "$c" >/dev/null 2>&1 || true; done ;;
  esac
}
