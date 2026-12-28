#!/usr/bin/env python3
"""My skills as a chip: an LQFP72 where the column is wide, the same part in a DIP where it is not.

    python3 assets/make-pinout.py

The pins come from PINS and GROUPS in data.py. The big card is drawn decapped, with the die
showing and a bond wire to every pin, and the groups light up one after the other.
"""

from kit import (ADVANCE, BLUE, DIM, FAINT, GREEN, LINE, TEXT, WHITE, escape, keyframes, logo_size,
                 num, save, symbols, text, width, window)
from data import COLOURS, FUNCTION, GROUPS, PINS, SHORT

SKILLS = dict(GROUPS)
GREY = "#8b949e"


def pinout():
    """[(pin number, label, logo or None, group or None)] and the sides they sit on."""
    n, sides = 0, []
    for side in PINS:
        row = []
        for entry in side:
            for label, logo in SKILLS.get(entry, [(entry, None)]):
                n += 1
                row.append((n, label, logo, entry if entry in SKILLS else None))
        sides.append(row)
    return sides


SIDES = pinout()
COUNT = sum(map(len, SIDES))


def tag(label, logo, group, out, fs, h, short=False, lead=6, foot=18, turned=False):
    """One pin with its label, drawn from the package edge at (0, 0) towards x = out * infinity."""
    c = COLOURS.get(group, GREY)
    name = SHORT.get(label, label) if short else label
    note = FUNCTION.get(label) if not logo else None
    iw, ih = logo_size(logo, fs + 3.4, 1.02 if turned else 1.35) if logo else (0, 0)
    pad, gap = (5, 4) if short else (7, 5)
    tw = width(name, fs)
    nw = width(note, fs - 1.5) + 6 if note else 0
    gap = gap if logo else 0
    w = pad + iw + gap + tw + nw + pad
    x0 = foot + lead                                     # near edge of the pill
    left = x0 if out > 0 else -x0 - w
    parts = [f'<use href="#pin" transform="scale({out},1)"/>',
             f'<path d="M{out * foot} 0H{num(out * x0)}" stroke="{c}" stroke-opacity=".7"/>',
             f'<rect x="{num(left)}" y="{num(-h / 2)}" width="{num(w)}" height="{h}" rx="{num(h / 3.2)}" '
             f'fill="{c}" fill-opacity=".12" stroke="{c}" stroke-opacity=".5"/>']
    ix = x0 + pad if out > 0 else -x0 - pad - iw
    tx = x0 + pad + iw + gap if out > 0 else -x0 - pad - iw - gap - tw
    if logo:
        parts.append(("icon", logo, ix, iw, ih))
    parts.append(text(tx, fs * 0.35, name, fs, TEXT if logo else "#aab4c0"))
    if note:
        parts.append(text(tx + tw + 6 if out > 0 else tx - nw, fs * 0.33, note, fs - 1.5, FAINT,
                          attrs=' font-style="italic"'))
    return parts, x0 + w


def draw(parts, turn=0):
    """Join a tag, keeping its logo upright when the whole tag is turned."""
    out = []
    for p in parts:
        if isinstance(p, str):
            out.append(p)
            continue
        _, logo, ix, iw, ih = p
        cx = ix + iw / 2
        spin = f' transform="rotate({-turn} {num(cx)} 0)"' if turn else ""
        out.append(f'<use href="#{logo}" x="{num(ix)}" y="{num(-ih / 2)}" width="{num(iw)}" height="{num(ih)}"{spin}/>')
    return "".join(out)


def runs(side):
    """(group, first index, last index) for each group on a side."""
    out = []
    for i, (_, _, _, group) in enumerate(side):
        if group and out and out[-1][0] == group:
            out[-1][2] = i
        elif group:
            out.append([group, i, i])
    return out


PIN = ('<linearGradient id="metal" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#5a6470"/>'
       '<stop offset=".45" stop-color="#aeb8c3"/><stop offset=".6" stop-color="#d5dce3"/><stop offset="1" stop-color="#8f9aa6"/></linearGradient>'
       '<path id="pin" d="M0-3.6H{0}a1.6 1.6 0 0 1 1.6 1.6V2a1.6 1.6 0 0 1-1.6 1.6H0Z" fill="url(#metal)"/>')


