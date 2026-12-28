"""What every generated picture shares: palette, type, the terminal window, README stamps.

Standard library only. Four rules the other scripts lean on:

* An SVG shrinks as a whole and its text shrinks with it, and GitHub's README column is
  not the window: 846px on a full desktop window, 575px on half a 1920 screen, 398px on
  a 768px tablet (the sidebar sits beside it), 308px on a phone. So the big cards come in
  three sizes, and the <source> rules in README.md pick the one that stays readable.
* Every label carries textLength, so a browser that forces its own font cannot push text
  out of its box.
* An SVG used as an image is repainted whole on every animated frame. Motion is stepped
  wherever the eye does not mind, and off under prefers-reduced-motion.
* README.md names every picture by its raw.githubusercontent.com address. A relative path
  ends up there too, but through a redirect on github.com that costs a first visit up to
  half a second per picture.
"""

import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.request
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
LOGOS = os.path.join(HERE, "logos")
README = os.path.join(HERE, os.pardir, "README.md")

MONO = ("ui-monospace,'SF Mono','JetBrains Mono','Fira Code',"
        "'DejaVu Sans Mono',Menlo,Consolas,monospace")
ADVANCE = 0.6                       # em per character; textLength pins the rest

BLUE, GREEN, RED, ORANGE = "#58a6ff", "#3fb950", "#ff6a69", "#f0883e"
YELLOW, PURPLE, TEAL, PINK = "#e3b341", "#bc8cff", "#39c5cf", "#f778ba"
WHITE, TEXT, DIM, FAINT = "#f0f6fc", "#dbe2ea", "#8b949e", "#5d6877"
PANEL, LINE = "#1b222c", "#2b3440"


def num(v):
    return f"{v:.1f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


def width(s, size):
    return len(s) * size * ADVANCE


def text(x, y, s, size=12, fill=TEXT, anchor="start", weight=None, attrs=""):
    return (f'<text x="{num(float(x))}" y="{num(float(y))}" font-size="{num(float(size))}" fill="{fill}"'
            + (f' text-anchor="{anchor}"' if anchor != "start" else "")
            + (f' font-weight="{weight}"' if weight else "")
            + f' textLength="{num(width(s, size))}"{attrs}>{escape(s)}</text>')


def keyframes(name, total, stops):
    """@keyframes from (second, css) pairs, so a timeline reads in seconds."""
    body = "".join(f"{num(100 * t / total)}%{{{css}}}" for t, css in stops)
    return f"@keyframes {name}{{{body}}}"


def blink(name, total, spans, on="opacity:1", off="opacity:0"):
    """Keyframes for something that is `on` during each (from, to) span. Use with step-end."""
    stops, last = [(0, off)], 0
    for a, b in spans:
        stops = [s for s in stops if s[0] != a] + [(a, on)]
        if b < total:
            stops.append((b, off))
        last = b
    stops.append((total, on if last >= total else off))
    return keyframes(name, total, stops)


