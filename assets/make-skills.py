#!/usr/bin/env python3
"""The plain list of skills in README.md, and the contact buttons. Content comes from data.py.

    python3 assets/make-skills.py

The list is text on purpose: it can be searched, copied and translated, and a screen
reader can walk through it. The picture of the same skills is make-pinout.py.

Why the buttons are files in the repo and not shields.io badges: GitHub fetches every
external image through its own proxy, and the proxy gives up after about four seconds.
With 71 badges on the page, 16 or 17 of them came back as "504 Error Fetching Resource"
on every visit. A file in the repo has nothing to time out.
"""

from data import GROUPS, LINKS
from kit import ADVANCE, MONO, escape, fill, load_logo, logo_size, num, save, text


def table():
    rows = [f'| **{title}** | {", ".join(label for label, _ in items)} |' for title, items in GROUPS]
    return "\n".join(["", "| Group | Skills |", "| --- | --- |", *rows, ""])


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


def main():
    save({f"links/{name}.svg": link_svg(label, name) for label, name in LINKS})
    print("the skills table " + ("changed" if fill("skills", table()) else "is up to date"))


if __name__ == "__main__":
    main()