# --------------------------------------------------------------------- LQFP
def lqfp():
    W, pitch, half, fs, ph = 900, 21, 212, 11.5, 17.5
    reach = [max(tag(l, g, s, 1, fs, ph, turned=k % 2)[1] for _, l, g, s in side) for k, side in enumerate(SIDES)]
    cx, cy = W / 2, 34 + 14 + 26 + reach[3] + half
    H = round(cy + half + reach[1] + 26 + 20)
    at = lambda i: (i - (len(SIDES[0]) - 1) / 2) * pitch
    # side -> outward normal, direction the pin numbers grow, how its tags are turned
    geo = [((-1, 0), (0, 1), -1, 0), ((0, 1), (1, 0), -1, -90), ((1, 0), (0, -1), 1, 0), ((0, -1), (-1, 0), 1, -90)]
    P = lambda n, t, d, a: (cx + n[0] * d + t[0] * a, cy + n[1] * d + t[1] * a)

    tags, numbers, fingers, wires, pads, brackets, order = [], [], [], {}, [], [], []
    for side, (n, t, out, turn) in zip(SIDES, geo):
        r = reach[SIDES.index(side)]
        for i, (no, label, logo, group) in enumerate(side):
            a = at(i)
            x, y = P(n, t, half, a)
            spin = f" rotate({turn})" if turn else ""
            tags.append(f'<g transform="translate({num(x)} {num(y)}){spin}">{draw(tag(label, logo, group, out, fs, ph, turned=turn)[0], turn)}</g>')
            x, y = P(n, t, half - 11, a)
            numbers.append(f'<text x="{num(x)}" y="{num(y + 2.8)}">{no}</text>')
            c = COLOURS.get(group, GREY)
            q = [P(n, t, 191, a - 3.4), P(n, t, 191, a + 3.4), P(n, t, 158, a * .82 + 2.4), P(n, t, 158, a * .82 - 2.4)]
            fingers.append(f'<path d="M{" ".join(f"{num(u)},{num(v)}" for u, v in q)}Z" fill="{c}"/>')
            (x1, y1), (x2, y2) = P(n, t, 107, a * .575), P(n, t, 162, a * .82)
            wires.setdefault(group, []).append(f"M{num(x1)} {num(y1)}L{num(x2)} {num(y2)}")
            pads.append(f"M{num(x1 - 2)} {num(y1 - 2)}h4v4h-4Z")
        for group, i, j in runs(side):
            order.append(group)
            c, name = COLOURS[group], group
            lo, hi = sorted((at(i), at(j)))
            (x1, y1), (x2, y2) = P(n, t, half + r + 9, lo - 8), P(n, t, half + r + 9, hi + 8)
            xm, ym = P(n, t, half + r + 9 + (13 if n[0] + n[1] < 0 else 17 if n[1] else 13), (lo + hi) / 2)
            spin = f' transform="rotate({-90 if n[0] < 0 else 90} {num(xm)} {num(ym)})"' if n[0] else ""
            brackets.append(f'<path d="M{num(x1)} {num(y1)}L{num(x2)} {num(y2)}" stroke="{c}" stroke-width="2" stroke-linecap="round"/>'
                            + text(xm, ym + (3.6 if n[0] else 0), name, 11, c, "middle", 700, spin))

    step = 1.5
    loop = step * len(order)
    css = (".n{font-size:7.6px;fill:#6c7785;text-anchor:middle}.f{fill:none;stroke-width:2.6;stroke-linecap:round;"
           "stroke-dasharray:15 200;stroke-dashoffset:16;opacity:0}"
           + keyframes("run", loop, [(0, "opacity:1;stroke-dashoffset:16"), (step * .9, "opacity:1;stroke-dashoffset:-62"),
                                     (step * .92, "opacity:0;stroke-dashoffset:-62"), (loop, "opacity:0;stroke-dashoffset:-62")]))
    flow = []
    for k, group in enumerate(order):
        css += f".f{k}{{animation:run {num(loop)}s {num(k * step)}s infinite steps(9,end)}}"
        flow.append(f'<path class="f f{k}" d="{"".join(wires[group])}" stroke="{COLOURS[group]}"/>')

    s = half
    body = f'''
  <g>{"".join(brackets)}</g>
  <g>{"".join(tags)}</g>
  <rect x="{num(cx - s)}" y="{num(cy - s)}" width="{2 * s}" height="{2 * s}" rx="9" fill="url(#plastic)" stroke="#3a4552"/>
  <rect x="{num(cx - s + 3)}" y="{num(cy - s + 3)}" width="{2 * s - 6}" height="{2 * s - 6}" rx="7" fill="none" stroke="#fff" stroke-opacity=".05"/>
  <g class="n">{"".join(numbers)}</g>
  <circle cx="{num(cx - s + 15)}" cy="{num(cy - s + 15)}" r="6.5" fill="#0b0f15" stroke="#4a5563"/>
  <rect x="{num(cx - 187)}" y="{num(cy - 187)}" width="374" height="374" rx="15" fill="url(#cavity)" stroke="#05080c" stroke-width="3"/>
  <g opacity=".5" clip-path="url(#lid)">{"".join(fingers)}</g>
  <g fill="none" stroke-width="1.15" opacity=".62">{"".join(f'<path d="{"".join(d)}" stroke="{COLOURS.get(g, GREY)}"/>' for g, d in wires.items())}</g>
  {die(cx, cy)}
  <path d="{"".join(pads)}" fill="#e3b341"/>
  <g>{"".join(flow)}</g>
  {text(26, 62, "Figure 1. Pinout", 13, WHITE, weight=700)}
  {text(26, 80, f"LQFP{COUNT}, top view, lid removed", 10.5, DIM)}
  {text(26, H - 38, "Notes", 10.5, DIM, weight=700)}
  {text(26, H - 22, "All pins are 5 V tolerant.", 10.5, DIM)}'''
    logos = [g for side in SIDES for _, _, g, _ in side if g]
    defs = (PIN.format(16.4) + f'<clipPath id="lid"><rect x="{num(cx - 186)}" y="{num(cy - 186)}" width="372" height="372" rx="14"/></clipPath>' + '<linearGradient id="plastic" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#262e39"/><stop offset=".5" stop-color="#1a2029"/><stop offset="1" stop-color="#12171e"/></linearGradient>'
            '<radialGradient id="cavity"><stop offset="0" stop-color="#16202e"/><stop offset="1" stop-color="#070a0f"/></radialGradient>'
            '<linearGradient id="si" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1d2b45"/><stop offset=".5" stop-color="#131d31"/><stop offset="1" stop-color="#1b2140"/></linearGradient>'
            + symbols(logos))
    return window(W, H, f"./pinout --package lqfp{COUNT}", body, defs, css)


