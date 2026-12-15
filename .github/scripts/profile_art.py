#!/usr/bin/env python3
"""Profile artwork for Denis7Kom: boarding pass, approach radar, ATC strip bay, a clearance radio exchange
and the contribution skyline restyled to match.

Every image is generated in two designed themes (not an inversion):
  dark  - night cockpit / radar room
  light - paper: ticket, aeronautical chart, strip board in daylight
Accessibility: <title>/<desc> carry the full content, CSS motion stops on
prefers-reduced-motion, SMIL motion plays once and freezes, status uses shape
as well as colour, and text colours are checked against WCAG contrast.

Usage: python3 profile_art.py OUT_DIR
"""
import json
import math
import re
import sys
from pathlib import Path

MONO = "ui-monospace,SFMono-Regular,'JetBrains Mono',Menlo,Consolas,'Liberation Mono',monospace"
SERIF = "'Iowan Old Style','Palatino Linotype',Palatino,Georgia,'Times New Roman',serif"
REDUCE = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"

# ------------------------------------------------------------------ themes
T = {
    "dark": dict(
        bg="#0E0B0C", ink="#F4ECE2", muted="#A99D93", neon="#2FE6D6", red="#E5203A",
        terra="#E07A50", rule="#2A2224",
        stub="#ECE6DC", stub_ink="#1B1416", stub_muted="#5E534C", stub_accent="#A84A26",
        # radar room
        r_bg="#0B0F0E", r_glass="#06140F", r_ring="#1F4B3F", r_spoke="#14332B", r_lbl="#79B09C",
        r_title="#5BFFC8", r_text="#D2DED8", r_sub="#93ABA1", r_rwy="#E6EDF3",
        sweep="#5BFFC8", sweep_op=".35",
        done="#5BD17A", active="#2FE6D6", learning="#F2B33D", r_note="#E07A50",
        # strip bay
        s_bg="#1A1517", s_title="#F2B33D", s_note="#E07A50", s_strip="#F3EEE3", s_div="#C9BFAE",
        s_ink="#1B1416", s_lbl="#5E534C", s_shadow="0", s_live="#1E6B37",
        # radio
        f_frame="#0B0F0E", f_panel="#0B0F0E", f_head="#A8C2B8", f_text="#E6EDF3", f_foot="#93ABA1",
        f_pilot="#2FE6D6", f_atc="#F2B33D", f_live="#E5203A",
        # third-party widgets in the README (stats, languages, quote) and the skyline
        w_bg="#0E0B0C", w_title="#F2B33D", w_text="#F4ECE2", w_icon="#2FE6D6", w_border="#2A2224",
        k_floor=("#1A1517", "#211A1C", "#2A2224"),
        k_cols=("#5A1019", "#741522", "#A81B2E", "#8C1A2A", "#D0263D", "#D82A40", "#FF5A6E"),
    ),
    "light": dict(
        bg="#FBF7F1", ink="#1B1416", muted="#5E534C", neon="#0A6F69", red="#C8102E",
        terra="#A84A26", rule="#E2D6C6",
        stub="#EFE3D3", stub_ink="#1B1416", stub_muted="#5E534C", stub_accent="#A84A26",
        # aeronautical chart
        r_bg="#F6F1E6", r_glass="#FFFDF7", r_ring="#9DB5AC", r_spoke="#D7E1DC", r_lbl="#3F5F55",
        r_title="#0A6F69", r_text="#1B2A25", r_sub="#3F5F55", r_rwy="#1B1416",
        sweep="#0A6F69", sweep_op=".14",
        done="#1E6B37", active="#0A6F69", learning="#8A4B00", r_note="#A84A26",
        # strip board in daylight
        s_bg="#E7DFD1", s_title="#7A4A00", s_note="#8E3B1C", s_strip="#FFFDF8", s_div="#D8CDBB",
        s_ink="#1B1416", s_lbl="#5E534C", s_shadow="1", s_live="#1E6B37",
        # radio: dark instrument in a light bezel
        f_frame="#E7DFD1", f_panel="#101615", f_head="#A8C2B8", f_text="#E6EDF3", f_foot="#93ABA1",
        f_pilot="#2FE6D6", f_atc="#F2B33D", f_live="#E5203A",
        w_bg="#FBF7F1", w_title="#7A4A00", w_text="#1B1416", w_icon="#0A6F69", w_border="#E2D6C6",
        k_floor=("#D8CDBB", "#CFC2AE", "#EAE1D3"),
        k_cols=("#7E1424", "#97182B", "#C8102E", "#8C1A2A", "#D0263D", "#B5122B", "#E5203A"),
    ),
}

