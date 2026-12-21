#!/usr/bin/env python3
"""Profile artwork for Denis7Kom: boarding pass, approach radar, type ratings, ATC strip bay,
a clearance radio exchange, live METAR, logbook (stats and languages), ATIS quote and the
contribution skyline.

Design system
  * Every image comes in two designed themes (dark: night cockpit, light: paper and charts)
    and two layouts: wide (900 px, desktop) and mobile (440 px, stacked, larger relative type).
  * All values come from the tokens below: type scale FS, letter spacing LS, radii RAD and the
    colour themes T. Nothing outside the tokens may use a raw colour or size.
  * One status language everywhere: square = done, diamond = active, triangle = learning.
  * Accessibility: <title>/<desc> carry the full content, CSS motion stops on
    prefers-reduced-motion, reveal animations never hide content in the first frame, SMIL motion
    plays once and freezes, and every text and graphic colour is checked against WCAG
    (4.5:1 for text, 3:1 for meaningful graphics).

Usage: python3 profile_art.py OUT_DIR
"""
import json
import math
import xml.etree.ElementTree as ET
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path

# ================================================================== tokens
MONO = "ui-monospace,SFMono-Regular,'JetBrains Mono',Menlo,Consolas,'Liberation Mono',monospace"
SERIF = "'Iowan Old Style','Palatino Linotype',Palatino,Georgia,'Times New Roman',serif"
# Reduced motion: CSS animations stop; SMIL ignores the media query, so every SMIL part is marked .ani
# and has a still twin marked .rm that shows its final frame instead.
REDUCE = (".rm{display:none} @media (prefers-reduced-motion:reduce){*{animation:none!important}"
          " .ani{display:none} .rm{display:inline}}")

FS = dict(xs=13, sm=14, md=16, lg=22, xl=34, hero=66)   # type scale; xs is the floor on wide
LS = dict(label=2, title=3)                               # letter spacing: field labels, panel titles
RAD = dict(panel=16, inner=4)                             # panels; strips, chips, inner bezels
WIDE, NARROW = 900, 440                                   # layouts: desktop, phone
MOBILE_MIN = FS["sm"]                                     # smallest type in the mobile layout

# motion: two characters, like the profile itself.
#   moscow = exact and digital: constant speed or hard steps, like a departures board
#   naples = soft arrival: fast start, long calm finish (easeOutQuart), like a wave on the shore
EASE = dict(moscow="linear", tick="steps(2)", naples="cubic-bezier(.25,1,.5,1)",
            snap="cubic-bezier(.34,1.56,.64,1)")           # easeOutBack: a 2-3 px overshoot, a strip clicking into its holder
DUR = dict(reveal=.6, stagger=.2, blink=.5, flap=.5, flap_step=.05, roll=.9, roll_step=.06, snap=.5, snap_step=.08)  # seconds
# motion budget, checked on every build:
#   * appear once, then rest: only the cards in LOOP_CARDS may loop, and each on one beat: every loop
#     of a card lasts its beat or an exact fraction of it, so the loops stay in step and never drift
#   * a CSS reveal ends by REVEAL_END; a SMIL story (plane, climb-out, typed radio) plays once, by STORY_END
#   * no SVG over MAX_KB
LOOP_CARDS = ("boarding-pass", "radar", "radio", "strips")
# Cards below the fold finish their entrance before anyone scrolls to them (an <img> SVG cannot see the
# viewport). So they replay it: the same entrance every REPLAY seconds, still for the rest of the cycle.
REPLAY = 20.0
REPLAY_CARDS = ("ratings", "strips", "radio", "metar", "logbook", "skyline")
# Relay, not choir: all images load together, so they share one clock. Each card owns a slot in the
# cycle, in reading order, and only one card moves at a time.
PHASE = dict(ratings=0, strips=2, radio=4.5, metar=15.6, logbook=16.9, skyline=18.3)
# Data cards (metar, logbook, skyline) move only to show what changed since the previous fetch.
MOTION = {}   # filled by motion_state(): source -> (previous, current)
REVEAL_END, STORY_END, MAX_KB = 1.5, 12.0, 200

def adv(fs):
    """Advance width of one monospace character."""
    return fs * .6

T = {
    "dark": dict(
        bg="#0E0B0C", ink="#F4ECE2", muted="#A99D93", neon="#2FE6D6", red="#E5203A",
        terra="#E07A50", rule="#2A2224", edge="#2A2224",
        stub="#ECE6DC", stub_ink="#1B1416", stub_muted="#5E534C", stub_accent="#A84A26",
        # radar room
        r_bg="#0B0F0E", r_glass="#06140F", r_ring="#1F4B3F", r_spoke="#14332B", r_lbl="#79B09C",
        r_title="#2FE6D6", r_text="#D2DED8", r_sub="#93ABA1", r_rwy="#E6EDF3",
        sweep="#2FE6D6", sweep_op=".30", r_note="#E07A50",
        # status on glass and screens
        done="#5BD17A", active="#2FE6D6", learning="#F2B33D",
        # strip bay and ratings: paper strips on a dark board
        s_bg="#1A1517", s_title="#F2B33D", s_note="#E07A50", s_strip="#F3EEE3", s_div="#C9BFAE",
        s_ink="#1B1416", s_lbl="#5E534C", s_shadow="0", s_live="#1E6B37", rail="#2A2224",
        # radio and METAR instruments
        f_frame="#0B0F0E", f_panel="#0B0F0E", f_head="#A8C2B8", f_text="#E6EDF3", f_foot="#93ABA1",
        f_pilot="#2FE6D6", f_atc="#F2B33D", f_live="#E5203A",
        # skyline
        k_floor=("#1A1517", "#211A1C", "#2A2224"),
        k_cols=("#5A1019", "#741522", "#A81B2E", "#8C1A2A", "#D0263D", "#D82A40", "#FF5A6E"),
        # language mix on the logbook (graphics on bg)
        lang=("#2FE6D6", "#F2B33D", "#FF5A6E", "#7DB4FF", "#5BD17A", "#A99D93"),
    ),
    "light": dict(
        bg="#FBF7F1", ink="#1B1416", muted="#5E534C", neon="#0A6F69", red="#C8102E",
        terra="#A84A26", rule="#E2D6C6", edge="#D8CDBB",
        stub="#EFE3D3", stub_ink="#1B1416", stub_muted="#5E534C", stub_accent="#A84A26",
        # aeronautical chart
        r_bg="#F6F1E6", r_glass="#FFFDF7", r_ring="#9DB5AC", r_spoke="#D7E1DC", r_lbl="#3F5F55",
        r_title="#0A6F69", r_text="#1B2A25", r_sub="#3F5F55", r_rwy="#1B1416",
        sweep="#0A6F69", sweep_op=".14", r_note="#A84A26",
        done="#1E6B37", active="#0A6F69", learning="#8A4B00",
        # strip board in daylight
        s_bg="#E7DFD1", s_title="#7A4A00", s_note="#8E3B1C", s_strip="#FFFDF8", s_div="#D8CDBB",
        s_ink="#1B1416", s_lbl="#5E534C", s_shadow="1", s_live="#1E6B37", rail="#C9BFAE",
        # radio and METAR: dark instruments in a light bezel
        f_frame="#E7DFD1", f_panel="#101615", f_head="#A8C2B8", f_text="#E6EDF3", f_foot="#93ABA1",
        f_pilot="#2FE6D6", f_atc="#F2B33D", f_live="#E5203A",
        k_floor=("#D8CDBB", "#CFC2AE", "#EAE1D3"),
        k_cols=("#7E1424", "#97182B", "#C8102E", "#8C1A2A", "#D0263D", "#B5122B", "#E5203A"),
        lang=("#0A6F69", "#8A4B00", "#C8102E", "#2F6FC0", "#1E6B37", "#5E534C"),
    ),
}
# Paper strips look the same in both themes, so their category bands and status marks are shared.
PAPER = dict(red="#C8102E", amber="#9A5B00", blue="#2F6FC0", rust="#A84A26", green="#1E6B37",
             done="#1E6B37", active="#0A6F69", learning="#8A4B00")
CAT_COL = {"VFR": "#5BD17A", "MVFR": "#7DB4FF", "IFR": "#FF7A7A", "LIFR": "#F08CFF"}  # on f_panel

