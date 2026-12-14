#!/usr/bin/env python3
"""Draw the documentation diagrams (light mode, realistic hardware) into docs/images/.

    python3 scripts/make_diagrams.py            # writes the 5 SVG files

Pure Python, no dependencies. Every device is drawn by a small function below so all
diagrams share one look: white background, soft shadows, 3D boxes, real-looking
Ethernet cables with plugs, and Wi-Fi waves.
"""
from __future__ import annotations

from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "docs" / "images"

# ------------------------------------------------------------------ palette
INK, INK2, INK3 = "#111827", "#374151", "#6b7280"
LINE = "#d1d5db"
PANEL = "#f6f7fb"
AMBER, AMBER_D, AMBER_L = "#d97706", "#b45309", "#fef3c7"
BLUE, BLUE_D, BLUE_L = "#2563eb", "#1d4ed8", "#dbeafe"
GREEN, GREEN_L = "#059669", "#d1fae5"
RED, RED_L = "#dc2626", "#fee2e2"
FIBRE = "#eab308"
FONT = "Segoe UI, Helvetica Neue, Helvetica, Arial, sans-serif"


def esc(s: str) -> str:
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class Svg:
    def __init__(self, w: int, h: int, title: str, subtitle: str = ""):
        self.w, self.h, self.parts = w, h, []
        self.title, self.subtitle = title, subtitle

    def add(self, s: str):
        self.parts.append(s)
        return self

    def save(self, name: str):
        head = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" font-family="{FONT}" font-size="13">
<defs>
  <filter id="sh" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#0f172a" flood-opacity=".16"/></filter>
  <filter id="sh2" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="1" stdDeviation="1.5" flood-color="#0f172a" flood-opacity=".12"/></filter>
  <linearGradient id="gMetal" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4b5160"/><stop offset=".5" stop-color="#2f333d"/><stop offset="1" stop-color="#1f2229"/></linearGradient>
  <linearGradient id="gMetalTop" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#6b7180"/><stop offset="1" stop-color="#4b5160"/></linearGradient>
  <linearGradient id="gWhite" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#e5e7eb"/></linearGradient>
  <linearGradient id="gWhiteTop" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#eef0f4"/></linearGradient>
  <linearGradient id="gSide" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#c9ccd3"/><stop offset="1" stop-color="#b3b7c0"/></linearGradient>
  <linearGradient id="gSideDark" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#1a1d23"/><stop offset="1" stop-color="#121418"/></linearGradient>
  <linearGradient id="gScreen" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#60a5fa"/><stop offset="1" stop-color="#1e40af"/></linearGradient>
  <linearGradient id="gScreenDark" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1e2340"/><stop offset="1" stop-color="#12152b"/></linearGradient>
  <linearGradient id="gCloud" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f0f6ff"/><stop offset="1" stop-color="#d6e4f7"/></linearGradient>
  <marker id="arA" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{AMBER}"/></marker>
  <marker id="arG" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{INK3}"/></marker>
