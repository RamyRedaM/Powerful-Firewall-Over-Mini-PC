# Performance check: 12 devices, 2.5G ports

**Question:** with the mini PC added between the internet and the Wi-Fi, will the family notice slower internet or slower response times? Household: 12 devices (3 laptops, 3 iPads, 4 phones, 2 IPTV boxes).

**Short answer:** no. In **gateway mode** (the default on the mini PC) speed was the same as going straight to the router, in each direction and with download and upload at the same time, on 1 Gbit/s and 2.5 Gbit/s lines. In **single-port mode** one direction is unchanged, but download + upload together is capped by the one port.

## How it was measured

`tests/netns/performance_test.py` builds the home network inside Linux network namespaces: 12 client devices, the ISP router, an "internet" server and the mini PC, with the **real Family Firewall ruleset** loaded by the real `ff-policyd` (12 accounted devices, port-block profiles on two phones, DoT blocking, DNS redirect, IPv6 drop). Each test runs twice: devices going **straight to the router** (baseline) and **through the mini PC**.

Link models: each of the mini PC's ports is shaped to **2.5 Gbit/s in each direction** (full duplex, like the real 2.5G ports). The ISP line is shaped to 1000 Mbit/s and then 2500 Mbit/s. All 12 devices run iperf3 at the same time.

```bash
sudo python3 tests/netns/performance_test.py --mode gateway --isp 1000,2500 --seconds 8 --out docs/performance-results-gateway.json
sudo python3 tests/netns/performance_test.py --mode single  --isp 1000,2500 --seconds 8 --out docs/performance-results-single.json
```

