#!/usr/bin/env python3
"""Regenerate the skills card and the contact buttons of the profile README.

    python3 assets/make-skills.py          # standard library only

Writes assets/skills.svg, assets/skills-mobile.svg and assets/links/*.svg, then
stamps README.md with their hashes and refreshes the card's alt text.

Why these are files in the repo and not shields.io badges: GitHub fetches every
external image through its own proxy, and the proxy gives up after about four
seconds. With 71 badges on the page, 16 or 17 of them came back as "504 Error
Fetching Resource" on every visit. A file in the repo has nothing to time out.

To add a skill, put its logo in assets/logos/<name>.svg, add ("Label", "name")
to GROUPS below and run the script. Any viewBox works; the logo is scaled to fit.
Sources and licences of the logos: assets/logos/CREDITS.md.
"""

import hashlib
import os
import re
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
LOGOS = os.path.join(HERE, "logos")
README = os.path.join(HERE, os.pardir, "README.md")

GROUPS = [
    ("Languages", [
        ("C", "c"), ("Embedded C", "embedded-c"), ("C++", "cplusplus"),
        ("Python", "python"), ("Assembly", "assembly"), ("Bash", "bash"),
        ("Verilog", "verilog"), ("MATLAB", "matlab"),
    ]),
    ("MCUs & RTOS", [
        ("STM32", "st"), ("ARM Cortex-M", "arm"), ("AVR", "avr"),
        ("ATmega32", "atmega"), ("PIC", "pic"), ("ESP32", "espressif"),
        ("FreeRTOS", "freertos"),
    ]),
    ("Automotive", [
        ("AUTOSAR", "autosar"), ("CAN", "can"), ("LIN", "lin"),
        ("DSRC / V2X", "v2x"),
    ]),
    ("Interfaces", [
        ("UART", "uart"), ("SPI", "spi"), ("I2C", "i2c"), ("Ethernet", "ethernet"),
    ]),
    ("PCB Design", [
        ("KiCad", "kicad"), ("Schematic Capture", "schematic"),
        ("PCB Layout & Routing", "pcb"), ("Component Selection", "component"),
        ("ERC / DRC", "erc"), ("Gerber / Drill / BOM", "gerber"),
        ("Proteus", "proteus"),
    ]),
    ("Embedded Linux", [
        ("Linux Kernel", "linux"), ("Device Drivers", "driver"),
        ("Yocto", "yocto"), ("Buildroot", "buildroot"), ("QEMU", "qemu"),
        ("systemd", "service"), ("Raspberry Pi", "raspberrypi"),
    ]),
    ("Toolchain", [
        ("GNU", "gnu"), ("GCC", "gcc"), ("arm-none-eabi-gcc", "arm"),
        ("avr-gcc", "gcc"), ("XC8", "compiler"), ("GDB", "gdb"), ("Make", "make"),
    ]),
    ("IDEs", [
        ("STM32CubeIDE", "cubeide"), ("MPLAB X", "mplab"),
        ("Atmel Studio", "atmel"), ("Keil µVision", "keil"),
        ("VS Code", "vscode"), ("Eclipse", "eclipse"),
    ]),
    ("Debug & Test", [
        ("JTAG / SWD", "jtag"), ("Logic Analyzer", "logic"),
        ("Oscilloscope", "scope"), ("Unit Testing", "test"),
    ]),
    ("OS & DevOps", [
        ("Linux", "linux"), ("Fedora", "fedora"), ("Ubuntu", "ubuntu"),
        ("zsh", "zsh"), ("Git", "git"), ("GitHub", "github"),
        ("Docker", "docker"), ("Ansible", "ansible"), ("Markdown", "markdown"),
    ]),
]

LINKS = [
    ("Portfolio", "portfolio"), ("Blog", "blog"), ("LinkedIn", "linkedin"),
    ("WhatsApp", "whatsapp"), ("Facebook", "facebook"), ("Gmail", "gmail"),
]

# Same stack and card styling as make-banner.py. Every face in it is close to
# 0.6em per character; textLength pins the rest, so a chip fits its label even
# where the browser forces a different font.
MONO = ("ui-monospace,'SF Mono','JetBrains Mono','Fira Code',"
        "'DejaVu Sans Mono',Menlo,Consolas,monospace")
ADVANCE = 0.6

WIDE = dict(out="skills.svg", W=900, bar=34, pad=26, top=22, label_w=142,
            fs=12, key=12.5, h=30, icon=16, gap=6, line=8, group=11, stacked=False)
