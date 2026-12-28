#!/usr/bin/env python3
"""How I got here, as `git log --graph`. The commits are in data.py.

    python3 assets/make-journey.py
"""

from hashlib import sha1

from data import BRANCHES, CAREER
from kit import BLUE, DIM, FAINT, TEXT, WHITE, YELLOW, keyframes, num, save, text, width, window


def graph(rows, lane_x, ys, r):
    """Lines and nodes. A branch leaves the row it was cut from and ends on its last commit,
    or bends back into the row that merged it."""
    out, colour = [], {b[0]: b[1] for b in BRANCHES}
    x = {b[0]: lane_x(i) for i, b in enumerate(BRANCHES)}
    trunk = BRANCHES[0][0]
    for name, _, cut, merged in BRANCHES:
        own = [i for i, row in enumerate(rows) if row["branch"] == name]
        if name == trunk:
            d = f"M{num(x[name])} {num(ys[own[-1]])}V{num(ys[own[0]])}"
        else:
            half = (ys[1] - ys[0]) * .9
            bottom, top = ys[cut], ys[own[0]]
            d = f"M{num(x[trunk])} {num(bottom)}C{num(x[name])} {num(bottom)} {num(x[name])} {num(bottom - half * .35)} {num(x[name])} {num(bottom - half)}"
            if merged is None:
                d += f"V{num(top)}"
            else:
                y = ys[merged]
                d += f"V{num(y + half)}C{num(x[name])} {num(y + half * .35)} {num(x[name])} {num(y)} {num(x[trunk])} {num(y)}"
        out.append((d, colour[name]))
    lines = "".join(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="2.4" stroke-opacity=".75"/>' for d, c in reversed(out))
    flow = "".join(f'<path class="flow" d="{d}" fill="none" stroke="{WHITE}" stroke-width="2.4" stroke-linecap="round"/>' for d, _ in out)
    nodes = ""
    for row, y in zip(rows, ys):
        cx, c = x[row["branch"]], colour[row["branch"]]
        if row.get("head"):
            nodes += f'<circle class="head" cx="{num(cx)}" cy="{num(y)}" r="{num(r * 2.1)}" fill="{c}" fill-opacity=".3"/><circle cx="{num(cx)}" cy="{num(y)}" r="{num(r + 1.0)}" fill="{WHITE}" stroke="{c}" stroke-width="2.4"/>'
        else:
            nodes += f'<circle cx="{num(cx)}" cy="{num(y)}" r="{num(r)}" fill="#0d1117" stroke="{c}" stroke-width="2.4"/>' + (f'<circle cx="{num(cx)}" cy="{num(y)}" r="{num(r - 2.4)}" fill="{c}"/>' if row.get("tag") else "")
    return lines + flow + nodes


def ref(x, y, label, colour):
    w = width(label, 10) + 12
    return f'<rect x="{num(x)}" y="{num(y - 11.5)}" width="{num(w)}" height="16" rx="8" fill="{colour}" fill-opacity=".16" stroke="{colour}" stroke-opacity=".7"/>' + text(x + 6, y, label, 10, colour, weight=600), w


def refs(row):
    """The labels git would print: HEAD, a tag, and the branch name on the tip of a branch."""
    colour = {b[0]: b[1] for b in BRANCHES}
    tip = next(r for r in CAREER if r["branch"] == row["branch"]) is row
    out = [("HEAD -> main", BLUE)] if row.get("head") else [(row["branch"], colour[row["branch"]])] if tip else []
    return out + ([(f"tag: {row['tag']}", YELLOW)] if row.get("tag") else [])


def card(W):
    big, wide = W > 400, W == 900
    pad = 20 if wide else 16 if big else 10
    pitch, first = (33, 62) if wide else (47, 62) if big else (57, 58)
    lane = (lambda i: pad + 12.0 + i * 22) if big else (lambda i: pad + 7.0 + i * 13)
    ys = [float(first + i * pitch) for i in range(len(CAREER))]
    x = lane(len(BRANCHES) - 1) + (24 if big else 14)
    out = [graph(CAREER, lane, ys, 5 if big else 4.4)]
    for row, y in zip(CAREER, ys):
        commit = sha1((row["when"] + row["title"]).encode()).hexdigest()[:7]
        if wide:
            out.append(text(x, y + 4, commit, 11, YELLOW, attrs=' opacity=".75"') + text(x + 60, y + 4, row["when"], 11, DIM))
            cx = x + 190
            for label, c in refs(row):
                pill, w = ref(cx, y + 3.6, label, c)
                out.append(pill)
                cx += w + 8
            out.append(text(cx, y + 4.4, row["title"], 12.8, WHITE, weight=700))
            if row.get("note"):
                out.append(text(cx + width(row["title"], 12.8) + 12, y + 4.4, row["note"], 11.6, "#aeb9c5"))
        else:
            size, small = (12.8, 11) if big else (11.6, 10.2)
            out.append(text(x, y + 4.2, row["title"], size, WHITE, weight=700))
            if big:
                cx = x + width(row["title"], size) + 10
                for label, c in refs(row):
                    pill, w = ref(cx, y + 3.8, label, c)
                    out.append(pill)
                    cx += w + 7
                out.append(text(W - pad - 4, y + 4, row["when"], 10.8, DIM, "end"))
                if row.get("note"):
                    out.append(text(x, y + 21, row["note"], small, "#aeb9c5"))
            else:
                out.append(text(x, y + 18.6, row.get("note", "")[:46], small, "#aeb9c5") if row.get("note") else "")
                out.append(text(x, y + (32 if row.get("note") else 18.6), row["when"], 10, FAINT if row.get("note") else DIM))
    css = (".flow{stroke-dasharray:1.5 30;animation:flow 3s infinite steps(21)}" + keyframes("flow", 3, [(0, "stroke-dashoffset:31.5"), (3, "stroke-dashoffset:0")])
           + ".head{animation:head 1.6s infinite step-end}" + keyframes("head", 1.6, [(0, "opacity:1"), (.8, "opacity:.35")]))
    last = 26 if wide else 40 if big else 46
    return window(W, round(ys[-1] + last), "git log --graph career" if not wide else "git log --graph --decorate career", "".join(out), "", css)


def main():
    words = "How I got here, as a git log. " + ". ".join(f"{r['when']}: {r['title']}" + (f", {r['note']}" if r.get("note") else "") for r in CAREER) + "."
    save({"journey.svg": card(900), "journey-medium.svg": card(600), "journey-mobile.svg": card(346)}, {"journey.svg": words})


if __name__ == "__main__":
    main()
