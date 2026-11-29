#!/usr/bin/env python3
"""
Profile README generator.

    python build.py            # rebuild README.md, assets/*.svg, preview.html
    python build.py --check    # build, then list any [PLACEHOLDER] still present

Reads profile.yml. Every visual asset is a self-contained SVG (fonts subset and
embedded, screenshots base64-embedded) because GitHub renders README images
inside <img>, where SVGs cannot load external files or run scripts.
Requirements: Python 3.9+, PyYAML, fonttools, brotli, Pillow, Markdown, Pygments.
"""
from __future__ import annotations
from profile_content import make_header, make_media, make_readme, community_svg

import base64
import html
import io
import json
import math
import random
import re
import sys
from pathlib import Path

import yaml
from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
VENDOR = ROOT / "vendor"

# ─────────────────────────────────────────────────────────────────────────────
# Themes. Every asset reads colours from P (dark surfaces) and LIGHT
# (accents for transparent assets on GitHub light mode). Pick one in profile.yml.
#   hot  primary accent      deep  secondary / wiring     glow  white-hot highlight
#   alt / mid / zest         extra accents for cards and stack panels
# ─────────────────────────────────────────────────────────────────────────────
THEMES = {
    "crimson": {  # red on black, white-hot cores, ember sparks
        "dark": {"bg0": "#060203", "bg1": "#0F0608", "bg2": "#170A0D", "line": "#2C1218", "line2": "#4A1A24",
                 "text": "#FFF2EF", "soft": "#EBCFCB", "muted": "#AD8A8E", "dim": "#76545B",
                 "hot": "#FF2D55", "deep": "#D0143A", "glow": "#FFD9D2", "alt": "#FF7A2F", "mid": "#FF5C8A", "zest": "#FFB03B",
                 "bgA": "#030102", "bgB": "#0D0305", "bgC": "#220509", "grid1": "#1E080D", "grid2": "#330D16", "cmd": "#FFE6E1", "ink": "#1A0005"},
        "light": {"text": "#1A0508", "soft": "#3D1A20", "muted": "#6B4248", "dim": "#A07F84", "line": "#EBD3D6",
                  "hot": "#D10F3A", "deep": "#9E0E27", "glow": "#B0302A", "alt": "#C2501A", "mid": "#C42A5E", "zest": "#A86400"},
        "ramp": ['#D0143A', '#FF2D55', '#FF7A2F', '#FFB03B'],
        "snake": ("#FFD9D2", "#160809,#4A0E1A,#8C1430,#D11E44,#FF2D55", "#D10F3A", "#EBEDF0,#FFC7D1,#FF8AA0,#E8355A,#B00F33"),
    },
    "plasma": {  # neon magenta / violet / cyan on ink, yellow spark
        "dark": {"bg0": "#04030A", "bg1": "#0B0816", "bg2": "#120D22", "line": "#251A3F", "line2": "#3A2862",
                 "text": "#F6F0FF", "soft": "#D6CBF0", "muted": "#9A8BBE", "dim": "#655A8E",
                 "hot": "#FF3DCB", "deep": "#7C4DFF", "glow": "#9AF8FF", "alt": "#22E4FF", "mid": "#C66BFF", "zest": "#FFE14D",
                 "bgA": "#030208", "bgB": "#0B0619", "bgC": "#1C0733", "grid1": "#170F2C", "grid2": "#26174D", "cmd": "#F2E8FF", "ink": "#1A0016"},
        "light": {"text": "#120A24", "soft": "#2E2150", "muted": "#5A4C80", "dim": "#9789B8", "line": "#DDD3F0",
                  "hot": "#C4128F", "deep": "#5A2FD6", "glow": "#0A7F95", "alt": "#087FA0", "mid": "#8A2FCC", "zest": "#8A6A00"},
        "ramp": ['#7C4DFF', '#FF3DCB', '#C66BFF', '#22E4FF'],
        "snake": ("#FFE14D", "#120D22,#3A1A5E,#7C2FA8,#C43DD6,#FF3DCB", "#C4128F", "#EBEDF0,#F3C4F0,#E58AE0,#C43DD6,#8A1F9E"),
    },
    "nebula": {  # deep-space indigo with violet, hot pink, orange and cyan
        "dark": {"bg0": "#05040D", "bg1": "#0C0A1A", "bg2": "#141029", "line": "#241D45", "line2": "#392D6B",
                 "text": "#F7F3FF", "soft": "#D9D0F5", "muted": "#9C92C4", "dim": "#675D92",
                 "hot": "#FF4FD8", "deep": "#6A5CFF", "glow": "#FFE9FB", "alt": "#2EE6FF", "mid": "#FF9F43", "zest": "#B8FF5A",
                 "bgA": "#030209", "bgB": "#0B0820", "bgC": "#1A0B33", "grid1": "#150F2E", "grid2": "#231952", "cmd": "#F5EDFF", "ink": "#1F0019"},
        "light": {"text": "#130C2A", "soft": "#2E2456", "muted": "#5B5185", "dim": "#9A90BE", "line": "#DED6F2",
                  "hot": "#C2189F", "deep": "#4B3BD6", "glow": "#8A3AA8", "alt": "#0A8BA3", "mid": "#B5600A", "zest": "#4E8A0E"},
        "ramp": ["#6A5CFF", "#FF4FD8", "#FF9F43", "#2EE6FF"],
        "snake": ("#2EE6FF", "#141029,#3B1E6E,#7A2A9E,#D23FC2,#FF4FD8", "#C2189F", "#EBEDF0,#F4C6EE,#E98BDD,#C845C0,#7A2A9E"),
    },
    "sunset": {  # synth sunset: violet into magenta, orange and gold, cyan spark
        "dark": {"bg0": "#08040A", "bg1": "#120912", "bg2": "#1B0E1B", "line": "#331A30", "line2": "#522646",
                 "text": "#FFF3EE", "soft": "#F1D3CF", "muted": "#B48E99", "dim": "#7B5866",
                 "hot": "#FF5E3A", "deep": "#FF2E88", "glow": "#FFE6C7", "alt": "#9B5CFF", "mid": "#FFC23D", "zest": "#2BD9FF",
                 "bgA": "#050206", "bgB": "#12060F", "bgC": "#2A0A1A", "grid1": "#1E0B19", "grid2": "#33122B", "cmd": "#FFEDE4", "ink": "#200800"},
        "light": {"text": "#1F0A12", "soft": "#432030", "muted": "#74505E", "dim": "#A8899A", "line": "#F0D9DE",
                  "hot": "#D1401A", "deep": "#C8136A", "glow": "#A8540A", "alt": "#6B34D6", "mid": "#A67800", "zest": "#0A85A3"},
        "ramp": ["#9B5CFF", "#FF2E88", "#FF5E3A", "#FFC23D"],
        "snake": ("#FFC23D", "#1B0E1B,#4F1440,#9E1F6A,#FF2E88,#FF5E3A", "#D1401A", "#EBEDF0,#FFD0C2,#FF9E85,#F0566A,#C8136A"),
    },
    "aurora": {  # polar night with blue, cyan, mint and violet curtains, pink spark
        "dark": {"bg0": "#02070A", "bg1": "#06111A", "bg2": "#0B1A26", "line": "#13303F", "line2": "#1E4A5E",
                 "text": "#ECFFF8", "soft": "#C6EDE2", "muted": "#83AFA6", "dim": "#4F7A74",
                 "hot": "#3DFFB5", "deep": "#4F7BFF", "glow": "#E3FFF5", "alt": "#C86BFF", "mid": "#2BD9FF", "zest": "#FF6FB5",
                 "bgA": "#010406", "bgB": "#041019", "bgC": "#05202A", "grid1": "#0B2230", "grid2": "#113548", "cmd": "#E6FFF6", "ink": "#00190F"},
        "light": {"text": "#04161A", "soft": "#1A3A40", "muted": "#3F6A6E", "dim": "#7FA3A5", "line": "#CFE6E4",
                  "hot": "#08906A", "deep": "#2F55D6", "glow": "#0B7A63", "alt": "#8A34CC", "mid": "#0880A8", "zest": "#C2307A"},
        "ramp": ["#4F7BFF", "#2BD9FF", "#3DFFB5", "#C86BFF"],
        "snake": ("#E3FFF5", "#0B1A26,#0E3B4F,#13707A,#21B597,#3DFFB5", "#08906A", "#EBEDF0,#BFF2E0,#7DE0C2,#2BB896,#08906A"),
    },
    "aurum": {  # obsidian and molten gold, copper wiring, patina-teal second voice
        "dark": {"bg0": "#070604", "bg1": "#100D08", "bg2": "#18130B", "line": "#2B2314", "line2": "#4A3A1E",
                 "text": "#FFF7E8", "soft": "#EADBBF", "muted": "#A99773", "dim": "#7A6B4D",
                 "hot": "#FFB800", "deep": "#C7781A", "glow": "#FFF1C9", "alt": "#3FD8C4", "mid": "#FFD15C", "zest": "#FF7A45",
                 "bgA": "#040302", "bgB": "#0E0A05", "bgC": "#1E1405", "grid1": "#1B150A", "grid2": "#2D2210", "cmd": "#FFF1D6", "ink": "#1A1000"},
        "light": {"text": "#1A1206", "soft": "#3A2C14", "muted": "#6A5530", "dim": "#A08D68", "line": "#EADFC8",
                  "hot": "#A86E00", "deep": "#8F4F0A", "glow": "#9A6A00", "alt": "#0B8A7A", "mid": "#A0740A", "zest": "#B8481A"},
        "ramp": ['#C7781A', '#FFB800', '#FFD15C', '#3FD8C4'],
        "snake": ("#FFF1C9", "#18130B,#4A3410,#8C5F10,#D69410,#FFB800", "#A86E00", "#EBEDF0,#FCE7B0,#F5C96B,#D69410,#8F5A00"),
    },
    "cryo": {  # black-blue lab, electric blue, cyan and ice
        "dark": {"bg0": "#02050C", "bg1": "#060D1A", "bg2": "#0A1628", "line": "#132A4A", "line2": "#1D3E6B",
                 "text": "#EAF6FF", "soft": "#BFD7F2", "muted": "#7E97BC", "dim": "#4C6489",
                 "hot": "#22D3FF", "deep": "#2F7BFF", "glow": "#A8EEFF", "alt": "#7383FF", "mid": "#4FB2FF", "zest": "#3DF2E0",
                 "bgA": "#010309", "bgB": "#040B1A", "bgC": "#03122A", "grid1": "#0E2242", "grid2": "#123060", "cmd": "#DDEEFF", "ink": "#021320"},
        "light": {"text": "#071226", "soft": "#1C3354", "muted": "#3F587D", "dim": "#7C93B5", "line": "#CBD8EA",
                  "hot": "#0384B0", "deep": "#1859D6", "glow": "#17769E", "alt": "#4652D9", "mid": "#1A6FC0", "zest": "#0B8A82"},
        "ramp": ['#2F7BFF', '#22D3FF', '#4FB2FF', '#A8EEFF'],
        "snake": ("#A8EEFF", "#0A1428,#0B2A55,#1257B0,#2F7BFF,#22D3FF", "#1859D6", "#EBEDF0,#BFE3FF,#7CC0FF,#2F7BFF,#1859D6"),
    },
}
P: dict = {}
LIGHT: dict = {}
SNAKE: tuple = ()
RAMP: list = []