NARROW = dict(out="skills-mobile.svg", W=440, bar=32, pad=20, top=20, label_w=0,
              fs=12.5, key=13.5, h=32, icon=17, gap=7, line=7, group=14, stacked=True)


# ------------------------------------------------------------------- logos
def load_logo(name, cache={}):
    """(viewBox, width / height, inner markup) of assets/logos/<name>.svg."""
    if name not in cache:
        with open(os.path.join(LOGOS, f"{name}.svg"), encoding="utf-8") as fh:
            svg = fh.read()
        box = re.search(r'viewBox="([^"]+)"', svg).group(1)
        w, h = map(float, box.split()[2:])
        inner = re.search(r"<svg[^>]*>(.*)</svg>", svg, re.S).group(1).strip()
        cache[name] = box, w / h, inner
    return cache[name]


def symbols(names):
    """Each logo once, however many chips use it."""
    return "\n    ".join(
        f'<symbol id="{n}" viewBox="{load_logo(n)[0]}">{load_logo(n)[2]}</symbol>'
        for n in dict.fromkeys(names))


def logo_size(name, size):
    """Fit into a box `size` tall and 1.35 as wide, so wordmarks stay legible."""
    ratio = load_logo(name)[1]
    w = min(size * ratio, size * 1.35)
    return w, w / ratio


# ------------------------------------------------------------------- chips
def chip_width(label, name, L):
    return 9 + logo_size(name, L["icon"])[0] + 6 + len(label) * L["fs"] * ADVANCE + 9


def chip(label, name, x, y, L):
    w, h = chip_width(label, name, L), L["h"]
    iw, ih = logo_size(name, L["icon"])
    text = len(label) * L["fs"] * ADVANCE
    return (f'<rect class="chip" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h}" rx="8"/>'
            f'<use href="#{name}" x="{x + 9:.1f}" y="{y + (h - ih) / 2:.1f}" '
            f'width="{iw:.1f}" height="{ih:.1f}"/>'
            f'<text class="t" x="{x + 15 + iw:.1f}" y="{y + h / 2 + L["fs"] * 0.35:.1f}" '
            f'textLength="{text:.1f}">{escape(label)}</text>')


def wrap(items, room, L):
    """Break a group into as few rows as fit, without stranding a chip.

    Filling greedily leaves one chip alone on the last row. This tries every
    break point for the same number of rows, keeps the upper rows as full as it
    can, and only accepts a last row of one when there is no other way.
    """
    size = [chip_width(label, name, L) for label, name in items]

    def span(a, b):
        return sum(size[a:b]) + L["gap"] * (b - a - 1)

    def cost(a, b):
        if b < len(items):
            return (room - span(a, b)) ** 2
        return 0 if a == 0 or b - a > 1 else room ** 2

    best = [(0, 0, [])]                        # (rows, cost, rows so far)
    for b in range(1, len(items) + 1):
        best.append(min(
            (best[a][0] + 1, best[a][1] + cost(a, b), best[a][2] + [items[a:b]])
            for a in range(b) if span(a, b) <= room))
    return best[-1][2]


