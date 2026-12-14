#!/usr/bin/env bash
# Restores the network settings saved by ff-cutover. Runs automatically
# 5 minutes after `ff-cutover ip` unless `ff-confirm-network` was run.
# Handles NetworkManager, ifupdown (Debian netinst) and netplan (Ubuntu Server).
set -u
HERE="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
. "$HERE/netstack.sh"
B=/var/lib/family-firewall/network-backup-latest
[[ -d $B ]] || { echo "no network backup found"; exit 1; }
logger -t family-firewall "Reverting network settings from $B ($(cat "$B/stack" 2>/dev/null || echo networkmanager))"
ff_net_restore "$B"
systemctl restart caddy 2>/dev/null || true
