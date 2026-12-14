#!/usr/bin/env python3
"""Regenerate the README screenshots from demo mode.

    pip install playwright && python -m playwright install chromium
    (or point FF_CHROME at an installed Chrome / Chromium, e.g. FF_CHROME=/usr/bin/google-chrome)
    FF_DEMO=1 FF_DB=/tmp/ff-demo.db python -m backend.app.main &   # from the repo root
    python scripts/screenshots.py http://127.0.0.1:8080 docs/images
"""
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8080"
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else "docs/images")
OUT.mkdir(parents=True, exist_ok=True)

PAGES = [
    ("02-overview", "#/overview", 1500),
    ("03-devices", "#/devices", 900),
    ("05-internet-access", "#/internet", 1000),
    ("06-app-control", "#/apps", 1000),
    ("07-content-filtering", "#/content", 1000),
    ("08-schedules", "#/schedules", 1000),
    ("09-traffic", "#/traffic", 4000),
    ("10-alerts", "#/alerts", 900),
    ("11-reports", "#/reports", 1000),
    ("12-settings", "#/settings", 1000),
    ("13-system-health", "#/health", 1000),
    ("14-people-groups", "#/people", 1000),
]


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("FF_CHROME") or None)
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        pg = ctx.new_page()
        pg.goto(f"{BASE}/login")
        pg.wait_for_timeout(500)
        pg.screenshot(path=str(OUT / "01-login.png"))
        pg.fill("input[name=username]", "admin")
        pg.fill("input[name=password]", "Firewall")
        pg.click("button")
        pg.wait_for_url("**/#/settings")
        pg.wait_for_timeout(2500)
        for name, route, wait in PAGES:
            pg.goto(f"{BASE}/{route}")
            pg.wait_for_timeout(wait)
            pg.screenshot(path=str(OUT / f"{name}.png"), full_page=True)
        # device detail: first child device
        pg.goto(f"{BASE}/#/devices")
        pg.wait_for_timeout(800)
        pg.locator("tr[data-id]", has_text="Omar's tablet").first.click()
        pg.wait_for_timeout(1400)
        pg.click("#verify")
        pg.wait_for_timeout(800)
        pg.screenshot(path=str(OUT / "04-device-detail.png"), full_page=True)
        # rule editor dialog
        pg.goto(f"{BASE}/#/apps")
        pg.wait_for_timeout(900)
        pg.click("#newrule")
        pg.wait_for_timeout(800)
        pg.screenshot(path=str(OUT / "15-rule-editor.png"))
        pg.keyboard.press("Escape")
        # pause dialog
        pg.goto(f"{BASE}/#/internet")
        pg.wait_for_timeout(900)
        pg.locator("[data-pause]").first.click()
        pg.wait_for_timeout(500)
        pg.screenshot(path=str(OUT / "16-pause-dialog.png"))
        pg.keyboard.press("Escape")
        pg.reload()
        # dialogs used in the step-by-step setup guide (README section 4)
        def dialog(name, route, selector, wait=900, pick=None):
            pg.goto(f"{BASE}/{route}")
            pg.wait_for_timeout(wait)
            if pick:
                pg.locator("tr[data-id]", has_text=pick).first.click()
                pg.wait_for_timeout(1200)
            pg.click(selector)
            pg.wait_for_timeout(700)
            pg.screenshot(path=str(OUT / f"{name}.png"))
            pg.keyboard.press("Escape")
            pg.reload()
            pg.wait_for_timeout(300)

        dialog("19-reserve-address", "#/devices", "#reserve", pick="Lina's phone")
        dialog("20-add-person", "#/people", "#addp")
        dialog("21-new-schedule", "#/schedules", "#add")
        dialog("22-internet-rule", "#/internet", "#newrule")
        dialog("23-content-rule", "#/content", "#newrule")
        dialog("24-lockdown-confirm", "#/internet", "#emerg")
        dialog("25-add-user", "#/settings", "#adduser")
        # settings: the password and two-step sign-in panels only
        pg.goto(f"{BASE}/#/settings")
        pg.wait_for_timeout(1000)
        pg.locator("section.panel", has=pg.locator("#pw")).first.screenshot(path=str(OUT / "26-change-password.png"))
        # block lists panel (Content filtering)
        pg.goto(f"{BASE}/#/content")
        pg.wait_for_timeout(1500)
        pg.locator("section.panel", has_text="Ad and tracker block lists").first.screenshot(path=str(OUT / "27-blocklists.png"))
        # mobile
        m = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        m.add_cookies(ctx.cookies())
        mp = m.new_page()
        mp.goto(f"{BASE}/#/overview")
        mp.wait_for_timeout(1800)
        mp.screenshot(path=str(OUT / "17-mobile-overview.png"))
        # kiosk screens (served to the mini PC itself; screenshots run on localhost)
        for w, h in ((1024, 600), (800, 480)):
            k = b.new_context(viewport={"width": w, "height": h})
            kp = k.new_page()
            kp.goto(f"{BASE}/kiosk")
            kp.wait_for_timeout(2500)
            kp.screenshot(path=str(OUT / f"18-kiosk-{w}x{h}.png"))
        b.close()
    print("screenshots written to", OUT)


if __name__ == "__main__":
    main()