def set_theme(name: str) -> None:
    global SNAKE
    t = THEMES[name]
    RAMP[:] = t["ramp"]
    P.clear(); P.update(t["dark"])
    LIGHT.clear(); LIGHT.update(t["light"])
    SNAKE = t["snake"]


THEMES["emerald"] = {'dark': {'bg0': '#041019', 'bg1': '#06111A', 'bg2': '#0B2230', 'line': '#13303F', 'line2': '#1E4A5E', 'text': '#ECFFF8', 'soft': '#C6EDE2', 'muted': '#83AFA6', 'dim': '#4F7A74', 'hot': '#3DFFB5', 'deep': '#4F7BFF', 'glow': '#E3FFF5', 'alt': '#C86BFF', 'mid': '#2BD9FF', 'zest': '#ACF6CF', 'bgA': '#010406', 'bgB': '#041019', 'bgC': '#05202A', 'grid1': '#0B2230', 'grid2': '#113548', 'cmd': '#E6FFF6', 'ink': '#041412'}, 'light': {'text': '#0C2927', 'soft': '#244845', 'muted': '#436C66', 'dim': '#577F78', 'line': '#C6DDD8', 'hot': '#087E5D', 'deep': '#345FC5', 'glow': '#176B53', 'alt': '#7B45B1', 'mid': '#086F88', 'zest': '#267743'}, 'ramp': ['#4F7BFF', '#3DFFB5', '#2BD9FF', '#C86BFF'], 'snake': ['#E3FFF5', '#111827,#0E3B33,#11735D,#1FB893,#3DFFB5', '#087E5D', '#EBEDF0,#B8F0DF,#6FDDBE,#1FB893,#087E5D']}
set_theme("emerald")
ACCENTS = ["hot", "deep", "glow", "alt", "mid", "zest"]

FONT_FILES = {
    "display": ("PRSG7", "space-grotesk-latin-700-normal.woff2", "'Segoe UI', Ubuntu, 'Helvetica Neue', Arial, sans-serif"),
    "body": ("PRSG5", "space-grotesk-latin-500-normal.woff2", "'Segoe UI', Ubuntu, 'Helvetica Neue', Arial, sans-serif"),
    "mono": ("PRJB4", "jetbrains-mono-latin-400-normal.woff2", "'Cascadia Code', 'Fira Code', Consolas, Menlo, monospace"),
    "monob": ("PRJB6", "jetbrains-mono-latin-600-normal.woff2", "'Cascadia Code', 'Fira Code', Consolas, Menlo, monospace"),
}
_font_cache: dict[str, TTFont] = {}


def font(key: str) -> TTFont:
    if key not in _font_cache:
        _font_cache[key] = TTFont(VENDOR / "fonts" / FONT_FILES[key][1])
    return _font_cache[key]


