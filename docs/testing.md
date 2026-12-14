# Test report

Run date: 14 December 2026 (full audit: [AUDIT.md](AUDIT.md)). Environment: Linux x86_64 cloud VM, 2 cores (kernel 6.18, nftables 1.0.9, IPv6 disabled in that kernel), Python 3.13, Google Chrome (Playwright) for the screenshots and UI checks. **Not yet run on the mini PC hardware**: see "Still to verify on the mini PC" below.

## How to run

```bash
pip install -r requirements-dev.txt
python -m pytest                                   # 96 unit + API tests (every API route)
sudo python3 tests/netns/enforcement_test.py       # 48 real-kernel enforcement checks (single + gateway)
sudo python3 tests/netns/performance_test.py --mode gateway   # 12 devices, 2.5G port model
```

## Results

| Suite | Result |
|---|---|
| Unit: schedules, DST, overnight, precedence, overrides, expiry, next transition | passed |
| Unit: nftables renderer validation and injection rejection, `nft -c` syntax check of every mode | passed |
| Unit: password hashing, password policy, TOTP (RFC 6238 vector), login rate limiter | passed |
| Unit (new): ifupdown hand-over keeps loopback and other interfaces, comments out only the two ports | passed |
| Unit (new): Ryzen `k10temp` Tctl / Intel `coretemp` temperature, CPU clock, API-compatible throttle field | passed |
| Integration: API security (auth, CSRF, roles, rate limit, input validation), enforcement path, backup/restore, reports | passed |
| Unit (new): block lists from EspHOLE and Smart PieHOLE: catalog, allowlist, local allowlist, dashboard switches, scoped allowlist rules, bypass canaries | passed |
| Integration (new): every one of the 79 API routes driven once with its effect checked (`test_functions.py`), block-list API and sync, default-password lock, CSV formula neutralising | passed |
| **Total pytest** | **96 / 96 passed** |
| Real-kernel enforcement (network namespaces, real `ff-policyd`, firewall ports named `enp2s0` / `enp1s0`) | **48 / 48 passed** (34 single-port, 15 gateway, incl. WAN-side exposure), 1 skipped (IPv6: kernel without IPv6) |
| Performance with 12 devices, 2.5G ports, 1 and 2.5 Gbit/s lines: see [performance.md](performance.md) | gateway mode: no slowdown, also down + up at once; single-port: one direction unchanged, down + up at once halved |
| Cutover script generation for NetworkManager, ifupdown and netplan, single and gateway (`sh -n` on each) | passed (found and fixed a single-port abort) |
| UI: browser sweep `tests/ui/ui_audit.py`: 12 pages, every device page, 16 dialogs, viewer view, phone layout, status screen | **65 / 65, 0 errors** |
| DNS filter against a **real AdGuard Home v1.0.2**: setup, lists, clients, rules, allowlist scoping, canaries (see [AUDIT.md](AUDIT.md)) | passed after 2 fixes |
| `bash -n` and shellcheck on installer and tools (warnings only: style) | passed |

### pytest cases