def skills_svg(L):
    W, pad, h = L["W"], L["pad"], L["h"]
    left = pad + L["label_w"]
    right = W - pad
    y = L["bar"] + L["top"]
    body = []
    for i, (title, items) in enumerate(GROUPS):
        if i:                                            # hairline between groups
            y += L["group"]
            body.append(f'<line class="rl" x1="{pad}" y1="{y:.1f}" x2="{right}" y2="{y:.1f}"/>')
            y += L["group"]
        end = pad + (len(title) + 1) * L["key"] * 0.62
        if L["stacked"]:
            y += 4
            body.append(f'<text class="k" x="{pad}" y="{y + 5:.1f}">{escape(title)}:</text>')
            y += 18
        else:
            mid = y + h / 2
            body.append(f'<text class="k" x="{pad}" y="{mid + 4.4:.1f}">{escape(title)}:</text>')
            body.append(f'<line class="ld" x1="{end + 6:.1f}" y1="{mid:.1f}" '
                        f'x2="{left - 12}" y2="{mid:.1f}"/>')
        for n, row in enumerate(wrap(items, right - left, L)):
            y += (h + L["line"]) if n else 0
            x = left
            for label, name in row:
                body.append(chip(label, name, x, y, L))
                x += chip_width(label, name, L) + L["gap"]
        y += h
    H = round(y + L["top"])
    bar = L["bar"]
    rows = "\n    ".join(body)
    used = [name for _, items in GROUPS for _, name in items]

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"
     viewBox="0 0 {W} {H}" role="img" aria-label="Skills and tools">
  <title>Skills and tools</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#0d1117"/><stop offset="1" stop-color="#161b22"/>
    </linearGradient>
    <linearGradient id="edge" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#8b949e"/><stop offset="0.48" stop-color="#58a6ff"/>
      <stop offset="1" stop-color="#8b949e"/>
    </linearGradient>
    {symbols(used)}
  </defs>
  <style>
    text  {{ font-family: {MONO}; white-space: pre; }}
    .bar  {{ font-size: 10.5px; fill: #8b949e; }}
    .k    {{ font-size: {L["key"]}px; fill: #58a6ff; font-weight: 600; }}
    .t    {{ font-size: {L["fs"]}px; fill: #dbe2ea; }}
    .chip {{ fill: #1b222c; stroke: #323b47; }}
    .rl   {{ stroke: #262d37; }}
    .ld   {{ stroke: #3d4855; stroke-dasharray: 1.5 3.5; stroke-linecap: round; }}
  </style>

  <rect width="{W}" height="{H}" rx="18" fill="url(#bg)"/>
  <path d="M3 {bar}V19a16 16 0 0 1 16-16H{W - 19}a16 16 0 0 1 16 16V{bar}Z" fill="#161b22"/>
  <line class="rl" x1="3" y1="{bar}" x2="{W - 3}" y2="{bar}"/>
  <circle cx="24" cy="{bar / 2 + 1.5:g}" r="4.5" fill="#58a6ff" opacity="0.88"/>
  <circle cx="42" cy="{bar / 2 + 1.5:g}" r="4.5" fill="#8b949e" opacity="0.70"/>
  <circle cx="60" cy="{bar / 2 + 1.5:g}" r="4.5" fill="#8b949e" opacity="0.78"/>
  <text class="bar" x="{W / 2:g}" y="{bar / 2 + 5:g}" text-anchor="middle">shehawey@embedded  ~  %  ./skills --all<tspan fill="#58a6ff"> &#9608;</tspan></text>
    {rows}
  <rect x="3" y="3" width="{W - 6}" height="{H - 6}" rx="16" fill="none"
        stroke="url(#edge)" stroke-width="2" opacity="0.76"/>
</svg>
'''


# ----------------------------------------------------------------- buttons
def link_svg(label, name):
    fs, h, size = 13, 36, 17
    iw, ih = logo_size(name, size)
    text = len(label) * fs * ADVANCE
    w = round(13 + iw + 8 + text + 14)
    box, _, inner = load_logo(name)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">'
            f'<title>{escape(label)}</title>'
            f'<rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="9" '
            f'fill="#161b22" stroke="#3a4552" stroke-width="1.5"/>'
            f'<svg x="13" y="{(h - ih) / 2:.1f}" width="{iw:.1f}" height="{ih:.1f}" '
            f'viewBox="{box}">{inner}</svg>'
            f'<text x="{21 + iw:.1f}" y="{h / 2 + fs * 0.35:.1f}" textLength="{text:.1f}" '
            f'font-family="{MONO}" font-size="{fs}" font-weight="500" fill="#e6edf3">'
            f'{escape(label)}</text></svg>\n')


def alt_text():
    return "Skills and tools. " + " ".join(
        f'{title}: {", ".join(label for label, _ in items)}.' for title, items in GROUPS)


def main():
    files = {L["out"]: skills_svg(L) for L in (WIDE, NARROW)}
    files.update({f"links/{name}.svg": link_svg(label, name) for label, name in LINKS})
    os.makedirs(os.path.join(HERE, "links"), exist_ok=True)

    with open(README, encoding="utf-8") as fh:
        readme = fh.read()
    for name, svg in files.items():
        with open(os.path.join(HERE, name), "w", encoding="utf-8") as fh:
            fh.write(svg)
        # GitHub caches README images by URL, so each reference carries a hash.
        digest = hashlib.sha256(svg.encode()).hexdigest()[:10]
        readme, hits = re.subn(rf'(assets/{re.escape(name)})(\?v=[0-9a-f]+)?"',
                               rf'\1?v={digest}"', readme)
        print(f"wrote {name}  ({len(svg) / 1024:.1f} KB)"
              + ("" if hits else "  -- not referenced in README.md"))
    alt = escape(alt_text(), {'"': "&quot;"})
    readme = re.sub(r'(<img src="assets/skills\.svg[^>]*\balt=")[^"]*"',
                    lambda m: m.group(1) + alt + '"', readme)
    with open(README, "w", encoding="utf-8") as fh:
        fh.write(readme)


if __name__ == "__main__":
    main()