def ff(key: str) -> str:
    """font-family attribute value: embedded face first, then system fallbacks."""
    name, _, fallback = FONT_FILES[key]
    return f"{name}, {fallback}".replace('"', "'")


def tw(text: str, key: str, size: float, ls: float = 0.0) -> float:
    """Measured text width (px) using the real font metrics."""
    f = font(key)
    cmap, hmtx, upm = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
    total = 0
    for ch in text:
        g = cmap.get(ord(ch))
        total += hmtx[g][0] if g else upm * 0.6
    return total * size / upm + ls * len(text)


def fit(text: str, key: str, size: float, max_w: float, ls: float = 0.0) -> str:
    if tw(text, key, size, ls) <= max_w:
        return text
    while text and tw(text + "…", key, size, ls) > max_w:
        text = text[:-1]
    return text.rstrip() + "…"


def wrap(text: str, key: str, size: float, max_w: float, max_lines: int) -> list[str]:
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if tw(trial, key, size) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = fit(lines[-1] + " …", key, size, max_w)
    return lines


def esc(s) -> str:
    return html.escape(str(s), quote=True)


def font_faces(svg_body: str, keys: list[str]) -> str:
    """Subset each font to the characters actually used and embed as woff2."""
    chars = set(html.unescape(" ".join(re.findall(r">([^<]*)<", svg_body))))
    chars |= set("0123456789 .…")
    text = "".join(sorted(chars))
    css = []
    for key in keys:
        name, file, _ = FONT_FILES[key]
        f = TTFont(VENDOR / "fonts" / file)
        opts = subset.Options()
        opts.flavor = "woff2"
        opts.layout_features = ["kern"]
        sub = subset.Subsetter(opts)
        sub.populate(text=text)
        sub.subset(f)
        buf = io.BytesIO()
        f.flavor = "woff2"
        f.save(buf)
        b64 = base64.b64encode(buf.getvalue()).decode()
        css.append(f"@font-face{{font-family:{name};src:url(data:font/woff2;base64,{b64}) format('woff2')}}")
    return "".join(css)


def svg_doc(w: int, h: int, body: str, css: str = "", fonts=("display", "body", "mono", "monob"), title: str = "") -> str:
    faces = font_faces(body, list(fonts)) if fonts else ""
    t = f"<title>{esc(title)}</title>" if title else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" fill="none">{t}<style>{faces}{css}'
        "@media (prefers-reduced-motion: reduce){*{animation:none!important}}</style>"
        f"{body}</svg>\n"
    )


def r1(v: float) -> str:
    return f"{v:.1f}".rstrip("0").rstrip(".")


# ─────────────────────────────────────────────────────────────────────────────
# Glyphs (original stroke icons, 24×24 unless noted)
# ─────────────────────────────────────────────────────────────────────────────
GLYPHS = {
    "about": '<rect x="3" y="5" width="18" height="14" rx="3"/><circle cx="9" cy="11" r="2.3"/><path d="M5.8 16.2c.8-1.7 5.6-1.7 6.4 0M14.5 10h3.5M14.5 13.5h3.5"/>',
    "stack": '<path d="M12 3.5 21 8l-9 4.5L3 8z"/><path d="m3 12 9 4.5 9-4.5"/><path d="m3 16 9 4.5 9-4.5"/>',
    "projects": '<rect x="3.5" y="3.5" width="7" height="7" rx="1.8"/><rect x="13.5" y="3.5" width="7" height="7" rx="1.8"/><rect x="3.5" y="13.5" width="7" height="7" rx="1.8"/><rect x="13.5" y="13.5" width="7" height="7" rx="1.8" fill="currentColor" fill-opacity=".35"/>',
    "activity": '<path d="M4 20V13M9 20V9M14 20v-5M19 20V6"/><path d="m3.5 9.5 5.5-5 5 4 5.5-4.5" stroke-dasharray="2 2.2"/>',
    "ending": '<path d="M3 16c2.5 0 2.5-6 5-6s2.5 6 5 6 2.5-6 5-6"/><circle cx="20" cy="10" r="2"/><path d="M4 20h16" stroke-dasharray="1.5 3"/>',
}
BTN_GLYPHS = {  # 16×16
    "mail": '<rect x="1.5" y="3.2" width="13" height="9.6" rx="2"/><path d="m2.2 4.3 5.8 4.6 5.8-4.6"/>',
    "linkedin": '<rect x="1.5" y="1.5" width="13" height="13" rx="3"/><path d="M5 7.2v4.3M8 11.5V7.2m0 2c0-2.6 3.5-2.6 3.5 0v2.3"/><circle cx="5" cy="4.8" r=".6" fill="currentColor"/>',
    "globe": '<circle cx="8" cy="8" r="6.5"/><ellipse cx="8" cy="8" rx="2.8" ry="6.5"/><path d="M1.5 8h13"/>',
    "github": '<path d="M6 13.5c-3 .9-3-1.5-4.2-1.8M10 15v-2.4c0-.7.1-1.2-.4-1.6 1.8-.2 3.6-.9 3.6-4a3 3 0 0 0-.8-2.1 2.8 2.8 0 0 0-.1-2.1s-.7-.2-2.2.8a7.6 7.6 0 0 0-4 0C4.6 2.6 3.9 2.8 3.9 2.8a2.8 2.8 0 0 0 0 2.1 3 3 0 0 0-.8 2.1c0 3.1 1.8 3.8 3.6 4-.4.4-.5.9-.4 1.6V15"/>',
    "link": '<path d="M6.5 9.5a3 3 0 0 0 4.2 0l2.3-2.3a3 3 0 0 0-4.2-4.2l-.9.9"/><path d="M9.5 6.5a3 3 0 0 0-4.2 0L3 8.8A3 3 0 0 0 7.2 13l.9-.9"/>',
    "file": '<path d="M4 1.5h5l3.5 3.5v9.5H4z"/><path d="M9 1.5V5h3.5M6 8.5h4.5M6 11h4.5"/>',
}
ARROW_NE = '<path d="M1 9 9 1M3 1h6v6"/>'  # 10×10


