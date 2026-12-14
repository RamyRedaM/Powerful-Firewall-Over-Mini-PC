# Network topology and cutover

## Why the mini PC must be the gateway

A device on Wi-Fi sends internet traffic to its **default gateway**. If that is still the ISP router, the traffic never touches the mini PC and no rule on it can stop it. So every managed device must either pass physically through the mini PC (gateway mode) or use it as gateway (single-port mode).

## Gateway mode (recommended on the mini PC)

![Gateway](images/topology-gateway.svg)

The mini PC has two 2.5G ports, so it can sit between the internet and your Wi-Fi with no extra hardware.

| Item | Example value |
|---|---|
| ISP router / ONT | Internet side. LAN changed to 192.168.100.1/24, **its Wi-Fi off**, DHCP on (it serves only the mini PC) |
| Mini PC WAN port (`enp1s0`) | DHCP from the ISP router, for example 192.168.100.2 |
| Mini PC LAN port (`enp2s0`) | 192.168.1.53/24, no gateway |
| Wi-Fi | Router or mesh in **Access Point / bridge mode**, DHCP off, cabled to the LAN port |
| Devices | gateway 192.168.1.53, DNS 192.168.1.53 (from the mini PC's DHCP) |

Your interface names may differ; the installer detects them, and `sudo ff-cutover blink` flashes the WAN port's lights so you know which cable goes where.

How traffic flows: device > access point > mini PC LAN port (filter, count) > mini PC WAN port (NAT) > ISP router > internet. There is no path around the mini PC: a device that types a manual gateway gets nowhere, because there is no other router on its network.

**Speed.** Each port is full duplex at 2.5 Gbit/s, and download and upload use different ports, so the mini PC is not the bottleneck on a 1 Gbit/s or 2.5 Gbit/s plan, even with both directions saturated. See [performance.md](performance.md).

**Double NAT.** If the ISP router stays in front (the common case with fibre in the UAE), traffic is translated twice. That is fine for browsing, streaming and most games; console NAT type may show "moderate". Many ISP routers have a "DMZ" or "DMZ host" setting: pointing it at the mini PC's WAN address (192.168.100.2) usually improves console NAT type.

**PPPoE (ISP router replaced, ONT cabled straight to the mini PC).** Configure PPPoE on the WAN port with NetworkManager, for example `nmcli con add type pppoe ifname enp1s0 con-name ff-pppoe username <user> password <pass>`, and set `FF_WAN_IF=ppp0` in `firewall.env`. This is not automated by the installer. Keeping the ISP router in front is simpler and is what UAE ISPs support.

**IPTV.** In gateway mode the IPTV boxes sit behind the mini PC too. ISP IPTV that relies on multicast or on the ISP router's own DHCP options may not work through a second router. If yours stops working, cable the IPTV box straight to the ISP router (it is then outside the firewall, which is usually fine for a TV box).

## Single-port mode ("router on a stick")

![Single-port](images/topology-single.svg)

Use this when your Wi-Fi router cannot run in Access Point mode. Only one of the mini PC's ports is used.

| Item | Example value |
|---|---|
| ISP router | 192.168.1.1, **DHCP off**, **IPv6 off on LAN**, Wi-Fi on |
| Mini PC | 192.168.1.53/24 on one port, gateway 192.168.1.1, DNS 127.0.0.1 |
| DHCP pool (mini PC) | 192.168.1.100 to 192.168.1.220 |
| Devices | gateway 192.168.1.53, DNS 192.168.1.53 |

How traffic flows: device > mini PC (filter, count, NAT) > ISP router > internet. Replies come back to the mini PC because it rewrites the source address (masquerade), so it sees both directions and can count and cut connections.

Settings applied by the installer:
- `net.ipv4.ip_forward=1`
- `send_redirects=0`: otherwise Linux tells devices "use 192.168.1.1 directly", which would bypass the mini PC.

**Limits of single-port mode**
- A device with a manually typed gateway (192.168.1.1) bypasses the mini PC. Use gateway mode for older children who might try this.
- The router keeps routing IPv6 if it advertises it. **Turn IPv6 off on the router's LAN.** The dashboard raises an alert if it sees a global IPv6 address on the LAN.
- Bandwidth: each packet crosses the one port twice (in and out). Download alone or upload alone reaches line speed; **download + upload combined** is limited by the port. With the router's 1 Gbit/s LAN port in the path this is about 940 Mbit/s combined; when the router has a 2.5G LAN port, about 2.35 Gbit/s. See [performance.md](performance.md).
- ISP IPTV boxes that need the router's own DHCP/DNS: mark them **Send directly to the router** on their device page (single-port mode only).
- Devices talking to each other inside the house (casting, file sharing) go through the router's switch/Wi-Fi directly and are not filtered or counted. That is usually what you want.

## Router features required

| Feature | Gateway | Single-port |
|---|---|---|
| Access Point / bridge mode | Required on the Wi-Fi router (or use a separate AP) | Not needed |
| Turn DHCP server off | Required on the AP | Required on the router |
| Change LAN subnet | Needed if the ISP router stays in front | Not needed |
| Turn IPv6 off on LAN | Recommended on the ISP router | Required |
| VLANs | Not needed | Not needed |

A managed switch with VLANs is a valid third design (client VLANs routed only through the mini PC) but is not automated here.

## Transparent bridge

Not supported. A bridge in front of a Wi-Fi router would still not see Wi-Fi traffic unless the Wi-Fi is behind the bridge, which is gateway mode with extra complexity.

## Cutover procedure (what `ff-cutover` does)

Do the cutover with a keyboard and monitor on the mini PC if you can. In gateway mode the cables move, and the screen lets you see the result without SSH.

1. `ff-cutover ip`:
   - checks which program manages the ports today: **NetworkManager**, **ifupdown** (Debian netinst) or **netplan** (Ubuntu Server);
   - backs up NetworkManager connections, `/etc/network/interfaces` and `/etc/netplan` to `/var/lib/family-firewall/network-backup-<date>`;
   - schedules an automatic rollback in 5 minutes (`ff-net-rollback`);
   - hands the ports to NetworkManager if needed (ifupdown stanzas for the two ports are commented out; netplan is switched to the NetworkManager renderer and cloud-init's network config is turned off);
   - sets the LAN port to the static address and, in gateway mode, the WAN port to DHCP, in a detached job (log: `/var/log/family-firewall-cutover.log`) so an SSH disconnect cannot interrupt it;
   - restarts Caddy so the dashboard binds to the new address.
2. `ff-confirm-network`: cancels the rollback.
3. Router and cable changes (manual).
4. `ff-cutover dhcp`: enables dnsmasq on the LAN port.
5. `ff-cutover undo-dhcp`: disables it again.

If you cannot reconnect after step 1, wait 5 minutes; the old settings return (including the ifupdown or netplan files). If that also fails, use the keyboard and screen on the mini PC: `sudo /opt/family-firewall/installer/rollback-network.sh`.
