#!/usr/bin/env python3
"""My GitHub numbers on a car's instrument cluster, with the CAN frames that drive it.

    python3 assets/make-cluster.py [folder]

Needs GITHUB_TOKEN, or a logged-in `gh`. .github/workflows/refresh.yml runs it every day,
next to make-activity.py. The DATA bytes are not decoration: they are the value in hex.
"""

import math
import sys
from datetime import date

from data import LOGIN
from kit import (BLUE, DIM, FAINT, GREEN, LINE, RED, TEXT, WHITE, YELLOW,
                 graphql, keyframes, num, text, width, window, write)

QUERY = """query($login: String!) { user(login: $login) { createdAt pullRequests { totalCount }
  contributionsCollection { contributionYears totalCommitContributions totalRepositoriesWithContributedCommits
    contributionCalendar { totalContributions weeks { contributionDays { date } } } }
  repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false) { nodes { stargazerCount } } } }"""
YEAR = """y{0}: contributionsCollection(from: "{0}-01-01T00:00:00Z", to: "{0}-12-31T23:59:59Z") {{
  contributionCalendar {{ weeks {{ contributionDays {{ date contributionCount }} }} }} }}"""

DARK = "#0b1017"
SWEEP = 135                         # degrees the needle goes to each side of the top


# ----------------------------------------------------------------- numbers
def streaks(counts):
    """(current, longest) run of days with a contribution. A day that is not over yet
    cannot break the current one."""
    longest = run = 0
    for n in counts:
        run = run + 1 if n else 0
        longest = max(longest, run)
    current = 0
    for n in reversed(counts if counts[-1] else counts[:-1]):
        if not n:
            break
        current += 1
    return current, longest


def read():
    user = graphql(QUERY, login=LOGIN)["user"]
    year = user["contributionsCollection"]
    recent = [d["date"] for week in year["contributionCalendar"]["weeks"] for d in week["contributionDays"]]
    past = graphql("query($login: String!) { user(login: $login) { "
                   + " ".join(YEAR.format(y) for y in sorted(year["contributionYears"])) + " } }", login=LOGIN)["user"]
    counts = [d["contributionCount"] for y in past.values() for week in y["contributionCalendar"]["weeks"]
              for d in week["contributionDays"] if d["date"] <= recent[-1]]
    now, best = streaks(counts)
    return dict(commits=year["totalCommitContributions"],
                weekly=round(year["contributionCalendar"]["totalContributions"] * 7 / len(recent)),
                total=sum(counts), since=date.fromisoformat(user["createdAt"][:10]),
                stars=sum(r["stargazerCount"] for r in user["repositories"]["nodes"]),
                pulls=user["pullRequests"]["totalCount"],
                repos=year["totalRepositoriesWithContributedCommits"], now=now, best=best)


def frames(s):
    """[(signal, value to print, numbers in the payload, colour)]"""
    return [("commits, last 12 months", f"{s['commits']:,}", [s["commits"]], BLUE),
            ("contributions per week", f"{s['weekly']:,}", [s["weekly"]], GREEN),
            ("contributions, all time", f"{s['total']:,}", [s["total"]], WHITE),
            ("stars", f"{s['stars']:,}", [s["stars"]], YELLOW),
            ("pull requests", f"{s['pulls']:,}", [s["pulls"]], YELLOW),
            ("repositories, 12 months", f"{s['repos']:,}", [s["repos"]], YELLOW),
            (f"day streak, best {s['best']}", str(s["now"]), [s["now"], s["best"]], YELLOW)]