# --------------------------------------------------------------- contrast
def _lum(hex_):
    c = [int(hex_[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

def contrast(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)

def text_pairs(t):
    """(foreground, background, minimum) for every text colour used."""
    p = [(t["ink"], t["bg"], 4.5), (t["muted"], t["bg"], 4.5), (t["neon"], t["bg"], 4.5),
         (t["terra"], t["bg"], 4.5), (t["stub_ink"], t["stub"], 4.5), (t["stub_muted"], t["stub"], 4.5),
         (t["stub_accent"], t["stub"], 4.5)]
    for k in ("r_lbl", "r_title", "r_text", "r_sub", "done", "active", "learning"):
        p.append((t[k], t["r_glass"], 4.5))
    for k in ("r_title", "r_sub", "r_note"):
        p.append((t[k], t["r_bg"], 4.5))
    for k in ("s_title", "s_note"):
        p.append((t[k], t["s_bg"], 4.5))
    for k in ("s_ink", "s_lbl", "s_live"):
        p.append((t[k], t["s_strip"], 4.5))
    for k in ("f_head", "f_text", "f_foot", "f_pilot", "f_atc"):
        p.append((t[k], t["f_panel"], 4.5))
    for c in CAT_COL.values():
        p.append((c, t["f_panel"], 4.5))
    for band, *_ in RATINGS:  # chip borders and markers: non-text, need 3:1
        p.append((band, t["s_strip"], 3.0))
    for k in ("w_title", "w_text", "w_icon"):
        p.append((t[k], t["w_bg"], 4.5))
    return p

# ------------------------------------------------------------- shapes
def marker(kind, x, y, col, size=5):
    """Status shown by shape and colour: done square, active diamond, learning triangle."""
    if kind == "done":
        return f'<rect x="{x-size:.1f}" y="{y-size:.1f}" width="{2*size}" height="{2*size}" fill="none" stroke="{col}" stroke-width="2"/>'
    if kind == "active":
        return f'<path d="M{x:.1f} {y-size-1:.1f} L{x+size+1:.1f} {y:.1f} L{x:.1f} {y+size+1:.1f} L{x-size-1:.1f} {y:.1f}Z" fill="none" stroke="{col}" stroke-width="2"/>'
    return f'<path d="M{x:.1f} {y-size-1:.1f} L{x+size+1:.1f} {y+size:.1f} L{x-size-1:.1f} {y+size:.1f}Z" fill="none" stroke="{col}" stroke-width="2"/>'

# ------------------------------------------------------ boarding pass
def barcode(x, y, h, seed="Denis7Kom"):
    out, cx = [], x
    for i, ch in enumerate(seed * 3):
        w = 1 + (ord(ch) + i) % 3
        out.append(f'<rect x="{cx}" y="{y}" width="{w}" height="{h}"/>')
        cx += w + 1 + (ord(ch) >> 3) % 2
    return "".join(out)

def boarding_pass(t, theme):
    paper = theme == "light"
    shadow = ('<filter id="sh" x="-5%" y="-5%" width="110%" height="120%"><feDropShadow dx="0" dy="2" stdDeviation="3" flood-opacity=".18"/></filter>'
              if paper else "")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="300" viewBox="0 0 900 300" role="img" aria-labelledby="t d">
<title id="t">Boarding pass, flight DEN 777, Moscow SVO to Naples NAP</title>
<desc id="d">Passenger Denis Komarov. Class: application security and secure development lifecycle (AppSec, SSDLC). Gate: open to work. Seat: internship or junior role, or freelance. Seat number 7K. A small aircraft flies once along the route from Moscow to Naples.</desc>
<style>
 .m{{font-family:{MONO}}} .s{{font-family:{SERIF}}}
 .route{{stroke-dasharray:4 7;animation:dash 1.2s linear infinite}} @keyframes dash{{to{{stroke-dashoffset:-11}}}}
 .gate{{animation:gate 1.6s steps(2) infinite}} @keyframes gate{{50%{{opacity:.45}}}}
 {REDUCE}
</style>
<defs><clipPath id="c"><rect x="4" y="4" width="892" height="288" rx="16"/></clipPath>{shadow}
<path id="arc" d="M176 128 Q366 34 494 126"/></defs>
<g {'filter="url(#sh)"' if paper else ''}><rect x="4" y="4" width="892" height="288" rx="16" fill="{t['bg']}" {'stroke="#E2D6C6"' if paper else ''}/></g>
<g clip-path="url(#c)">
 <rect x="4" y="4" width="892" height="6" fill="{t['red']}"/>
 <text x="36" y="44" class="m" font-size="12" letter-spacing="3" fill="{t['muted']}">BOARDING PASS · CARTA D'IMBARCO</text>
 <text x="636" y="44" text-anchor="end" class="m" font-size="14" letter-spacing="2" fill="{t['neon']}">FLIGHT DEN 777</text>
 <text x="36" y="168" class="m" font-size="66" font-weight="700" fill="{t['ink']}">SVO</text>
 <text x="38" y="194" class="m" font-size="12" letter-spacing="3" fill="{t['neon']}">MOSCOW · PRECISION</text>
 <text x="636" y="168" text-anchor="end" class="m" font-size="66" font-weight="700" fill="{t['ink']}">NAP</text>
 <text x="636" y="194" text-anchor="end" class="s" font-style="italic" font-size="16" fill="{t['terra']}">Napoli · craft</text>
 <use href="#arc" fill="none" stroke="{t['muted']}" stroke-width="2" class="route"/>
 <path fill="{t['red']}" d="M0-4 L14 0 L0 4 L3 0Z M2-1 L-6-9 L-2-9 L8-1Z M2 1 L-6 9 L-2 9 L8 1Z">
  <animateMotion dur="6s" repeatCount="1" fill="freeze" rotate="auto"><mpath href="#arc"/></animateMotion>
 </path>
 <line x1="36" y1="222" x2="636" y2="222" stroke="{t['rule']}"/>
 <g class="m" font-size="10" letter-spacing="2" fill="{t['muted']}">
  <text x="36" y="244">PASSENGER</text><text x="200" y="244">CLASS</text><text x="350" y="244">GATE</text><text x="500" y="244">SEAT</text>
 </g>
 <g class="m" font-size="14" fill="{t['ink']}">
  <text x="36" y="266">DENIS KOMAROV</text><text x="200" y="266">APPSEC · SSDLC</text>
  <text x="350" y="266" fill="{t['neon']}" class="gate">OPEN TO WORK</text><text x="500" y="266">INTERN · JUNIOR</text>
 </g>
 <text x="500" y="284" class="m" font-size="11" fill="{t['muted']}">or FREELANCE</text>
 <line x1="668" y1="4" x2="668" y2="296" stroke="{t['muted']}" stroke-dasharray="3 6"/>
 <rect x="672" y="4" width="228" height="292" fill="{t['stub']}"/>
 <rect x="672" y="4" width="228" height="6" fill="{t['stub_accent']}"/>
 <text x="694" y="44" class="s" font-style="italic" font-size="15" fill="{t['stub_accent']}">Carta d'imbarco</text>
 <text x="694" y="92" class="s" font-size="34" fill="{t['stub_ink']}">DEN 777</text>
 <g class="m" font-size="10" letter-spacing="2" fill="{t['stub_muted']}"><text x="694" y="126">TO</text><text x="800" y="126">SEAT</text></g>
 <g class="s" font-size="24" fill="{t['stub_ink']}"><text x="694" y="154">NAP</text><text x="800" y="154">7K</text></g>
 <text x="694" y="186" class="m" font-size="11" fill="{t['stub_muted']}">github.com/Denis7Kom</text>
 <g fill="{t['stub_ink']}">{barcode(694, 206, 54)}</g>
</g></svg>
"""

# ------------------------------------------------------------- radar
CX, CY, R, SWEEP = 450, 236, 196, 6.0
TARGETS = [  # callsign, role, stack, bearing, range, status
    ("VS01", "TEAM LEAD", "JAVA·MYSQL", 300, .58, "done"),
    ("AU02", "SEC RULES", "FIRESTORE", 28, .70, "done"),
    ("FD03", "AUTH+PKCE", "RN·SUPABASE", 118, .62, "done"),
    ("AV04", "SOLO", "WEBGL·FIREBASE", 200, .82, "active"),
    ("BN06", "SOLO · 3 LANG", "THREE.JS·CI", 72, .9, "done"),
]

def pt(bearing, rng):
    a = math.radians(bearing)
    return CX + R * rng * math.sin(a), CY - R * rng * math.cos(a)

def radar(t, theme):
    chart = theme == "light"
    b = []
    for k in (1, 2, 3, 4):
        b.append(f'<circle cx="{CX}" cy="{CY}" r="{R*k/4}" fill="none" stroke="{t["r_ring"]}" stroke-width="1"/>')
        b.append(f'<text x="{CX+4}" y="{CY - R*k/4 + 12:.0f}" class="m" font-size="10" fill="{t["r_lbl"]}">{k*10}</text>')
    for brg in range(0, 360, 30):
        x, y = pt(brg, 1)
        b.append(f'<line x1="{CX}" y1="{CY}" x2="{x:.1f}" y2="{y:.1f}" stroke="{t["r_spoke"]}"/>')
        tx, ty = pt(brg, 1.08)
        b.append(f'<text x="{tx:.1f}" y="{ty+3:.1f}" text-anchor="middle" class="m" font-size="10" fill="{t["r_lbl"]}">{brg:03d}</text>')
    if chart:  # compass-rose ticks, like a printed chart
        for brg in range(0, 360, 10):
            x1, y1 = pt(brg, .97); x2, y2 = pt(brg, 1)
            b.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{t["r_lbl"]}"/>')
    x1, y1 = pt(50, .045); x2, y2 = pt(230, .045); ex, ey = pt(230, .5)
    b.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{t["r_rwy"]}" stroke-width="3"/>')
    b.append(f'<line x1="{x2:.1f}" y1="{y2:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{t["r_ring"]}" stroke-dasharray="3 5"/>')
    b.append(f'<text x="{CX-18}" y="{CY+42}" text-anchor="end" class="m" font-size="10" fill="{t["r_sub"]}">LIRN · RWY 05/23</text>')
    w1x, w1y = pt(0, 1); w2x, w2y = pt(-35, 1)
    b.append(f'<g class="sweep"><path d="M{CX} {CY} L{w1x:.1f} {w1y:.1f} A{R} {R} 0 0 0 {w2x:.1f} {w2y:.1f}Z" fill="url(#sw)"/>'
             f'<line x1="{CX}" y1="{CY}" x2="{w1x:.1f}" y2="{w1y:.1f}" stroke="{t["sweep"]}" stroke-width="1.5" opacity=".8"/></g>')
    for cs, l2, l3, brg, rng, st in TARGETS:
        x, y = pt(brg, rng)
        col = t[st]
        lx = x + (14 if x < CX + 120 else -104)
        b.append(f'<g class="hit" style="animation-delay:{brg / 360 * SWEEP:.2f}s">{marker(st, x, y, col)}'
                 f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{lx+2:.1f}" y2="{y-14:.1f}" stroke="{col}" opacity=".6"/>'
                 f'<text x="{lx:.1f}" y="{y-16:.1f}" class="m" font-size="11" font-weight="700" fill="{col}">{cs}</text>'
                 f'<text x="{lx:.1f}" y="{y-3:.1f}" class="m" font-size="10" fill="{t["r_text"]}">{l2}</text>'
                 f'<text x="{lx:.1f}" y="{y+9:.1f}" class="m" font-size="10" fill="{t["r_sub"]}">{l3}</text></g>')
    sx, sy = pt(230, .06); fx, fy = pt(230, .55)
    b.append(f'<path id="dep" d="M{sx:.1f} {sy:.1f} L{fx:.1f} {fy:.1f}" fill="none"/>'
             f'<g>{marker("learning", 0, 0, t["learning"])}'
             f'<text x="12" y="-8" class="m" font-size="11" font-weight="700" fill="{t["learning"]}">SB05 ↑</text>'
             f'<text x="12" y="5" class="m" font-size="10" fill="{t["r_text"]}">CLIMBING</text>'
             f'<text x="12" y="17" class="m" font-size="10" fill="{t["r_sub"]}">SPRING BOOT</text>'
             f'<animateMotion dur="9s" repeatCount="1" fill="freeze"><mpath href="#dep"/></animateMotion></g>')
    legend = (f'<g class="m" font-size="11" fill="{t["r_sub"]}">'
              f'{marker("done", 690, 452, t["done"], 4)}<text x="700" y="456">done</text>'
              f'{marker("active", 748, 452, t["active"], 4)}<text x="758" y="456">active</text>'
              f'{marker("learning", 812, 452, t["learning"], 4)}<text x="822" y="456">learning</text></g>')
    frame = (f'<rect width="900" height="480" rx="16" fill="{t["r_bg"]}" stroke="#D8CDBB"/>' if chart
             else f'<rect width="900" height="480" rx="16" fill="{t["r_bg"]}"/>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="480" viewBox="0 0 900 480" role="img" aria-labelledby="t d">
<title id="t">Approach radar around Naples airport (LIRN, runway 05/23). Each target is a project.</title>
<desc id="d">VS01, VibeShop: done, team lead, Java and MySQL. AU02, Appunti Unisa: done, security rules, Firestore. FD03, FantaD: done, sign-in and PKCE, React Native and Supabase. AV04, denis-aviation: active, solo project, WebGL and Firebase. BN06, BINARIO: done, solo guide to Italian trains in three languages, Three.js and CI checks. SB05, Spring Boot: learning, climbing out of runway 23. Done targets are squares, active is a diamond, learning is a triangle.</desc>
<style>
 .m{{font-family:{MONO}}} .s{{font-family:{SERIF}}}
 .sweep{{transform-origin:{CX}px {CY}px;animation:spin {SWEEP}s linear infinite}} @keyframes spin{{to{{transform:rotate(360deg)}}}}
 .hit{{animation:hit {SWEEP}s linear infinite}} @keyframes hit{{0%{{opacity:1}}70%{{opacity:.45}}100%{{opacity:1}}}}
 {REDUCE}
</style>
<defs><linearGradient id="sw" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="{t['sweep']}" stop-opacity="{t['sweep_op']}"/><stop offset="1" stop-color="{t['sweep']}" stop-opacity="0"/></linearGradient></defs>
{frame}
<text x="28" y="38" class="m" font-size="13" letter-spacing="3" fill="{t['r_title']}">NAPLES APPROACH</text>
<text x="28" y="58" class="m" font-size="11" letter-spacing="3" fill="{t['r_sub']}">{'CHART · ' if chart else ''}RADAR CONTACT</text>
<text x="872" y="38" text-anchor="end" class="m" font-size="11" letter-spacing="2" fill="{t['r_sub']}">RINGS 10 NM</text>
<circle cx="{CX}" cy="{CY}" r="{R+20}" fill="{t['r_glass']}" stroke="{t['r_ring']}"/>
{''.join(b)}
<text x="28" y="456" class="s" font-style="italic" font-size="14" fill="{t['r_note']}">Each target is a project. Data block: callsign · my role · stack.</text>
{legend}
</svg>
"""

# -------------------------------------------------------- strip bay
STRIPS = [  # band, name, role, details  (source: denis-aviation, Dec 2026)
    ("#E5203A", "INFINITE FLT", "IFATC SPECIALIST", "DENISKOM · EXPERT SERVER · TWR + GND · 1250+ H FLOWN"),
    ("#F2B33D", "ATC TRAINING", "VATITA·IFATC·ATCMH", "APP · DEP · CTR IN TRAINING · 7800+ H CONTROLLING"),
    ("#2F6FC0", "VATSIM", "PILOT · CMEL", "VATRUS + VATSTAR · M2 IR · OCEANIC · {vatsim_hours} H FLOWN"),
    ("#B4522B", "MSFS 2020", "PILOT", "1830 H · FENIX · PMDG · FBW · ALSO ON IVAO"),
    ("#5BD17A", "LOGBOOK", "VOLANTA", "246 H RECORDED · 53 FLIGHTS · 68 AIRPORTS"),
]

MONTHS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()

def vatsim_status(v):
    """(live, short text for the strip, sentence for the description) from vatsim.json."""
    if not v:
        return False, "", ""
    on = v.get("online")
    if on:
        stamp = v["fetched"][11:16].replace(":", "") + "Z"
        if on["type"] == "atc":
            tail = f'{on["callsign"]} {on.get("frequency") or ""}'.strip()
        else:
            route = f'{on["dep"]}-{on["arr"]}' if on.get("dep") and on.get("arr") else ""
            tail = f'{on["callsign"]} {route}'.strip()
        return True, f"ONLINE {stamp} · {on['callsign']}", f"Online on VATSIM at {stamp} as {tail}."
    last = v.get("last")
    if not last:
        return False, "", ""
    y, m, d = last["end"][:10].split("-")
    when = f"{int(d)} {MONTHS[int(m) - 1]}"
    route = f' {last["dep"]}-{last["arr"]}' if last.get("dep") and last.get("arr") else ""
    return False, f'LAST {last["callsign"]}{route} {when}', \
        f'Last VATSIM session: {last["callsign"]}{route.replace("-", " to ")}, {when} {y}.'

def strip_bay(t, theme):
    h, gap, y0 = 50, 10, 58
    rows = []
    v = load("vatsim")
    hours = f'{int(v["pilot_hours"])}' if v and v.get("pilot_hours") else "400+"
    live, status, status_desc = vatsim_status(v)
    strips = [(b, n, r, d.replace("{vatsim_hours}", hours)) for b, n, r, d in STRIPS]
    for i, (band, name, role, det) in enumerate(strips):
        y = y0 + i * (h + gap)
        sh = ' filter="url(#sh)"' if t["s_shadow"] == "1" else ""
        rows.append(f'<g class="in" style="animation-delay:{i*.2:.1f}s">'
                    f'<rect x="28" y="{y}" width="844" height="{h}" rx="3" fill="{t["s_strip"]}"{sh}/>'
                    f'<rect x="28" y="{y}" width="10" height="{h}" fill="{band}"/>'
                    f'<line x1="250" y1="{y}" x2="250" y2="{y+h}" stroke="{t["s_div"]}"/><line x1="470" y1="{y}" x2="470" y2="{y+h}" stroke="{t["s_div"]}"/>'
                    + (f'<text x="52" y="{y+24}" class="m" font-size="19" font-weight="700" fill="{t["s_ink"]}">{name}</text>'
                       + (marker("active", 57, y + 37, t["s_live"], 4).replace("/>", ' class="pulse"/>') if live else "")
                       + f'<text x="{68 if live else 52}" y="{y+41}" class="m" font-size="10" fill="{t["s_live"] if live else t["s_lbl"]}">{esc(status)}</text>'
                       if name == "VATSIM" and status else
                       f'<text x="52" y="{y+31}" class="m" font-size="19" font-weight="700" fill="{t["s_ink"]}">{name}</text>')
                    + f'<text x="264" y="{y+21}" class="m" font-size="10" letter-spacing="2" fill="{t["s_lbl"]}">ROLE</text>'
                    f'<text x="264" y="{y+39}" class="m" font-size="12" fill="{t["s_ink"]}">{role}</text>'
                    f'<text x="484" y="{y+21}" class="m" font-size="10" letter-spacing="2" fill="{t["s_lbl"]}">DETAILS</text>'
                    f'<text x="484" y="{y+39}" class="m" font-size="12" fill="{t["s_ink"]}">{det}</text></g>')
    rails = ""
    if theme == "light":  # metal holder rails of a daylight strip board
        rails = "".join(f'<rect x="20" y="{y0 + i*(h+gap) - 3}" width="860" height="2" fill="#C9BFAE"/>' for i in range(len(strips)))
    desc = " ".join(f"{n}: {r}; {d.replace(' · ', ', ')}." for _, n, r, d in strips) + (f" {status_desc}" if status_desc else "")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="372" viewBox="0 0 900 372" role="img" aria-labelledby="t d">
<title id="t">Flight progress strips: where I fly and control</title>
<desc id="d">{desc}</desc>
<style>.m{{font-family:{MONO}}} .s{{font-family:{SERIF}}}
 .in{{animation:in .6s cubic-bezier(.2,.8,.2,1) both}} @keyframes in{{from{{transform:translateX(-40px);opacity:0}}to{{transform:none;opacity:1}}}}
 .pulse{{animation:pulse 1.6s ease-in-out infinite}} @keyframes pulse{{50%{{opacity:.25}}}}
 {REDUCE}</style>
<defs><filter id="sh" x="-2%" y="-20%" width="104%" height="160%"><feDropShadow dx="0" dy="2" stdDeviation="2" flood-opacity=".18"/></filter></defs>
<rect width="900" height="372" rx="16" fill="{t['s_bg']}"/>
<text x="28" y="38" class="m" font-size="13" letter-spacing="3" fill="{t['s_title']}">STRIP BAY · WHERE I FLY AND CONTROL</text>
<text x="872" y="38" text-anchor="end" class="s" font-style="italic" font-size="14" fill="{t['s_note']}">paper strips: the classic of every tower</text>
{rails}{''.join(rows)}
</svg>
"""

# ----------------------------------------------------- radio exchange
LINES = [  # who, role, text
    ("DEN777", "pilot", "Fiumicino Delivery, DEN777, request IFR clearance to Junior Developer."),
    ("DEL", "atc", "DEN777, cleared to Junior Developer via INTERN 1A departure, climb flight level 350, squawk 4721."),
    ("DEN777", "pilot", "Cleared to Junior Developer via INTERN 1A, flight level 350, squawk 4721, DEN777."),
]

def wrap(text, width=62):
    out, cur = [], ""
    for word in text.split():
        if len(cur) + len(word) + 1 > width and cur:
            out.append(cur); cur = word
        else:
            cur = f"{cur} {word}".strip()
    return out + [cur]

def radio(t, theme):
    rows, y, start = [], 86, 0.5
    plan = []
    for who, role, txt in LINES:
        for j, chunk in enumerate(wrap(txt)):
            plan.append((who if j == 0 else "", role, chunk, y))
            y += 26
        y += 12
    total = start + sum(len(c) * .04 + .25 for _, _, c, _ in plan)
    t0 = start
    for who, role, chunk, yy in plan:
        col = t["f_pilot"] if role == "pilot" else t["f_atc"]
        w = round(9 * len(chunk) + 12)
        dur = len(chunk) * .04
        k = len(chunk)
        xs = ";".join(str(118 + round(w * i / k)) for i in range(k + 1))
        kt = ";".join(f"{(t0 + dur * i / k) / total:.4f}" for i in range(k + 1))
        if who:
            rows.append(f'<text x="40" y="{yy}" class="m" font-size="13" font-weight="700" fill="{col}">{who}</text>')
        rows.append(f'<text x="118" y="{yy}" class="m" font-size="15" fill="{t["f_text"]}">{chunk}</text>'
                    f'<rect x="{118 + w}" y="{yy-18}" width="{w}" height="25" fill="{t["f_panel"]}">'
                    f'<animate attributeName="x" dur="{total:.2f}s" calcMode="discrete" fill="freeze" values="118;{xs}" keyTimes="0;{kt}"/></rect>')
        t0 += dur + .25
    height = y + 34
    bezel = theme == "light"
    panel = (f'<rect width="900" height="{height}" rx="16" fill="{t["f_frame"]}"/>'
             f'<rect x="12" y="12" width="876" height="{height-24}" rx="10" fill="{t["f_panel"]}"/>') if bezel else \
            f'<rect width="900" height="{height}" rx="16" fill="{t["f_panel"]}"/>'
    transcript = " ".join(f"{w}: {x}" for w, _, x in LINES)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{height}" viewBox="0 0 900 {height}" role="img" aria-labelledby="t d">
<title id="t">Radio exchange with Fiumicino Delivery: IFR clearance to Junior Developer</title>
<desc id="d">{transcript} The text is typed once, line by line.</desc>
<style>.m{{font-family:{MONO}}} .live{{animation:b 1.2s steps(2) infinite}} @keyframes b{{50%{{opacity:.35}}}} {REDUCE}</style>
<defs><clipPath id="pc"><rect x="12" y="12" width="876" height="{height-24}" rx="10"/></clipPath></defs>
{panel}
<circle cx="44" cy="46" r="6" fill="{t['f_live']}" class="live"/>
<text x="60" y="51" class="m" font-size="13" letter-spacing="3" fill="{t['f_head']}">FIUMICINO DELIVERY · CLEARANCE</text>
<g clip-path="url(#pc)">{''.join(rows)}</g>
<text x="40" y="{height-26}" class="m" font-size="12" fill="{t['f_foot']}">Gate open: internships in Italy · freelance · international roles</text>
</svg>
"""


# -------------------------------------------------------- type ratings
RATINGS = [  # band, kind, label, sub, chips
    ("#1E6B37", "done", "RATED", "USED IN PROJECTS",
     ["JAVA", "JSP / SERVLETS", "MYSQL", "HTML · CSS · JS", "TYPESCRIPT", "REACT NATIVE", "FIREBASE", "SUPABASE", "GIT + ACTIONS"]),
    ("#C8102E", "active", "SECURITY", "SHIPPED IN CODE",
     ["PARAMETERIZED SQL", "ACCESS FILTERS", "ROLE-BASED ROUTES", "FIRESTORE RULES", "PKCE RECOVERY", "RULE TESTS IN CI"]),
    ("#2F6FC0", "done", "NETWORKS", "SYSADMIN BACKGROUND",
     ["NETWORKING", "SYSTEM ADMINISTRATION"]),
    ("#8A4B00", "learning", "IN TRAINING", "NEXT RATINGS",
     ["SPRING BOOT", "DEVSECOPS", "DEVOPS", "PENTESTING", "SOC", "COMPLIANCE"]),
]
CH_W, CH_PAD, CH_GAP, CH_H = 7.25, 10, 8, 22   # 12px mono: ~7.25 px per char

def ratings(t, theme):
    x0, x_chips, x_max = 28, 236, 860
    y, rows = 58, []
    for i, (band, kind, label, sub, chips) in enumerate(RATINGS):
        lines, cur, cx = [], [], x_chips
        for c in chips:
            w = len(c) * CH_W + 2 * CH_PAD
            if cur and cx + w > x_max:
                lines.append(cur); cur, cx = [], x_chips
            cur.append((c, cx, w)); cx += w + CH_GAP
        lines.append(cur)
        h = 24 + len(lines) * CH_H + (len(lines) - 1) * 8
        h = max(h, 58)
        sh = ' filter="url(#sh)"' if t["s_shadow"] == "1" else ""
        mk = marker(kind, x0 + 30, y + 21, band, 5) if kind != "learning" else \
            f'<path d="M{x0+30} {y+15} L{x0+36} {y+26} L{x0+24} {y+26}Z" fill="none" stroke="{band}" stroke-width="2"/>'
        g = [f'<g class="in" style="animation-delay:{i*.2:.1f}s">',
             f'<rect x="{x0}" y="{y}" width="844" height="{h}" rx="3" fill="{t["s_strip"]}"{sh}/>',
             f'<rect x="{x0}" y="{y}" width="10" height="{h}" fill="{band}"/>', mk,
             f'<text x="{x0+46}" y="{y+27}" class="m" font-size="16" font-weight="700" fill="{t["s_ink"]}">{label}</text>',
             f'<text x="{x0+24}" y="{y+46}" class="m" font-size="10" letter-spacing="1.5" fill="{t["s_lbl"]}">{sub}</text>',
             f'<line x1="{x_chips-14}" y1="{y}" x2="{x_chips-14}" y2="{y+h}" stroke="{t["s_div"]}"/>']
        for li, line in enumerate(lines):
            cy = y + 12 + li * (CH_H + 8)
            for c, cx, w in line:
                g.append(f'<rect x="{cx:.1f}" y="{cy}" width="{w:.1f}" height="{CH_H}" rx="3" fill="none" stroke="{band}" stroke-width="1.4"/>'
                         f'<text x="{cx+CH_PAD:.1f}" y="{cy+15}" class="m" font-size="12" fill="{t["s_ink"]}">{c}</text>')
        g.append('</g>')
        rows.append("".join(g)); y += h + 10
    H = y + 34
    desc = " ".join(f"{l.title()} ({s.lower()}): {', '.join(c.title() for c in ch)}." for _, _, l, s, ch in RATINGS)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{H}" viewBox="0 0 900 {H}" role="img" aria-labelledby="t d">
<title id="t">Type ratings: what I am cleared for and what I am training for</title>
<desc id="d">{desc}</desc>
<style>.m{{font-family:{MONO}}} .s{{font-family:{SERIF}}}
 .in{{animation:in .6s cubic-bezier(.2,.8,.2,1) both}} @keyframes in{{from{{transform:translateX(-40px);opacity:0}}to{{transform:none;opacity:1}}}}
 {REDUCE}</style>
<defs><filter id="sh" x="-2%" y="-20%" width="104%" height="160%"><feDropShadow dx="0" dy="2" stdDeviation="2" flood-opacity=".18"/></filter></defs>
<rect width="900" height="{H}" rx="16" fill="{t['s_bg']}"/>
<text x="28" y="38" class="m" font-size="13" letter-spacing="3" fill="{t['s_title']}">TYPE RATINGS · CLEARED FOR</text>
<text x="872" y="38" text-anchor="end" class="s" font-style="italic" font-size="14" fill="{t['s_note']}">square: rated · diamond: shipped · triangle: in training</text>
{''.join(rows)}
<text x="28" y="{H-14}" class="m" font-size="11" letter-spacing="1" fill="{t['s_note']}">FOCUS: SECURE DEVELOPMENT OF APPS AND WEBSITES · BUILDING SECURITY SYSTEMS</text>
</svg>
"""


# ------------------------------------------------------------- live data
DATA = Path(__file__).resolve().parents[1] / "assets" / "flight" / "data"

def load(name):
    f = DATA / f"{name}.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None

CAT_COL = {"VFR": "#5BD17A", "MVFR": "#7DB4FF", "IFR": "#FF7A7A", "LIFR": "#F08CFF"}

def decode_metar(raw):
    """Plain decoding of the groups shown on the panel. Unknown groups are ignored."""
    tok = raw.split()
    out = {"wind": "-", "vis": "-", "temp": "-", "qnh": "-", "ceiling": None, "time": "-"}
    vis_m = None
    for x in tok:
        if re.fullmatch(r"\d{6}Z", x):
            out["time"] = f"{x[:2]} · {x[2:4]}:{x[4:6]}Z"
        elif m := re.fullmatch(r"(\d{3}|VRB)(\d{2,3})(G(\d{2,3}))?(KT|MPS)", x):
            d = "VRB" if m[1] == "VRB" else f"{m[1]}°"
            out["wind"] = f"{d} {int(m[2])}{' G' + str(int(m[4])) if m[4] else ''} {m[5]}"
        elif x == "CAVOK":
            vis_m = 10000; out["vis"] = "CAVOK"
        elif re.fullmatch(r"\d{4}", x) and vis_m is None:
            vis_m = int(x); out["vis"] = "10 KM+" if vis_m >= 9999 else f"{vis_m} M"
        elif m := re.fullmatch(r"(M?\d{2})/(M?\d{2})?", x):
            c = lambda v: v.replace("M", "-") if v else "-"
            out["temp"] = f"{c(m[1])}° / {c(m[2])}°"
        elif m := re.fullmatch(r"Q(\d{4})", x):
            out["qnh"] = f"{int(m[1])} HPA"
        elif m := re.fullmatch(r"(BKN|OVC|VV)(\d{3}).*", x):
            ft = int(m[2]) * 100
            out["ceiling"] = ft if out["ceiling"] is None else min(out["ceiling"], ft)
    ceil = out["ceiling"] if out["ceiling"] is not None else 99999
    vis = vis_m if vis_m is not None else 99999
    out["cat"] = ("LIFR" if ceil < 500 or vis < 1600 else "IFR" if ceil < 1000 or vis < 4800
                  else "MVFR" if ceil <= 3000 or vis <= 8000 else "VFR")
    return out

def metar(t, theme):
    data = load("metar")
    raw = data["raw"] if data else "LIRN awaiting first observation"
    d = decode_metar(raw) if data else {"wind": "-", "vis": "-", "temp": "-", "qnh": "-", "time": "-", "cat": None}
    lines = wrap(raw, 84)
    H = 184 + 20 * len(lines)
    bezel = theme == "light"
    panel = (f'<rect width="900" height="{H}" rx="16" fill="{t["f_frame"]}"/>'
             f'<rect x="12" y="12" width="876" height="{H-24}" rx="10" fill="{t["f_panel"]}"/>') if bezel else \
            f'<rect width="900" height="{H}" rx="16" fill="{t["f_panel"]}"/>'
    raw_t = "".join(f'<text x="40" y="{82 + 20*i}" class="m" font-size="14" fill="{t["f_text"]}">{esc(l)}</text>' for i, l in enumerate(lines))
    y = 82 + 20 * len(lines) + 16
    cells, x = [], 40
    for lbl, val in (("WIND", d["wind"]), ("VISIBILITY", d["vis"]), ("TEMP / DEW", d["temp"]), ("QNH", d["qnh"]), ("OBSERVED", d["time"])):
        cells.append(f'<text x="{x}" y="{y}" class="m" font-size="10" letter-spacing="2" fill="{t["f_head"]}">{lbl}</text>'
                     f'<text x="{x}" y="{y+20}" class="m" font-size="14" fill="{t["f_atc"]}">{esc(val)}</text>')
        x += 152
    cat = d["cat"]
    badge = ""
    if cat:
        col = CAT_COL[cat]
        badge = (f'<rect x="{900-40-86}" y="30" width="86" height="26" rx="4" fill="none" stroke="{col}" stroke-width="1.6"/>'
                 f'<text x="{900-40-43}" y="48" text-anchor="middle" class="m" font-size="13" font-weight="700" fill="{col}">{cat}</text>')
    desc = (f"Latest METAR for Naples Capodichino (LIRN): {raw}. Wind {d['wind']}, visibility {d['vis']}, "
            f"temperature and dew point {d['temp']}, QNH {d['qnh']}, flight category {cat or 'unknown'}. Updated every 6 hours.")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{H}" viewBox="0 0 900 {H}" role="img" aria-labelledby="t d">
<title id="t">Weather at the gate: Naples Capodichino METAR</title>
<desc id="d">{esc(desc)}</desc>
<style>.m{{font-family:{MONO}}}</style>
{panel}
<text x="40" y="48" class="m" font-size="13" letter-spacing="3" fill="{t['f_head']}">WEATHER AT THE GATE · LIRN NAPLES CAPODICHINO</text>
{badge}{raw_t}{''.join(cells)}
<text x="40" y="{H-26}" class="m" font-size="11" fill="{t['f_foot']}">METAR from aviationweather.gov · refreshed every 6 hours by GitHub Actions</text>
</svg>
"""

def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

# ------------------------------------------------------------- skyline
# GitHub Skyline output (isometric contribution calendar) restyled per theme.
# Source fills: three floor shades, then the contribution columns, darkest first.
SKY_FLOOR = ("#222027", "#242128", "#353039")
SKY_COLS = ("#57202c", "#681d30", "#912c43", "#7a243a", "#b6324e", "#bd294b", "#ff5b75")
SKY_SRC = Path(__file__).resolve().parents[1] / "assets" / "cinema" / "skyline.svg"

def skyline(t, theme, src=SKY_SRC):
    data = load("contributions")
    if data:
        return skyline_from_data(t, data)
    return skyline_legacy(t, theme, src)

def skyline_legacy(t, theme, src=SKY_SRC):
    raw = src.read_text(encoding="utf-8")
    body = raw[raw.index("<g>") + 3: raw.index("</g>")]
    for old, new in zip(SKY_FLOOR + SKY_COLS, t["k_floor"] + t["k_cols"]):
        body = body.replace(f'fill="{old}"', f'fill="{new}"')
    sub = raw[raw.rindex('font-size="22"'):]
    sub = sub[sub.index(">") + 1: sub.index("</text>")]
    frame = (f'<rect x=".5" y=".5" width="849" height="184" rx="10" fill="{t["bg"]}" stroke="{t["rule"]}"/>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 850 185" width="850" height="185" role="img" aria-labelledby="t d">
<title id="t">Contribution skyline</title>
<desc id="d">Isometric view of the public GitHub contribution calendar, {sub}. Taller columns mean more contributions that day.</desc>
<style>.m{{font-family:{MONO}}}</style>
{frame}
<g>{body}</g>
<text class="m" x="30" y="36" font-size="13" letter-spacing="2.5" fill="{t['neon']}">FLIGHT LOG · CONTRIBUTION SKYLINE</text>
<text class="m" x="30" y="166" font-size="13" letter-spacing="1" fill="{t['muted']}">{sub}</text>
</svg>
"""

def skyline_from_data(t, data):
    """Isometric contribution calendar: weeks run right and away, days run toward the viewer."""
    weeks = data["weeks"]
    peak = max([c for w in weeks for c in w] + [1])
    WX, WY, DX, DY, TW = 12.0, -1.4, 7.0, 4.0, 12.0
    ox, oy = 92, 146
    cols = t["k_cols"]
    faces = {1: (cols[0], cols[1], cols[2]), 2: (cols[3], cols[1], cols[4]),
             3: (cols[3], cols[4], cols[5]), 4: (cols[5], cols[4], cols[6])}
    parts = []
    for w in range(len(weeks) - 1, -1, -1):        # far weeks first
        for d, c in enumerate(weeks[w]):            # back days first
            x, y = ox + w * WX + d * DX, oy + w * WY + d * DY
            if c == 0:
                left, front, top, h = *t["k_floor"], 2
            else:
                lvl = min(4, 1 + int(4 * c / (peak + 1)))
                left, front, top = faces[lvl]
                h = 3 + 46 * (c / peak) ** .6
            parts.append(f'<path fill="{left}" d="M{x:.1f} {y:.1f}v-{h:.1f}l{DX} {DY}v{h:.1f}z"/>'
                         f'<path fill="{front}" d="M{x+DX:.1f} {y+DY:.1f}v-{h:.1f}l{TW} {WY}v{h:.1f}z"/>'
                         f'<path fill="{top}" d="M{x:.1f} {y-h:.1f}l{TW} {WY} {DX} {DY} -{TW} {-WY}z"/>')
    sub = f"{data['user']} · {data['from']} → {data['to']} · {data['total']} contributions"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 850 185" width="850" height="185" role="img" aria-labelledby="t d">
<title id="t">Contribution skyline</title>
<desc id="d">Isometric view of the public GitHub contribution calendar, {sub}. Taller columns mean more contributions that day. Rebuilt weekly.</desc>
<style>.m{{font-family:{MONO}}}</style>
<rect x=".5" y=".5" width="849" height="184" rx="10" fill="{t['bg']}" stroke="{t['rule']}"/>
<g>{''.join(parts)}</g>
<text class="m" x="30" y="36" font-size="13" letter-spacing="2.5" fill="{t['neon']}">FLIGHT LOG · CONTRIBUTION SKYLINE</text>
<text class="m" x="30" y="58" font-size="12" letter-spacing="1" fill="{t['muted']}">{sub}</text>
</svg>
"""

# ------------------------------------------------------------- main
def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    out.mkdir(parents=True, exist_ok=True)
    failures = []
    for theme, t in T.items():
        for fg, bg, need in text_pairs(t):
            ratio = contrast(fg, bg)
            if ratio < need:
                failures.append(f"{theme}: {fg} on {bg} = {ratio:.2f} < {need}")
        for name, fn in (("boarding-pass", boarding_pass), ("radar", radar), ("strips", strip_bay), ("radio", radio), ("skyline", skyline), ("ratings", ratings), ("metar", metar)):
            (out / f"{name}-{theme}.svg").write_text(fn(t, theme), encoding="utf-8")
    if failures:
        sys.exit("WCAG contrast check failed:\n" + "\n".join(failures))
    print(f"wrote 14 SVGs to {out}, all text colours pass WCAG AA (4.5:1)")

if __name__ == "__main__":
    main()