</defs>
<rect width="{self.w}" height="{self.h}" fill="#ffffff"/>
<rect x="0.5" y="0.5" width="{self.w - 1}" height="{self.h - 1}" rx="14" fill="none" stroke="#e5e7eb"/>
'''
        head += text(28, 40, self.title, 19, 700, INK)
        if self.subtitle:
            head += text(28, 62, self.subtitle, 12.5, 400, INK3)
        (OUT / name).write_text(head + "\n".join(self.parts) + "\n</svg>\n")
        print("wrote", OUT / name)


# ------------------------------------------------------------------ primitives
def text(x, y, s, size=13, weight=400, color=INK2, anchor="start", italic=False):
    st = ' font-style="italic"' if italic else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" '
            f'text-anchor="{anchor}"{st}>{esc(s)}</text>')


def lines(x, y, rows, size=12, color=INK3, anchor="start", gap=None, weight=400):
    gap = gap or size + 4
    return "".join(text(x, y + i * gap, r, size, weight, color, anchor) for i, r in enumerate(rows))


def pill(x, y, s, fg=INK2, bg="#f3f4f6", stroke=LINE, size=11.5, anchor="middle"):
    w = len(s) * size * 0.56 + 16
    x0 = x - w / 2 if anchor == "middle" else x
    return (f'<rect x="{x0:.1f}" y="{y - size - 3}" width="{w:.1f}" height="{size + 9}" rx="{(size + 9) / 2}" '
            f'fill="{bg}" stroke="{stroke}"/>' + text(x0 + w / 2, y, s, size, 600, fg, "middle"))


def panel(x, y, w, h, title="", color=LINE, fill=PANEL, title_color=INK2, note=""):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{fill}" stroke="{color}" stroke-width="1.3"/>'
    if title:
        s += text(x + 16, y + 24, title, 13.5, 700, title_color)
    if note:
        s += text(x + w - 16, y + 24, note, 12, 400, title_color, "end")
    return s


def card(x, y, w, h, title, rows=(), accent=None, size=11.5):
    stroke = accent or LINE
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#ffffff" stroke="{stroke}" '
         f'stroke-width="{1.6 if accent else 1.2}" filter="url(#sh2)"/>')
    if accent:
        s += f'<rect x="{x}" y="{y + 8}" width="4" height="{h - 16}" rx="2" fill="{accent}"/>'
    s += text(x + 14, y + 22, title, 13, 700, accent if accent in (AMBER, AMBER_D) else INK)
    s += lines(x + 14, y + 40, rows, size, INK3)
    return s


def cable(points, color=BLUE, plugs=True, width=6, dash=None):
    """Ethernet cable along an orthogonal polyline with RJ45 plugs at both ends."""
    d = "M" + " L".join(f"{x} {y}" for x, y in points)
    dk = {"#2563eb": BLUE_D, AMBER: AMBER_D, FIBRE: "#a16207"}.get(color, "#374151")
    da = f' stroke-dasharray="{dash}"' if dash else ""
    s = (f'<path d="{d}" fill="none" stroke="{dk}" stroke-width="{width + 2.5}" stroke-linecap="round" '
         f'stroke-linejoin="round"{da}/>'
         f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" '
         f'stroke-linejoin="round"{da}/>'
         f'<path d="{d}" fill="none" stroke="#ffffff" stroke-opacity=".35" stroke-width="1.6" '
         f'stroke-linecap="round" stroke-linejoin="round" transform="translate(-1 -1)"{da}/>')
    if plugs:
        for (x1, y1), (x2, y2) in ((points[0], points[1]), (points[-1], points[-2])):
            s += plug(x1, y1, x2, y2)
    return s


def plug(x, y, nx, ny):
    """Clear RJ45 plug head at (x, y), the cable leaving towards (nx, ny)."""
    if abs(nx - x) >= abs(ny - y):      # horizontal
        sx = 1 if nx > x else -1
        bx = x if sx > 0 else x - 14
        return (f'<rect x="{bx}" y="{y - 6}" width="14" height="12" rx="2" fill="#e8eef7" stroke="#94a3b8"/>'
                f'<rect x="{bx + (2 if sx > 0 else 6)}" y="{y - 4}" width="6" height="8" rx="1" fill="#cbd5e1"/>')
    sy = 1 if ny > y else -1
    by = y if sy > 0 else y - 14
    return (f'<rect x="{x - 6}" y="{by}" width="12" height="14" rx="2" fill="#e8eef7" stroke="#94a3b8"/>'
            f'<rect x="{x - 4}" y="{by + (2 if sy > 0 else 6)}" width="8" height="6" rx="1" fill="#cbd5e1"/>')


def wifi(x, y, size=1.0, color=BLUE, rot=0):
    s = f'<g transform="translate({x} {y}) rotate({rot}) scale({size})" fill="none" stroke="{color}" stroke-linecap="round">'
    for r, o in ((10, 1), (18, .75), (26, .5)):
        s += f'<path d="M{-r * .7:.1f} {-r * .7:.1f} A{r} {r} 0 0 1 {r * .7:.1f} {-r * .7:.1f}" stroke-width="3" stroke-opacity="{o}"/>'
    s += f'<circle cx="0" cy="0" r="3" fill="{color}" stroke="none"/></g>'
    return s


def arrow(points, color=AMBER, width=2.4, dash=None, marker="arA"):
    d = "M" + " L".join(f"{x} {y}" for x, y in points)
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linejoin="round"{da} '
            f'marker-end="url(#{marker})"/>')


def curve(d, color=AMBER, width=2.4, dash=None, marker="arA"):
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"{da} marker-end="url(#{marker})"/>'


def badge(x, y, n, color=AMBER):
    return (f'<circle cx="{x}" cy="{y}" r="11" fill="{color}"/>'
            + text(x, y + 4.5, str(n), 12, 800, "#ffffff", "middle"))


def caption(cx, top, bottom, title, sub, where, title_color=INK):
    """Device name and details, above the device (cables then run freely underneath) or below it."""
    subs = [] if not sub else (list(sub) if isinstance(sub, (list, tuple)) else [sub])
    if where == "above":
        y0 = top - 14 - 17 * len(subs)
        s = text(cx, y0, title, 14, 800, title_color, "middle")
        return s + lines(cx, y0 + 17, subs, 11.5, INK3, "middle", gap=16)
    s = text(cx, bottom + 22, title, 14, 800, title_color, "middle")
    return s + lines(cx, bottom + 39, subs, 11.5, INK3, "middle", gap=16)


# ------------------------------------------------------------------ devices
def box3d(x, y, w, h, d, front, top, side, rx=8):
    """A box seen slightly from above and the right: front face, top face, right face."""
    return (f'<g filter="url(#sh)">'
            f'<path d="M{x + rx} {y} L{x + d} {y - d * .6} L{x + w + d} {y - d * .6} L{x + w} {y} Z" fill="{top}"/>'
            f'<path d="M{x + w} {y} L{x + w + d} {y - d * .6} L{x + w + d} {y + h - d * .6 - rx / 2} L{x + w} {y + h} Z" fill="{side}"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{front}"/></g>')


def rj45(x, y, label="", lit=True, led=GREEN, w=26, h=20, label_color=INK3, label_above=False):
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2.5" fill="#0b0d10" stroke="#5b6170" stroke-width="1"/>'
         f'<path d="M{x + 5} {y + h - 4} V{y + 7} H{x + 9} V{y + 4} H{x + w - 9} V{y + 7} H{x + w - 5} V{y + h - 4} Z" fill="#1f232b"/>'
         f'<rect x="{x + 7}" y="{y + h - 7}" width="{w - 14}" height="2.4" fill="#d4af37"/>')
    if lit:
        s += (f'<rect x="{x + 2}" y="{y - 5}" width="6" height="3" rx="1" fill="{led}"/>'
              f'<rect x="{x + w - 8}" y="{y - 5}" width="6" height="3" rx="1" fill="#f59e0b"/>')
    if label:
        ly = y - 4 if label_above else y + h + 13
        s += text(x + w / 2, ly, label, 9.5 if label_above else 10, 700, label_color, "middle")
    return s


def mini_pc(x, y, w=250, h=72, title="Mini PC", sub="", wan_label="WAN", lan_label="LAN",
            highlight=True, show_title=True, cap="above", labels="above"):
    """The firewall: dark metal mini PC, rear panel with two 2.5G ports. Returns (svg, ports dict)."""
    s = box3d(x, y, w, h, 18, "url(#gMetal)", "url(#gMetalTop)", "url(#gSideDark)", rx=10)
    s += f'<rect x="{x + 1}" y="{y + 1}" width="{w - 2}" height="10" rx="9" fill="#ffffff" fill-opacity=".07"/>'
    # rear panel: DC in, HDMI, DP, USB-C, USB-A, 2 x RJ45
    s += f'<circle cx="{x + 20}" cy="{y + 36}" r="6" fill="#0b0d10" stroke="#5b6170"/><circle cx="{x + 20}" cy="{y + 36}" r="2" fill="#9ca3af"/>'
    s += text(x + 20, y + 58, "DC", 8.5, 700, "#9ca3af", "middle")
    s += f'<path d="M{x + 38} {y + 30} h22 l-3 10 h-16 z" fill="#0b0d10" stroke="#5b6170"/>' + text(x + 49, y + 58, "HDMI", 8.5, 700, "#9ca3af", "middle")
    s += f'<path d="M{x + 72} {y + 30} h18 v10 h-14 l-4 -4 z" fill="#0b0d10" stroke="#5b6170"/>' + text(x + 81, y + 58, "DP", 8.5, 700, "#9ca3af", "middle")
    s += f'<rect x="{x + 102}" y="{y + 31}" width="14" height="7" rx="3.5" fill="#0b0d10" stroke="#5b6170"/>' + text(x + 109, y + 58, "USB-C", 8.5, 700, "#9ca3af", "middle")
    s += f'<rect x="{x + 132}" y="{y + 29}" width="16" height="10" rx="1" fill="#1d4ed8" stroke="#5b6170"/>' + text(x + 140, y + 58, "USB", 8.5, 700, "#9ca3af", "middle")
    wx, lx = x + w - 96, x + w - 50
    s += rj45(wx, y + 28, "", lit=False) + rj45(lx, y + 28, "", lit=False)
    for px_ in (wx, lx):
        s += f'<rect x="{px_ + 2}" y="{y + 23}" width="5" height="2.5" rx="1" fill="#22c55e"/><rect x="{px_ + 19}" y="{y + 23}" width="5" height="2.5" rx="1" fill="#f59e0b"/>'

    # labels: "above", "below", or "split" (WAN label below, LAN label above: cables from both sides)
    wy = y + 17 if labels == "above" else y + 62
    lyy = y + 62 if labels == "below" else y + 17
    s += text(wx + 13, wy, wan_label, 10, 800, "#fbbf24" if highlight else "#e5e7eb", "middle")
    s += text(lx + 13, lyy, lan_label, 10, 800, "#93c5fd" if highlight else "#e5e7eb", "middle")
    s += text(x + 14, y + 15, "2 x 2.5 GbE", 8.5, 700, "#9ca3af")
    s += f'<circle cx="{x + w - 10}" cy="{y + 12}" r="2.6" fill="#38bdf8"/>'
    if show_title:
        s += caption(x + w / 2 + 9, y - 18, y + h, title, sub, cap, AMBER_D if highlight else INK)
    ports = {"wan": (wx + 13, y + 28 + 20), "lan": (lx + 13, y + 28 + 20),
             "wan_top": (wx + 13, y + 28), "lan_top": (lx + 13, y + 28)}
    return s, ports


def isp_router(x, y, w=200, h=56, title="ISP router", sub="", wifi_on=True, cap="above"):
    s = ""
    for ax in (x + 26, x + w - 26):     # antennas behind the box
        s += (f'<rect x="{ax - 4}" y="{y - 52}" width="8" height="56" rx="4" fill="#d1d5db" stroke="#9ca3af" filter="url(#sh2)"/>')
    s += box3d(x, y, w, h, 16, "url(#gWhite)", "url(#gWhiteTop)", "url(#gSide)", rx=8)
    s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="none" stroke="#c7cbd3"/>'
    for i, c in enumerate(("#22c55e", "#22c55e", "#22c55e" if wifi_on else "#d1d5db", "#22c55e", "#f59e0b")):
        s += f'<circle cx="{x + 12 + i * 8}" cy="{y + 14}" r="2.4" fill="{c}"/>'
    ports = {}
    px = x + w - 5 * 30 - 6
    for i, lab in enumerate(("WAN", "LAN1", "LAN2", "LAN3", "LAN4")):
        rx_ = px + i * 30
        s += rj45(rx_, y + 28, lab, lit=False, w=24, h=18, label_above=True)
        ports[lab.lower()] = (rx_ + 12, y + 46)
    if not wifi_on:
        s += (f'<g transform="translate({x + 16} {y + 38})"><circle r="9" fill="#ffffff" stroke="{RED}" stroke-width="1.6"/>'
              f'<path d="M-5 -5 L5 5" stroke="{RED}" stroke-width="1.8"/></g>')
    s += caption(x + w / 2, y - 56, y + h + 16, title, sub, cap)
    return s, ports


def mesh_ap(x, y, w=86, h=104, title="Wi-Fi router / mesh", sub="", waves=True, cap="above"):
    s = (f'<g filter="url(#sh)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="22" fill="url(#gWhite)" stroke="#c7cbd3"/>'
         f'<ellipse cx="{x + w / 2}" cy="{y + 12}" rx="{w / 2 - 10}" ry="6" fill="#f3f4f6" stroke="#d1d5db"/></g>'
         f'<circle cx="{x + w / 2}" cy="{y + h - 18}" r="3" fill="#22c55e"/>'
         f'<rect x="{x + 18}" y="{y + 30}" width="{w - 36}" height="2" rx="1" fill="#e5e7eb"/>')
    if waves:
        s += wifi(x + w / 2, y - 6, 0.9, BLUE)
    s += caption(x + w / 2, y - (36 if waves else 4), y + h, title, sub, cap)
    return s, {"port": (x + w / 2, y + h), "left": (x, y + h - 30), "bottom": (x + w / 2, y + h)}


def ont(x, y, w=96, h=60, title="Fibre ONT", sub="ISP handoff", cap="above"):
    s = box3d(x, y, w, h, 12, "url(#gWhite)", "url(#gWhiteTop)", "url(#gSide)", rx=8)
    s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="none" stroke="#c7cbd3"/>'
    for i in range(3):
        s += f'<circle cx="{x + 16 + i * 12}" cy="{y + 14}" r="2.4" fill="#22c55e"/>'
    s += f'<rect x="{x + 14}" y="{y + 30}" width="14" height="12" rx="2" fill="#16a34a"/>'   # SC/APC fibre port
    s += rj45(x + w - 36, y + 28, "", lit=False, w=22, h=16)
    s += caption(x + w / 2 + 6, y - 10, y + h, title, sub, cap)
    return s, {"fibre": (x + 21, y + 42), "lan": (x + w - 25, y + 44)}


def cloud(x, y, w=180, h=96, title="Internet", sub=""):
    p = (f"M{x + w * .22} {y + h * .9} C{x - w * .02} {y + h * .9} {x - w * .02} {y + h * .45} {x + w * .2} {y + h * .45} "
         f"C{x + w * .2} {y + h * .1} {x + w * .55} {y - h * .02} {x + w * .64} {y + h * .28} "
         f"C{x + w * .8} {y + h * .12} {x + w * 1.0} {y + h * .3} {x + w * .9} {y + h * .52} "
         f"C{x + w * 1.05} {y + h * .6} {x + w * 1.0} {y + h * .92} {x + w * .82} {y + h * .9} Z")
    s = f'<path d="{p}" fill="url(#gCloud)" stroke="#a9c1e3" stroke-width="1.4" filter="url(#sh2)"/>'
    s += text(x + w / 2, y + h * .62, title, 15, 800, "#1e3a8a", "middle")
    if sub:
        s += text(x + w / 2, y + h * .62 + 17, sub, 11, 400, "#3b5b9a", "middle")
    return s


def phone(x, y, s_=1.0):
    w, h = 30 * s_, 58 * s_
    return (f'<g filter="url(#sh2)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{6 * s_}" fill="#111827"/>'
            f'<rect x="{x + 2.5 * s_}" y="{y + 5 * s_}" width="{w - 5 * s_}" height="{h - 10 * s_}" rx="{3 * s_}" fill="url(#gScreen)"/>'
            f'<rect x="{x + w / 2 - 5 * s_}" y="{y + 2 * s_}" width="{10 * s_}" height="{2 * s_}" rx="1" fill="#374151"/></g>')


def tablet(x, y, s_=1.0):
    w, h = 54 * s_, 72 * s_
    return (f'<g filter="url(#sh2)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{7 * s_}" fill="#1f2937"/>'
            f'<rect x="{x + 4 * s_}" y="{y + 4 * s_}" width="{w - 8 * s_}" height="{h - 8 * s_}" rx="{3 * s_}" fill="url(#gScreen)"/></g>')


def laptop(x, y, s_=1.0):
    w, h = 84 * s_, 52 * s_
    return (f'<g filter="url(#sh2)"><rect x="{x + 8 * s_}" y="{y}" width="{w - 16 * s_}" height="{h}" rx="{4 * s_}" fill="#374151"/>'
            f'<rect x="{x + 12 * s_}" y="{y + 4 * s_}" width="{w - 24 * s_}" height="{h - 8 * s_}" rx="2" fill="url(#gScreen)"/>'
            f'<path d="M{x} {y + h} H{x + w} L{x + w - 6 * s_} {y + h + 8 * s_} H{x + 6 * s_} Z" fill="#9ca3af"/>'
            f'<rect x="{x + w / 2 - 9 * s_}" y="{y + h}" width="{18 * s_}" height="{2.5 * s_}" rx="1" fill="#6b7280"/></g>')


def tv(x, y, s_=1.0):
    w, h = 104 * s_, 62 * s_
    return (f'<g filter="url(#sh2)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{4 * s_}" fill="#111827"/>'
            f'<rect x="{x + 4 * s_}" y="{y + 4 * s_}" width="{w - 8 * s_}" height="{h - 8 * s_}" rx="2" fill="url(#gScreen)"/>'
            f'<path d="M{x + w / 2 - 14 * s_} {y + h + 10 * s_} L{x + w / 2 - 6 * s_} {y + h} H{x + w / 2 + 6 * s_} L{x + w / 2 + 14 * s_} {y + h + 10 * s_} Z" fill="#4b5563"/></g>')


def tv_box(x, y, s_=1.0):
    return (f'<g filter="url(#sh2)"><rect x="{x}" y="{y}" width="{46 * s_}" height="{16 * s_}" rx="{4 * s_}" fill="#1f2937"/>'
            f'<circle cx="{x + 38 * s_}" cy="{y + 8 * s_}" r="{2 * s_}" fill="#22c55e"/></g>')


def monitor(x, y, w=236, h=140, content=""):
    s = (f'<g filter="url(#sh)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#111827"/>'
         f'<rect x="{x + 7}" y="{y + 7}" width="{w - 14}" height="{h - 14}" rx="3" fill="url(#gScreenDark)"/>'
         f'<path d="M{x + w / 2 - 22} {y + h + 24} L{x + w / 2 - 10} {y + h} H{x + w / 2 + 10} L{x + w / 2 + 22} {y + h + 24} Z" fill="#4b5563"/>'
         f'<rect x="{x + w / 2 - 50}" y="{y + h + 22}" width="100" height="6" rx="3" fill="#374151"/></g>')
    return s + content


def kiosk_content(x, y, w, h):
    """A tiny version of the real status screen."""
    s = f'<circle cx="{x + 14}" cy="{y + 16}" r="5" fill="#34d399"/>' + text(x + 24, y + 21, "Internet online", 12.5, 800, "#e5e7eb")
    s += text(x + w - 8, y + 21, "21:59", 12.5, 800, "#e5e7eb", "end")
    s += f'<path d="M{x + 6} {y + h - 46} q12 -14 24 -6 t24 -4 t24 -12 t24 8 t24 -10 t24 2 t24 -8 t24 6 V{y + h - 34} H{x + 6} Z" fill="#334a8a" opacity=".9"/>'
    s += text(x + 10, y + 52, "12.0", 22, 800, "#93c5fd") + text(x + 62, y + 52, "Mb/s down", 9.5, 600, "#9ca3af")
    s += text(x + 132, y + 52, "1.4", 22, 800, "#c4b5fd") + text(x + 166, y + 52, "up", 9.5, 600, "#9ca3af")
    s += text(x + 10, y + h - 14, "11/12 online   4 paused   CPU 3%   47 C", 9.5, 600, "#cbd5e1")
    return s


# ------------------------------------------------------------------ diagrams
def topology_gateway():
    g = Svg(1180, 500, "Gateway mode (recommended): the mini PC sits between the internet and your Wi-Fi",
            "Both 2.5G ports are used. Every device passes through the mini PC: there is no way around it.")
    g.add(cloud(24, 170, 150, 84, "Internet"))
    s, onp = ont(222, 196, title="Fibre ONT", sub="from your ISP")
    g.add(s)
    g.add(f'<path d="M172 214 C204 214 206 238 236 238" fill="none" stroke="{FIBRE}" stroke-width="4"/>')
    s, rp = isp_router(380, 200, 196, 56, "ISP router", ["LAN moved to 192.168.100.1", "its Wi-Fi switched OFF"], wifi_on=False)
    g.add(s)
    s, mp = mini_pc(650, 196, 250, 72, "Mini PC (Ryzen 5 3500U)", ["firewall, DHCP, DNS filter, NAT", "LAN port = 192.168.1.53"])
    g.add(s)
    s, ap = mesh_ap(990, 166, title="Wi-Fi router / mesh", sub=["Access Point mode", "DHCP off"])
    g.add(s)
    g.add(cable([onp["lan"], (onp["lan"][0], 300), (rp["wan"][0], 300), rp["wan"]], "#6b7280"))
    g.add(cable([rp["lan1"], (rp["lan1"][0], 322), (mp["wan"][0], 322), mp["wan"]], AMBER))
    g.add(cable([mp["lan"], (mp["lan"][0], 344), (960, 344), (960, ap["left"][1]), ap["left"]], BLUE))
    g.add(pill(640, 350, "WAN cable: internet side", AMBER_D, AMBER_L, "#fcd34d"))
    g.add(pill(905, 372, "LAN cable: home side", BLUE_D, BLUE_L, "#93c5fd"))
    g.add(phone(1000, 388, .9) + tablet(1036, 378, .85) + laptop(1090, 394, .8))
    g.add(f'<path d="M1033 296 V368" stroke="{BLUE}" stroke-width="2" stroke-dasharray="6 6"/>')
    g.add(lines(1078, 462, ["Phones, tablets, laptops, TVs", "gateway + DNS = 192.168.1.53"], 11.5, INK3, "middle"))
    g.add(panel(24, 392, 860, 90, "", "#fde68a", "#fffbeb"))
    g.add(lines(42, 420, ["Uses the mini PC's two built-in 2.5G ports: no adapter needed.",
                          "Download and upload travel on different ports, so the firewall is not the bottleneck on a 1 or 2.5 Gbit/s plan.",
                          "Needs a Wi-Fi router or mesh with Access Point mode (or a separate access point)."], 12.5, INK2, gap=21))
    g.save("topology-gateway.svg")


def topology_single():
    g = Svg(1180, 520, "Single-port mode: for Wi-Fi routers without access point mode",
            "One cable. The mini PC tells every device \"I am your gateway\"; traffic goes in and out of the same port.")
    g.add(cloud(24, 170, 150, 84, "Internet"))
    s, rp = isp_router(250, 200, 210, 56, "ISP router + Wi-Fi", ["192.168.1.1", "DHCP OFF, IPv6 OFF, Wi-Fi ON"])
    g.add(s)
    g.add(f'<path d="M172 214 C210 214 220 236 252 236" fill="none" stroke="{FIBRE}" stroke-width="4"/>')
    s, mp = mini_pc(290, 390, 250, 70, "Mini PC  192.168.1.53", "DHCP, DNS filter, firewall, NAT", lan_label="", wan_label="LAN",
                    cap="below", labels="below")
    g.add(s)
    g.add(cable([rp["lan1"], (rp["lan1"][0], 330), (mp["wan_top"][0], 330), mp["wan_top"]], BLUE))
    g.add(pill(560, 334, "1 Ethernet cable", BLUE_D, BLUE_L, "#93c5fd"))
    g.add(wifi(480, 214, 1.0, BLUE, 90))
    g.add(f'<path d="M520 214 H716" stroke="{BLUE}" stroke-width="2" stroke-dasharray="7 7"/>')
    g.add(text(612, 204, "Wi-Fi", 12, 700, BLUE_D, "middle"))
    g.add(panel(720, 96, 430, 250, "Family devices (Wi-Fi or cable)"))
    g.add(phone(748, 142) + tablet(800, 130) + laptop(874, 148) + tv(990, 140, .95))
    g.add(lines(744, 262, ["Get from the mini PC by DHCP:", "gateway = 192.168.1.53", "DNS = 192.168.1.53"], 12.5, INK2, gap=20))
    g.add(curve("M718 330 C640 340 640 420 562 428", AMBER, 2.6))
    g.add(badge(648, 382, 1) + text(560, 360, "traffic to the mini PC", 12, 700, AMBER_D))
    g.add(curve("M298 420 C200 420 180 330 300 272", AMBER, 2.6))
    g.add(badge(206, 360, 2) + text(60, 396, "filtered, sent on", 12, 700, AMBER_D) + text(60, 412, "to the router", 12, 700, AMBER_D))
    g.add(panel(720, 400, 430, 100, "", "#fecaca", "#fef2f2"))
    g.add(lines(736, 428, ["Limit: a device with a manually typed gateway (192.168.1.1)",
                           "can go around the mini PC. Down + up together share",
                           "the one port. Use gateway mode when you can."], 12.5, INK2, gap=21))
    g.save("topology-single.svg")


def cabling():
    g = Svg(1180, 670, "Cables before and after the switch-over (gateway mode)",
            "Only one cable moves: the one from your Wi-Fi router / mesh. The mini PC's WAN cable is already in place from the installation.")
    g.add(panel(24, 86, 548, 562, "BEFORE (today)"))
    g.add(panel(604, 86, 552, 562, "AFTER", AMBER, "#fffdf6", AMBER_D))
    # before
    s, rp = isp_router(60, 236, 200, 56, "ISP router", ["192.168.1.1, Wi-Fi ON"])
    g.add(s)
    s, ap = mesh_ap(430, 216, title="Wi-Fi router / mesh", sub="router mode")
    g.add(s)
    s, mp = mini_pc(240, 460, 250, 70, "Mini PC", "WAN: cable to router, LAN: empty", cap="below", labels="below")
    g.add(s)
    g.add(cable([rp["lan1"], (rp["lan1"][0], 330), (400, 330), (400, ap["left"][1]), ap["left"]], "#6b7280"))
    g.add(pill(300, 356, "cable A", INK2))
    g.add(cable([rp["lan2"], (rp["lan2"][0], 400), (mp["wan_top"][0], 400), mp["wan_top"]], AMBER))
    g.add(pill(270, 426, "cable B (WAN)", AMBER_D, AMBER_L, "#fcd34d"))
    g.add(text(48, 612, "Phones and laptops use the Wi-Fi of either router.", 12.5, 400, INK2))
    g.add(text(48, 630, "Nothing is filtered.", 12.5, 800, RED))
    # after
    s, rp2 = isp_router(640, 236, 200, 56, "ISP router", ["192.168.100.1, Wi-Fi OFF"], wifi_on=False)
    g.add(s)
    s, mp2 = mini_pc(650, 460, 250, 70, "Mini PC", "LAN port = 192.168.1.53", cap="below", labels="split")
    g.add(s)
    s, ap2 = mesh_ap(1040, 420, title="Wi-Fi router / mesh", sub="ACCESS POINT mode")
    g.add(s)
    g.add(cable([rp2["lan1"], (rp2["lan1"][0], 400), (mp2["wan_top"][0], 400), mp2["wan_top"]], AMBER))
    g.add(pill(822, 406, "cable B (WAN), unchanged", AMBER_D, AMBER_L, "#fcd34d", anchor="start"))
    g.add(cable([mp2["lan"], (mp2["lan"][0], 586), (1010, 586), (1010, ap2["left"][1]), ap2["left"]], BLUE))
    g.add(pill(940, 612, "cable A, moved", BLUE_D, BLUE_L, "#93c5fd"))
    g.add(phone(940, 176) + tablet(982, 164) + laptop(1050, 182))
    g.add(text(1025, 274, "all devices filtered", 12.5, 800, GREEN, "middle"))
    g.add(f'<path d="M1083 340 V288" stroke="{BLUE}" stroke-width="2" stroke-dasharray="6 6"/>')
    g.add(text(626, 636, "Internet path: device > Wi-Fi > mini PC LAN > mini PC WAN > ISP router", 12, 600, INK2))
    g.save("cabling-gateway.svg")


def architecture():
    g = Svg(1000, 520, "Software on the mini PC (Debian, amd64)",
            "The web app never runs commands as root. Only ff-policyd may change the firewall, through a fixed set of commands.")
    g.add(panel(24, 84, 952, 150, "Unprivileged (user ffweb and service users)"))
    g.add(card(44, 122, 190, 92, "Caddy HTTPS", ["192.168.1.53:443 only", "AdGuard UI on :8443"]))
    g.add(card(256, 122, 270, 92, "ff-web (FastAPI)", ["dashboard, API, policy engine,", "scheduler, statistics, block lists"]))
    g.add(card(548, 122, 190, 92, "SQLite", ["devices, rules, traffic,", "settings, audit log"]))
    g.add(card(760, 122, 196, 92, "Status screen", ["cage + Chromium on", "HDMI / DP / USB-C"]))
    g.add(arrow([(234, 168), (254, 168)], INK3, 1.8, marker="arG") + arrow([(526, 168), (546, 168)], INK3, 1.8, marker="arG"))
    g.add(panel(24, 270, 952, 130, "Privileged (root)", AMBER, "#fffbeb", AMBER_D, "tiny fixed command set over a Unix socket"))
    g.add(card(44, 306, 270, 78, "ff-policyd", ["validate, nft -c, atomic apply,", "rollback, fail-closed boot"], AMBER))
    g.add(card(340, 306, 270, 78, "nftables (kernel)", ["block sets, NAT, DNS redirect,", "per-device counters"]))
    g.add(card(636, 306, 320, 78, "dnsmasq (DHCP only)", ["leases and reservations on the LAN port"]))
    g.add(arrow([(314, 345), (338, 345)], AMBER, 2))
    g.add(arrow([(296, 214), (296, 304)], AMBER, 2.2))
    g.add(pill(310, 252, "JSON over /run/family-firewall/policyd.sock", AMBER_D, AMBER_L, "#fcd34d", 11, "start"))
    g.add(panel(24, 424, 952, 80, ""))
    g.add(card(44, 436, 380, 56, "AdGuard Home v1.0.2 (DNS filter, port 53)", ["per-device apps, categories, Safe Search, block lists"]))
    g.add(lines(446, 458, ["ff-web drives AdGuard Home through its local API (127.0.0.1:3000):",
                           "clients, rules, the EspHOLE / Smart PieHOLE lists and the allowlist."], 12, INK2, gap=19))
    g.save("architecture.svg")


def schematic():
    g = Svg(1240, 1270, "Mini PC Family Firewall: detailed schematic (gateway mode, example addresses)",
            "Physical connections, IP plan, services on the mini PC and the path every packet takes. Port names are examples; the installer detects yours.")
    # legend
    lx = 30
    g.add(cable([(lx, 92), (lx + 30, 92)], AMBER, plugs=False, width=5) + text(lx + 38, 96, "WAN cable", 11.5, 600, INK3))
    g.add(cable([(lx + 120, 92), (lx + 150, 92)], BLUE, plugs=False, width=5) + text(lx + 158, 96, "LAN cable", 11.5, 600, INK3))
    g.add(f'<path d="M{lx + 240} 92 H{lx + 270}" stroke="{BLUE}" stroke-width="2" stroke-dasharray="6 6"/>' + text(lx + 278, 96, "Wi-Fi", 11.5, 600, INK3))
    g.add(f'<path d="M{lx + 330} 92 H{lx + 360}" stroke="{FIBRE}" stroke-width="4"/>' + text(lx + 368, 96, "fibre", 11.5, 600, INK3))
    # row 1: internet, ONT, ISP router
    g.add(cloud(30, 170, 170, 96, "Internet", "Quad9 / Cloudflare DNS"))
    s, onp = ont(260, 214)
    g.add(s)
    g.add(f'<path d="M198 226 C230 226 236 256 274 256" fill="none" stroke="{FIBRE}" stroke-width="4"/>')
    s, rp = isp_router(500, 218, 240, 60, "ISP router (e.g. e& / du)",
                       ["LAN 192.168.100.1/24, NAT to the internet", "DHCP ON (only for the mini PC), Wi-Fi OFF, IPv6 OFF"],
                       wifi_on=False)
    g.add(s)
    g.add(cable([onp["lan"], (onp["lan"][0], 306), (rp["wan"][0], 306), rp["wan"]], "#6b7280"))
    # mini PC panel
    g.add(panel(30, 346, 780, 600, "", AMBER, "#fffdf7"))
    s, mp = mini_pc(60, 392, 330, 86, "", show_title=False, labels="split")
    g.add(s)
    g.add(cable([rp["lan1"], (rp["lan1"][0], 326), (mp["wan_top"][0], 326), mp["wan_top"]], AMBER))
    g.add(pill(rp["lan1"][0] + 14, 332, "Cat6, 192.168.100.0/24", AMBER_D, AMBER_L, "#fcd34d", 11, "start"))
    g.add(text(420, 402, "Mini PC (origimagic C4 Air)", 16, 800, AMBER_D))
    g.add(lines(420, 424, ["LAN 192.168.1.53  /  WAN 192.168.100.2 (DHCP)",
                           "Ryzen 5 3500U 4C/8T, 8 GB DDR4, 256 GB SSD",
                           "Debian 13 amd64.  Wi-Fi 5 and Bluetooth: OFF"], 12, INK2, gap=18))
    cw, gap = 236, 14
    c0, c1, c2 = 52, 52 + cw + gap, 52 + 2 * (cw + gap)
    rA, rB, rC, rD = 512, 604, 696, 800
    hh = 80
    g.add(card(c0, rA, cw, rC + 74 - rA, "nftables  table inet ff", [
        "input: the LAN may reach 22, 53, 67,", "  80, 443, 8443", "  WAN side: nothing (replies only)", "",
        "forward: drop IPv6, lockdown,", "  blocked set (IP + MAC, both ways),", "  DoT 853, per-device ports,",
        "  byte counters per device", "",
        "dstnat: any DNS :53 on the LAN to .53", "srcnat: masquerade out of WAN", "",
        "loaded atomically by ff-policyd,", "last good ruleset kept"], AMBER, 11.5))
    g.add(card(c1, rA, cw, hh, "AdGuard Home  UDP/TCP 53", ["10 ad / tracker lists (EspHOLE,", "Smart PieHOLE), per-device rules"]))
    g.add(card(c2, rA, cw, hh, "Caddy  TCP 443 / 80", ["HTTPS on the LAN address only,", "AdGuard UI on 8443"]))
    g.add(card(c1, rB, cw, hh, "ff-web  127.0.0.1:8080", ["dashboard, API, policy engine,", "scheduler, stats (user ffweb)"]))
    g.add(card(c2, rB, cw, hh, "dnsmasq  DHCP 67 (LAN only)", ["pool .100 to .220, reservations,", "gives gateway .53 and DNS .53"]))
    g.add(card(c1, rC, cw, 74, "ff-policyd", ["root, Unix socket, applies", "the firewall rules"], AMBER))
    g.add(card(c2, rC, cw, 74, "NetworkManager", ["LAN fixed .53, WAN by DHCP"]))
    g.add(card(c0, rD, cw, 70, "SQLite on the SSD", ["devices, rules, traffic, audit log"]))
    g.add(card(c1, rD, cw, 70, "Backups 03:00", ["/var/lib/family-firewall/backups"]))
    g.add(card(c2, rD, cw, 70, "ff-nic-tune (at boot)", ["fq_codel, EEE off, larger rings"]))
    g.add(arrow([(c1 + cw / 2, rB), (c1 + cw / 2, rA + hh + 1)], INK3, 1.8, marker="arG"))
    g.add(arrow([(c1 + cw / 2, rB + hh), (c1 + cw / 2, rC - 1)], AMBER, 2))
    g.add(arrow([(c1, rC + 37), (c0 + cw + 1, rC + 37)], AMBER, 2))
    g.add(lines(52, 900, ["ff-web drives AdGuard Home over its local API and asks ff-policyd for every firewall change;",
                          "it never runs commands as root. Health checks every 30 s: CPU temperature, port link speed, internet, DNS."],
                11.5, INK3, gap=17))
    # access point and devices
    s, ap = mesh_ap(1090, 390, title="Wi-Fi router / mesh", sub=["Access Point mode", "DHCP OFF, no routing"])
    g.add(s)
    g.add(cable([mp["lan"], (mp["lan"][0], 500), (860, 500), (860, ap["left"][1]), ap["left"]], BLUE))
    g.add(pill(880, 526, "LAN, up to 2.5 Gbit/s", BLUE_D, BLUE_L, "#93c5fd", 11, "start"))
    g.add(f'<path d="M1133 500 V586" stroke="{BLUE}" stroke-width="2" stroke-dasharray="6 6"/>')
    g.add(panel(850, 590, 360, 356, "Family devices (12)"))
    g.add(text(866, 634, "DHCP from the mini PC: gateway .53, DNS .53", 11.5, 400, INK3))
    cells = [(laptop, .8, 30, "Laptops x 3", ".21 .22 .23 reserved"),
             (tablet, .8, 20, "iPads x 3", ".31 .32 .33"),
             (phone, 1.0, 20, "Phones x 4", ".41 to .44, admin protected"),
             (tv, .78, 26, "TVs + IPTV x 2", ".61 .62, 4K at 25 Mbit/s")]
    for i, (fn, sc, off, t1, t2) in enumerate(cells):
        cx, cy = (874 if i % 2 == 0 else 1046), (656 if i < 2 else 794)
        g.add(fn(cx, cy + off, sc))
        g.add(text(cx, cy + 108, t1, 12, 700, INK) + text(cx, cy + 124, t2, 11, 400, INK3))
    # bottom row
    g.add(panel(30, 966, 300, 284, "Status screen (HDMI / DP / USB-C)"))
    g.add(monitor(60, 1004, 240, 140, kiosk_content(67, 1011, 226, 126)))
    g.add(lines(180, 1196, ["read-only, served only to the mini PC", "itself, no sign-in"], 11.5, INK3, "middle", gap=17))
    g.add(panel(350, 966, 300, 284, "IP plan (example)"))
    plan = [("192.168.1.0/24", "home LAN"), ("192.168.1.53", "mini PC LAN port"), (".20 to .99", "reservations"),
            (".100 to .220", "DHCP pool, 12 h"), ("192.168.100.1", "ISP router"), ("192.168.100.2", "mini PC WAN port"),
            ("https://192.168.1.53", "dashboard"), ("ssh 192.168.1.53", "maintenance"), ("Asia/Dubai", "schedules")]
    for i, (a_, b_) in enumerate(plan):
        yy = 1010 + i * 26
        g.add(text(368, yy, a_, 12, 700, INK) + text(526, yy, b_, 11.5, 400, INK3))
        if i < len(plan) - 1:
            g.add(f'<line x1="368" y1="{yy + 9}" x2="634" y2="{yy + 9}" stroke="#eceef2"/>')
    g.add(panel(670, 966, 540, 284, "How a request flows (a phone opens a website)"))
    flow = [("DHCP", ["phone joins the Wi-Fi; the mini PC gives it .41, gateway .53, DNS .53"]),
            ("DNS", ["phone asks .53 (other DNS servers are redirected). AdGuard Home checks",
                     "the device's rules and the block lists: blocked = refused"]),
            ("Data", ["phone > AP > mini PC LAN port: nftables checks blocks and", "ports, and counts bytes"]),
            ("NAT", ["out of the WAN port as .100.2 > ISP router > internet. Download and",
                     "upload use different 2.5G ports"]),
            ("Control", ["admin browser > https://.53 > ff-web > ff-policyd + AdGuard Home"])]
    yy = 1012
    for i, (k, rows) in enumerate(flow):
        g.add(badge(696, yy - 4, i + 1) + text(716, yy, k, 12, 800, INK))
        g.add(lines(776, yy, rows, 11.5, INK2, gap=17))
        yy += 17 * len(rows) + 14
    g.save("schematic.svg")


if __name__ == "__main__":
    topology_gateway()
    topology_single()
    cabling()
    architecture()
    schematic()
