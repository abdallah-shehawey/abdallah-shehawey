#!/usr/bin/env python3
"""My last year on GitHub as a logic-analyzer capture, one probe per weekday.

    python3 assets/make-activity.py [folder]

Needs GITHUB_TOKEN, or a logged-in `gh`. .github/workflows/refresh.yml runs it every day
and publishes the result on the `output` branch, so main never fills up with robot commits.
"""

import json
import os
import subprocess
import sys
import urllib.request
from datetime import date

from kit import (BLUE, DIM, FAINT, GREEN, LINE, ORANGE, PANEL, PURPLE, RED, TEXT, WHITE, YELLOW,
                 keyframes, num, text, width, window)

LOGIN = os.environ.get("GITHUB_REPOSITORY_OWNER") or "abdallah-shehawey"
QUERY = """query($login: String!) { user(login: $login) { contributionsCollection { contributionCalendar {
  weeks { contributionDays { date weekday contributionCount contributionLevel } } } } } }"""

LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
GREENS = [None, "#0e4429", "#006d32", "#26a641", "#39d353"]        # GitHub's own contribution greens
PROBES = [("Sun", "#c08457"), ("Mon", RED), ("Tue", ORANGE), ("Wed", YELLOW), ("Thu", GREEN), ("Fri", BLUE), ("Sat", PURPLE)]
DARK = "#0b1017"