```text
integration/test_api.py::test_unauthenticated_rejected
integration/test_api.py::test_kiosk_only_for_local_or_signed_in
integration/test_api.py::test_security_headers
integration/test_api.py::test_wrong_password_and_rate_limit
integration/test_api.py::test_csrf_required
integration/test_api.py::test_default_password_flag_and_change
integration/test_api.py::test_malformed_policy_rejected
integration/test_api.py::test_block_rule_is_enforced_and_verified
integration/test_api.py::test_pause_and_resume
integration/test_api.py::test_protected_device_cannot_be_paused
integration/test_api.py::test_viewer_cannot_change_policy
integration/test_api.py::test_schedule_crud_and_validation
integration/test_api.py::test_backup_restore_roundtrip
integration/test_api.py::test_reports_and_exports
integration/test_api.py::test_logout_invalidates_session
integration/test_api.py::test_direct_to_router_for_iptv
integration/test_api.py::test_blocklists_api_and_sync
integration/test_functions.py::test_read_only_views
integration/test_functions.py::test_people_and_groups_crud
integration/test_functions.py::test_device_lifecycle
integration/test_functions.py::test_schedule_policy_override_and_lockdown
integration/test_functions.py::test_apps_categories_and_domains
integration/test_functions.py::test_blocklist_refresh_job
integration/test_functions.py::test_events_settings_users_backup_system
integration/test_functions.py::test_two_step_sign_in
integration/test_functions.py::test_csv_export_neutralises_formulas
integration/test_functions.py::test_restore_from_backup_file
integration/test_functions.py::test_event_ack_forced
integration/test_functions.py::test_logout
unit/test_blocklists.py::test_sources_file_is_valid_and_merged_from_both_projects
unit/test_blocklists.py::test_allowlist_and_canaries_from_the_projects
unit/test_blocklists.py::test_local_allowlist_is_merged_and_validated
unit/test_blocklists.py::test_overrides_switch_lists
unit/test_blocklists.py::test_allowlist_never_beats_a_parents_block
unit/test_blocklists.py::test_service_domains_from_adguard_rules
unit/test_ifupdown_strip.py::test_only_our_ports_are_commented_out
unit/test_ifupdown_strip.py::test_untouched_when_names_absent
unit/test_nft_auth.py::test_render_contains_core_rules
unit/test_nft_auth.py::test_gateway_mode_masquerades_on_wan
unit/test_nft_auth.py::test_render_rejects_bad_input[bad0]
unit/test_nft_auth.py::test_render_rejects_bad_input[bad1]
unit/test_nft_auth.py::test_render_rejects_bad_input[bad2]
unit/test_nft_auth.py::test_render_rejects_bad_input[bad3]
unit/test_nft_auth.py::test_render_rejects_bad_input[bad4]
unit/test_nft_auth.py::test_render_rejects_bad_input[bad5]
unit/test_nft_auth.py::test_render_rejects_bad_input[bad6]
unit/test_nft_auth.py::test_render_rejects_bad_input[bad7]
unit/test_nft_auth.py::test_bad_interface_name_rejected
unit/test_nft_auth.py::test_nft_accepts_ruleset[False-single]
unit/test_nft_auth.py::test_nft_accepts_ruleset[False-gateway]
unit/test_nft_auth.py::test_nft_accepts_ruleset[True-single]
unit/test_nft_auth.py::test_nft_accepts_ruleset[True-gateway]
unit/test_nft_auth.py::test_parse_counters
unit/test_nft_auth.py::test_password_hash_roundtrip
unit/test_nft_auth.py::test_password_policy
unit/test_nft_auth.py::test_totp_known_vector
unit/test_nft_auth.py::test_login_limiter
unit/test_policyd_reservations.py::test_reservations_and_direct_tag
unit/test_policyd_reservations.py::test_reservations_rejected[bad0]
unit/test_policyd_reservations.py::test_reservations_rejected[bad1]
unit/test_policyd_reservations.py::test_reservations_rejected[bad2]
unit/test_policyd_reservations.py::test_reservations_rejected[bad3]
unit/test_policyd_reservations.py::test_reservations_rejected[bad4]
unit/test_schedule_policy.py::test_overnight_every_day[20-59-False]
unit/test_schedule_policy.py::test_overnight_every_day[21-0-True]
unit/test_schedule_policy.py::test_overnight_every_day[23-59-True]
unit/test_schedule_policy.py::test_overnight_every_day[0-0-True]
unit/test_schedule_policy.py::test_overnight_every_day[6-59-True]
unit/test_schedule_policy.py::test_overnight_every_day[7-0-False]
unit/test_schedule_policy.py::test_overnight_every_day[12-0-False]
unit/test_schedule_policy.py::test_selected_weekdays_mon_thu
unit/test_schedule_policy.py::test_weekend_only_and_week_boundary
unit/test_schedule_policy.py::test_multiple_windows_one_day
unit/test_schedule_policy.py::test_whole_day_window
unit/test_schedule_policy.py::test_holiday_and_date_range
unit/test_schedule_policy.py::test_dst_spring_forward_keeps_wall_clock
unit/test_schedule_policy.py::test_dst_fall_back
unit/test_schedule_policy.py::test_validation
unit/test_schedule_policy.py::test_group_bedtime_blocks_kid_at_night_only
unit/test_schedule_policy.py::test_protected_admin_is_never_blocked
unit/test_schedule_policy.py::test_emergency_beats_everything_else
unit/test_schedule_policy.py::test_device_allow_beats_group_block
unit/test_schedule_policy.py::test_same_level_block_wins_at_equal_priority_allow_wins_with_higher_priority
unit/test_schedule_policy.py::test_temporary_pause_and_expiry
unit/test_schedule_policy.py::test_one_hour_exception_overrides_schedule
unit/test_schedule_policy.py::test_newest_override_wins_within_level
unit/test_schedule_policy.py::test_policy_expiry
unit/test_schedule_policy.py::test_unknown_device_default
unit/test_schedule_policy.py::test_apps_and_categories_layering
unit/test_schedule_policy.py::test_next_transition_overnight
unit/test_schedule_policy.py::test_direct_device_is_never_filtered
unit/test_sysinfo_x86.py::test_k10temp_tctl_preferred_over_nvme_and_acpi
unit/test_sysinfo_x86.py::test_intel_coretemp_package
unit/test_sysinfo_x86.py::test_no_sensor_returns_none_from_hwmon
unit/test_sysinfo_x86.py::test_cpu_clock
unit/test_sysinfo_x86.py::test_throttled_kept_for_api_compatibility
```

### Enforcement test output

