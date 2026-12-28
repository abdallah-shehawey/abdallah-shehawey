#!/usr/bin/env python3
"""A 20x4 character LCD, the first display on every AVR bench, showing the numbers from data.py.

    python3 assets/make-lcd.py

Each character is five columns of the classic 5x7 font, bit 0 at the top. The star is the
one custom character, and like on the real part it costs a slot in CGRAM.
"""

from data import SCREENS
from kit import blink, num, save

FONT = dict(zip(" !\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ", (
    "0000000000 00005F0000 0007000700 147F147F14 242A7F2A12 2313086462 3649562050 0008070300 001C224100 0041221C00 2A1C7F1C2A 08083E0808 "
    "0080703000 0808080808 0000606000 2010080402 3E5149453E 00427F4000 7249494946 2141494D33 1814127F10 2745454539 3C4A494931 4121110907 "
    "3649494936 464949291E 0000140000 0040340000 0008142241 1414141414 0041221408 0201590906 3E415D594E 7C1211127C 7F49494936 3E41414122 "
    "7F4141413E 7F49494941 7F09090901 3E41415173 7F0808087F 00417F4100 2040413F01 7F08142241 7F40404040 7F021C027F 7F0408107F 3E4141413E "
    "7F09090906 3E4151215E 7F09192946 2649494932 03017F0103 3F4040403F 1F2040201F 3F4038403F 6314081463 0304780403 6159494D43").split()))
FONT.update(zip("abcdefghijklmnopqrstuvwxyz", (
    "2054547840 7F28444438 3844444428 384444287F 3854545418 00087E0902 18A4A49C78 7F08040478 00447D4000 2040403D00 7F10284400 00417F4000 7C04780478 "
    "7C08040478 3844444438 FC18242418 18242418FC 7C08040408 4854545424 04043F4424 3C4040207C 1C2040201C 3C4030403C 4428102844 4C9090907C 4464544C44").split()))
FONT["*"] = "245C3F5C24"                                        # CGRAM: a five-pointed star

DOT, W, H = 3.72, 540, 258
SX, SY = (W - 119 * DOT) / 2, 70                                 # first dot of the first character


def glyph(c):
    columns = bytes.fromhex(FONT[c])
    return "".join(f"M{x} {y}h.86v.86h-.86z" for x, bits in enumerate(columns) for y in range(8) if bits >> y & 1)


def main():
    used = sorted({c for _, lines in SCREENS for line in lines for c in line} - {" "})
    ids = {c: f"g{i}" for i, c in enumerate(used)}
    total = sum(s for s, _ in SCREENS)
    css, screens, t = "", [], 0
    for n, (seconds, lines) in enumerate(SCREENS):
        cells = "".join(f'<use href="#{ids[c]}" x="{i * 6}" y="{r * 9}"/>' for r, line in enumerate(lines) for i, c in enumerate(line) if c != " ")
        assert len(lines) <= 4 and all(len(line) <= 20 for line in lines), "the display is 20x4"
        end = lines[-1]
        cursor = f'<rect class="cur" x="{len(end) * 6}" y="{(len(lines) - 1) * 9}" width="4.86" height="7.86"/>' if len(end) < 20 else ""
        css += f".s{n}{{opacity:{int(n == 1)};animation:s{n} {total}s infinite step-end}}" + blink(f"s{n}", total, [(t + .15, t + seconds)])
        screens.append(f'<g class="s{n}">{cells}{cursor}</g>')
        t += seconds
    css += ".cur{animation:cur 1s infinite step-end}" + blink("cur", 1, [(0, .5)])
    idle = "".join(f"M{num(SX + c * 6 * DOT)} {num(SY + r * 9 * DOT)}h{num(4.86 * DOT)}v{num(7.86 * DOT)}h{num(-4.86 * DOT)}z" for r in range(4) for c in range(20))
    pads = "".join(f'<circle cx="{56 + i * 18}" cy="19" r="5"/>' for i in range(16))
    holes = "".join(f'<circle cx="{x}" cy="{y}" r="9" fill="#c9a227"/><circle cx="{x}" cy="{y}" r="5.4" fill="#0d1117"/>' for x in (20, W - 20) for y in (19, H - 16))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">
  <defs>
    <linearGradient id="pcb" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0f4a33"/><stop offset="1" stop-color="#0a3224"/></linearGradient>
    <linearGradient id="bezel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#23272d"/><stop offset=".08" stop-color="#0d0f12"/><stop offset="1" stop-color="#15181c"/></linearGradient>
    <radialGradient id="light" cx=".5" cy=".45" r=".75"><stop offset="0" stop-color="#2f6bff"/><stop offset=".6" stop-color="#1c4fe0"/><stop offset="1" stop-color="#1438ab"/></radialGradient>
    {"".join(f'<path id="{ids[c]}" d="{glyph(c)}"/>' for c in used)}
  </defs>
  <style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="10" fill="url(#pcb)" stroke="#1f7a54" stroke-width="2"/>
  <path d="M56 19v18M74 19v18M92 19v18M{W - 150} 12h90M{W - 150} 20h90M{W - 150} 28h60M50 {H - 14}h150M{W - 190} {H - 14}h140" fill="none" stroke="#1a6244" stroke-width="3"/>
  <g fill="#0d1117" stroke="#e3b341" stroke-width="3.4">{pads}</g>{holes}
  <rect x="12" y="38" width="{W - 24}" height="{H - 68}" rx="7" fill="url(#bezel)" stroke="#05070a"/>
  <rect x="{num(SX - 16)}" y="{SY - 13}" width="{num(119 * DOT + 32)}" height="{num(35 * DOT + 26)}" rx="4" fill="url(#light)" stroke="#0a1c5c" stroke-width="2"/>
  <path d="{idle}" fill="#0b2a8c" fill-opacity=".32"/>
  <g transform="translate({num(SX)} {SY}) scale({DOT})" fill="#eef4ff">{"".join(screens)}</g>
</svg>
'''
    words = " ".join(f"Screen {n}: " + "; ".join(" ".join(line.split()) for line in lines if len(line) > 1).replace("*", "-star") + "."
                     for n, (_, lines) in enumerate(SCREENS, 1))
    save({"lcd.svg": svg}, {"lcd.svg": f"A 20x4 character LCD. {words}".replace("!;", "!").replace("..", ".").replace(":;", ":")})


if __name__ == "__main__":
    main()