def die(cx, cy):
    """The silicon: my name where the mask artwork goes, and a floor plan around it."""
    def cells(x, y, w, h, dx, dy):                     # a memory array
        return (f'<path d="{"".join(f"M{num(x + i * dx)} {num(y)}v{num(h)}" for i in range(int(w // dx) + 1))}'
                f'{"".join(f"M{num(x)} {num(y + i * dy)}h{num(w)}" for i in range(int(h // dy) + 1))}" stroke="#4d74ad" stroke-opacity=".38" stroke-width=".7"/>')

    def block(x, y, w, h, name, art=""):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="#0d1626" fill-opacity=".75" stroke="#4d74ad" stroke-opacity=".6"/>{art}'
                + text(x + w / 2, y + h / 2 + 3, name, 8.6, "#9db8de", "middle", 600))

    x = -96
    plan = (cells(x, -94, 88, 50, 5.5, 5) + block(x, -94, 88, 50, "FLASH")
            + block(0, -94, 46, 50, "DMA") + block(50, -94, 46, 50, "NVIC")
            + block(x, 34, 58, 60, "CORE") + cells(-34, 34, 74, 60, 4.6, 6) + block(-34, 34, 74, 60, "SRAM")
            + block(44, 34, 52, 28, "TIM") + block(44, 66, 52, 28, "CAN"))
    wide = width("SHEHAWEY", 32)
    return (f'<g transform="translate({num(cx)} {num(cy)})"><rect x="-112" y="-112" width="224" height="224" rx="3" fill="url(#si)" stroke="#5b7fb5"/>'
            f'<rect x="-102" y="-102" width="204" height="204" fill="none" stroke="#5b7fb5" stroke-opacity=".35"/>{plan}'
            + text(0, 3, "SHEHAWEY", 32, WHITE, "middle", 800)
            + f'<path d="M{num(-wide / 2)} 11h{num(wide)}" stroke="{BLUE}" stroke-opacity=".6"/>'
            + text(0, 24, "FIRMWARE + PCB   EGY 2026", 9.4, "#a9bcd8", "middle") + '</g>')