# =============================================================== contrast
def _lum(hex_):
    c = [int(hex_[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

def contrast(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)

def colour_pairs(t):
    """(foreground, background, minimum) for every text colour (4.5) and meaningful graphic (3.0)."""
    p = [(t[k], t["bg"], 4.5) for k in ("ink", "muted", "neon", "terra")]
    p += [(t[k], t["stub"], 4.5) for k in ("stub_ink", "stub_muted", "stub_accent")]
    p += [(t[k], t["r_glass"], 4.5) for k in ("r_lbl", "r_title", "r_text", "r_sub", "done", "active", "learning")]
    p += [(t[k], t["r_bg"], 4.5) for k in ("r_title", "r_sub", "r_note")]
    p += [(t[k], t["s_bg"], 4.5) for k in ("s_title", "s_note")]
    p += [(t[k], t["s_bg"], 3.0) for k in ("done", "active", "learning")]   # legend marks on the board
    p += [(t[k], t["s_strip"], 4.5) for k in ("s_ink", "s_lbl", "s_live")]
    p += [(c, t["s_strip"], 4.5) for c in ("#8A4B00", "#1556A0")]
    p += [(t[k], t["f_panel"], 4.5) for k in ("f_head", "f_text", "f_foot", "f_pilot", "f_atc")]
    p += [(c, t["f_panel"], 4.5) for c in CAT_COL.values()]
    p += [(PAPER[k], t["s_strip"], 3.0) for k in PAPER]          # bands, chip borders, status marks
    p += [(c, t["bg"], 3.0) for c in t["lang"]]                  # language bar segments
    return p

# ================================================================ helpers
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def tx(x, y, s, fs, fill, cls="m", anchor=None, weight=None, ls=None, italic=False, extra=""):
    a = [f'x="{x:.1f}"' if isinstance(x, float) else f'x="{x}"',
         f'y="{y:.1f}"' if isinstance(y, float) else f'y="{y}"',
         f'class="{cls}"', f'font-size="{FS[fs] if isinstance(fs, str) else fs}"', f'fill="{fill}"']
    if anchor: a.append(f'text-anchor="{anchor}"')
    if weight: a.append(f'font-weight="{weight}"')
    if ls: a.append(f'letter-spacing="{LS[ls]}"')
    if italic: a.append('font-style="italic"')
    return f'<text {" ".join(a)}{extra}>{esc(s)}</text>'

def doc(w, h, title, desc, body, style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-labelledby="t d">\n<title id="t">{esc(title)}</title>\n<desc id="d">{esc(desc)}</desc>\n'
            f'<style>.m{{font-family:{MONO}}} .s{{font-family:{SERIF}}} {style} {REDUCE}</style>\n{body}\n</svg>\n')

def wrap(text, width):
    out, cur = [], ""
    for word in text.split():
        if len(cur) + len(word) + 1 > width and cur:
            out.append(cur); cur = word
        else:
            cur = f"{cur} {word}".strip()
    return out + [cur]

def marker(kind, x, y, col, size=5):
    """Status by shape and colour: done square, active diamond, learning triangle."""
    if kind == "done":
        return f'<rect x="{x-size:.1f}" y="{y-size:.1f}" width="{2*size}" height="{2*size}" fill="none" stroke="{col}" stroke-width="2"/>'
    if kind == "active":
        return f'<path d="M{x:.1f} {y-size-1:.1f} L{x+size+1:.1f} {y:.1f} L{x:.1f} {y+size+1:.1f} L{x-size-1:.1f} {y:.1f}Z" fill="none" stroke="{col}" stroke-width="2"/>'
    return f'<path d="M{x:.1f} {y-size-1:.1f} L{x+size+1:.1f} {y+size:.1f} L{x-size-1:.1f} {y+size:.1f}Z" fill="none" stroke="{col}" stroke-width="2"/>'

def legend(x, y, cols, text_col, fs="xs", anchor_end=False):
    """The one status legend used on every panel."""
    items = (("done", "done"), ("active", "active"), ("learning", "learning"))
    w = sum(20 + len(lbl) * adv(FS[fs]) + 14 for _, lbl in items) - 14
    cx = x - w if anchor_end else x
    out = []
    for kind, lbl in items:
        out.append(marker(kind, cx + 5, y - FS[fs] * .35, cols[kind], 4))
        out.append(tx(cx + 16, y, lbl, fs, text_col))
        cx += 20 + len(lbl) * adv(FS[fs]) + 14
    return "".join(out)

def replay(cls, dur, ease, frm, phase=0.0, to="transform:none"):
    """An entrance that plays for `dur` seconds from `phase` in every REPLAY cycle and rests otherwise."""
    a, b = phase / REPLAY * 100, (phase + dur) / REPLAY * 100
    rest = f"0%,{a:.2f}%{{{to}}}" if a else ""
    start = f"{a + .01:.2f}%" if a else "0%"
    return (f".{cls}{{animation:{cls} {REPLAY:.0f}s linear infinite both}} "
            f"@keyframes {cls}{{{rest}{start}{{{frm};animation-timing-function:{ease}}}{b:.2f}%,100%{{{to}}}}} ")


def reel(x, y, s, fs, fill, kind, delay=0.0, step=0.0, anchor=None, weight=None, cls="m", was=None):
    """Characters on reels, clipped to one line: a split-flap board (kind="flap", Moscow: hard steps)
    or an odometer (kind="roll", Naples: one soft roll). The resting state is the real text, so with
    reduced motion or no animation the right value shows; the reel only runs on the way in."""
    size = FS[fs] if isinstance(fs, str) else fs
    a, L = adv(size), round(size * 1.1, 1)
    k = 5 if kind == "flap" else 6
    if anchor == "end":
        x -= len(s) * a
    elif anchor == "middle":
        x -= len(s) * a / 2
    cid = f"r{int(x)}x{int(y)}"
    out = [f'<clipPath id="{cid}"><rect x="{x - 2:.1f}" y="{y - size * .86:.1f}" width="{len(s) * a + 4:.1f}" height="{size * 1.08:.1f}"/></clipPath>',
           f'<g clip-path="url(#{cid})">']
    if was is not None and not (s.isdigit() and was.isdigit()):
        return tx(x, y, s, fs, fill, cls=cls, weight=weight)
    for i, ch in enumerate(s):
        cx = round(x + i * a, 1)
        if ch == " ":
            continue
        sign = 1
        if was is not None:   # odometer from the previous value: only the digits that changed turn
            old = was.rjust(len(s), "0")[-len(s):][i]
            down = int(s) < int(was)
            n = ((int(old) - int(ch)) if down else (int(ch) - int(old))) % 10 if old.isdigit() and ch.isdigit() else 0
            if n == 0:
                out.append(tx(cx, y, ch, fs, fill, cls=cls, weight=weight)); continue
            sign = -1 if down else 1
            prev = [str((int(ch) + (j if down else -j)) % 10) for j in range(1, n + 1)]
        elif ch.isdigit():
            prev = [str((int(ch) - j) % 10) for j in range(1, k)]
        elif ch.isalpha():
            prev = [chr(65 + (ord(ch) * 7 + i * 13 + j * 11) % 26) for j in range(1, k)]
        else:
            prev = [ch] * (k - 1)
        glyphs = tx(cx, y, ch, fs, fill, cls=cls, weight=weight) + "".join(
            tx(cx, round(y - sign * j * L, 1), g, fs, fill, cls=cls, weight=weight) for j, g in enumerate(prev, 1))
        out.append(f'<g class="{kind}{k}" style="--d:{sign * len(prev) * L:.0f}px;animation-delay:{delay + i * step:.2f}s">{glyphs}</g>')
    out.append("</g>")
    return "".join(out)

def reel_css(kind):
    k = 5 if kind == "flap" else 6
    if kind == "roll":   # the logbook sits below the fold: replay the roll
        return replay(f"roll{k}", DUR["roll"], EASE["naples"], "transform:translateY(var(--d))", PHASE["logbook"])
    dur, ease = (DUR["flap"], f"steps({k - 1})") if kind == "flap" else (DUR["roll"], EASE["naples"])
    return (f".{kind}{k}{{animation:{kind}{k} {dur}s {ease} both}} "
            f"@keyframes {kind}{k}{{from{{transform:translateY(var(--d))}}}} ")

SHADOW = ('<filter id="sh" x="-2%" y="-20%" width="104%" height="160%">'
          '<feDropShadow dx="0" dy="2" stdDeviation="2" flood-opacity=".18"/></filter>')

def bezel(w, h, t, light):
    """Instrument panel: a dark screen, in a paper bezel on the light theme."""
    if light:
        return (f'<rect width="{w}" height="{h}" rx="{RAD["panel"]}" fill="{t["f_frame"]}"/>'
                f'<rect x="12" y="12" width="{w-24}" height="{h-24}" rx="{RAD["inner"]}" fill="{t["f_panel"]}"/>')
    return f'<rect width="{w}" height="{h}" rx="{RAD["panel"]}" fill="{t["f_panel"]}"/>'

# ================================================================ live data
DATA = Path(__file__).resolve().parents[1] / "assets" / "flight" / "data"

def load(name):
    f = DATA / f"{name}.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None

MONTHS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()

# =========================================================== boarding pass
def barcode(x, y, h, seed="Denis7Kom"):
    out, cx = [], x
    for i, ch in enumerate(seed * 3):
        w = 1 + (ord(ch) + i) % 3
        out.append(f'<rect x="{cx}" y="{y}" width="{w}" height="{h}"/>')
        cx += w + 1 + (ord(ch) >> 3) % 2
    return "".join(out)

def wave_barcode(x, y, h, col):
    """Each bar jerks sideways, the next bar a moment later and the other way: a wave of snaps runs
    along the code, every bar yanking its neighbour. Hard steps, no easing."""
    out, cx = [], x
    for i, ch in enumerate("Denis7Kom" * 3):
        w = 1 + (ord(ch) + i) % 3
        out.append(f'<rect class="bar" x="{cx}" y="{y}" width="{w}" height="{h}" '
                   f'style="--j:{BAR_JERK if i % 2 else -BAR_JERK}px;animation-delay:{BAR_T0 + i * BAR_STEP:.2f}s"/>')
        cx += w + 1 + (ord(ch) >> 3) % 2
    return f'<g fill="{col}">{"".join(out)}</g>'

SHEEN_TRAVEL = 250   # px the foil band crosses: the width of the flight number plus the slant
FOIL = ("#1B1416", "#0E7C74", "#8A6A00", "#1B1416")   # one foil sheen, each stop >= 3:1 on the stub paper

def holo(x, y, s, fs, accent):
    """The flight number as an anti-counterfeit foil, like a banknote. One colour sheen runs through
    the whole word and drifts slowly (8 s, there and back), the 7 included;
    a fine, even guilloche sits on a pale plate behind the word; a soft diagonal glint crosses it every
    4 s. At rest (and with reduced motion) nothing moves and the glint is hidden."""
    size = FS[fs]
    w = len(s) * size * .63              # serif capitals ~.63 em
    word = f'<text x="{x}" y="{y}" class="s" font-size="{size}">{esc(s)}</text>'
    px0, py0, pw, ph = x - 8, y - size - 2, w + 16, size + 12
    lines = "".join(
        '<path d="M' + " L".join(f"{px0 + i * 2:.0f} {py0 + 4 + k * 3.4 + 3 * math.sin(i / 4 + k * .7):.1f}"
                                for i in range(int(pw / 2) + 2))
        + f'" fill="none" stroke="{accent}" stroke-width=".6" stroke-opacity=".22"/>' for k in range(int(ph / 3.4)))
    stops = "".join(f'<stop offset="{i / (len(FOIL) - 1):g}" stop-color="{c}"/>' for i, c in enumerate(FOIL))
    return (f'<defs><linearGradient id="foil" gradientUnits="userSpaceOnUse" spreadMethod="reflect" '
            f'x1="{x}" x2="{x + w:.0f}" y1="0" y2="0">{stops}</linearGradient>'
            '<linearGradient id="glint"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
            '<stop offset=".5" stop-color="#fff" stop-opacity=".85"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<clipPath id="foilc">{word}</clipPath>'
            f'<clipPath id="plate"><rect x="{px0:.0f}" y="{py0}" width="{pw:.0f}" height="{ph}" rx="{RAD["inner"]}"/></clipPath></defs>'
            f'<rect x="{px0:.0f}" y="{py0}" width="{pw:.0f}" height="{ph}" rx="{RAD["inner"]}" fill="{accent}" fill-opacity=".06"/>'
            f'<g clip-path="url(#plate)">{lines}</g>'
            f'<g clip-path="url(#foilc)"><rect class="foil" x="{x - w:.0f}" y="{py0}" width="{3 * w:.0f}" height="{ph}" fill="url(#foil)"/>'
            f'<path class="sheen" d="M{x - 44} {y + 8} l30 0 l22 -{size + 12} l-30 0Z" fill="url(#glint)"/></g>')

def stamp(cx, cy, rot, col, code, word, delay, small="xs"):
    """A rubber stamp: airport code, flight number, DEPARTED or ARRIVED, in a double frame. It thumps
    onto the pass (drops from 1.5x, a small bounce) and lifts before the beat repeats; at rest it is
    simply printed there, so reduced motion shows both stamps."""
    return (f'<g transform="translate({cx} {cy}) rotate({rot})"><g class="stamp" style="animation-delay:{delay:g}s">'
            f'<rect x="-62" y="-34" width="124" height="68" rx="{RAD["inner"]}" fill="none" stroke="{col}" stroke-width="3"/>'
            f'<rect x="-57" y="-29" width="114" height="58" rx="2" fill="none" stroke="{col}"/>'
            + tx(0, -12, code, small, col, anchor="middle", weight=700, ls="label")
            + tx(0, 6, "DEN7BEST", "md", col, anchor="middle", weight=700)
            + tx(0, 22, word, small, col, anchor="middle", weight=700) + '</g></g>')

def typed(x, y, s, fs, ink, cursor, bg):
    """A line that types itself, holds, erases and types again: a paper-coloured cover steps away
    one character at a time, the caret riding its edge. At rest the cover sits off the line."""
    size = FS[fs]
    w = len(s) * adv(size)
    cid = f"ty{int(x)}x{int(y)}"
    return (f'<clipPath id="{cid}"><rect x="{x - 2:.1f}" y="{y - size:.1f}" width="{w + 6:.1f}" height="{size * 1.4:.1f}"/></clipPath>'
            + tx(x, y, s, fs, ink) +
            f'<g clip-path="url(#{cid})"><g class="type">'
            f'<rect x="{x - 1:.1f}" y="{y - size:.1f}" width="{w + 4:.1f}" height="{size * 1.4:.1f}" fill="{bg}"/>'
            f'<rect class="ani cur" x="{x:.1f}" y="{y - size * .78:.1f}" width="2" height="{size:.1f}" fill="{cursor}"/></g></g>')

BP_TITLE = "Boarding pass, flight DEN7BEST, Moscow SVO to Naples NAP"
BP_DESC = ("Passenger Denis Komarov. Class: application security and secure development lifecycle (AppSec, SSDLC). "
           "Gate: open to work. Seat: internship or junior role, or freelance. "
           "A small aircraft flies once along the route from Moscow to Naples. The passenger name types and erases "
           "in a loop, the gate status pulses softly, each barcode bar snaps sideways in a wave, and two stamps, "
           "SVO departed and NAP arrived, thump onto the pass.")
# Three loops on one 8 s beat (Den asked for them to run forever): the gate breathes 4 times, the name types,
# holds and erases once, the barcode runs a wave of snaps twice. Resting state = everything shown, so reduced motion is still.
BP_BEAT = 8.0
BAR_JERK, BAR_T0, BAR_STEP, BAR_BEAT = 3, .4, .07, BP_BEAT / 2   # px; first bar at .4 s; delay between bars; two waves per beat
BP_NAME = "DENIS KOMAROV"
def bp_style():
    b, n, w = BP_BEAT, len(BP_NAME), len(BP_NAME) * adv(FS["md"])
    glitch = (f".bar{{animation:bar {BAR_BEAT:g}s steps(1,end) infinite}} "
              "@keyframes bar{0%{transform:none} 1.5%{transform:translateX(var(--j))} 3.5%{transform:translateX(calc(var(--j) * -.5))}"
              " 5.5%{transform:none}} ")
    return (".route{stroke-dasharray:4 7} " + reel_css("flap") +
            f".stamp{{opacity:.9;transform-box:fill-box;transform-origin:center;animation:stamp {b:g}s infinite}} "
            "@keyframes stamp{0%,8%{opacity:0;transform:scale(1.5);animation-timing-function:cubic-bezier(.5,0,1,1)}"
            " 11%{opacity:.9;transform:scale(.96)} 12.5%,86%{opacity:.9;transform:none} 92%,100%{opacity:0;transform:none}} " +
            f".foil{{animation:foil {b:g}s ease-in-out infinite alternate}} @keyframes foil{{to{{transform:translateX({SHEEN_TRAVEL * .6:g}px)}}}} "
            f".sheen{{opacity:0;animation:sheen {b / 2:g}s ease-in-out infinite}} "
            f"@keyframes sheen{{0%{{opacity:0;transform:none}} 8%{{opacity:1}} 40%{{opacity:1;transform:translateX({SHEEN_TRAVEL}px)}}"
            f" 46%,100%{{opacity:0;transform:translateX({SHEEN_TRAVEL}px)}}}} " +
            f".gate{{animation:breathe {b / 4:g}s ease-in-out 1s infinite}} "
            "@keyframes breathe{50%{opacity:.4}} "
            f".type{{transform:translateX({w:g}px);animation:type {b:g}s infinite}} "
            f"@keyframes type{{0%{{transform:none;animation-timing-function:steps({n},end)}}"
            f" 17%,74%{{transform:translateX({w:g}px);animation-timing-function:steps({n},end)}}"
            " 84%,100%{transform:none}} "
            f".cur{{animation:cur {b / 8:g}s steps(1,end) infinite}} @keyframes cur{{50%{{opacity:0}}}} " + glitch)
PLANE = "M0-4 L14 0 L0 4 L3 0Z M2-1 L-6-9 L-2-9 L8-1Z M2 1 L-6 9 L-2 9 L8 1Z"

def boarding_pass(t, theme, mobile=False):
    paper = theme == "light"
    W, H = (NARROW, 524) if mobile else (WIDE, 300)
    shadow = ('<filter id="sh" x="-5%" y="-5%" width="110%" height="120%"><feDropShadow dx="0" dy="2" stdDeviation="3" flood-opacity=".18"/></filter>'
              if paper else "")
    filt = ' filter="url(#sh)"' if paper else ""
    stroke = f' stroke="{t["rule"]}"' if paper else ""
    card = f'<g{filt}><rect x="4" y="4" width="{W-8}" height="{H-12}" rx="{RAD["panel"]}" fill="{t["bg"]}"{stroke}/></g>'
    clip = f'<clipPath id="c"><rect x="4" y="4" width="{W-8}" height="{H-12}" rx="{RAD["panel"]}"/></clipPath>'
    if mobile:
        R = W - 28
        arc = '<path id="arc" d="M150 96 Q220 44 290 96"/>'
        stub_y = 402
        body = [
            f'<rect x="4" y="4" width="{W-8}" height="6" fill="{t["red"]}"/>',
            tx(28, 42, "BOARDING PASS", "sm", t["muted"], ls="label"),
            tx(R, 42, "FLIGHT DEN7BEST", "sm", t["neon"], anchor="end", ls="label"),
            reel(26, 126, "SVO", "hero", t["ink"], "flap", 0, DUR["flap_step"], weight=700),
            reel(R, 126, "NAP", "hero", t["ink"], "flap", .2, DUR["flap_step"], anchor="end", weight=700),
            tx(28, 152, "MOSCOW · PRECISION", "sm", t["neon"], ls="label"),
            tx(R, 152, "Napoli · craft", "md", t["terra"], cls="s", anchor="end", italic=True),
            f'<line x1="28" y1="176" x2="{R}" y2="176" stroke="{t["rule"]}"/>',
        ]
        for (lbl, val, x, y, cls) in (("PASSENGER", BP_NAME, 28, 204, ""), ("CLASS", "APPSEC · SSDLC", 228, 204, ""),
                                      ("GATE", "OPEN TO WORK", 28, 262, "gate"), ("SEAT", "INTERN · JUNIOR", 228, 262, "")):
            body.append(tx(x, y, lbl, "sm", t["muted"], ls="label"))
            body.append(f'<g class="gate">{reel(x, y + 24, val, "md", t["neon"], "flap", .4, DUR["flap_step"])}</g>' if cls
                        else typed(x, y + 24, val, "md", t["ink"], t["neon"], t["bg"]) if lbl == "PASSENGER"
                        else tx(x, y + 24, val, "md", t["ink"]))
        body.append(tx(228, 306, "or FREELANCE", "sm", t["muted"]))
        body += [stamp(112, 356, -8, t["red"], "SVO", "DEPARTED", 0, "sm"), stamp(258, 360, 6, t["neon"], "NAP", "ARRIVED", 1.2, "sm")]
        stub = [f'<line x1="4" y1="{stub_y}" x2="{W-4}" y2="{stub_y}" stroke="{t["muted"]}" stroke-dasharray="3 6"/>',
                f'<rect x="4" y="{stub_y+4}" width="{W-8}" height="{H-stub_y-16}" fill="{t["stub"]}"/>',
                tx(28, stub_y + 34, "Carta d'imbarco", "md", t["stub_accent"], cls="s", italic=True),
                holo(28, stub_y + 76, "DEN7BEST", "xl", t["stub_accent"]),
                tx(228, stub_y + 30, "TO", "sm", t["stub_muted"], ls="label"), tx(318, stub_y + 30, "GATE", "sm", t["stub_muted"], ls="label"),
                tx(228, stub_y + 58, "NAP", "lg", t["stub_ink"], cls="s"), tx(318, stub_y + 58, "OPEN", "lg", t["stub_ink"], cls="s"),
                wave_barcode(228, stub_y + 72, 26, t["stub_ink"])]
    else:
        arc = '<path id="arc" d="M176 128 Q366 34 494 126"/>'
        body = [
            f'<rect x="4" y="4" width="{W-8}" height="6" fill="{t["red"]}"/>',
            tx(36, 44, "BOARDING PASS · CARTA D'IMBARCO", "xs", t["muted"], ls="title"),
            tx(636, 44, "FLIGHT DEN7BEST", "sm", t["neon"], anchor="end", ls="label"),
            reel(36, 168, "SVO", "hero", t["ink"], "flap", 0, DUR["flap_step"], weight=700),
            reel(636, 168, "NAP", "hero", t["ink"], "flap", .2, DUR["flap_step"], anchor="end", weight=700),
            tx(38, 194, "MOSCOW · PRECISION", "xs", t["neon"], ls="title"),
            tx(636, 194, "Napoli · craft", "md", t["terra"], cls="s", anchor="end", italic=True),
            f'<line x1="36" y1="218" x2="636" y2="218" stroke="{t["rule"]}"/>',
        ]
        for (lbl, val, x, cls) in (("PASSENGER", BP_NAME, 36, ""), ("CLASS", "APPSEC · SSDLC", 196, ""),
                                   ("GATE", "OPEN TO WORK", 352, "gate"), ("SEAT", "INTERN · JUNIOR", 490, "")):
            body.append(tx(x, 240, lbl, "xs", t["muted"], ls="label"))
            body.append(f'<g class="gate">{reel(x, 262, val, "md", t["neon"], "flap", .4, DUR["flap_step"])}</g>' if cls
                        else typed(x, 262, val, "md", t["ink"], t["neon"], t["bg"]) if lbl == "PASSENGER"
                        else tx(x, 262, val, "md", t["ink"]))
        body.append(tx(490, 280, "or FREELANCE", "xs", t["muted"]))
        body += [stamp(304, 166, -8, t["red"], "SVO", "DEPARTED", 0), stamp(428, 170, 6, t["neon"], "NAP", "ARRIVED", 1.2)]
        stub = [f'<line x1="668" y1="4" x2="668" y2="{H-8}" stroke="{t["muted"]}" stroke-dasharray="3 6"/>',
                f'<rect x="672" y="4" width="228" height="{H-12}" fill="{t["stub"]}"/>',
                f'<rect x="672" y="4" width="228" height="6" fill="{t["stub_accent"]}"/>',
                tx(694, 44, "Carta d'imbarco", "md", t["stub_accent"], cls="s", italic=True),
                holo(694, 92, "DEN7BEST", "xl", t["stub_accent"]),
                tx(694, 126, "TO", "xs", t["stub_muted"], ls="label"), tx(790, 126, "GATE", "xs", t["stub_muted"], ls="label"),
                tx(694, 154, "NAP", "lg", t["stub_ink"], cls="s"), tx(790, 154, "OPEN", "lg", t["stub_ink"], cls="s"),
                tx(694, 186, "github.com/Denis7Kom", "xs", t["stub_muted"]),
                wave_barcode(694, 204, 54, t["stub_ink"])]
    (qx, qy), (ex, ey) = [tuple(map(float, xy)) for xy in re.findall(r"([\d.]+) ([\d.]+)", arc)[1:3]]
    landed = math.degrees(math.atan2(ey - qy, ex - qx))   # heading at the end of the route
    route = (f'<use href="#arc" fill="none" stroke="{t["muted"]}" stroke-width="2" class="route"/>'
             f'<path fill="{t["red"]}" d="{PLANE}" class="ani"><animateMotion dur="6s" repeatCount="1" fill="freeze" rotate="auto">'
             f'<mpath href="#arc"/></animateMotion></path>'
             f'<path fill="{t["red"]}" d="{PLANE}" class="rm" transform="translate({ex:g} {ey:g}) rotate({landed:.1f})"/>')
    return doc(W, H, BP_TITLE, BP_DESC,
               f'<defs>{clip}{shadow}{arc}</defs>{card}<g clip-path="url(#c)">{"".join(body)}{route}{"".join(stub)}</g>', bp_style())

# ================================================================== radar
# Distance from the field means time: the closer a target, the more recent my own work on it (rings: 1, 2, 4, 8 months).
# "last" is the date of my last feature work (not maintenance); None = in progress now.
TARGETS = [  # code, project, status, bearing, last, label side
    ("AU02", "Appunti Unisa", "done", 350, "2026-10-31", "right"),   # six targets, 60° apart
    ("BN06", "BINARIO", "done", 110, "2026-11-14", "right"),
    ("FD03", "FantaD", "done", 170, "2026-12-05", "right"),
    ("AV04", "denis-aviation", "active", 230, None, "left"),
    ("VS01", "VibeShop", "done", 290, "2026-07-07", "right"),
]
LEARNING = ("SB05", "Spring Boot", 50)          # climbs out on runway 05
RINGS = ((0, .36), (1, .52), (2, .66), (4, .82), (8, 1.0))   # months ago -> share of the radius
SWEEP = 6.0
TRAIL = ((0, -8, 1), (-8, -18, .55), (-18, -32, .28), (-32, -50, .12))   # wedge from, to (degrees), brightness
RADAR_DESC = ("Distance from Naples airport shows how long ago I last worked on each project; the rings mark 1, 2, 4 and "
              "8 months. In progress now: denis-aviation (AV04, WebGL and Firebase). Learning: Spring Boot (SB05), climbing "
              "out. Done: VibeShop (VS01, team lead, Java and MySQL), Appunti Unisa (AU02, Firestore security rules), FantaD "
              "(FD03, sign-in and PKCE, React Native and Supabase), BINARIO (BN06, Italian trains guide, Three.js). Done targets "
              "are squares, in progress is a diamond, learning is a triangle.")

def months_ago(day, today):
    if day is None:
        return 0.0
    y, m, d = (int(x) for x in day.split("-"))
    return max(0.0, (today - date(y, m, d)).days / 30.44)

def ring_range(months):
    """Piecewise-linear map from months ago to the share of the radius, so recent work is not squeezed."""
    for (m0, r0), (m1, r1) in zip(RINGS, RINGS[1:]):
        if months <= m1:
            return r0 + (r1 - r0) * (months - m0) / (m1 - m0)
    return RINGS[-1][1]

def halo(t):
    """Glass-coloured outline behind scope text, so rings never cut through letters."""
    return f' stroke="{t["r_glass"]}" stroke-width="4" stroke-linejoin="round" paint-order="stroke"'

def radar(t, theme, mobile=False, today=None):
    """Calm scope. Distance = how recent; the one active project is the hero; names first, codes second."""
    today = today or datetime.now(timezone.utc).date()
    chart = theme == "light"
    if mobile:
        W, H, CX, CY, R = NARROW, 480, 220, 252, 168
    else:
        W, H, CX, CY, R = WIDE, 480, 450, 240, 190
    hl = halo(t)

    def pt(brg, rng):
        a = math.radians(brg)
        return CX + R * rng * math.sin(a), CY - R * rng * math.cos(a)

    scope = []
    for months, rr in RINGS[1:]:
        scope.append(f'<circle cx="{CX}" cy="{CY}" r="{R*rr:.1f}" fill="none" stroke="{t["r_ring"]}"/>')
    for brg in (0, 90, 180, 270):
        x, y = pt(brg, 1)
        scope.append(f'<line x1="{CX}" y1="{CY}" x2="{x:.1f}" y2="{y:.1f}" stroke="{t["r_spoke"]}"/>')
    x1, y1 = pt(50, .07); x2, y2 = pt(230, .07)
    scope.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{t["r_rwy"]}" stroke-width="4" stroke-linecap="round"/>')
    w1x, w1y = pt(0, 1)
    trail = []   # phosphor afterglow: the screen fades behind the beam in steps, like a real PPI scope
    for a0, a1, k in TRAIL:
        ax, ay = pt(a0, 1); bx, by = pt(a1, 1)
        trail.append(f'<path d="M{CX} {CY} L{ax:.1f} {ay:.1f} A{R} {R} 0 0 0 {bx:.1f} {by:.1f}Z" '
                     f'fill="{t["sweep"]}" fill-opacity="{float(t["sweep_op"]) * k:.3f}"/>')
    sweep = (f'<g class="sweep">{"".join(trail)}'
             f'<line x1="{CX}" y1="{CY}" x2="{w1x:.1f}" y2="{w1y:.1f}" stroke="{t["sweep"]}" stroke-width="1.5" opacity=".8"/></g>')
    labels = []
    labels.append(tx(CX - 16, CY + 5, "LIRN", "sm", t["r_text"], anchor="end", weight=700, extra=hl))

    nf, cf = ("sm", "xs") if not mobile else ("sm", "sm")
    # obstacles the labels must avoid: airfield label, runway, ring labels
    lirn_w = 4 * adv(FS["sm"])
    obstacles = [(CX - 16 - lirn_w, CY - 9, lirn_w, 16), (CX - 14, CY - 14, 28, 28)]
    items = []  # (key, x, y, status, lines, final drawing info)
    for code, name, st, brg, last, _side in TARGETS:
        x, y = pt(brg, ring_range(months_ago(last, today)))
        hero = st == "active"
        lines = [(name, nf, t[st] if hero else t["r_text"], 700 if hero else None, None)]
        sub = "IN PROGRESS" if hero else ""   # names only; the hero carries one tag
        if sub:
            lines.append((sub, cf, t[st] if hero else t["r_sub"], None, "label" if hero else None))
        items.append(dict(key=code, x=x, y=y, st=st, brg=brg, lines=lines, hero=hero))
    code, name, brg = LEARNING
    fx, fy = pt(brg, RINGS[0][1])
    items.append(dict(key=code, x=fx, y=fy, st="learning", brg=brg, hero=False, learning=True,
                      lines=[(f"{name} ↑", nf, t["learning"], 700, None),
                             ("LEARNING", cf, t["learning"], None, "label")]))
    markers = [(it["x"] - 9, it["y"] - 9, 18, 18) for it in items]
    zones = [(it["x"] - 30, it["y"] - 30, 60, 60) for it in items]  # soft berth, so a label never reads as another target's

    def block_size(lines):
        w = max(len(s_) * (adv(FS[f]) + (LS[l] if l else 0)) for s_, f, _, _, l in lines)
        return w, 16 * len(lines)

    def overlap(a_, b_):
        ax, ay, aw, ah = a_; bx, by, bw, bh = b_
        return max(0, min(ax + aw, bx + bw) - max(ax, bx)) * max(0, min(ay + ah, by + bh) - max(ay, by))

    def outside(box):
        bx, by, bw, bh = box
        far = max(math.hypot(px - CX, py - CY) for px in (bx, bx + bw) for py in (by, by + bh))
        return max(0, far - (R + 24)) * 40

    # place crowded inner targets first, the hero before everyone
    order = sorted(items, key=lambda it: (not it["hero"], math.hypot(it["x"] - CX, it["y"] - CY)))
    placed = []
    for it in order:
        w, h = block_size(it["lines"])
        x, y = it["x"], it["y"]
        out_right = x >= CX   # read outward, away from the airfield
        sides = [("start", 1), ("end", -1)] if out_right else [("end", -1), ("start", 1)]
        cands = [(a_, x + 16 * k, y - 9) for a_, k in sides]
        cands += [(a_, x + 14 * k, y - h - 6) for a_, k in sides] + [(a_, x + 14 * k, y + 10) for a_, k in sides]
        cands += [("middle", x, y - h - 14), ("middle", x, y + 16)]
        best = None
        for rank, (anc, ax, top) in enumerate(cands):
            left = ax if anc == "start" else ax - w if anc == "end" else ax - w / 2
            core = (left - 2, top, w + 4, h)
            pad = (left - 10, top - 8, w + 20, h + 16)   # breathing room on every side
            hard = sum(overlap(core, o) for o in obstacles + [c for c, _ in placed] + markers)
            soft = (sum(overlap(pad, o) for o in obstacles + [q for _, q in placed])
                    + sum(overlap(pad, z) for z, other in zip(zones, items) if other is not it))
            cost = hard * 1000 + soft * 10 + outside(core) + rank * 50
            if best is None or cost < best[0]:
                best = (cost, anc, ax, top, (core, pad), hard)
        if best[5] > 0:  # every candidate overlaps text or a marker: fail the build instead of shipping a clash
            raise SystemExit(f"radar {theme}{' mobile' if mobile else ''}: no free spot for the {it['key']} label")
        _, anc, ax, top, box, _ = best
        placed.append(box)
        it["label"] = (anc, ax, top)

    targets = []
    for it in items:
        anc, ax, top = it["label"]
        col = t[it["st"]]
        anchor = None if anc == "start" else anc
        dx, dy = (it["x"], it["y"]) if it.get("learning") else (0, 0)   # the learning target moves: draw relative
        text = "".join(tx(round(ax - dx, 1), round(top + 14 + i * 16 - dy, 1), s_, f, c, anchor=anchor, weight=wt, ls=l, extra=hl)
                       for i, (s_, f, c, wt, l) in enumerate(it["lines"]))
        if it.get("learning"):
            sx, sy = pt(it["brg"], .08)
            targets.append(f'<path id="dep" d="M{sx:.1f} {sy:.1f} L{it["x"]:.1f} {it["y"]:.1f}" fill="none"/>'
                           f'<g class="ani">{marker("learning", 0, 0, col)}{text}'
                           '<animateMotion dur="6s" repeatCount="1" fill="freeze"><mpath href="#dep"/></animateMotion></g>'
                           f'<g class="rm" transform="translate({it["x"]:.1f} {it["y"]:.1f})">{marker("learning", 0, 0, col)}{text}</g>')
            continue
        hit = f'animation-delay:{it["brg"] / 360 * SWEEP:.2f}s'   # the moment the beam crosses this target
        ring = (f'<circle cx="{it["x"]:.1f}" cy="{it["y"]:.1f}" r="14" fill="none" stroke="{col}" stroke-width="1.5" opacity=".55"/>'
                f'<circle cx="{it["x"]:.1f}" cy="{it["y"]:.1f}" r="14" fill="none" stroke="{col}" stroke-width="1.5" class="ping" '
                f'style="transform-origin:{it["x"]:.1f}px {it["y"]:.1f}px;{hit}"/>'
                if it["hero"] else "")   # the one pulse on the scope, fired by the beam: focus, not noise
        blip = (f'<circle cx="{it["x"]:.1f}" cy="{it["y"]:.1f}" r="11" fill="{col}" class="blip" '
                f'style="{hit}"/>')
        targets.append(blip + ring + marker(it["st"], it["x"], it["y"], col) + text)

    frame_edge = f' stroke="{t["edge"]}"' if chart else ""
    frame = f'<rect width="{W}" height="{H}" rx="{RAD["panel"]}" fill="{t["r_bg"]}"{frame_edge}/>'
    x0 = 24 if mobile else 28
    head = (tx(x0, 38, "NAPLES APPROACH", "sm", t["r_title"], ls="title")
            + tx(x0, 60, "CLOSER = MORE RECENT", "xs" if not mobile else "sm", t["r_sub"], ls="label")
            + ("" if mobile else tx(x0, 80, "RINGS: 1 · 2 · 4 · 8 MONTHS", "xs", t["r_sub"], ls="label")))
    if mobile:
        foot = legend(x0, H - 20, t, t["r_sub"], fs="sm")
    else:
        foot = (tx(x0, H - 24, "Each target is a project.", "md", t["r_note"], cls="s", italic=True)
                + legend(W - x0, H - 24, t, t["r_sub"], anchor_end=True))
    style = (f".sweep{{transform-origin:{CX}px {CY}px;animation:spin {SWEEP}s {EASE['moscow']} infinite}} @keyframes spin{{to{{transform:rotate(360deg)}}}} "
             f".blip{{opacity:0;animation:blip {SWEEP}s {EASE['moscow']} infinite}} @keyframes blip{{0%{{opacity:.28}}25%{{opacity:0}}100%{{opacity:0}}}} "
             f".ping{{opacity:0;animation:ping {SWEEP}s {EASE['naples']} infinite}} "
             "@keyframes ping{0%{opacity:.55;transform:scale(1)}30%{opacity:0;transform:scale(2.2)}100%{opacity:0;transform:scale(2.2)}}")
    defs = ""
    glass = f'<circle cx="{CX}" cy="{CY}" r="{R + 16}" fill="{t["r_glass"]}" stroke="{t["r_ring"]}"/>'
    return doc(W, H, "Approach radar around Naples airport: my projects, closer means more recent", RADAR_DESC,
               defs + frame + head + glass + "".join(scope) + sweep + "".join(labels) + "".join(targets) + foot, style)

# ============================================================ type ratings
RATINGS = [  # band, status, label, sub, chips
    ("green", "done", "RATED", "USED IN PROJECTS",
     ["JAVA", "JSP / SERVLETS", "MYSQL", "HTML · CSS · JS", "TYPESCRIPT", "REACT NATIVE", "FIREBASE", "SUPABASE", "GIT + ACTIONS"]),
    ("red", "done", "SECURITY", "SHIPPED IN CODE",
     ["PARAMETERIZED SQL", "ACCESS FILTERS", "ROLE-BASED ROUTES", "FIRESTORE RULES", "PKCE RECOVERY", "RULE TESTS IN CI"]),
    ("blue", "done", "NETWORKS", "SYSADMIN BACKGROUND",
     ["NETWORKING", "SYSTEM ADMINISTRATION"]),
    ("amber", "learning", "IN TRAINING", "NEXT RATINGS",
     ["SPRING BOOT", "DEVSECOPS", "DEVOPS", "PENTESTING", "SOC", "COMPLIANCE"]),
]
FOCUS = "FOCUS: SECURE DEVELOPMENT OF APPS AND WEBSITES · BUILDING SECURITY SYSTEMS"

def chips_layout(chips, x0, x_max, fs):
    pad, gap, lines, cur, cx = 10, 8, [], [], x0
    for c in chips:
        w = len(c) * adv(FS[fs]) + 2 * pad
        if cur and cx + w > x_max:
            lines.append(cur); cur, cx = [], x0
        cur.append((c, cx, w)); cx += w + gap
    return lines + [cur]

def ratings(t, theme, mobile=False):
    W = NARROW if mobile else WIDE
    x0, chip_h, fs = (20, 28, "sm") if mobile else (28, 26, "sm")
    sh = ' filter="url(#sh)"' if t["s_shadow"] == "1" else ""
    head_h = 76 if mobile else 58
    y, rows = head_h, []
    for i, (band, kind, label, sub, chips) in enumerate(RATINGS):
        col = PAPER[band]
        if mobile:
            lines = chips_layout(chips, x0 + 24, W - x0 - 14, fs)
            top = 58
            h = top + len(lines) * (chip_h + 8) + 6
        else:
            x_chips = 266
            lines = chips_layout(chips, x_chips, W - x0 - 14, fs)
            top = 12
            h = max(66, 2 * top + len(lines) * chip_h + (len(lines) - 1) * 8)
        opener, band_attr, extra_fx = fx(RATING_MOTION.get(label, ""), f"r{i}", x0, y, W - 2 * x0, h, col)
        g = [opener,
             f'<rect x="{x0}" y="{y}" width="{W-2*x0}" height="{h}" rx="{RAD["inner"]}" fill="{t["s_strip"]}"{sh}/>',
             f'<rect x="{x0}" y="{y}" width="10" height="{h}" fill="{col}"{band_attr}/>',
             marker(kind, x0 + 30, y + 22, PAPER[kind], 5),
             tx(x0 + 46, y + 28, label, "md", t["s_ink"], weight=700),
             tx(x0 + 24, y + 48, sub, "sm" if mobile else "xs", t["s_lbl"], ls="label")]
        if not mobile:
            g.append(f'<line x1="{x_chips-16}" y1="{y}" x2="{x_chips-16}" y2="{y+h}" stroke="{t["s_div"]}"/>')
        for li, line in enumerate(lines):
            cy = y + top + li * (chip_h + 8)
            for c, cx, w in line:
                g.append(f'<rect x="{cx:.1f}" y="{cy}" width="{w:.1f}" height="{chip_h}" rx="{RAD["inner"]}" fill="none" stroke="{col}" stroke-width="1.4"/>'
                         + tx(cx + 10, cy + chip_h / 2 + 5, c, fs, t["s_ink"]))
        g.append(extra_fx + '</g>')
        rows.append("".join(g)); y += h + 10
    if mobile:
        foot_lines = wrap(FOCUS, 44)
        H = y + 12 + 20 * len(foot_lines)
        head = tx(x0, 36, "CLEARED FOR", "sm", t["s_title"], ls="title")
        leg = legend(x0, 64, t, t["s_note"], fs="sm")
        foot = "".join(tx(x0, y + 18 + 20 * i, s, "sm", t["s_note"]) for i, s in enumerate(foot_lines))
    else:
        H = y + 34
        head = tx(28, 38, "CLEARED FOR", "sm", t["s_title"], ls="title")
        leg = legend(872, 38, t, t["s_note"], anchor_end=True)
        foot = tx(28, H - 14, FOCUS, "xs", t["s_note"])
    desc = " ".join(f"{l.title()} ({s.lower()}): {', '.join(c.title() for c in ch)}." for _, _, l, s, ch in RATINGS)
    return doc(W, H, "Type ratings: what I am cleared for and what I am training for", desc,
               f'<defs>{SHADOW}</defs><rect width="{W}" height="{H}" rx="{RAD["panel"]}" fill="{t["s_bg"]}"/>{head}{leg}{"".join(rows)}{foot}',
               fx_css({"fill": PHASE["ratings"], "beacon": PHASE["ratings"] + .45, "trace": PHASE["ratings"] + .9, "glint": PHASE["ratings"] + 1.35}))

# =============================================================== strip bay
STRIPS = [  # band, name, role, details  (source: denis-aviation, Dec 2026)
    ("red", "INFINITE FLT", "IFATC SPECIALIST", "DENISKOM · EXPERT SERVER · TWR + GND · 1250+ H FLOWN"),
    ("amber", "ATC TRAINING", "VATITA · IFATC · ATCMH", "APP · DEP · CTR IN TRAINING · 7800+ H CONTROLLING"),
    ("blue", "VATSIM", "PILOT ID · 1942713", ""),
    ("rust", "MSFS 2020", "PILOT", "1830 H · FENIX · PMDG · FBW · ALSO ON IVAO"),
    ("green", "LOGBOOK", "VOLANTA", "246 H RECORDED · 53 FLIGHTS · 68 AIRPORTS"),
]

def vatsim_status(v):
    """Return the badge and detail lines; phases are estimates, not VATSIM states."""
    v = v or {}
    on = v.get("online")
    if on:
        kind = on.get("type")
        phase = on.get("phase", "ONLINE") if kind == "pilot" else ("CONTROLLING" if kind == "atc" else "OBSERVING")
        if phase not in {"ONLINE", "DEPARTING", "ON GROUND", "CLIMBING", "CRUISING", "DESCENDING", "CONTROLLING", "OBSERVING"}:
            phase = "ONLINE"
        bits = [on.get("callsign") or ""]
        if on.get("dep") and on.get("arr"):
            bits.append(f'{on["dep"]} → {on["arr"]}')
        if on.get("aircraft"):
            bits.append(on["aircraft"])
        if kind == "atc" and on.get("frequency"):
            bits.append(on["frequency"])
        return phase, " · ".join(filter(None, bits)), ""
    last = v.get("last") or {}
    if last.get("type") != "pilot":
        return "OFFLINE", "", ""
    bits = [last.get("callsign") or ""]
    if last.get("dep") and last.get("arr"):
        bits.append(f'{last["dep"]} → {last["arr"]}')
    if last.get("aircraft"):
        bits.append(last["aircraft"])
    try:
        dt = datetime.fromisoformat(last["end"].replace("Z", "+00:00"))
        bits.append(f"{dt.day} {MONTHS[dt.month - 1]} {dt.year}")
    except (KeyError, ValueError, TypeError):
        pass
    return "OFFLINE", "", "MOST RECENT FLIGHT · " + " · ".join(filter(None, bits)) if any(bits) else ""

# One strip, one kind of motion, each taken from what the strip says. They run one after another
# in the strips slot, top to bottom.
STRIP_MOTION = {"INFINITE FLT": "beacon",   # tower: the band flashes like an aerodrome beacon (Moscow: steps)
                "ATC TRAINING": "trace",    # in training: a line runs along the strip
                "VATSIM": "cock",           # live: cocked out of line, the controller's "look at me"
                "MSFS 2020": "glint",       # sim pilot: light across the glass
                "LOGBOOK": "fill"}          # logbook: the band fills up like logged hours

def cycle(cls, keys, ease=None):
    """Keyframes for one REPLAY cycle from (second, declarations) pairs; rests on the first and last."""
    ease = ease or EASE["naples"]
    pct = lambda sec: f"{sec / REPLAY * 100:.2f}%"
    frames = [f"0%,{pct(keys[0][0])}{{{keys[0][1]};animation-timing-function:{ease}}}"]
    frames += [f"{pct(sec)}{{{d};animation-timing-function:{ease}}}" for sec, d in keys[1:-1]]
    frames.append(f"{pct(keys[-1][0])},100%{{{keys[-1][1]}}}")
    return f".{cls}{{animation:{cls} {REPLAY:.0f}s linear infinite both}} @keyframes {cls}{{{''.join(frames)}}} "

def fx(kind, uid, x0, y, w, h, col):
    """Markup for one row's motion kind: (opening <g>, attributes for the colour band, extra elements)."""
    opener = '<g class="cock">' if kind == "cock" else "<g>"
    band = (f' class="{kind}"' if kind in ("beacon", "fill") else "") + (
        f' style="transform-origin:{x0}px {y + h}px"' if kind == "fill" else "")
    extra = ""
    if kind == "trace":     # a line runs along the row's foot, then fades
        extra = (f'<line class="trace" x1="{x0 + 10}" y1="{y + h - 2}" x2="{x0 + w}" y2="{y + h - 2}" '
                 f'stroke="{col}" stroke-width="3" stroke-dasharray="{w}" stroke-dashoffset="{w}" style="--l:{w}px"/>')
    if kind == "glint":     # light slides across the row like sun over cockpit glass
        extra = (f'<clipPath id="gl{uid}"><rect x="{x0}" y="{y}" width="{w}" height="{h}" rx="{RAD["inner"]}"/></clipPath>'
                 f'<g clip-path="url(#gl{uid})"><rect class="glint" x="{x0 - 70}" y="{y}" width="46" height="{h}" '
                 f'fill="{col}" opacity=".22" transform="skewX(-18)" style="transform-origin:{x0}px {y}px;--w:{w + 140}px"/></g>')
    return opener, band, extra

def fx_css(starts):
    """One CSS cycle per motion kind, each starting at its second of the REPLAY cycle."""
    out = ""
    for kind, t in starts.items():
        out += {
            "beacon": lambda: cycle("beacon", [(t, "opacity:1"), (t + .15, "opacity:.2"), (t + .3, "opacity:1"),
                                               (t + .45, "opacity:.2"), (t + .6, "opacity:1")], EASE["tick"]),
            "trace": lambda: cycle("trace", [(t, "stroke-dashoffset:var(--l);opacity:1"), (t + .55, "stroke-dashoffset:0;opacity:1"),
                                             (t + .9, "stroke-dashoffset:0;opacity:0")]),
            "cock": lambda: cycle("cock", [(t, "transform:none"), (t + .3, "transform:translateX(18px)"),
                                           (t + .9, "transform:translateX(18px)"), (t + 1.25, "transform:none")]),
            "glint": lambda: cycle("glint", [(t, "transform:skewX(-18deg)"), (t + .65, "transform:translateX(var(--w)) skewX(-18deg)")]),
            "fill": lambda: cycle("fill", [(t - .01, "transform:none"), (t, "transform:scaleY(.15)"), (t + .6, "transform:none")]),
        }[kind]()
    return out

def strip_motion_css():
    t0 = PHASE["strips"]
    return fx_css({"beacon": t0, "trace": t0 + .45, "cock": t0 + .9, "glint": t0 + 1.35, "fill": t0 + 1.8})

# Type ratings get the same language, one kind per row, chosen by meaning; done before the strips slot.
RATING_MOTION = {"RATED": "fill",          # proven: the band fills up
                 "SECURITY": "beacon",     # security: the band flashes like a warning light
                 "NETWORKS": "trace",      # networks: a link runs along the row
                 "IN TRAINING": "glint"}   # next ratings: light moves across what is coming

def strip_bay(t, theme, mobile=False):
    W = NARROW if mobile else WIDE
    x0 = 20 if mobile else 28
    v = load("vatsim")
    status, flight_details, recent = vatsim_status(v)
    strips = STRIPS
    sh = ' filter="url(#sh)"' if t["s_shadow"] == "1" else ""
    y = 76 if mobile else 58
    rows, rails = [], []
    for i, (band, name, role, det) in enumerate(strips):
        is_vatsim = name == "VATSIM"
        extra = (recent if status == "OFFLINE" else flight_details) if is_vatsim else ""
        if mobile:
            det_lines = [] if is_vatsim else wrap(det, 40)
            h = 64 + 20 * (1 if is_vatsim else len(det_lines)) + (20 * len(wrap(extra, 40)) if extra else 0) + 6
        else:
            h = 64
        if theme == "light":  # metal holder rails of a daylight strip board
            rails.append(f'<rect x="{x0-8}" y="{y-3}" width="{W-2*x0+16}" height="2" fill="{t["rail"]}"/>')
        kind = STRIP_MOTION.get(name, "")
        sw = W - 2 * x0
        opener, band_attr, extra_fx = fx(kind, f"s{i}", x0, y, sw, h, PAPER[band])
        g = [opener,
             f'<rect x="{x0}" y="{y}" width="{sw}" height="{h}" rx="{RAD["inner"]}" fill="{t["s_strip"]}"{sh}/>',
             f'<rect x="{x0}" y="{y}" width="10" height="{h}" fill="{PAPER[band]}"{band_attr}/>',
             tx(x0 + 24, y + 30, name, "lg", t["s_ink"], weight=700),
             tx(x0 + 24, y + 51, role, "sm", t["s_lbl"])]
        if is_vatsim:
            badge_x = x0 + 29 if mobile else 321
            badge_y = y + 73 if mobile else y + 23
            badge_col = (t["s_lbl"] if status == "OFFLINE" else
                         "#8A4B00" if status in ("DEPARTING", "ON GROUND") else
                         "#1556A0" if status in ("CONTROLLING", "OBSERVING") else t["s_live"])
            pulse = ' class="status-pulse"' if status not in ("OFFLINE", "ONLINE", "OBSERVING") else ""
            g.append(f'<circle cx="{badge_x}" cy="{badge_y}" r="4" fill="{badge_col}"{pulse}/>'
                     + tx(badge_x + 10, badge_y + 5, status, "sm", badge_col, weight=700))
        if mobile:
            g += [tx(x0 + 24, y + 78 + 20 * j, s, "sm", t["s_ink"]) for j, s in enumerate(det_lines)]
            if extra:
                sy = y + 78 + 20 * (1 if is_vatsim else len(det_lines))
                for j, line in enumerate(wrap(extra, 40)):
                    g.append(tx(x0 + 24, sy + 20 * j, line, "sm", t["s_lbl"]))
        else:
            g.append(f'<line x1="300" y1="{y}" x2="300" y2="{y+h}" stroke="{t["s_div"]}"/>')
            if not is_vatsim:
                g.append(tx(316, y + (28 if extra else 38), det, "md", t["s_ink"]))
            if extra:
                g.append(tx(316, y + 51, extra, "xs", t["s_lbl"]))
        g.append(extra_fx + "</g>")
        rows.append("".join(g)); y += h + 10
    H = y + 14
    if mobile:
        head = (tx(x0, 36, "WHERE I FLY AND CONTROL", "sm", t["s_title"], ls="title")
                + tx(x0, 60, "paper strips: the classic of every tower", "md", t["s_note"], cls="s", italic=True))
    else:
        head = (tx(28, 38, "WHERE I FLY AND CONTROL", "sm", t["s_title"], ls="title")
                + tx(872, 38, "paper strips: the classic of every tower", "md", t["s_note"], cls="s", anchor="end", italic=True))
    desc = " ".join(f"{n}: {r}; {d.replace(' · ', ', ')}." for _, n, r, d in strips) + f" VATSIM status: {status}. {flight_details or recent}."
    style = strip_motion_css() + " .status-pulse{animation:status-pulse 2s linear infinite} @keyframes status-pulse{50%{opacity:.25}}"
    return doc(W, H, "Flight progress strips: where I fly and control", desc,
               f'<defs>{SHADOW}</defs><rect width="{W}" height="{H}" rx="{RAD["panel"]}" fill="{t["s_bg"]}"/>{head}{"".join(rails)}{"".join(rows)}',
               style)

# ========================================================= radio exchange
LINES = [  # who, role, text
    ("DEN7BEST", "pilot", "Fiumicino Delivery, DEN7BEST, request IFR clearance to Junior Developer."),
    ("DEL", "atc", "DEN7BEST, cleared to Junior Developer via INTERN 1A departure, climb flight level 350, squawk 4721."),
    ("DEN7BEST", "pilot", "Cleared to Junior Developer via INTERN 1A, flight level 350, squawk 4721, DEN7BEST."),
]

TYPE_S = .035   # seconds per typed character: the whole exchange stays inside STORY_END

def radio(t, theme, mobile=False):
    W = NARROW if mobile else WIDE
    who_x, text_x, fs, width, lh = (28, 96, "sm", 36, 22) if mobile else (40, 118, "md", 70, 26)
    rows, y, start, plan = [], 90, PHASE["radio"] + .5, []
    for who, role, txt in LINES:
        for j, chunk in enumerate(wrap(txt, width)):
            plan.append((who if j == 0 else "", role, chunk, y))
            y += lh
        y += 12
    story = .5 + sum(len(c) * TYPE_S + .25 for _, _, c, _ in plan)
    if story > STORY_END:
        raise SystemExit(f"radio: the exchange takes {story:.1f}s > {STORY_END}s")
    total = REPLAY   # the exchange is typed again every REPLAY seconds; times below are shares of this cycle
    t0 = start
    cw = adv(FS[fs])
    segs, speaker = [], ""   # (from, to, callsign, role): who holds the push-to-talk, for the meter
    for who, role, chunk, yy in plan:
        end = t0 + len(chunk) * TYPE_S
        if not who and segs:      # a wrapped line is the same transmission: keep the button pressed
            segs[-1] = (segs[-1][0], end, speaker, role)
        else:
            speaker = who
            segs.append((t0, end, speaker, role))
        col = t["f_pilot"] if role == "pilot" else t["f_atc"]
        w = round(cw * len(chunk) + 12)
        dur, k = len(chunk) * TYPE_S, len(chunk)
        xs = ";".join(str(text_x + round(w * i / k)) for i in range(k + 1))
        kt = ";".join(f"{(t0 + dur * i / k) / total:.4f}" for i in range(k + 1))
        if who:
            rows.append(tx(who_x, yy, who, "sm", col, weight=700))
        rows.append(tx(text_x, yy, chunk, fs, t["f_text"])
                    + f'<rect class="ani" x="{text_x + w}" y="{yy-FS[fs]-3}" width="{w}" height="{FS[fs]+9}" fill="{t["f_panel"]}">'
                      f'<animate attributeName="x" dur="{total:.2f}s" calcMode="discrete" fill="freeze" '
                      f'values="{text_x + w};{text_x};{xs}" keyTimes="0;{(start - .3) / total:.4f};{kt}"/></rect>')   # rest: full text
        t0 += dur + .25
    H = y + 18
    transcript = " ".join(f"{w}: {x}" for w, _, x in LINES)
    head = (f'<circle cx="{who_x+4}" cy="46" r="6" fill="{t["f_live"]}" class="live"/>'
            + tx(who_x + 20, 51, "FIUMICINO DELIVERY", "sm", t["f_head"], ls="title")
            + f'<g class="ani">{ptt_meter(W - who_x, 51, segs, total, t)}</g>'
            + f'<g class="rm">{tx(W - who_x - 9 * 6 - 10, 51, "STANDBY", "sm", t["f_head"], anchor="end")}'
            + "".join(f'<rect x="{W - who_x - (9 - i) * 6}" y="{51 - 8}" width="3" height="2" rx="1" fill="{t["f_head"]}"/>' for i in range(9))
            + "</g>")
    body = (f'<defs><clipPath id="pc"><rect x="12" y="12" width="{W-24}" height="{H-24}" rx="{RAD["inner"]}"/></clipPath></defs>'
            f'{bezel(W, H, t, theme == "light")}{head}<g clip-path="url(#pc)">{"".join(rows)}</g>').replace('fill="freeze"', 'repeatCount="indefinite"')
    return doc(W, H, "Radio exchange with Fiumicino Delivery: IFR clearance to Junior Developer",
               f"{transcript} The text is typed line by line, again every {REPLAY:.0f} seconds.", body,
               f".live{{animation:b 1.2s {EASE['tick']} infinite}} @keyframes b{{50%{{opacity:.35}}}}")   # on air: the second looping card

def ptt_meter(x_end, y, segs, total, t, bars=9):
    """Push-to-talk meter: a voice meter that moves only while someone transmits, coloured and
    labelled by who holds the button, then rests on STANDBY. One SMIL story, synced to the typing."""
    def key(sec):
        return f"{min(sec / total, 1):.4f}"
    # label: who transmits now; resting state (and the end) is STANDBY
    calls = sorted({c for _, _, c, _ in segs})
    lab_x = x_end - bars * 6 - 10
    out = []
    for name in calls + ["STANDBY"]:
        on = [(a, b) for a, b, c, _ in segs if c == name]
        if name == "STANDBY":
            vals, kts = ["1"], ["0"]
            for a, b, _, _ in segs:
                vals += ["0", "1"]; kts += [key(a), key(b)]
        else:
            vals, kts = ["0"], ["0"]
            for a, b in on:
                vals += ["1", "0"]; kts += [key(a), key(b)]
        col = t["f_head"] if name == "STANDBY" else (t["f_pilot"] if any(r == "pilot" for _, _, c, r in segs if c == name) else t["f_atc"])
        anim = (f'<animate attributeName="opacity" dur="{total:.2f}s" calcMode="discrete" fill="freeze" '
                f'values="{";".join(vals)}" keyTimes="{";".join(kts)}"/>')
        out.append(tx(lab_x, y, name, "sm", col, anchor="end",
                      extra="" if name == "STANDBY" else ' opacity="0"').replace("</text>", anim + "</text>"))
    # bars: deterministic "voice" heights while a line is spoken, flat between lines
    for i in range(bars):
        bx = x_end - (bars - i) * 6
        vals, kts = ["2"], ["0"]
        for a, b, _, _ in segs:
            n = max(2, int((b - a) / .12))
            for j in range(n):
                tt = a + (b - a) * j / n
                vals.append(str(4 + (i * 7 + j * 5 + int(a * 10)) % 13)); kts.append(key(tt))
            vals.append("2"); kts.append(key(b))
        if kts[-1] != "1.0000":   # linear SMIL needs its last key at 1
            vals.append("2"); kts.append("1")
        hs = ";".join(vals); ys = ";".join(str(round(y - 7 - int(v) / 2, 1)) for v in vals)
        kt = ";".join(kts)
        out.append(f'<rect x="{bx}" y="{y - 8}" width="3" height="2" rx="1" fill="{t["f_head"]}">'
                   f'<animate attributeName="height" dur="{total:.2f}s" fill="freeze" values="{hs}" keyTimes="{kt}"/>'
                   f'<animate attributeName="y" dur="{total:.2f}s" fill="freeze" values="{ys}" keyTimes="{kt}"/></rect>')
    return "".join(out)

# ================================================================== METAR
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

def swing(was, now):
    """Swing from the previous wind to this one; quiet if the wind did not change."""
    old = wind_of(was) if was else None
    if not old or (old[0] == now[0] and abs(old[1] - now[1]) < .01):
        return ""
    turn = (old[0] - now[0] + 180) % 360 - 180   # the short way round
    return f' class="sock" style="--r:{turn}deg;--s:{old[1] / now[1]:.2f}"'

def wind_of(raw):
    m = re.search(r"\b(\d{3}|VRB)(\d{2,3})(?:G\d{2,3})?KT\b", raw or "")
    if not m:
        return None
    vrb, kt = m.group(1) == "VRB", int(m.group(2))
    down = 180 if vrb or kt == 0 else (int(m.group(1)) + 180) % 360
    return down, (.35 if kt == 0 else .45 + .55 * min(kt, 15) / 15)

def windsock(x, y, raw, t, was=None):
    """Top view of the field windsock: it points downwind and fills with speed (limp when calm,
    straight out from 15 kt). On arrival it swings from limp into the observed wind once."""
    w = wind_of(raw)
    if not w:
        return ""
    down, fill = w
    stripes, n, L = [], 5, 26
    for i in range(n):   # a cone from the mouth (wide) to the tail, alternating bands
        x0, x1 = L * i / n, L * (i + 1) / n
        h0, h1 = 6 - 3 * i / n, 6 - 3 * (i + 1) / n
        col = t["f_live"] if i % 2 == 0 else t["f_text"]
        stripes.append(f'<path d="M{x0:.1f} {-h0:.1f}L{x1:.1f} {-h1:.1f}L{x1:.1f} {h1:.1f}L{x0:.1f} {h0:.1f}Z" fill="{col}"/>')
    ring = f'<circle cx="{x}" cy="{y}" r="{L + 4}" fill="none" stroke="{t["f_foot"]}" stroke-dasharray="2 4" opacity=".6"/>'
    return (ring + f'<g transform="translate({x} {y}) rotate({down - 90}) scale({fill:.2f} 1)">'
            f'<g{swing(was, w)}>{"".join(stripes)}</g></g><circle cx="{x}" cy="{y}" r="2.5" fill="{t["f_head"]}"/>')

def metar(t, theme, mobile=False):
    W = NARROW if mobile else WIDE
    data = load("metar")
    raw = data["raw"] if data else "LIRN awaiting first observation"
    d = decode_metar(raw) if data else {"wind": "-", "vis": "-", "temp": "-", "qnh": "-", "time": "-", "cat": None}
    cells = (("WIND", d["wind"]), ("VISIBILITY", d["vis"]), ("TEMP / DEW", d["temp"]), ("QNH", d["qnh"]), ("OBSERVED", d["time"]))
    x0 = 32 if mobile else 40
    if mobile:
        head = (tx(x0, 46, "WEATHER AT THE GATE", "sm", t["f_head"], ls="title")
                + tx(x0, 68, "LIRN · NAPLES CAPODICHINO", "sm", t["f_head"]))
        raw_lines, y = wrap(raw, 42), 102
    else:
        head = tx(x0, 48, "WEATHER AT THE GATE · LIRN NAPLES CAPODICHINO", "sm", t["f_head"], ls="title")
        raw_lines, y = wrap(raw, 80), 84
    body = [tx(x0, y + 22 * i, s, "sm" if mobile else "md", t["f_text"]) for i, s in enumerate(raw_lines)]
    y += 22 * len(raw_lines) + 20
    for i, (lbl, val) in enumerate(cells):
        if mobile:
            cx, cy = x0 + (i % 2) * 190, y + (i // 2) * 52
        else:
            cx, cy = x0 + i * 164, y
        body.append(tx(cx, cy, lbl, "sm" if mobile else "xs", t["f_head"], ls="label")
                    + tx(cx, cy + 22, val, "md", t["f_atc"]))
    y += (3 * 52 if mobile else 52) + 8
    foot = (["METAR from aviationweather.gov", "refreshed every 6 hours"] if mobile
            else ["METAR from aviationweather.gov · refreshed every 6 hours by GitHub Actions"])
    body += [tx(x0, y + 20 * i, s, "sm" if mobile else "xs", t["f_foot"]) for i, s in enumerate(foot)]
    H = y + 20 * len(foot) + 18
    cat = d["cat"]
    # wide: beside the category badge; mobile: the free sixth cell of the grid
    was = (MOTION.get("metar", (None, None))[0] or {}).get("raw")
    body.append(windsock(x0 + 190 + 40, y - 3 * 52 - 8 + 2 * 52 + 12, raw, t, was) if mobile else windsock(W - x0 - 86 - 44, 45, raw, t, was))
    if cat:
        col = CAT_COL[cat]
        bx = W - x0 - 86
        body.append(f'<rect x="{bx}" y="30" width="86" height="28" rx="{RAD["inner"]}" fill="none" stroke="{col}" stroke-width="1.6"/>'
                    + tx(bx + 43, 49, cat, "sm", col, anchor="middle", weight=700))
    desc = (f"Latest METAR for Naples Capodichino (LIRN): {raw}. Wind {d['wind']}, visibility {d['vis']}, "
            f"temperature and dew point {d['temp']}, QNH {d['qnh']}, flight category {cat or 'unknown'}. "
            "A windsock seen from above points downwind and fills with the wind; when the wind changed since the previous report "
            "it swings from the old wind to the new one. Updated every 6 hours.")
    return doc(W, H, "Weather at the gate: Naples Capodichino METAR", desc, bezel(W, H, t, theme == "light") + head + "".join(body),
               replay("sock", 1.2, EASE["naples"], "transform:rotate(var(--r)) scaleX(var(--s))", PHASE["metar"]))

# ============================================== logbook: stats and languages
METRICS = (("CONTRIBUTIONS", "contributions"), ("COMMITS", "commits"), ("PULL REQUESTS", "prs"),
           ("ISSUES", "issues"), ("STARS", "stars"), ("PUBLIC REPOS", "repos"))

def lang_mix(s, n=5):
    langs = sorted(((k, v) for k, v in (s.get("languages") or []) if v > 0), key=lambda kv: -kv[1])
    total = sum(v for _, v in langs) or 1
    top = [(k, v / total) for k, v in langs[:n]]
    rest = 1 - sum(p for _, p in top)
    return top + ([("Other", rest)] if rest > .005 else [])

def logbook_value(x, y, val, prev, key, i, t):
    """The number; if it changed since the previous fetch, it rolls from the old value and shows the delta."""
    old = (prev or {}).get(key)
    if not isinstance(old, int) or not val.isdigit() or old == int(val):
        return tx(x, y, val, "xl", t["ink"], weight=700)   # unchanged: quiet
    d = int(val) - old
    return (reel(x, y, val, "xl", t["ink"], "roll", i * DUR["roll_step"], .04, weight=700, was=str(old))
            + tx(x + len(val) * adv(FS["xl"]) + 8, y, f"{d:+d}", "sm", t["neon"]))

def logbook(t, theme, mobile=False):
    W = NARROW if mobile else WIDE
    s = load("stats") or {}
    c = load("contributions")
    if c and "contributions" not in s:
        s["contributions"] = c["total"]
    x0 = 24 if mobile else 28
    stamp = s.get("fetched", "")[:10]
    upd = ""
    if stamp:
        yy, mm, dd = stamp.split("-")
        upd = f"UPDATED {int(dd)} {MONTHS[int(mm) - 1]}"
    body = [tx(x0, 38, "LOGBOOK · LAST 12 MONTHS", "sm", t["neon"], ls="title")]
    if upd and not mobile:
        body.append(tx(W - x0, 38, upd, "xs", t["muted"], anchor="end", ls="label"))
    for i, (lbl, key) in enumerate(METRICS):
        val = s.get(key)
        val = str(val) if isinstance(val, int) else "-"
        if mobile:
            cx, cy = x0 + (i % 2) * 200, 76 + (i // 2) * 66
        else:
            cx, cy = x0 + i * 144, 80
        body.append(tx(cx, cy, lbl, "sm" if mobile else "xs", t["muted"], ls="label")
                    + logbook_value(cx, cy + 38, val, MOTION.get("stats", (None, None))[0], key, i, t))
    y = (76 + 3 * 66 - 6) if mobile else 146
    body.append(f'<line x1="{x0}" y1="{y}" x2="{W-x0}" y2="{y}" stroke="{t["rule"]}"/>')
    basis = "BY CODE SIZE" if s.get("basis") == "bytes" else "BY REPOSITORY"
    body.append(tx(x0, y + 30, f"LANGUAGES · {basis}", "sm" if mobile else "xs", t["muted"], ls="label"))
    mix = lang_mix(s)
    bar_y, bar_w = y + 44, W - 2 * x0
    cx = x0
    body.append(f'<clipPath id="bar"><rect x="{x0}" y="{bar_y}" width="{bar_w}" height="14" rx="{RAD["inner"]}"/></clipPath><g clip-path="url(#bar)">')
    for i, (name, p) in enumerate(mix):
        w = bar_w * p
        body.append(f'<rect x="{cx:.1f}" y="{bar_y}" width="{max(w-2, 1):.1f}" height="14" fill="{t["lang"][i]}"/>')
        cx += w
    body.append("</g>")
    ly = bar_y + 44
    for i, (name, p) in enumerate(mix):
        if mobile:
            lx, lyy = x0 + (i % 2) * 200, ly + (i // 2) * 26
        else:
            lx, lyy = x0 + (i % 3) * 290, ly + (i // 3) * 28
        body.append(f'<rect x="{lx}" y="{lyy-11}" width="12" height="12" rx="2" fill="{t["lang"][i]}"/>'
                    + tx(lx + 20, lyy, f"{name} {p*100:.0f}%", "sm", t["ink"]))
    rows = (len(mix) + (1 if mobile else 2)) // (2 if mobile else 3)
    H = ly + rows * (26 if mobile else 28) + (36 if mobile and upd else 8)
    if mobile and upd:
        body.append(tx(x0, H - 22, upd, "sm", t["muted"], ls="label"))
    frame = f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="{RAD["panel"]}" fill="{t["bg"]}" stroke="{t["edge"]}"/>'
    desc = ("Logbook for the last 12 months: " + ", ".join(f"{lbl.lower()} {s.get(k, 'unknown')}" for lbl, k in METRICS)
            + ". Languages in public repositories, " + basis.lower() + ": "
            + ", ".join(f"{n} {p*100:.0f} percent" for n, p in mix) + ". Refreshed every 6 hours; numbers that changed since the previous refresh roll to their new value and show the change.")
    return doc(W, H, "Logbook: GitHub activity and language mix", desc, frame + "".join(body), reel_css("roll"))

# ============================================================ ATIS (quote)
QUOTES = [  # text, author  (attributions checked against primary sources)
    ("Simplicity is prerequisite for reliability.", "Edsger W. Dijkstra"),
    ("Security is a process, not a product.", "Bruce Schneier"),
    ("Aviate, navigate, communicate.", "pilot's order of priorities"),
    ("Trust, but verify.", "Russian proverb"),
    ("Program testing can be used to show the presence of bugs, but never to show their absence.", "Edsger W. Dijkstra"),
    ("Chi va piano va sano e va lontano.", "Neapolitan and Italian proverb"),
    ("Premature optimization is the root of all evil.", "Donald Knuth"),
    ("Given enough eyeballs, all bugs are shallow.", "Eric S. Raymond"),
]
PHONETIC = ("ALFA BRAVO CHARLIE DELTA ECHO FOXTROT GOLF HOTEL INDIA JULIETT KILO LIMA MIKE NOVEMBER "
            "OSCAR PAPA QUEBEC ROMEO SIERRA TANGO UNIFORM VICTOR WHISKEY XRAY YANKEE ZULU").split()

def atis(t, theme, mobile=False, today=None):
    W = NARROW if mobile else WIDE
    today = today or datetime.now(timezone.utc).date()
    n = today.toordinal()
    text, who = QUOTES[n % len(QUOTES)]
    letter = PHONETIC[n % len(PHONETIC)]
    x0 = 24 if mobile else 28
    lines = wrap(f"“{text}”", 30 if mobile else 66)
    body = [tx(x0, 38, "NAPLES ATIS · INFORMATION " + letter, "sm", t["neon"], ls="title")]
    body += [tx(x0, 78 + 30 * i, s, "lg", t["ink"], cls="s", italic=True) for i, s in enumerate(lines)]
    y = 78 + 30 * len(lines) + 4
    body.append(tx(x0, y, f"— {who}", "sm", t["terra"]))
    H = y + 26
    frame = f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="{RAD["panel"]}" fill="{t["bg"]}" stroke="{t["edge"]}"/>'
    return doc(W, H, f"Naples ATIS, information {letter.title()}: quote of the day",
               f"“{text}” {who}. A new quote and ATIS letter every day.", frame + "".join(body))

# =============================================================== skyline
def changed_weeks(data, weeks):
    """Indexes (into `weeks`) of the weeks whose days differ from the previous fetch, matched by date."""
    prev = MOTION.get("contributions", (None, None))[0]
    if not prev or not prev.get("weeks") or not data.get("from"):
        return set()
    off = len(data["weeks"]) - len(weeks)   # mobile shows the last weeks only
    start = date.fromisoformat(data["from"])
    pstart = date.fromisoformat(prev["from"])
    out = set()
    for i, wk in enumerate(weeks):
        j = (start - pstart).days // 7 + off + i
        old = prev["weeks"][j] if 0 <= j < len(prev["weeks"]) else None
        if old != wk:
            out.add(i)
    return out

def skyline(t, theme, mobile=False):
    W, H = (NARROW, 196) if mobile else (WIDE, 196)
    data = load("contributions") or {"user": "Denis7Kom", "total": 0, "from": "", "to": "", "weeks": [[0] * 7]}
    weeks = data["weeks"][-26:] if mobile else data["weeks"]
    peak = max([c for w in weeks for c in w] + [1])
    WX, WY, DX, DY, TW = 12.0, -1.4, 7.0, 4.0, 12.0
    span = len(weeks) * WX + 7 * DX
    ox, oy = (W - span) / 2, 156
    cols = t["k_cols"]
    faces = {1: (cols[0], cols[1], cols[2]), 2: (cols[3], cols[1], cols[4]),
             3: (cols[3], cols[4], cols[5]), 4: (cols[5], cols[4], cols[6])}
    parts = []
    rise = 1.0 / max(len(weeks), 1)                 # the city rises week by week, oldest first, within REVEAL_END
    for w in range(len(weeks) - 1, -1, -1):        # far weeks first
        gx, gy = ox + w * WX + 7 * DX, oy + w * WY + 7 * DY
        grew = changed_weeks(data, weeks)
        parts.append(f'<g class="rise" style="transform-origin:{gx:.0f}px {gy:.0f}px;animation-delay:{w * rise:.2f}s">'
                     if w in grew else "<g>")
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
        parts.append("</g>")
    x0 = 24 if mobile else 28
    if mobile:
        sub = f"{data['total']} contributions · last 26 weeks"
    else:
        sub = f"{data['user']} · {data['from']} → {data['to']} · {data['total']} contributions"
    desc_sub = f"{data['user']}, {data['from']} to {data['to']}, {data['total']} contributions"
    return doc(W, H, "Contribution skyline",
               f"Isometric view of the public GitHub contribution calendar, {desc_sub}"
               f"{', last 26 weeks shown' if mobile else ''}. Taller columns mean more contributions that day; "
               "weeks that changed since the previous refresh rise again.",
               f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="{RAD["panel"]}" fill="{t["bg"]}" stroke="{t["edge"]}"/>'
               f'<g>{"".join(parts)}</g>'
               + tx(x0, 38, "FLIGHT LOG · CONTRIBUTION SKYLINE", "sm", t["neon"], ls="title")
               + tx(x0, 60, sub, "sm" if mobile else "xs", t["muted"]),
               replay("rise", .45, EASE["naples"], "transform:scaleY(.25)", PHASE["skyline"]))

# ================================================================== checks
def check_type(svg, mobile):
    """Fail if any text in a layout is smaller than that layout's floor."""
    floor = MOBILE_MIN if mobile else FS["xs"]
    sizes = [float(x) for x in re.findall(r'font-size="([\d.]+)"', svg)]
    return [z for z in sizes if z < floor]

def check_motion(name, svg):
    """Enforce the motion budget. Returns (problems, loops)."""
    bad = []
    css = " ".join(re.findall(r"<style>(.*?)</style>", svg, re.S))
    delays = {}
    for cls, d in re.findall(r'class="([\w-]+)"[^>]*?style="[^"]*?animation-delay:([\d.]+)s', svg):
        delays[cls] = max(delays.get(cls, 0), float(d))
    rhythms = set()
    for cls, anim, dur, rest in re.findall(r"\.([\w-]+)\{[^}]*?animation:([\w-]+) ([\d.]+)s([^;}]*)", css):
        dur = float(dur)
        if "infinite" in rest:
            if dur == REPLAY:
                if name not in REPLAY_CARDS:
                    bad.append(f"{name}: .{cls} replays, but only {', '.join(REPLAY_CARDS)} may")
            else:
                rhythms.add(dur)
            continue
        n = re.search(r"\s(\d+)(?:\s|$)", rest)
        end = delays.get(cls, 0) + dur * (int(n.group(1)) if n else 1)
        if end > REVEAL_END + 1e-6:
            bad.append(f"{name}: .{cls} ends at {end:.2f}s > {REVEAL_END}s")
    for tag in re.findall(r"<animate\w*[^>]*>", svg):
        dur = float(re.search(r'dur="([\d.]+)s"', tag).group(1))
        if 'repeatCount="indefinite"' in tag:
            if dur == REPLAY and name in REPLAY_CARDS:
                continue
            rhythms.add(dur)
        elif dur > STORY_END:
            bad.append(f"{name}: SMIL story of {dur:.1f}s > {STORY_END}s")
    if rhythms and name not in LOOP_CARDS:
        bad.append(f"{name}: loops, but only {', '.join(LOOP_CARDS)} may loop")
    beat = max(rhythms, default=0)
    off = [r for r in rhythms if abs(beat / r - round(beat / r)) > 1e-6]
    if off:
        bad.append(f"{name}: loops {sorted(off)} s are not fractions of the {beat:g} s beat")
    kb = len(svg.encode()) / 1024
    if kb > MAX_KB:
        bad.append(f"{name}: {kb:.0f} KB > {MAX_KB} KB")
    return bad, bool(rhythms)

def motion_state():
    """Remember the previous fetch of each data source, so motion can show the change. The state moves
    on only when a source brings a new fetch; re-renders of the same data keep the same delta."""
    f = DATA / "motion.json"
    st = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    for src, ident in (("stats", lambda d: d.get("fetched")), ("metar", lambda d: d.get("fetched")),
                       ("contributions", lambda d: f'{d.get("to")}/{d.get("total")}/{sum(map(sum, d.get("weeks", [])))}')):
        now = load(src)
        if not now:
            continue
        keep = {k: v for k, v in now.items() if k != "languages"}
        rec = st.get(src)
        if not rec:
            rec = {"id": ident(now), "prev": None, "cur": keep}
        elif rec["id"] != ident(now):
            rec = {"id": ident(now), "prev": rec["cur"], "cur": keep}
        st[src] = rec
        MOTION[src] = (rec["prev"], rec["cur"])
    f.write_text(json.dumps(st, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

# ==================================================================== main
PANELS = (("boarding-pass", boarding_pass), ("radar", radar), ("ratings", ratings), ("strips", strip_bay),
          ("radio", radio), ("metar", metar), ("logbook", logbook), ("atis", atis), ("skyline", skyline))

def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    out.mkdir(parents=True, exist_ok=True)
    failures, count, looping = [], 0, set()
    motion_state()
    for theme, t in T.items():
        for fg, bg, need in colour_pairs(t):
            ratio = contrast(fg, bg)
            if ratio < need:
                failures.append(f"{theme}: {fg} on {bg} = {ratio:.2f} < {need}")
        for name, fn in PANELS:
            for mobile in (False, True):
                svg = fn(t, theme, mobile=mobile)
                try:
                    ET.fromstring(svg)
                except ET.ParseError as e:
                    failures.append(f"{name} {theme}: invalid SVG ({e})")
                small = check_type(svg, mobile)
                if small:
                    failures.append(f"{name} {theme} {'mobile' if mobile else 'wide'}: text below the floor {sorted(set(small))}")
                motion, loops = check_motion(name, svg)
                failures += [f"{m} ({theme} {'mobile' if mobile else 'wide'})" for m in dict.fromkeys(motion)]
                if loops:
                    looping.add(name)
                suffix = f"-mobile-{theme}" if mobile else f"-{theme}"
                (out / f"{name}{suffix}.svg").write_text(svg, encoding="utf-8")
                count += 1
    if len(looping) > len(LOOP_CARDS):
        failures.append(f"{len(looping)} cards loop: {sorted(looping)}")
    if failures:
        sys.exit("Design check failed:\n" + "\n".join(failures))
    print(f"wrote {count} SVGs to {out}: contrast passes WCAG AA, type passes the size floor, "
          f"motion fits the budget (looping: {', '.join(sorted(looping))}; max {MAX_KB} KB)")

if __name__ == "__main__":
    main()