def fetch():
    token = os.environ.get("GITHUB_TOKEN") or subprocess.run(
        ["gh", "auth", "token"], capture_output=True, text=True, check=True).stdout.strip()
    request = urllib.request.Request(
        "https://api.github.com/graphql", json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        {"Authorization": f"bearer {token}", "User-Agent": "profile-readme"})
    with urllib.request.urlopen(request, timeout=30) as reply:
        body = json.load(reply)
    if body.get("errors"):
        sys.exit(f"GitHub said no: {body['errors'][0]['message']}")
    return body["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def runs(values):
    """[(value, first, last + 1)] for each stretch of equal values."""
    out = []
    for i, v in enumerate(values):
        if out and out[-1][0] == v:
            out[-1][2] = i + 1
        else:
            out.append([v, i, i + 1])
    return out


def measure(days):
    counts = [d["contributionCount"] for d in days]
    peak = max(days, key=lambda d: d["contributionCount"])
    on = date.fromisoformat(peak["date"])
    longest = max((b - a for v, a, b in runs([c > 0 for c in counts]) if v), default=0)
    return [(f"{sum(counts):,}", "contributions / year", GREEN),
            (f"{100 * sum(c > 0 for c in counts) / len(counts):.0f}%", "duty cycle, by day", BLUE),
            (f"{longest} days", "longest high pulse", YELLOW),
            (f"{peak['contributionCount']} in a day", f"peak, {on.day} {on:%b %Y}", PURPLE)]


def card(W, weeks, days):
    big = W > 400
    pad, tag, row, amp = (20, 58, 26, 16) if W == 900 else (16, 54, 25, 15) if big else (12, 44, 24, 14)
    shown = weeks if big else weeks[-26:]
    top, x0, x1 = 48 if big else 44, pad + tag + 8, W - pad - 10
    step = (x1 - x0) / len(shown)
    at = lambda i: x0 + i * step
    ruler, analog, decode = 28, 58, 34
    y_analog = top + ruler + 7 * row + 6
    y_decode = y_analog + analog + 6
    bottom = y_decode + decode
    out = [f'<rect x="{pad}" y="{top}" width="{W - 2 * pad}" height="{bottom - top}" rx="10" fill="{DARK}" stroke="{LINE}"/>']

    # time base: weeks counted back from now
    every = 8 if big else 5
    out.append(f'<circle class="run" cx="{pad + 14}" cy="{top + 14}" r="4" fill="{GREEN}"/>' + text(pad + 23, top + 17.8, "RUN", 10.4, GREEN, weight=700))
    grid, labels = [], []
    for k in range(0, len(shown), every):
        x = at(len(shown) - k)
        grid.append(f"M{num(x)} {top + 22}V{bottom}")
        labels.append(text(x, top + 16, f"-{k}w" if k else "now", 10, DIM, "middle" if k else "end"))
    out.append(f'<path d="{"".join(grid)}" stroke="#18202b"/><path d="M{x0} {top + 22}H{x1}" stroke="{LINE}"/>{"".join(labels)}')

    # seven digital channels: high on a day with contributions, brighter when there were more
    level = [[None] * len(shown) for _ in range(7)]
    for w, week in enumerate(shown):
        for d in week:
            level[d["weekday"]][w] = LEVELS.index(d["contributionLevel"])
    fills, lines = {n: [] for n in range(1, 5)}, []
    for r, (name, colour) in enumerate(PROBES):
        hi = top + ruler + r * row + (row - amp) / 2
        lo, mid, end = hi + amp, hi + amp / 2, pad + tag
        out.append(f'<path d="M{pad + 8} {num(hi - 1)}H{end - 5}L{end + 1} {num(mid)}L{end - 5} {num(lo + 1)}H{pad + 8}Z" fill="{colour}" fill-opacity=".2" stroke="{colour}" stroke-opacity=".8" stroke-linejoin="round"/>'
                   + text(pad + 14, mid + 3.6, name, 10.4, colour, weight=700))
        for v, a, b in runs(level[r]):
            if v:
                fills[v].append(f"M{num(at(a))} {num(hi)}H{num(at(b))}V{num(lo)}H{num(at(a))}Z")
        pen, last = [], None
        for v, a, b in runs([None if v is None else v > 0 for v in level[r]]):
            if v is not None:
                y = hi if v else lo
                pen.append((f"M{num(at(a))} {num(y)}" if last is None else f"V{num(y)}") + f"H{num(at(b))}")
            last = v
        lines.append("".join(pen))
    out += [f'<path d="{"".join(d)}" fill="{GREENS[n]}"/>' for n, d in fills.items() if d]
    out.append(f'<path d="{"".join(lines)}" fill="none" stroke="#56d364" stroke-width="1.3" stroke-linejoin="round"/>')

    # one analog channel: the weekly total
    totals = [sum(d["contributionCount"] for d in week) for week in shown]
    floor, scale = y_analog + analog - 4, (analog - 14) / max(max(totals), 1)
    points = [(at(i + .5), floor - t * scale) for i, t in enumerate(totals)]
    trace = "L".join(f"{num(x)} {num(y)}" for x, y in points)
    out.append(f'<path d="M{pad} {y_analog - 3}H{W - pad}M{pad} {y_decode - 1}H{W - pad}" stroke="{LINE}"/>'
               f'<path d="M{num(points[0][0])} {floor}L{trace}V{floor}Z" fill="{BLUE}" fill-opacity=".16"/><path d="M{trace}" fill="none" stroke="{BLUE}" stroke-width="1.8" stroke-linejoin="round"/>'
               + text(pad + 10, y_analog + 22, "weekly", 10.4, BLUE, weight=700) + text(pad + 10, y_analog + 37, f"max {max(totals)}" if big else str(max(totals)), 10, DIM))

    # the protocol decoder: months, with how much each one carried
    out.append(text(pad + 10, y_decode + 20.6, "month", 10.4, PURPLE, weight=700))
    flat = [(d["date"][:7], w, d["contributionCount"]) for w, week in enumerate(shown) for d in week]
    months = list(dict.fromkeys(m for m, _, _ in flat))
    starts = [min(w for m, w, _ in flat if m == month) for month in months] + [len(shown)]
    for i, month in enumerate(months):
        a, b = at(starts[i]) + .8, at(starts[i + 1]) - .8
        if b - a < 9:
            continue
        name, total = f"{date.fromisoformat(month + '-01'):%b}", sum(c for m, _, c in flat if m == month)
        label = next((s for s in (f"{name} {total}", name) if width(s, 10) < b - a - 10), "")
        y, h = y_decode + 7, 20
        out.append(f'<path d="M{num(a + 4)} {y}H{num(b - 4)}L{num(b)} {y + h // 2}L{num(b - 4)} {y + h}H{num(a + 4)}L{num(a)} {y + h // 2}Z" fill="{PURPLE}" fill-opacity=".16" stroke="{PURPLE}" stroke-opacity=".75"/>'
                   + (text((a + b) / 2, y + 13.6, label, 10, TEXT, "middle") if label else ""))

    # the capture runs once per loop: a cover slides away to the right
    span = num(x1 - x0)
    out.append(f'<g clip-path="url(#plot)"><g class="sweep"><rect x="{x0}" y="{top + 23}" width="{num(x1 - x0 + 20)}" height="{bottom - top - 24}" fill="{DARK}" fill-opacity=".86"/>'
               f'<path d="M{x0} {top + 23}V{bottom}" stroke="{WHITE}" stroke-width="1.4"/><path d="M{x0 - 4} {top + 23}h8l-4 6Z" fill="{WHITE}"/></g></g>')

    # measurements
    boxes = measure(days)
    per, gap, y = 4 if big else 2, 10, bottom + 12
    bw = (W - 2 * pad - (per - 1) * gap) / per
    for i, (value, label, colour) in enumerate(boxes):
        x, by = pad + i % per * (bw + gap), y + i // per * 62
        out.append(f'<rect x="{num(x)}" y="{by}" width="{num(bw)}" height="54" rx="9" fill="{PANEL}" stroke="{LINE}"/><path d="M{num(x + .5)} {by + 12}v30" stroke="{colour}" stroke-width="3" stroke-linecap="round"/>'
                   + text(x + 13, by + 24, value, 15.5, WHITE, weight=700)
                   + text(x + 13, by + 42, label, 10.6 if W == 900 else 9.8 if big else 10, DIM))
    y += (len(boxes) + per - 1) // per * 62
    today = date.today()
    out.append(text(pad + 2, y + 9, "1 sample = 1 day" if big else "last 26 weeks", 10, FAINT)
               + text(W - pad - 2, y + 9, f"captured {today.day} {today:%b %Y}", 10, FAINT, "end"))
    T = 18
    css = (f".sweep{{transform:translateX({span}px);animation:sweep {T}s infinite steps({len(shown)},end)}}"
           + keyframes("sweep", T, [(0, "transform:translateX(0)"), (8, f"transform:translateX({span}px)"), (T, f"transform:translateX({span}px)")])
           + ".run{animation:run 1s infinite step-end}" + keyframes("run", 1, [(0, "opacity:1"), (.5, "opacity:.25")]))
    defs = f'<clipPath id="plot"><rect x="{x0 - 4}" y="{top}" width="{num(x1 - x0 + 5)}" height="{bottom - top}"/></clipPath>'
    return window(W, y + 9 + (18 if big else 14), "sigrok-cli --driver github --time 1y" if big else "sigrok-cli -d github", "".join(out), defs, css)


def main():
    folder = sys.argv[1] if len(sys.argv) > 1 else "output"
    weeks = [week["contributionDays"] for week in fetch()["weeks"]]
    days = [d for week in weeks for d in week]
    os.makedirs(folder, exist_ok=True)
    for name, w in (("activity", 900), ("activity-medium", 600), ("activity-mobile", 346)):
        svg = card(w, weeks, days)
        with open(os.path.join(folder, f"{name}.svg"), "w", encoding="utf-8") as fh:
            fh.write(svg)
        print(f"wrote {folder}/{name}.svg  ({len(svg.encode()) / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