# ---------------------------------------------------------------------- DIP
def dip(W, pitch, fs, ph, body_w, short):
    left, right = SIDES[0] + SIDES[1], (SIDES[2] + SIDES[3])[::-1]
    foot, lead, rows = (9, 4, len(left)) if short else (14, 6, len(left))
    top = 34 + (34 if short else 56)
    x1, x2 = (W - body_w) / 2, (W + body_w) / 2
    row = lambda i: top + 16 + (i + .5) * pitch
    end = top + 32 + rows * pitch
    parts, brackets = [], []
    for side, out, x in ((left, -1, x1), (right, 1, x2)):
        reach = max(tag(l, g, s, 1, fs, ph, short, lead, foot)[1] for _, l, g, s in side)
        for i, (no, label, logo, group) in enumerate(side):
            parts.append(f'<g transform="translate({num(x)} {num(row(i))})">{draw(tag(label, logo, group, out, fs, ph, short, lead, foot)[0])}</g>'
                         f'<text class="n" x="{num(x - out * (7 if short else 10))}" y="{num(row(i) + 2.8)}">{no}</text>')
        if not short:
            for group, i, j in runs(side):
                bx = x + out * (reach + 10)
                c, ym = COLOURS[group], (row(i) + row(j)) / 2
                brackets.append(f'<path d="M{num(bx)} {num(row(i) - 8)}V{num(row(j) + 8)}" stroke="{c}" stroke-width="2" stroke-linecap="round"/>'
                                + text(bx + out * 13, ym + 3.6, group, 11, c, "middle", 700,
                                       f' transform="rotate({out * 90} {num(bx + out * 13)} {num(ym)})"'))
    big = 38 if short else 58
    mid, cx = (top + end) / 2, W / 2
    legend, H = "", end + 22
    if short:                                            # no room for brackets: name the colours below
        cells = []
        for k, (group, _) in enumerate(GROUPS):
            x, y = 22 + (k % 2) * 160, end + 28 + (k // 2) * 19
            cells.append(f'<rect x="{x}" y="{y - 9}" width="11" height="11" rx="3" fill="{COLOURS[group]}"/>' + text(x + 18, y + .6, group, 11.4, TEXT))
        legend, H = "".join(cells), end + 28 + 5 * 19 + 4
    head = (text(20, 56, f"Pinout, DIP{COUNT}, top view", 11, DIM) if short else
            text(26, 62, "Figure 1. Pinout", 13, WHITE, weight=700) + text(26, 80, f"DIP{COUNT}, top view", 10.5, DIM))
    body = f'''
  {head}<g>{"".join(brackets)}</g>
  <g>{"".join(parts)}</g>
  <rect x="{num(x1)}" y="{top}" width="{body_w}" height="{num(end - top)}" rx="7" fill="url(#plastic)" stroke="#3a4552" style="mix-blend-mode:normal"/>
  <path d="M{num(cx - 11)} {top}a11 11 0 0 0 22 0" fill="#0b0f15" stroke="#4a5563"/>
  <g class="n">{"".join(p[p.index('<text class="n"'):] for p in parts)}</g>
  <circle cx="{num(x1 + (17 if short else 24))}" cy="{top + 13}" r="4" fill="#0b0f15" stroke="#4a5563"/>
  {text(cx, mid - 40, "SHEHAWEY", big, "#c6d0db", "middle", 800, f' transform="rotate(-90 {num(cx)} {num(mid)}) translate(0 {num(40 + big * (.35 if short else .2))})"')}
  {"" if short else text(cx, mid - 40, "FIRMWARE + PCB   EGY 2026", big * .27, FAINT, "middle", None, f' transform="rotate(-90 {num(cx)} {num(mid)}) translate(0 {num(40 + big * .62)})"')}
  {legend}'''
    logos = [g for side in SIDES for _, _, g, _ in side if g]
    defs = (PIN.format(num(foot - 1.6)) + '<linearGradient id="plastic" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#131920"/><stop offset=".5" stop-color="#29313d"/><stop offset="1" stop-color="#131920"/></linearGradient>'
            + symbols(logos))
    css = f".n{{font-size:{6.6 if short else 8}px;fill:#6c7785;text-anchor:middle}}"
    return window(W, round(H), f"./pinout --package dip{COUNT}", body, defs, css)


def main():
    words = (f"My skills drawn as the pinout of a {COUNT}-pin chip marked SHEHAWEY. "
             + " ".join(f'{g}: {", ".join(label for label, _ in items)}.' for g, items in GROUPS))
    save({"pinout.svg": lqfp(), "pinout-medium.svg": dip(600, 21, 11.8, 17.5, 116, False),
          "pinout-mobile.svg": dip(346, 20, 11, 17, 56, True)}, {"pinout.svg": words})


if __name__ == "__main__":
    main()