def payload(numbers):
    """Big-endian, as many bytes as each number needs: 1628 is 06 5C."""
    return " ".join(n.to_bytes(max(1, (n.bit_length() + 7) // 8), "big").hex(" ").upper() for n in numbers)


# ------------------------------------------------------------------- dials
def scale(value):
    """(step, steps) of a round scale that leaves the needle about three quarters up."""
    choices = [(m * 10 ** e, n) for e in range(7) for m in (1, 2, 5) for n in range(6, 11)]
    return min(choices, key=lambda c: abs(value / (c[0] * c[1]) - .75))


def polar(r, angle):
    a = math.radians(angle)
    return f"{num(r * math.sin(a))} {num(-r * math.cos(a))}"


def arc(r, a, b):
    return f"M{polar(r, a)}A{r} {r} 0 {int(b - a > 180)} 1 {polar(r, b)}"


def dial(cx, cy, r, name, value, colour, caption, redline=False):
    big = r > 90
    step, steps = scale(value)
    top = step * steps
    at = lambda v: 2 * SWEEP * v / top - SWEEP
    power = 10 ** int(math.log10(step)) if top >= 100 else 1
    major, minor, fs = [], [], 11 if big else 9.4
    ring, labels = r - (8 if big else 6), []
    for i in range(steps + 1):
        a = at(i * step)
        major.append(f"M{polar(ring - 6, a)}L{polar(ring - (16 if big else 12), a)}")
        x, y = (float(v) for v in polar(ring - (28 if big else 21), a).split())
        labels.append(text(x, y + fs * .35, f"{i * step // power}", fs, "#ff9d9c" if redline and i >= steps - 1 else "#c5d2e0", "middle"))
        if i < steps:
            minor += [f"M{polar(ring - 6, at((i + k / 5) * step))}L{polar(ring - (11 if big else 9), at((i + k / 5) * step))}" for k in range(1, 5)]
    span, turn = 2 * math.pi * ring * SWEEP / 180, at(min(value, top))
    lit = span * (turn + SWEEP) / (2 * SWEEP)
    track, w = arc(ring, -SWEEP, SWEEP), 5 if big else 4
    needle, tail, hub = ring - (10 if big else 8), 16 if big else 11, 9 if big else 6.5
    svg = (f'<g transform="translate({num(cx)} {num(cy)})"><circle r="{r + 3}" fill="url(#rim)"/><circle r="{r}" fill="url(#face)"/>'
           f'<path d="{track}" fill="none" stroke="#1d2733" stroke-width="{w}"/>'
           + (f'<path d="{arc(ring, at(top - step), SWEEP)}" fill="none" stroke="{RED}" stroke-opacity=".75" stroke-width="{w}"/>' if redline else "")
           + "".join(f'<path class="{name}a" d="{track}" fill="none" stroke="{colour}"{more} stroke-dasharray="{num(lit)} {num(2 * span)}"/>'
                     for more in (f' stroke-width="{3 * w}" stroke-opacity=".13"', f' stroke-width="{w}"'))
           + f'<path d="{"".join(minor)}" stroke="#46525f" stroke-width="1"/><path d="{"".join(major)}" stroke="#aab6c3" stroke-width="{1.8 if big else 1.4}"/>'
           + "".join(labels)
           + (text(0, -r * .3, f"x{power}", 10 if big else 8.6, DIM, "middle") if power > 1 else "")
           + text(0, r * .66, f"{value:,}", 21 if big else 15, WHITE, "middle", 700)
           + f'<g class="{name}n" style="transform:rotate({num(turn)}deg)"><g class="idle"><path d="M-3.2 {tail}L-1.1 {num(float(-needle))}H1.1L3.2 {tail}Z" fill="{RED}"/></g></g>'
           f'<circle r="{hub}" fill="#1b222c" stroke="#465361" stroke-width="1.5"/><circle r="{num(hub * .34)}" fill="#0b1017"/></g>'
           + text(cx, cy + r + (21 if big else 18), caption, 11 if big else 9.8, colour, "middle"))
    # ignition: both needles go to the end of the scale and come back to the value
    full = f"stroke-dasharray:{num(span)} {num(2 * span)}"
    css = (f".{name}n{{animation:{name}n 2.6s ease-in-out}}.{name}a{{animation:{name}a 2.6s ease-in-out}}"
           + keyframes(name + "n", 100, [(0, f"transform:rotate(-{SWEEP}deg)"), (42, f"transform:rotate({SWEEP}deg)"), (50, f"transform:rotate({SWEEP}deg)")])
           + keyframes(name + "a", 100, [(0, f"stroke-dasharray:0 {num(2 * span)}"), (42, full), (50, full)]))
    return svg, css


# ------------------------------------------------------------------- panel
def odometer(x, y, s, big):
    w, h, fs = (25, 34, 20) if big else (22, 30, 17.5)
    digits = f"{s['total']:06d}"
    lead = len(digits) - len(digits.lstrip("0"))
    out = [f'<rect x="{num(x)}" y="{num(y)}" width="{num(float(w * len(digits) + 4))}" height="{h + 4}" rx="6" fill="#05080c" stroke="#33404d"/>']
    for i, d in enumerate(digits):
        out.append(f'<rect x="{num(x + 2.5 + i * w)}" y="{num(y + 2)}" width="{w - 1}" height="{h}" rx="3.5" fill="url(#drum)"/>'
                   + text(x + 2 + (i + .5) * w, y + 2 + h / 2 + fs * .35, d, fs, FAINT if i < lead else WHITE, "middle", 700))
    tx = x + w * len(digits) + 18
    return "".join(out) + text(tx, y + h / 2 - 1.5, "contributions", 11 if big else 10.4, TEXT) + text(tx, y + h / 2 + 14.5, f"since {s['since']:%b %Y}", 11 if big else 10.4, DIM)


def panel(x, y, w, s, big):
    """The display between the dials: the odometer, then one line per CAN frame."""
    fs, row, pad = (10.6, 21.5, 16) if big else (10, 21, 11)
    odo, rows = 34 if big else 30, frames(s)
    head = y + 14 + odo + 26
    h = head - y + 9 + len(rows) * row + 7
    cols = x + pad + 9, x + pad + 9 + width("1A0   ", fs), x + pad + 9 + width("1A0  06 5C   ", fs), x + w - pad
    out = [f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" rx="10" fill="{DARK}" stroke="{LINE}"/>',
           odometer(x + pad - 2, y + 13, s, big),
           text(cols[0], head, "ID", fs - .6, FAINT), text(cols[1], head, "DATA", fs - .6, FAINT), text(cols[2], head, "SIGNAL", fs - .6, FAINT),
           text(cols[3], head, "VALUE", fs - .6, FAINT, "end"), f'<path d="M{num(x + pad - 2)} {num(head + 7)}H{num(x + w - pad + 2)}" stroke="{LINE}"/>']
    for i, (signal, value, numbers, colour) in enumerate(rows):
        top = head + 9 + i * row
        base = top + row / 2 + fs * .35
        out.append(f'<rect class="rx" style="animation-delay:-{num(7.0 - i)}s" x="{num(x + 5)}" y="{num(top + .75)}" width="{num(w - 10)}" height="{num(row - 1.5)}" rx="5" fill="{colour}" opacity="0"/>'
                   f'<circle cx="{num(x + pad)}" cy="{num(top + row / 2)}" r="2.6" fill="{colour}"/>'
                   + text(cols[0], base, f"{0x1A0 + i:X}", fs, DIM) + text(cols[1], base, payload(numbers), fs, "#79c0ff")
                   + text(cols[2], base, signal, fs) + text(cols[3], base, value, fs + .6, WHITE, "end", 700))
    return "".join(out), h


# -------------------------------------------------------------------- card
def card(W, s):
    big, wide, pad = W > 400, W == 900, 20 if W == 900 else 16 if W == 600 else 12
    r, top = 113 if wide else 108 if big else 73, 50 if big else 44
    cy = top + r + 3
    left, right = (pad + r + 3, W - pad - r - 3) if W != 600 else (W * .27, W * .73)
    a, css_a = dial(left, cy, r, "c", s["commits"], BLUE, "commits, last 12 months" if big else "commits, 12 months", True)
    b, css_b = dial(right, cy, r, "w", s["weekly"], GREEN, "contributions per week")
    foot = cy + r + (21 if big else 18)
    if wide:
        x = pad + 2 * r + 22
        body, h = panel(x, top, W - 2 * x, s, True)
        foot = max(foot, top + h)
    else:
        body, h = panel(pad, foot + 14, W - 2 * pad, s, big)
        foot += 14 + h
    today = date.today()
    out = [a, b, body, text(pad + 2, foot + 19, "DATA is the value in hex", 10, FAINT),
           text(W - pad - 2, foot + 19, f"read {today.day} {today:%b %Y}", 10, FAINT, "end")]
    defs = (f'<radialGradient id="face"><stop offset="0" stop-color="#18212c"/><stop offset="1" stop-color="{DARK}"/></radialGradient>'
            '<linearGradient id="rim" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#566371"/><stop offset="1" stop-color="#1b222c"/></linearGradient>'
            '<linearGradient id="drum" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a0e14"/><stop offset=".5" stop-color="#232c38"/><stop offset="1" stop-color="#0a0e14"/></linearGradient>')
    css = (css_a + css_b
           + ".idle{animation:idle 1.6s 2.6s infinite step-end}" + keyframes("idle", 4, [(0, ""), (1, "transform:rotate(.8deg)"), (2, "transform:rotate(.2deg)"), (3, "transform:rotate(1.1deg)")])
           + ".rx{animation:rx 7s infinite step-end}" + keyframes("rx", 7, [(0, "opacity:.16"), (.5, "opacity:0")]))
    return window(W, round(foot + 19 + (17 if big else 14)), "cantools monitor -c can0 github.dbc" if big else "cantools monitor github.dbc",
                  "".join(out), defs, css)


def main():
    stats = read()
    write(sys.argv[1] if len(sys.argv) > 1 else "output",
          {"cluster.svg": card(900, stats), "cluster-medium.svg": card(600, stats), "cluster-mobile.svg": card(346, stats)})


if __name__ == "__main__":
    main()