```text
== single-port mode ==
  PASS  baseline: kid reaches internet before firewall
  PASS  policyd applies base ruleset
  PASS  allowed device reaches internet (routed via the mini PC, NAT)
  PASS  plain DNS to an outside server is redirected to the mini PC
  PASS  DNS-over-TLS (853) is refused
  PASS  admin device may use DoT (protected)
  SKIP  IPv6 forwarding test (this kernel has IPv6 disabled)
  PASS  dashboard/SSH port reachable from LAN
  PASS  AdGuard UI port 3000 NOT reachable from LAN
  PASS  per-device byte counters increase
  PASS  block applied
  PASS  blocked device cannot reach internet (IPv4)
  PASS  other device still online
  PASS  blocked device still gets DNS from the mini PC
  PASS  blocked device still reaches the mini PC (management stays up)
  PASS  byte counters survive a ruleset re-apply
  PASS  verify: kernel set lists the blocked IP
  PASS  refuses to block a protected admin device
  PASS  rejects injection attempt
  PASS  failed update leaves previous rules in force (atomic)
  PASS  port profile: game port blocked
  PASS  port profile: web still works
  PASS  port profile does not affect others
  PASS  lockdown: kid offline
  PASS  lockdown: other offline
  PASS  lockdown: protected admin online
  PASS  (simulated reboot) rules gone
  PASS  after restart the block is restored
  PASS  rollback to last known-good works
  PASS  fail-closed: unreadable policy at boot => clients offline
  PASS  fail-closed: mini PC itself still reachable for repair
  PASS  admins-only management: kid cannot open the dashboard port
  PASS  admins-only management: admin can
  PASS  unprivileged user is refused by policyd

== gateway mode (both ports: LAN enp2s0, WAN enp1s0) ==
  PASS  gateway: policyd applies base ruleset
  PASS  gateway: client reaches internet through NAT (no route back without it)
  PASS  gateway: plain DNS to an outside server is redirected to the mini PC
  PASS  gateway: DNS-over-TLS (853) is refused
  PASS  gateway: SSH from WAN side is refused
  PASS  gateway: dashboard (443) from WAN side is refused
  PASS  gateway: DNS from WAN side is refused
  PASS  gateway: dashboard reachable from LAN
  PASS  gateway: AdGuard UI port 3000 NOT reachable from LAN
  PASS  gateway: per-device byte counters increase
  PASS  gateway: blocked device offline
  PASS  gateway: other device online
  PASS  gateway: blocked device still reaches the mini PC
  PASS  gateway: lockdown takes the other device offline
  PASS  gateway: lockdown spares the protected admin

48/48 enforcement checks passed
```

## Coverage of the acceptance criteria (spec section 18.5)

| # | Criterion | Status |
|---|---|---|
| 1 | All managed clients route through the mini PC | Logic verified in namespaces (single and gateway). **Verify on your network** with the steps below |
| 2 | IPv4 and IPv6 enforcement tested | IPv4 verified. IPv6 drop rule verified syntactically; runtime IPv6 check skipped here (kernel without IPv6). **Run the netns test on the mini PC**, where IPv6 is available |
| 3 | Device identity stable enough | MAC + reservation + merge implemented and tested; depends on turning off private MACs on kids' devices |
| 4 | Block/resume per device | Verified (kernel + API) |
| 5 | Schedules survive reboot | Daemon restart restores rules (verified); scheduler is level-triggered (unit tested) |
| 6 | Content filtering works, limits visible | Engine and sync logic tested against a simulated AdGuard Home; **verify with the real AdGuard Home on the mini PC** |
| 7 | App rules show enforcement method, no overpromising | Implemented in UI and API (methods, confidence, side effects) |
| 8 | KPIs reconcile with counters | Report totals equal the sum of per-device rows (tested); counters survive re-apply (kernel test) |
| 9 | Backup and restore tested | Round trip tested |
| 10 | Recovery procedure tested | Fail-closed boot, rollback and restore of rules after restart tested in namespaces; `ff-recover` to be exercised on the mini PC |

## Still to verify on the mini PC (please run these after cutover)

1. `sudo python3 tests/netns/enforcement_test.py` on the mini PC (adds the IPv6 check).
2. From a child's device: confirm gateway and DNS are 192.168.1.53 (Wi-Fi details), pause it from the dashboard, confirm no website loads, resume.
3. Block TikTok for that device; confirm tiktok.com no longer loads and the device page **Verify now** shows both checks OK.
4. `iperf3` throughput and CPU temperature under load (docs/operations.md); both ports show the expected link speed in **System health**.
5. `sudo python3 tests/netns/performance_test.py --mode gateway` on the mini PC itself, for numbers from its own CPU.
6. Reboot the mini PC during an active bedtime block; confirm the device is still blocked after boot.
7. `sudo ff-recover open`, then `sudo systemctl start ff-web`.
8. Status screen on your monitor (resolution and rotation, docs/kiosk-screen.md).
9. `sudo ff-blocklists status`: all 10 block lists loaded with rule counts.
10. Pull the power cord: the mini PC should start by itself when power returns (BIOS: Restore on AC power loss).
