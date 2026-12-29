"""The look of my portfolio (abdallahshehawey.vercel.app) for the project pictures.

The drawings in assets/art are the ones the site shows, already moving by themselves. They
come from the site's repo and are not edited here:

    npm run readme-art -- <this repo>/assets/art v2x-live stm32-cots rtos-avr ...

This file puts the site's card around them. A picture in a README may not load anything,
so the site's two fonts travel inside each file, cut down to the letters used here.
"""

import base64
import json
import os
import re

from kit import HERE, escape, num

BACK, CARD, BOX, LINE = "#0c0e12", "#15181e", "#21252c", "#2b303b"      # hsl values of the site
INK, DIM, SOFT, TEAL, GREEN = "#f1f3f5", "#7b899d", "#b9bfc8", "#26d9d9", "#2eb873"

FONTS, ART = os.path.join(HERE, "fonts"), os.path.join(HERE, "art")
with open(os.path.join(FONTS, "poetsen-one.json"), encoding="utf-8") as fh:
    ADVANCE = json.load(fh)

# lucide.dev, the site's icons, on a 24 x 24 grid
ICONS = {
    "graduation": '<path d="M21.42 10.922a1 1 0 0 0-.019-1.838L12.83 5.18a2 2 0 0 0-1.66 0L2.6 9.08a1 1 0 0 0 0 1.832l8.57 3.908a2 2 0 0 0 1.66 0zM22 10v6M6 12.5V16a6 3 0 0 0 12 0v-3.5"/>',
    "award": '<path d="m15.477 12.89 1.515 8.526a.5.5 0 0 1-.81.47l-3.58-2.687a1 1 0 0 0-1.197 0l-3.586 2.686a.5.5 0 0 1-.81-.469l1.514-8.526"/><circle cx="12" cy="8" r="6"/>',
    "github": '<path d="M15 22v-4a4.8 4.8 0 0 0-1-3.5c3 0 6-2 6-5.5.08-1.25-.27-2.48-1-3.5.28-1.15.28-2.35 0-3.5 0 0-1 0-3 1.5-2.64-.5-5.36-.5-8 0C6 2 5 2 5 2c-.3 1.15-.3 2.35 0 3.5A5.403 5.403 0 0 0 4 9c0 3.5 3 5.5 6 5.5-.39.49-.68 1.05-.85 1.65-.17.6-.22 1.23-.15 1.85v4M9 18c-4.51 2-5-2-7-2"/>',
    "terminal": '<path d="m4 17 6-6-6-6M12 19h8"/>',
    "package": '<path d="M11 21.73a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73zM12 22V12M3.29 7 12 12l8.71-5M7.5 4.27l9 5.15"/>',
}


# ---------------------------------------------------------------- lettering
def measure(s, size):
    return sum(ADVANCE.get(c, .6) for c in s) * size


def label(x, y, s, size=13, fill=INK, anchor="start"):
    """Text in the site's font. textLength holds its place if another font steps in."""
    return (f'<text class="n" x="{num(float(x))}" y="{num(float(y))}" font-size="{num(float(size))}" fill="{fill}"'
            + (f' text-anchor="{anchor}"' if anchor != "start" else "")
            + f' textLength="{num(measure(s, size))}">{escape(s)}</text>')


def wrap(s, size, width):
    lines = [""]
    for word in s.split():
        longer = f"{lines[-1]} {word}".strip()
        if measure(longer, size) <= width:
            lines[-1] = longer
        else:
            lines.append(word)
    return lines


# ------------------------------------------------------------------- pieces
def icon(name, x, y, size, colour=TEAL):
    """A logo of assets/art/logos or an icon from ICONS, in a square whose corner is x, y."""
    if name in ICONS:
        return (f'<svg x="{num(float(x))}" y="{num(float(y))}" width="{num(float(size))}" height="{num(float(size))}" viewBox="0 0 24 24" fill="none" stroke="{colour}" '
                f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>')
    with open(os.path.join(ART, "logos", f"{name}.svg"), encoding="utf-8") as fh:
        box, body = re.search(r'viewBox="([^"]+)"[^>]*>(.*)</svg>', fh.read(), re.S).groups()
    return f'<svg x="{num(float(x))}" y="{num(float(y))}" width="{num(float(size))}" height="{num(float(size))}" viewBox="{box}">{body.strip()}</svg>'


def pill(x, y, words, logo=None, size=11, height=22, pad=10, ink="#e2e6ea", fill=BOX, edge=None):
    """A rounded tag. Returns its markup and its width."""
    mark = size + 2.5 if logo else 0
    w = pad * 2 + measure(words, size) + (mark + 5 if logo else 0)
    glass = f' fill-opacity=".1" stroke="{edge}" stroke-opacity=".35"' if edge else ""
    return (f'<rect x="{num(float(x))}" y="{num(float(y))}" width="{num(w)}" height="{height}" rx="{num(height / 2)}" fill="{fill}"{glass}/>'
            + (icon(logo, x + pad, y + (height - mark) / 2, mark, ink if edge else TEAL) if logo else "")
            + label(x + pad + (mark + 5 if logo else 0), y + height / 2 + size * .35, words, size, ink)), w


def tags(x, y, width, items, size=11, height=22, gap=6):
    """Tags in rows. Returns their markup and the y under the last row."""
    out, at = [], x
    for words, logo in items:
        w = pill(0, 0, words, logo, size, height)[1]
        if at > x and at + w > x + width:
            at, y = x, y + height + gap
        out.append(pill(at, y, words, logo, size, height)[0])
        at += w + gap
    return "".join(out), y + height


def drawing(name, x, y, width):
    """A drawing of the site, `width` wide. Returns its markup and its height."""
    with open(os.path.join(ART, f"{name}.svg"), encoding="utf-8") as fh:
        svg = fh.read().strip()
    w, h = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg).groups())
    height = width * h / w
    return svg.replace("<svg ", f'<svg x="{num(float(x))}" y="{num(float(y))}" width="{num(float(width))}" height="{num(height)}" ', 1), height


def card(w, h, title, body, defs=""):
    """The site's card: dark glass, a teal edge, a soft light in two corners."""
    fonts = ""
    for family, name in (("Poetsen One", "poetsen-one"), ("JetBrains Mono", "jetbrains-mono")):
        with open(os.path.join(FONTS, f"{name}.woff2"), "rb") as fh:
            data = base64.b64encode(fh.read()).decode()
        fonts += f"@font-face{{font-family:'{family}';src:url(data:font/woff2;base64,{data}) format('woff2')}}"
    h = round(h)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">
  <title>{escape(title)}</title>
  <defs>
    <linearGradient id="ink" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{TEAL}"/><stop offset="1" stop-color="{GREEN}"/></linearGradient>
    <radialGradient id="teal"><stop offset="0" stop-color="{TEAL}" stop-opacity=".16"/><stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></radialGradient>
    <radialGradient id="green"><stop offset="0" stop-color="{GREEN}" stop-opacity=".16"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/></radialGradient>
    <clipPath id="card"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="15"/></clipPath>{defs}
  </defs>
  <style>{fonts}</style>
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="15" fill="{CARD}"/>
  <g clip-path="url(#card)"><circle cx="{w - 40}" cy="30" r="230" fill="url(#teal)"/><circle cx="40" cy="{h - 30}" r="230" fill="url(#green)"/>
  {body}</g>
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="15" fill="none" stroke="{TEAL}" stroke-opacity=".38" stroke-width="1.5"/>
</svg>
'''