# ─────────────────────────────────────────────────────────────────────────────
# 1. Header
# ─────────────────────────────────────────────────────────────────────────────
def ease(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def header_svg(cfg):
    return make_header(cfg,ROOT,font_faces,tw,ff)


def typewriter_svg(lines: list[str], theme: str) -> str:
    W, H, size = 900, 46, 18
    pal = P if theme == "dark" else {**P, **LIGHT}
    cw = tw("a", "mono", size)
    lines = [fit("› " + l, "mono", size, W - 40) for l in lines]
    tc, hold, dc, gap = 0.048, 1.9, 0.02, 0.4
    spans = []
    t = 0.0
    for l in lines:
        n = len(l)
        spans.append((t, n))
        t += n * tc + hold + n * dc + gap
    T = t
    b = []
    for i, (l, (t0, n)) in enumerate(zip(lines, spans)):
        x0 = (W - n * cw) / 2
        times, widths = [0.0], [0]
        for k in range(1, n + 1):
            times.append(t0 + k * tc); widths.append(k)
        t1 = t0 + n * tc + hold
        for k in range(n - 1, -1, -1):
            times.append(t1 + (n - k) * dc); widths.append(k)
        kt = ";".join(f"{x / T:.4f}" for x in times)
        wv = ";".join(r1(k * cw) for k in widths)
        xv = ";".join(r1(x0 + k * cw) for k in widths)
        vis_t = [0.0, t0 / T, (t1 + n * dc) / T]
        vis_v = ["0", "1", "0"] if t0 > 0 else ["1", "1", "0"]
        a = f'dur="{T:.2f}s" repeatCount="indefinite" calcMode="discrete"'
        b.append(f'<clipPath id="c{i}"><rect x="{r1(x0)}" y="0" width="0" height="{H}">'
                 f'<animate attributeName="width" values="{wv}" keyTimes="{kt}" {a}/></rect></clipPath>')
        body = esc(l[2:])
        b.append(f'<text x="{r1(x0)}" y="29" font-family="{ff("mono")}" font-size="{size}" fill="{pal["soft"]}" clip-path="url(#c{i})">'
                 f'<tspan fill="{pal["hot"]}">› </tspan>{body}</text>')
        b.append(f'<g opacity="0"><animate attributeName="opacity" values="{";".join(vis_v)}" keyTimes="{";".join(f"{v:.4f}" for v in vis_t)}" {a}/>'
                 f'<rect class="cur" x="{r1(x0)}" y="13" width="2.5" height="21" fill="{pal["hot"]}">'
                 f'<animate attributeName="x" values="{xv}" keyTimes="{kt}" {a}/></rect></g>')
    css = ".cur{animation:blink 1s step-end infinite}@keyframes blink{50%{opacity:0}}"
    return svg_doc(W, H, "".join(b), css, fonts=("mono",), title="Things I build: " + " / ".join(l[2:] for l in lines))


# ─────────────────────────────────────────────────────────────────────────────
# 3. Section dividers
# ─────────────────────────────────────────────────────────────────────────────
def title_svg(num: int, label: str, glyph: str, accent: str, theme: str) -> str:
    W, H, y = 900, 72, 38
    pal = P if theme == "dark" else {**P, **LIGHT}
    col = pal[accent]
    num_s = f"{num:02d}"
    lw = 24 + 12 + tw(num_s, "monob", 13) + 10 + tw(label, "display", 22, 3)
    x0 = (W - lw) / 2
    gap = 26
    left_end, right_start = x0 - gap, x0 + lw + gap
    b = [f'<linearGradient id="gl" gradientUnits="userSpaceOnUse" x1="{r1(left_end)}" x2="60" y1="0" y2="0"><stop offset="0" stop-color="{col}"/><stop offset="1" stop-color="{col}" stop-opacity=".12"/></linearGradient>',
         f'<linearGradient id="gr" gradientUnits="userSpaceOnUse" x1="{r1(right_start)}" x2="840" y1="0" y2="0"><stop offset="0" stop-color="{col}"/><stop offset="1" stop-color="{col}" stop-opacity=".12"/></linearGradient>']
    L1, L2 = left_end - 60, 840 - right_start
    b.append(f'<path d="M{r1(left_end)} {y}H60" stroke="url(#gl)" stroke-width="1.6" stroke-linecap="round" class="draw" style="--l:{r1(L1)}"/>')
    b.append(f'<path d="M{r1(right_start)} {y}H840" stroke="url(#gr)" stroke-width="1.6" stroke-linecap="round" class="draw" style="--l:{r1(L2)}"/>')
    for x in (56, 844):
        b.append(f'<rect x="{x - 3}" y="{y - 3}" width="6" height="6" transform="rotate(45 {x} {y})" fill="{col}" fill-opacity=".5" class="node"/>')
    for k, (xa, xb) in enumerate([(left_end, 60), (right_start, 840)]):
        b.append(f'<circle cy="{y}" r="2.4" fill="{col}" opacity="0">'
                 f'<animate attributeName="cx" values="{r1(xa)};{r1(xb)}" dur="2.8s" begin="{1.6 + k * 0.2}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.1;.8;1" dur="2.8s" begin="{1.6 + k * 0.2}s" repeatCount="indefinite"/></circle>')
    b.append(f'<g class="lab"><g transform="translate({r1(x0)} {y - 12})" stroke="{col}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" color="{col}">{GLYPHS[glyph]}</g>')
    nx = x0 + 36
    b.append(f'<text x="{r1(nx)}" y="{y + 5}" font-family="{ff("monob")}" font-size="13" fill="{col}">{num_s}</text>')
    b.append(f'<text x="{r1(nx + tw(num_s, "monob", 13) + 10)}" y="{y + 8}" font-family="{ff("display")}" font-size="22" letter-spacing="3" fill="{pal["text"]}">{esc(label)}</text></g>')
    css = (".draw{stroke-dasharray:var(--l);stroke-dashoffset:var(--l);animation:draw 1.4s cubic-bezier(.6,0,.2,1) .2s forwards}"
           "@keyframes draw{to{stroke-dashoffset:0}}"
           ".node{opacity:0;animation:pop .4s ease-out 1.4s forwards}@keyframes pop{to{opacity:1}}"
           ".lab{animation:fade .8s ease-out both}@keyframes fade{from{opacity:0}to{opacity:1}}")
    return svg_doc(W, H, "".join(b), css, fonts=("display", "monob"), title=label)


# ─────────────────────────────────────────────────────────────────────────────
# 4. Contact buttons
# ─────────────────────────────────────────────────────────────────────────────
def button_svg(link: dict, primary: bool, accent: str) -> str:
    label = link["label"]
    H = 42
    W = int(18 + 16 + 9 + tw(label, "display", 14.5, 0.3) + 20)
    icon = link.get("icon", "link")
    glyph = BTN_GLYPHS.get(icon)
    icons = _icons()
    if not glyph and icon in icons:
        glyph = f'<g transform="scale(.6667)" fill="currentColor" stroke="none"><path d="{icons[icon]["path"]}"/></g>'
    glyph = glyph or BTN_GLYPHS["link"]
    if primary:
        fill, fg, stroke = P["hot"], P["ink"], P["hot"]
    else:
        fill, fg, stroke = P["bg1"], P["text"], P["line2"]
    ic = P["ink"] if primary else P[accent]
    b = [f'<clipPath id="pill"><rect width="{W}" height="{H}" rx="{H / 2}"/></clipPath>',
         f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="{(H - 1.5) / 2}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>']
    if primary:
        b.append(f'<linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
                 f'<g clip-path="url(#pill)"><rect x="-60" y="0" width="50" height="{H}" fill="url(#sh)" transform="skewX(-20)" class="shine"/></g>')
    b.append(f'<g transform="translate(18 13)" stroke="{ic}" color="{ic}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">{glyph}</g>')
    b.append(f'<text x="{18 + 16 + 9}" y="26.5" font-family="{ff("display")}" font-size="14.5" letter-spacing=".3" fill="{fg}">{esc(label)}</text>')
    css = f".shine{{animation:shine 4.5s ease-in-out infinite}}@keyframes shine{{0%,60%{{transform:skewX(-20deg) translateX(0)}}100%{{transform:skewX(-20deg) translateX({W + 140}px)}}}}"
    return svg_doc(W, H, "".join(b), css, fonts=("display",), title=label)


# ─────────────────────────────────────────────────────────────────────────────
# 5. Tech stack panels
# ─────────────────────────────────────────────────────────────────────────────
_ICONS = None


def _icons():
    global _ICONS
    if _ICONS is None:
        _ICONS = json.loads((VENDOR / "simple-icons.json").read_text(encoding="utf-8"))
    return _ICONS


SHORT = {"Apache Spark": "Spark", "Apache Airflow": "Airflow", "Apache Kafka": "Kafka", "Apache NiFi": "NiFi",
         "Apache Hadoop": "Hadoop", "Apache Flink": "Flink", "GitHub Actions": "Actions", "Hugging Face": "HuggingFace",
         "Google Cloud": "GCP", "Weights & Biases": "W&B", "Visual Studio Code": "VS Code", "scikit-learn": "sklearn"}


def _lum(hexc: str) -> float:
    r, g, bb = (int(hexc[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(bb)


def stack_svg(group: dict) -> str:
    W = 900
    icons = _icons()
    items = group["items"]
    acc = P[group.get("accent", "hot")]
    tile, step, left = 56, 74, 214
    per_row = (W - left - 20) // step
    rows = max(1, math.ceil(len(items) / per_row))
    H = 28 + rows * 90 - 6
    b = [f'<clipPath id="panel"><rect width="{W}" height="{H}" rx="16"/></clipPath>',
         f'<linearGradient id="band" x1="0" x2="1"><stop offset="0" stop-color="{acc}" stop-opacity="0"/><stop offset=".5" stop-color="{acc}" stop-opacity=".07"/><stop offset="1" stop-color="{acc}" stop-opacity="0"/></linearGradient>',
         f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="15.5" fill="{P["bg1"]}" stroke="{P["line"]}" stroke-width="1.5"/>',
         f'<g clip-path="url(#panel)"><rect x="-200" y="0" width="200" height="{H}" fill="url(#band)" class="band"/></g>']
    my = H / 2
    b.append(f'<rect x="26" y="{r1(my - 20)}" width="4" height="40" rx="2" fill="{acc}"/>')
    b.append(f'<text x="42" y="{r1(my - 2)}" font-family="{ff("display")}" font-size="18" fill="{P["text"]}">{esc(fit(group["title"], "display", 18, 150))}</text>')
    b.append(f'<text x="42" y="{r1(my + 17)}" font-family="{ff("mono")}" font-size="11" fill="{P["dim"]}">// {len(items)} tools</text>')
    b.append(f'<path d="M{left - 16} 18V{H - 18}" stroke="{P["line"]}" stroke-dasharray="2 4"/>')
    for i, slug in enumerate(items):
        r_, c_ = divmod(i, per_row)
        x = left + c_ * step
        y = 18 + r_ * 90
        info = icons.get(slug)
        b.append(f'<g class="tile" style="animation-delay:{0.1 + i * 0.06:.2f}s">')
        b.append(f'<rect x="{x}" y="{y}" width="{tile}" height="{tile}" rx="13" fill="{P["bg2"]}" stroke="{P["line"]}"/>')
        if info:
            col = "#" + info["hex"]
            if _lum(info["hex"]) < 0.06:
                col = P["text"]
            sc = 28 / 24
            b.append(f'<path d="{info["path"]}" fill="{col}" transform="translate({x + 14} {y + 14}) scale({sc:.4f})"/>')
            name = SHORT.get(info["title"], info["title"])
        else:
            name = slug
            mono = re.sub(r"[^A-Za-z0-9]", "", slug)[:2].upper() or "?"
            b.append(f'<text x="{x + tile / 2}" y="{y + 35}" text-anchor="middle" font-family="{ff("display")}" font-size="19" fill="{acc}">{esc(mono)}</text>')
        b.append(f'<text x="{x + tile / 2}" y="{y + tile + 16}" text-anchor="middle" font-family="{ff("mono")}" font-size="10" fill="{P["muted"]}">{esc(fit(name, "mono", 10, step - 6))}</text></g>')
    css = (".tile{animation:rise .6s cubic-bezier(.2,.7,.2,1) both}"
           "@keyframes rise{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}"
           f".band{{animation:band 7s ease-in-out infinite}}@keyframes band{{0%{{transform:translateX(0)}}60%,100%{{transform:translateX({W + 400}px)}}}}")
    return svg_doc(W, H, "".join(b), css, fonts=("display", "mono"), title=group["title"] + ": " + ", ".join(items))


# ─────────────────────────────────────────────────────────────────────────────
# 6. Project cards (+ media slot)
# ─────────────────────────────────────────────────────────────────────────────
def card_svg(p: dict, idx: int) -> str:
    W = 480
    media = p.get("media")
    acc = P[p.get("accent", ACCENTS[idx % len(ACCENTS)])]
    has_media = bool(media)
    H = 350 if has_media else 216
    off = 0 if has_media else -164
    b = [f'<clipPath id="cardc"><rect width="{W}" height="{H}" rx="16"/></clipPath>',
         f'<radialGradient id="cg" cx="1" cy="1" r="1"><stop offset="0" stop-color="{acc}" stop-opacity=".16"/><stop offset=".6" stop-color="{acc}" stop-opacity="0"/></radialGradient>',
         f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="15.5" fill="{P["bg1"]}"/>',
         f'<rect width="{W}" height="{H}" fill="url(#cg)" clip-path="url(#cardc)"/>',
         f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="15.5" stroke="{P["line"]}" stroke-width="1.5"/>']
    per = 2 * (W + H) - 27.5
    for wdt, op in ((4, 0.18), (1.6, 0.95)):
        b.append(f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="15.5" stroke="{acc}" stroke-opacity="{op}" stroke-width="{wdt}" '
                 f'stroke-linecap="round" stroke-dasharray="70 {r1(per - 70)}" class="orbit" style="--p:{r1(per)};animation-delay:-{idx * 1.3:.1f}s"/>')
    if has_media:
        b.append(_media(media, acc, idx))
    ty = 212 + off
    b.append(f'<rect x="24" y="{ty - 17}" width="4" height="22" rx="2" fill="{acc}"/>')
    b.append(f'<text x="38" y="{ty}" font-family="{ff("display")}" font-size="20" fill="{P["text"]}">{esc(fit(p["title"], "display", 20, 345))}</text>')
    action = p.get("action", "repo")
    rw = tw(action, "monob", 12)
    b.append(f'<text x="{r1(456 - 16 - rw)}" y="{ty - 2}" font-family="{ff("monob")}" font-size="12" fill="{acc}">{esc(action)}</text>'
             f'<g transform="translate(446 {ty - 12})" stroke="{acc}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{ARROW_NE}</g>')
    lines = wrap(p.get("description", ""), "body", 14.5, 432, 3)
    b.append(f'<text font-family="{ff("body")}" font-size="14.5" fill="{P["muted"]}">'
             + "".join(f'<tspan x="24" y="{ty + 26 + k * 20}">{esc(l)}</tspan>' for k, l in enumerate(lines)) + "</text>")
    x = 24
    yt = ty + 88
    for tag in p.get("tags", [])[:5]:
        w = tw(tag, "monob", 11) + 20
        if x + w > 456:
            break
        b.append(f'<rect x="{r1(x)}" y="{yt}" width="{r1(w)}" height="24" rx="12" fill="{acc}" fill-opacity=".1" stroke="{acc}" stroke-opacity=".4"/>'
                 f'<text x="{r1(x + w / 2)}" y="{yt + 16}" text-anchor="middle" font-family="{ff("monob")}" font-size="11" fill="{acc}">{esc(tag)}</text>')
        x += w + 8
    css = (".orbit{animation:orbit 8s linear infinite}@keyframes orbit{to{stroke-dashoffset:calc(var(--p) * -1)}}"
           ".pk{animation:none}.tl{opacity:0}"
           ".dash{animation:dash 12s linear infinite}@keyframes dash{to{stroke-dashoffset:-120}}"
           "@media (prefers-reduced-motion: reduce){.tl{opacity:1}}")
    css += getattr(card_svg, "_extra_css", "")
    card_svg._extra_css = ""
    return svg_doc(W, H, "".join(b), css, title=f'{p["title"]} — {p.get("description", "")}')


def _media(m: dict, acc: str, idx: int) -> str:
    X, Y, MW, MH = 16, 16, 448, 162
    kind = m.get("type", "slot")
    b = [f'<clipPath id="mc"><rect x="{X}" y="{Y}" width="{MW}" height="{MH}" rx="10"/></clipPath>',
         f'<pattern id="mg" width="16" height="16" patternUnits="userSpaceOnUse"><circle cx="8" cy="8" r=".8" fill="#1F2B45"/></pattern>',
         f'<rect x="{X}" y="{Y}" width="{MW}" height="{MH}" rx="10" fill="{P["bg0"]}"/>',
         f'<g clip-path="url(#mc)">']
    if kind == "image":
        src = ROOT / m["src"]
        if src.exists():
            mime = {"png": "png", "jpg": "jpeg", "jpeg": "jpeg", "gif": "gif", "webp": "webp", "svg": "svg+xml"}[src.suffix.lower().lstrip(".")]
            data = base64.b64encode(src.read_bytes()).decode()
            b.append(f'<image x="{X}" y="{Y}" width="{MW}" height="{MH}" preserveAspectRatio="xMidYMid slice" href="data:image/{mime};base64,{data}"/>')
        else:
            kind = "slot"
            m = {**m, "missing": m["src"]}
    if kind == "diagram":
        b.append(f'<rect x="{X}" y="{Y}" width="{MW}" height="{MH}" fill="url(#mg)"/>')
        b.append(_diagram(m.get("nodes", []), acc, X, Y, MW, MH))
    elif kind == "terminal":
        b.append(_terminal(m.get("lines", []), acc, X, Y, MW, MH))
    elif kind == "slot":
        b.append(f'<rect x="{X}" y="{Y}" width="{MW}" height="{MH}" fill="url(#mg)"/>')
        b.append(f'<rect x="{X + 8}" y="{Y + 8}" width="{MW - 16}" height="{MH - 16}" rx="8" stroke="{acc}" stroke-opacity=".55" stroke-dasharray="6 6" class="dash"/>')
        cx, cy = X + MW / 2, Y + 58
        b.append(f'<g transform="translate({cx - 16} {cy - 13})" stroke="{acc}" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round">'
                 '<rect x="0" y="0" width="32" height="26" rx="4"/><circle cx="10" cy="9" r="3"/><path d="m2 23 9-9 6 6 4-4 9 8"/></g>')
        msg = "media slot · screenshot · demo GIF · diagram"
        sub = f"file not found: {m['missing']}" if m.get("missing") else "set  media:  for this project in profile.yml"
        b.append(f'<text x="{cx}" y="{Y + 104}" text-anchor="middle" font-family="{ff("monob")}" font-size="11.5" fill="{P["soft"]}">{esc(msg)}</text>')
        b.append(f'<text x="{cx}" y="{Y + 124}" text-anchor="middle" font-family="{ff("mono")}" font-size="10.5" fill="{P["dim"]}">{esc(sub)}</text>')
    b.append("</g>")
    b.append(f'<rect x="{X + .5}" y="{Y + .5}" width="{MW - 1}" height="{MH - 1}" rx="9.5" stroke="#ffffff" stroke-opacity=".07"/>')
    cap = m.get("caption")
    if cap and kind != "slot":
        cw = tw(cap, "mono", 9.5) + 14
        b.append(f'<rect x="{r1(X + MW - cw - 8)}" y="{Y + MH - 26}" width="{r1(cw)}" height="18" rx="9" fill="{P["bg0"]}" fill-opacity=".8" stroke="{P["line"]}"/>'
                 f'<text x="{r1(X + MW - 8 - cw / 2)}" y="{Y + MH - 13.5}" text-anchor="middle" font-family="{ff("mono")}" font-size="9.5" fill="{P["muted"]}">{esc(cap)}</text>')
    return "".join(b)


def _diagram(nodes, acc, X, Y, MW, MH) -> str:
    nodes = [n if isinstance(n, str) else n.get("label", "") for n in nodes][:6] or ["A", "B", "C"]
    n = len(nodes)
    gap = 20
    bw = min(86, (MW - 36 - gap * (n - 1)) / n)
    total = n * bw + (n - 1) * gap
    x0 = X + (MW - total) / 2
    cy = Y + 72
    bh = 36
    b = []
    period = 0.55 * n + 1.2
    for i, lab in enumerate(nodes):
        x = x0 + i * (bw + gap)
        edge = i in (0, n - 1)
        st = acc if edge else P["line2"]
        b.append(f'<rect x="{r1(x)}" y="{cy - bh / 2}" width="{r1(bw)}" height="{bh}" rx="8" fill="{P["bg1"]}" stroke="{st}" stroke-opacity="{1 if edge else .9}"/>')
        b.append(f'<rect x="{r1(x)}" y="{cy - bh / 2}" width="{r1(bw)}" height="{bh}" rx="8" stroke="{acc}" stroke-width="1.6" opacity="0">'
                 f'<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;{(i * .55) / period:.3f};{(i * .55 + .2) / period:.3f};{(i * .55 + .7) / period:.3f};1" dur="{period:.2f}s" repeatCount="indefinite"/></rect>')
        b.append(f'<text x="{r1(x + bw / 2)}" y="{cy + 4}" text-anchor="middle" font-family="{ff("monob")}" font-size="10.5" fill="{P["text"] if edge else P["soft"]}">{esc(fit(lab, "monob", 10.5, bw - 8))}</text>')
        b.append(f'<text x="{r1(x + bw / 2)}" y="{cy + bh / 2 + 18}" text-anchor="middle" font-family="{ff("mono")}" font-size="9" fill="{P["dim"]}">{i + 1:02d}</text>')
        if i < n - 1:
            xa, xb = x + bw + 3, x + bw + gap - 3
            b.append(f'<path d="M{r1(xa)} {cy}H{r1(xb)}" stroke="{P["line2"]}" stroke-width="1.2"/><path d="M{r1(xb - 4)} {cy - 3}l4 3-4 3" stroke="{P["line2"]}" stroke-width="1.2"/>')
            t0 = (i * .55 + .2) / period
            t1 = ((i + 1) * .55) / period
            b.append(f'<circle cy="{cy}" r="2.6" fill="{acc}" opacity="0">'
                     f'<animate attributeName="cx" values="{r1(xa)};{r1(xa)};{r1(xb)};{r1(xb)}" keyTimes="0;{t0:.3f};{t1:.3f};1" dur="{period:.2f}s" repeatCount="indefinite"/>'
                     f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;{t0:.3f};{t0 + .01:.3f};{t1 - .01:.3f};{t1:.3f};1" dur="{period:.2f}s" repeatCount="indefinite"/></circle>')
    return "".join(b)


def _terminal(lines, acc, X, Y, MW, MH) -> str:
    lines = lines[:7]
    b = [f'<rect x="{X}" y="{Y}" width="{MW}" height="22" fill="{P["bg2"]}"/>',
         f'<path d="M{X} {Y + 22}h{MW}" stroke="{P["line"]}"/>']
    for j, c in enumerate(["deep", "mid", "hot"]):
        b.append(f'<circle cx="{X + 14 + j * 13}" cy="{Y + 11}" r="3.6" fill="{P[c]}" fill-opacity=".8"/>')
    b.append(f'<text x="{X + MW / 2}" y="{Y + 15}" text-anchor="middle" font-family="{ff("mono")}" font-size="9.5" fill="{P["dim"]}">bash — demo</text>')
    n = len(lines)
    step, hold = 0.7, 3.2
    T = n * step + hold
    kf = []
    for i, l in enumerate(lines):
        y = Y + 42 + i * 17
        t_in = i * step / T * 100
        cmd = l.startswith("$")
        body = fit(l[1:].lstrip() if cmd else l, "mono", 11, MW - 46)
        cls = f"tl l{i}"
        kf.append(f".l{i}{{animation:l{i} {T:.1f}s steps(1) infinite}}@keyframes l{i}{{0%{{opacity:0}}{t_in:.1f}%{{opacity:1}}96%{{opacity:1}}100%{{opacity:0}}}}")
        if cmd:
            b.append(f'<text class="{cls}" x="{X + 14}" y="{y}" font-family="{ff("mono")}" font-size="11" fill="{P["text"]}"><tspan fill="{acc}">$ </tspan>{esc(body)}</text>')
        else:
            b.append(f'<text class="{cls}" x="{X + 14}" y="{y}" font-family="{ff("mono")}" font-size="11" fill="{P["muted"]}">{esc(body)}</text>')
    card_svg._extra_css = "".join(kf)
    return "".join(b)


# ─────────────────────────────────────────────────────────────────────────────
# Sample media (placeholder screenshots so the template shows the image slot)
# ─────────────────────────────────────────────────────────────────────────────
SECTIONS = [("about", "ABOUT ME", "about", "hot"), ("stack", "TECH STACK", "stack", "mid"),
            ("projects", "FEATURED PROJECTS", "projects", "deep"), ("activity", "ACTIVITY", "activity", "alt")]


def picture(base: str, width: str, alt: str) -> str:
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="{base}-dark.svg"/>'
            f'<source media="(prefers-color-scheme: light)" srcset="{base}-light.svg"/>'
            f'<img src="{base}-dark.svg" width="{width}" alt="{esc(alt)}"/></picture>')


def stats_urls(user: str) -> dict:
    c = {k: P[k].lstrip("#") for k in P}
    q = f"hide_border=true&bg_color={c['bg1']}&title_color={c['hot']}&icon_color={c['glow']}&text_color={c['soft']}"
    return {
        "stats": f"https://github-readme-stats.vercel.app/api?username={user}&show_icons=true&count_private=true&include_all_commits=true&hide_rank=true&disable_animations=true&{q}",
        "langs": f"https://github-readme-stats.vercel.app/api/top-langs/?username={user}&layout=compact&langs_count=8&hide=jupyter%20notebook&disable_animations=true&{q}",
        "streak": f"https://streak-stats.demolab.com?user={user}&hide_border=true&background={c['bg1']}&ring={c['hot']}&fire={c['glow']}&currStreakLabel={c['hot']}&sideLabels={c['mid']}&currStreakNum={c['text']}&sideNums={c['text']}&dates={c['muted']}&stroke={c['line']}",
        "snake_dark": f"https://raw.githubusercontent.com/{user}/{user}/output/snake-dark.svg",
        "snake_light": f"https://raw.githubusercontent.com/{user}/{user}/output/snake-light.svg",
    }


def readme(cfg: dict, n_titles: dict) -> str:
    h = cfg["header"]
    user = cfg["github_username"]
    u = stats_urls(user)
    o = ["<!-- ════════════════════════════════════════════════════════════════════",
         "  GENERATED by build.py from profile.yml — edit profile.yml, then rebuild.",
         "  ════════════════════════════════════════════════════════════════════ -->", "",
         '<div align="center">',
         f'  <img src="assets/header.svg" width="100%" alt="{esc(h["name"])} — {esc(h["role"])}"/>',
         "  <br/><br/>",
         "  " + picture("assets/typewriter", "82%", "Things I build: " + " / ".join(cfg["typewriter"])),
         "  <br/><br/>"]
    btns = []
    for i, l in enumerate(cfg.get("links", [])):
        btns.append(f'<a href="{esc(l["url"])}"><img src="assets/buttons/button-{i + 1}.svg" height="42" alt="{esc(l["label"])}"/></a>')
    o += ["  " + "&nbsp;\n  ".join(btns), "</div>", "", "<br/>", ""]

    # about
    o += [f'<div align="center">{picture("assets/titles/about", "100%", "About me")}</div>', ""]
    o += [f"- {bl}" for bl in cfg["about"]["bullets"]]
    code = cfg["about"]["code"]
    keys = list(code["fields"].keys())
    pad = max(len(k) for k in keys)
    o += ["", "```python", f"class {code['class_name']}:"]
    for k in keys:
        v = code["fields"][k]
        vs = json.dumps(v, ensure_ascii=False)
        o.append(f"    {k.ljust(pad)} = {vs}")
    o += ["```", "", "<br/>", ""]

    # stack
    o += [f'<div align="center">{picture("assets/titles/stack", "100%", "Tech stack")}</div>', "", '<div align="center">']
    for i, g in enumerate(cfg["stack"]):
        o.append(f'  <img src="assets/stack/stack-{i + 1}.svg" width="100%" alt="{esc(g["title"])}: {esc(", ".join(g["items"]))}"/>')
    o += ["</div>", "", "<br/>", ""]

    # projects
    o += [f'<div align="center">{picture("assets/titles/projects", "100%", "Featured projects")}</div>', ""]
    projs = cfg["projects"]
    for r in range(0, len(projs), 2):
        o.append('<p align="center">')
        for i in range(r, min(r + 2, len(projs))):
            p = projs[i]
            o.append(f'  <a href="{esc(p["repo"])}"><img src="assets/cards/card-{i + 1}.svg" width="49%" alt="{esc(p["title"])} — {esc(p.get("description", ""))}"/></a>')
        o.append("</p>")
    o.append("")
    more = cfg.get("more_projects") or []
    if more:
        o += ["<details>", '<summary align="center"><b>More projects</b></summary>', "<br/>", "",
              '<table align="center">', "  <tr><th>Project</th><th>What it does</th><th>Stack</th></tr>"]
        for m in more:
            o.append(f'  <tr><td><a href="{esc(m["url"])}">{esc(m["name"])}</a></td><td>{esc(m["what"])}</td><td>{esc(m["stack"])}</td></tr>')
        o += ["</table>", "", "</details>", ""]
    o += ["<br/>", ""]

    # activity
    a = cfg.get("activity", {})
    o += [f'<div align="center">{picture("assets/titles/activity", "100%", "Activity")}</div>', "", '<div align="center">']
    if a.get("stats", True):
        o.append(f'  <img height="165" src="{esc(u["stats"])}" alt="GitHub stats"/>')
    if a.get("top_languages", True):
        o.append(f'  <img height="165" src="{esc(u["langs"])}" alt="Top languages"/>')
    if a.get("streak", True):
        o += ["  <br/>", f'  <img src="{esc(u["streak"])}" alt="Contribution streak"/>']
    o += ["</div>", "", "<br/>", ""]

    e = cfg.get("ending", {})
    o += [f'<div align="center">{picture("assets/titles/ending", "100%", e.get("title", "One more thing"))}</div>', ""]
    if e.get("snake", True):
        o += ['<div align="center">', "  <picture>",
              f'    <source media="(prefers-color-scheme: dark)" srcset="{esc(u["snake_dark"])}"/>',
              f'    <source media="(prefers-color-scheme: light)" srcset="{esc(u["snake_light"])}"/>',
              f'    <img src="{esc(u["snake_dark"])}" width="100%" alt="Contribution graph snake"/>',
              "  </picture>", "</div>", ""]
    if e.get("caption"):
        o += [f'<p align="center"><sub>{esc(e["caption"])}</sub></p>', ""]
    o += ["<br/>", f'<p align="center"><sub>{esc(cfg.get("footer", ""))}</sub></p>', ""]
    return "\n".join(o)


def preview_html(cfg: dict, md_text: str, inline: bool = False) -> str:
    import markdown
    from pygments.formatters import HtmlFormatter
    body = markdown.markdown(md_text, extensions=["markdown.extensions.fenced_code", "markdown.extensions.codehilite", "markdown.extensions.tables"],
                             extension_configs={"markdown.extensions.codehilite": {"guess_lang": False, "css_class": "highlight"}})
    if inline:
        def to_data(m):
            path = ROOT / m.group(2)
            if not path.exists():
                return m.group(0)
            data = base64.b64encode(path.read_bytes()).decode()
            mime = "image/svg+xml" if path.suffix == ".svg" else "image/png"
            return f'{m.group(1)}="data:{mime};base64,{data}"'
        body = re.sub(r'(src|srcset)="(assets/[^"]+)"', to_data, body)
    dark_css = HtmlFormatter(style="github-dark").get_style_defs(".theme-dark .highlight")
    light_css = HtmlFormatter(style="default").get_style_defs(".theme-light .highlight")
    user = cfg["github_username"]
    name = cfg["header"]["name"]
    tpl = (ROOT / "preview.template.html").read_text(encoding="utf-8")
    return (tpl.replace("{{BODY}}", body).replace("{{PYG}}", dark_css + light_css)
            .replace("{{USER}}", esc(user)).replace("{{NAME}}", esc(name)))


# ─────────────────────────────────────────────────────────────────────────────
def main():
    cfg = yaml.safe_load((ROOT / "profile.yml").read_text(encoding="utf-8"))
    theme_name = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--theme=")), cfg.get("theme", "crimson"))
    set_theme(theme_name)
    anim_arg = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--animation=")), None)
    if anim_arg:
        cfg["header"]["animation"] = anim_arg
    for sub in ("titles", "buttons", "stack", "cards", "media"):
        (ASSETS / sub).mkdir(parents=True, exist_ok=True)
    for old in list((ASSETS / "cards").glob("card-*.svg")) + list((ASSETS / "stack").glob("stack-*.svg")) + list((ASSETS / "buttons").glob("button-*.svg")):
        old.unlink()
    for old in (ASSETS / "media").glob("sample-*.png"):
        old.unlink()                            # samples follow the theme
    make_media(cfg, ROOT, P, ff, svg_doc)

    w = lambda path, s: (ASSETS / path).write_text(s, encoding="utf-8")
    w("header.svg", header_svg(cfg))
    w("community.svg", community_svg(cfg,ROOT,P,ff,svg_doc))
    for theme in ("dark", "light"):
        w(f"typewriter-{theme}.svg", typewriter_svg(cfg["typewriter"], theme))
        for i, (key, label, glyph, acc) in enumerate(SECTIONS, 1):
            w(f"titles/{key}-{theme}.svg", title_svg(i, label, glyph, acc, theme))
        w(f"titles/ending-{theme}.svg", title_svg(5, cfg.get("ending", {}).get("title", "ONE MORE THING"), "ending", "zest", theme))
    btn_acc = ["hot", "mid", "glow", "alt", "zest"]
    for i, l in enumerate(cfg.get("links", [])):
        w(f"buttons/button-{i + 1}.svg", button_svg(l, i == 0, btn_acc[i % 5]))
    for i, g in enumerate(cfg["stack"]):
        w(f"stack/stack-{i + 1}.svg", stack_svg(g))
    for i, p in enumerate(cfg["projects"]):
        w(f"cards/card-{i + 1}.svg", card_svg(p, i))

    md = make_readme(cfg, picture, stats_urls)
    (ROOT / "README.md").write_text(md, encoding="utf-8")
    (ROOT / "preview.html").write_text(preview_html(cfg, md), encoding="utf-8")
    (ROOT / "preview-standalone.html").write_text(preview_html(cfg, md, inline=True), encoding="utf-8")

    sizes = sorted(((p.stat().st_size, p.relative_to(ROOT)) for p in ASSETS.rglob("*.svg")), reverse=True)
    print(f"✓ theme {theme_name}: built README.md, preview.html and {len(sizes)} SVGs (largest: {sizes[0][1]} {sizes[0][0] // 1024} KB)")
    if "--check" in sys.argv:
        src = "\n".join(l.split(" #")[0] for l in (ROOT / "profile.yml").read_text(encoding="utf-8").splitlines() if not l.lstrip().startswith("#"))
        left = sorted(set(re.findall(r"\[[A-Z][^\]\n]{1,40}\]|YOUR-GITHUB-USERNAME", src)))
        print(f"{len(left)} placeholder(s) still in profile.yml:" if left else "No placeholders left.")
        for x in left:
            print("  ·", x)


if __name__ == "__main__":
    main()