def window(w, h, command, body, defs="", css=""):
    """The terminal window every card sits in, same frame as the banner."""
    bar = 34 if w > 400 else 32
    size = 10.5 if w > 400 else 9.8
    cx = w / 2 if w > 400 else w / 2 + 18
    title = f"{'shehawey@embedded  ~' if w > 400 else '~'}  %  {command}"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0d1117"/><stop offset="1" stop-color="#161b22"/></linearGradient>
    <linearGradient id="edge" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8b949e"/><stop offset=".48" stop-color="#58a6ff"/><stop offset="1" stop-color="#8b949e"/></linearGradient>
    {defs}
  </defs>
  <style>text{{font-family:{MONO};font-variant-ligatures:none;white-space:pre}}{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
  <rect width="{w}" height="{h}" rx="18" fill="url(#bg)"/>
  <path d="M3 {bar}V19a16 16 0 0 1 16-16H{w - 19}a16 16 0 0 1 16 16V{bar}Z" fill="#161b22"/>
  <path d="M3 {bar}H{w - 3}" stroke="#262d37"/>
  <g fill="#8b949e"><circle cx="24" cy="{num(bar / 2 + 1.5)}" r="4.5" fill="#58a6ff" opacity=".88"/><circle cx="42" cy="{num(bar / 2 + 1.5)}" r="4.5" opacity=".7"/><circle cx="60" cy="{num(bar / 2 + 1.5)}" r="4.5" opacity=".78"/></g>
  {text(cx, bar / 2 + 5, title, size, DIM, "middle")}
  <rect x="{num(cx + width(title, size) / 2 + 5)}" y="{num(bar / 2 - 4.5)}" width="6" height="12" fill="#58a6ff"/>
  {body}
  <rect x="3" y="3" width="{w - 6}" height="{h - 6}" rx="16" fill="none" stroke="url(#edge)" stroke-width="2" opacity=".76"/>
</svg>
'''


# ------------------------------------------------------------------- logos
def load_logo(name, cache={}):
    """(viewBox, width / height, inner markup) of assets/logos/<name>.svg."""
    if name not in cache:
        with open(os.path.join(LOGOS, f"{name}.svg"), encoding="utf-8") as fh:
            svg = fh.read()
        box = re.search(r'viewBox="([^"]+)"', svg).group(1)
        w, h = map(float, box.split()[2:])
        cache[name] = box, w / h, re.search(r"<svg[^>]*>(.*)</svg>", svg, re.S).group(1).strip()
    return cache[name]


def symbols(names):
    """Each logo once, however often it is used."""
    return "\n    ".join(f'<symbol id="{n}" viewBox="{load_logo(n)[0]}">{load_logo(n)[2]}</symbol>'
                         for n in dict.fromkeys(names))


def logo_size(name, size, stretch=1.35):
    """Fit into a box `size` tall and `stretch` as wide, so wordmarks stay legible."""
    ratio = load_logo(name)[1]
    w = min(size * ratio, size * stretch)
    return w, w / ratio


# ------------------------------------------------------------------ GitHub
def graphql(query, **variables):
    """Ask GitHub's API, with GITHUB_TOKEN or else a logged-in `gh`."""
    token = os.environ.get("GITHUB_TOKEN") or subprocess.run(
        ["gh", "auth", "token"], capture_output=True, text=True, check=True).stdout.strip()
    request = urllib.request.Request(
        "https://api.github.com/graphql", json.dumps({"query": query, "variables": variables}).encode(),
        {"Authorization": f"bearer {token}", "User-Agent": "profile-readme"})
    with urllib.request.urlopen(request, timeout=30) as reply:
        body = json.load(reply)
    if body.get("errors"):
        sys.exit(f"GitHub said no: {body['errors'][0]['message']}")
    return body["data"]


def write(folder, files):
    """Files README.md does not stamp, because they are redrawn every day."""
    os.makedirs(folder, exist_ok=True)
    for name, svg in files.items():
        with open(os.path.join(folder, name), "w", encoding="utf-8") as fh:
            fh.write(svg)
        print(f"wrote {folder}/{name}  ({len(svg.encode()) / 1024:.1f} KB)")


# ------------------------------------------------------------------ README
def fill(name, body):
    """Put body between <!-- name:start --> and <!-- name:end -->. True if that changed README.md."""
    start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
    with open(README, encoding="utf-8") as fh:
        old = fh.read()
    new = re.sub(f"{re.escape(start)}.*?{re.escape(end)}", lambda _: f"{start}\n{body}\n{end}", old, flags=re.S)
    if new != old:
        with open(README, "w", encoding="utf-8") as fh:
            fh.write(new)
    return new != old


def save(files, alt=None):
    """Write the files, stamp README.md with their hashes, refresh alt texts and heights.

    Browsers and GitHub's servers cache a picture by its URL, so every reference carries
    ?v=<hash>. The username comes from data.py, so a fork points at its own pictures. A
    <source> with a width and a height holds the picture's place while it loads.
    """
    from data import LOGIN                          # data.py imports this file
    repo = f"https://raw.githubusercontent.com/{LOGIN}/{LOGIN}/"
    with open(README, encoding="utf-8") as fh:
        readme = re.sub(r'https://raw\.githubusercontent\.com/[^/"]+/[^/"]+/', repo, fh.read())
    for name, svg in files.items():
        path = os.path.join(HERE, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(svg)
        digest = hashlib.sha256(svg.encode()).hexdigest()[:10]
        readme, hits = re.subn(rf'"[^"]*\bassets/{re.escape(name)}(\?v=[0-9a-f]+)?"',
                               f'"{repo}main/assets/{name}?v={digest}"', readme)
        w, h = map(float, re.search(r'<svg[^>]* width="([\d.]+)" height="([\d.]+)"', svg).groups())
        readme = re.sub(rf'(<source [^>]*\bassets/{re.escape(name)}\b[^>]* width="(\d+)" height=")\d+',
                        lambda m: m.group(1) + str(round(int(m.group(2)) * h / w)), readme)
        print(f"wrote {name}  ({len(svg.encode()) / 1024:.1f} KB)"
              + ("" if hits else "  -- not referenced in README.md"))
    for name, words in (alt or {}).items():
        words = escape(words, {'"': "&quot;"})
        readme = re.sub(rf'(<img src="[^"]*\bassets/{re.escape(name)}[^>]*\balt=")[^"]*"',
                        lambda m: m.group(1) + words + '"', readme)
    with open(README, "w", encoding="utf-8") as fh:
        fh.write(readme)