Raw output: [gateway](performance-results-gateway.json), [single-port](performance-results-single.json). Run date 14 December 2026, on a 2-core Intel Xeon cloud VM (kernel 6.18, nftables 1.0.9). **Not the mini PC itself**: see [Limits of this test](#limits-of-this-test).

## Results: gateway mode (default)

### Speed, 12 devices at once

| ISP plan | Test | Without mini PC | Through mini PC | Change |
|---|---|---|---|---|
| 1 Gbit/s | Download, all 12 devices | 962.9 Mbit/s | 960.1 Mbit/s | -0.3% |
| 1 Gbit/s | Upload, all 12 devices | 961.0 Mbit/s | 962.7 Mbit/s | none |
| 1 Gbit/s | Download and upload at the same time | 1858 Mbit/s | 1917 Mbit/s | none |
| 2.5 Gbit/s | Download, all 12 devices | 2402 Mbit/s | 2398 Mbit/s | -0.2% |
| 2.5 Gbit/s | Upload, all 12 devices | 2398 Mbit/s | 2398 Mbit/s | none |
| 2.5 Gbit/s | Download and upload at the same time | 4115 Mbit/s | 4780 Mbit/s | none (see note) |

Note: with 24 iperf3 processes on a 2-core VM, the "both at once" figures at 2.5 Gbit/s are limited by the test machine's CPU and vary by around 15% from run to run, in both columns. The point they show is that the mini PC does not halve the combined speed, as one port would: download and upload use different ports.

### Response time (round trip to the internet server)

| ISP plan | Condition | Without mini PC | Through mini PC | Added |
|---|---|---|---|---|
| 1 Gbit/s | Idle, average of 12 devices | 0.101 ms | 0.095 ms | none |
| 2.5 Gbit/s | Idle, average of 12 devices | 0.064 ms | 0.089 ms | +0.03 ms |
| 1 Gbit/s | A phone while 11 devices download flat out | 4.5 ms | 6.3 ms | +1.8 ms |
| 2.5 Gbit/s | A phone while 11 devices download flat out | 3.9 ms | 3.1 ms | none |

The idle numbers exclude your real internet distance (typically 5 to 30 ms in the UAE to nearby servers) and Wi-Fi (typically 2 to 10 ms). Under full load the delay comes from the queues; the installer sets `fq_codel` on both ports (`ff-nic-tune`), which keeps it low on the real hardware.

### IPTV quality while everyone else downloads at full speed

| ISP plan | Stream | Delivered | Packet loss | Jitter |
|---|---|---|---|---|
| 1 Gbit/s | IPTV 1 (25 Mbit/s, 4K) | 25.0 Mbit/s | 0% | 0.21 ms |
| 1 Gbit/s | IPTV 2 (25 Mbit/s, 4K) | 25.0 Mbit/s | 0% | 0.18 ms |
| 2.5 Gbit/s | IPTV 1 | 25.0 Mbit/s | 0% | 0.30 ms |
| 2.5 Gbit/s | IPTV 2 | 25.0 Mbit/s | 0% | 0.13 ms |

## Results: single-port mode

| ISP plan | Test | Without mini PC | Through mini PC | Change |
|---|---|---|---|---|
| 1 Gbit/s | Download, all 12 devices | 961.9 Mbit/s | 960.6 Mbit/s | none |
| 1 Gbit/s | Upload, all 12 devices | 962.3 Mbit/s | 962.4 Mbit/s | none |
| 1 Gbit/s | Download and upload at the same time | 1842 Mbit/s | 1622 Mbit/s | -12% |
| 2.5 Gbit/s | Download, all 12 devices | 2399 Mbit/s | 2397 Mbit/s | none |
| 2.5 Gbit/s | Upload, all 12 devices | 2402 Mbit/s | 2396 Mbit/s | none |
| 2.5 Gbit/s | Download and upload at the same time | 4787 Mbit/s | 2401 Mbit/s | **-50%** (single-port limit) |
| 1 Gbit/s | Phone ping while 11 devices download | 4.4 ms | 4.9 ms | +0.5 ms |
| 2.5 Gbit/s | Phone ping while 11 devices download | 3.1 ms | 10.5 ms | +7.4 ms |

IPTV: 25.0 Mbit/s with 0% loss on both streams at both plan speeds.

In single-port mode every packet enters and leaves through the same port, so download + upload together share 2.5 Gbit/s in each direction of that port. In this model the router was connected at 2.5G; a typical ISP router has **Gigabit** LAN ports, which caps single-port mode at about **940 Mbit/s combined**, as in the Raspberry Pi edition. This is the main reason gateway mode is the default on the mini PC.

## DNS (website name lookups) through the mini PC

| Case | Answer time |
|---|---|
| Name already in the cache (most lookups) | under 1 ms |
| New name (asks the upstream resolver, simulated at 20 ms) | 20 ms, i.e. the upstream time, nothing added |

This test used dnsmasq as the cache (AdGuard Home was not available in the test environment). AdGuard Home also caches answers and serves stale entries instantly while refreshing them ("optimistic cache", turned on by the installer).

## Cost of the firewall rules themselves

With all speed limits removed, one device forwarded through the mini PC namespace at 13.8 Gbit/s with the full ruleset versus 14.4 Gbit/s with NAT only in gateway mode (4% difference), and 13.7 versus 13.9 Gbit/s in single-port mode (1%). That is on the test VM's CPU; the point is that the ruleset adds only a few percent to the cost of plain NAT, so on the mini PC the 2.5G ports, not the rules, set the limit.

## What 12 devices actually need

| Devices | Typical peak use | Bandwidth |
|---|---|---|
| 2 IPTV boxes | 4K streaming | 2 x 25 = 50 Mbit/s |
| 3 laptops | video calls, streaming, downloads | 3 x 10 = 30 Mbit/s (bursts higher) |
| 3 iPads | HD video | 3 x 8 = 24 Mbit/s |
| 4 phones | social video, browsing | 4 x 5 = 20 Mbit/s |
| **Total, everyone at once** | | **about 125 Mbit/s** |

That is about 5% of one 2.5G port. Large downloads (game updates) use whatever is free and are the only case that approaches the line speed.

## Conclusions and settings

1. **Use gateway mode.** With both 2.5G ports in use the mini PC was not a bottleneck in any test, in either direction or both at once.
2. **Single-port mode** is fine for normal use (one direction is unchanged), but halves "both at once" and adds some delay under full load. Use it only if your Wi-Fi router cannot run in Access Point mode.
3. **Cables:** Cat5e or Cat6 on both ports. Check **System health > Network interfaces** shows the speed you expect (2.5 Gb/s to a 2.5G device, 1 Gb/s to a Gigabit router).
4. **ISP IPTV boxes** (for example e& eLife or du TV): if one misbehaves behind the mini PC, cable it straight to the ISP router (gateway mode) or tick **Send directly to the router** on its device page (single-port mode).
5. **Measure on your own box** after cutover: `iperf3` (docs/operations.md) and a speed test from a wired laptop and from Wi-Fi.

## Limits of this test

- It ran on a 2-core Intel Xeon cloud VM, not on the Ryzen 5 3500U. The forwarding path (nftables rules, NAT, queues) is the same Linux code, but the real ceiling is set by the mini PC's CPU, its Realtek or Intel 2.5G chips and their drivers. Run the same scripts on the mini PC, or `iperf3` through it, for your own numbers.
- Links are modelled with token-bucket shapers on virtual Ethernet pairs; real NICs add interrupt and driver costs that are not modelled.
- Wi-Fi was not simulated. Wi-Fi speed and latency depend on your access point and are the same with or without the mini PC.
- Internet distance (ISP latency) was not simulated; it adds the same amount with and without the mini PC.
