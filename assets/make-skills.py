#!/usr/bin/env python3
"""The plain list of skills, grouped, and the contact buttons. Content comes from data.py.

    python3 assets/make-skills.py

Why these are files in the repo and not shields.io badges: GitHub fetches every external
image through its own proxy, and the proxy gives up after about four seconds. With 71
badges on the page, 16 or 17 of them came back as "504 Error Fetching Resource" on every
visit. A file in the repo has nothing to time out.
"""

from data import GROUPS, LINKS
from kit import ADVANCE, BLUE, MONO, escape, load_logo, logo_size, num, save, symbols, text, width, window

WIDE = dict(W=900, y=56, pad=26, label=142, fs=12, h=30, icon=16, gap=6, line=8, group=11)
MEDIUM = dict(W=600, y=54, pad=20, label=136, fs=11.4, h=29, icon=15.5, gap=6, line=8, group=11)
NARROW = dict(W=346, y=52, pad=16, label=0, fs=11.6, h=29, icon=15.5, gap=6, line=7, group=13)


def chip_width(label, name, L):
    return 8 + logo_size(name, L["icon"])[0] + 6 + width(label, L["fs"]) + 9


def chip(label, name, x, y, L):
    w, h = chip_width(label, name, L), L["h"]
    iw, ih = logo_size(name, L["icon"])
    return (f'<rect class="chip" x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{h}" rx="8"/>'
            f'<use href="#{name}" x="{num(x + 8)}" y="{num(y + (h - ih) / 2)}" width="{num(iw)}" height="{num(ih)}"/>'
            + text(x + 14 + iw, y + h / 2 + L["fs"] * .35, label, L["fs"]))


def wrap(items, room, L):
    """Break a group into as few rows as fit, without stranding a chip.

    Filling greedily leaves one chip alone on the last row. This tries every break point
    for the same number of rows, keeps the upper rows as full as it can, and only accepts
    a last row of one when there is no other way.
    """
    size = [chip_width(label, name, L) for label, name in items]

    def span(a, b):
        return sum(size[a:b]) + L["gap"] * (b - a - 1)

    def cost(a, b):
        if b < len(items):
            return (room - span(a, b)) ** 2
        return 0 if a == 0 or b - a > 1 else room ** 2

    best = [(0, 0, [])]                                  # (rows, cost, rows so far)
    for b in range(1, len(items) + 1):
        best.append(min((best[a][0] + 1, best[a][1] + cost(a, b), best[a][2] + [items[a:b]])
                        for a in range(b) if span(a, b) <= room))
    return best[-1][2]


def skills_svg(L):
    W, pad, h, y = L["W"], L["pad"], L["h"], float(L["y"])
    left, right, body = pad + L["label"], W - pad, []
    for i, (title, items) in enumerate(GROUPS):
        if i:                                            # hairline between groups
            y += L["group"]
            body.append(f'<path class="rl" d="M{pad} {num(y)}H{right}"/>')
            y += L["group"]
        if L["label"]:
            mid = y + h / 2
            body.append(text(pad, mid + 4.4, title + ":", 12.2, BLUE, weight=600)
                        + f'<path class="ld" d="M{num(pad + width(title + ": ", 12.2) + 2)} {num(mid)}H{left - 11}"/>')
        else:
            body.append(text(pad, y + 10, title + ":", 12.6, BLUE, weight=600))
            y += 21
        for n, row in enumerate(wrap(items, right - left, L)):
            y += (h + L["line"]) if n else 0
            x = float(left)
            for label, name in row:
                body.append(chip(label, name, x, y, L))
                x += chip_width(label, name, L) + L["gap"]
        y += h
    css = ".chip{fill:#1b222c;stroke:#323b47}.rl{stroke:#262d37}.ld{stroke:#3d4855;stroke-dasharray:1.5 3.5;stroke-linecap:round}"
    return window(W, round(y + 22), "./skills --all", "\n  ".join(body),
                  symbols(name for _, items in GROUPS for _, name in items), css)


def link_svg(label, name):
    """A contact button. The 3px of nothing above and below keep two rows apart on a phone,
    where the buttons wrap; GitHub would drop a margin."""
    fs, h, air = 13, 36, 3
    iw, ih = logo_size(name, 17)
    w, H = round(13 + iw + 8 + len(label) * fs * ADVANCE + 14), h + 2 * air
    box, _, inner = load_logo(name)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{H}" viewBox="0 0 {w} {H}" role="img">'
            f'<title>{escape(label)}</title><style>text{{font-family:{MONO}}}</style>'
            f'<rect x=".75" y="{air + .75}" width="{w - 1.5}" height="{h - 1.5}" rx="9" fill="#161b22" stroke="#3a4552" stroke-width="1.5"/>'
            f'<svg x="13" y="{num((H - ih) / 2)}" width="{num(iw)}" height="{num(ih)}" viewBox="{box}">{inner}</svg>'
            + text(21 + iw, H / 2 + fs * .35, label, fs, "#e6edf3", weight=500) + "</svg>\n")


def words():
    return "Skills and tools. " + " ".join(f'{title}: {", ".join(label for label, _ in items)}.' for title, items in GROUPS)


def main():
    save({"skills.svg": skills_svg(WIDE), "skills-medium.svg": skills_svg(MEDIUM), "skills-mobile.svg": skills_svg(NARROW),
          **{f"links/{name}.svg": link_svg(label, name) for label, name in LINKS}}, {"skills.svg": words()})


if __name__ == "__main__":
    main()
