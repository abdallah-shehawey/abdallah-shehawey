"""The project animations of my portfolio (abdallahshehawey.vercel.app), in this README's look.

The files in assets/art come from the portfolio's repo, where the site shows the same scenes:

    npm run readme-art -- <this repo>/assets/art v2x-live stm32-cots rtos-avr ...

That command turns their motion into CSS and gives them the colours, the font and the logos
of assets/kit.py. They are not edited here, the makers only put their frames around them.
"""

import os
import re

from kit import HERE, num


def drawing(name, x, y, width):
    """assets/art/<name>.svg, `width` wide with its corner at x, y. Returns its markup and height."""
    with open(os.path.join(HERE, "art", f"{name}.svg"), encoding="utf-8") as fh:
        svg = fh.read().strip()
    w, h = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg).groups())
    height = width * h / w
    place = f'<svg x="{num(float(x))}" y="{num(float(y))}" width="{num(float(width))}" height="{num(height)}" '
    return svg.replace("<svg ", place, 1), height
