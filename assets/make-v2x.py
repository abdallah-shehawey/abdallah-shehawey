#!/usr/bin/env python3
"""The graduation project as a 16 second story: two scaled cars, a traffic light and a pedestrian.

    python3 assets/make-v2x.py

Every number below is a second on the same clock, so the cars, the radio waves, the lamps
and the status panel stay in step. With animations off it shows second 2.6, mid-braking.
"""

from kit import (BLUE, DIM, FAINT, GREEN, LINE, ORANGE, PANEL, RED, TEAL, TEXT, WHITE, YELLOW, blink,
                 keyframes, logo_size, num, save, symbols, text, width, window)

T = 16
HEARD, CRITICAL, PASSED = 1.4, 2.1, 4.7            # the crossing car, over ESP-NOW
LIGHT_RED, LIGHT_GREEN = 7.0, 12.9                 # the traffic light, over MQTT
SEEN, GONE = 8.9, 12.5                             # the pedestrian, by camera
STILL = 2.6

WIDE = dict(sw=600, sh=300, lane=42, ry=112, vx=166, cw=438, k=1.0)
SMALL = dict(sw=322, sh=240, lane=33, ry=98, vx=84, cw=244, k=.76)


class Clock:
    """Collects the CSS of everything that moves."""

    def __init__(self):
        self.css, self.n = [], 0

    def on(self, *spans):
        """Class of something visible only during the given (from, to) spans."""
        self.n += 1
        base = int(any(a <= STILL < b for a, b in spans))
        self.css.append(f".t{self.n}{{opacity:{base};animation:t{self.n} {T}s infinite step-end}}" + blink(f"t{self.n}", T, spans))
        return f"t{self.n}"

    def move(self, still, *stops):
        """Class of something that travels: (second, x, y, easing to the next stop)."""
        self.n += 1
        css = [(t, f"transform:translate({num(float(x))}px,{num(float(y))}px)" + (f";animation-timing-function:{e}" if e else "")) for t, x, y, e in stops]
        self.css.append(f".t{self.n}{{transform:translate({num(float(still[0]))}px,{num(float(still[1]))}px);animation:t{self.n} {T}s infinite linear}}" + keyframes(f"t{self.n}", T, css))
        return f"t{self.n}"


def car(colour, dark, brake=""):
    """A scaled car from above, heading right: four wheels, a chassis, the board on top."""
    wheels = "".join(f'<rect x="{x}" y="{y}" width="14" height="7" rx="2.5" fill="#05080c" stroke="#4a5563" stroke-width=".8"/>' for x in (-23, 9) for y in (-17.5, 10.5))
    return (f'{wheels}<rect x="-28" y="-12.5" width="56" height="25" rx="7" fill="{dark}" stroke="{colour}" stroke-width="1.6"/>'
            f'<path d="M15-9.5h5.5a5 5 0 0 1 5 5v9a5 5 0 0 1-5 5H15Z" fill="{colour}" fill-opacity=".45"/>'
            '<rect x="-19" y="-8.5" width="29" height="17" rx="2" fill="#12692f" stroke="#3fb950" stroke-width=".8"/>'
            '<rect x="-9" y="-4.5" width="9" height="9" rx="1" fill="#0b0f15"/><path d="M-16-6v12M4-6v12" stroke="#e3b341" stroke-width="1.6" stroke-dasharray="1.6 1.4"/>'
            '<path d="M27-9v4M27 5v4" stroke="#fff3c4" stroke-width="2.4" stroke-linecap="round"/>'
            + (f'<g class="{brake}"><ellipse cx="-33" cy="0" rx="9" ry="13" fill="{RED}" opacity=".28"/><path d="M-28-9v5M-28 4v5" stroke="{RED}" stroke-width="3.4" stroke-linecap="round"/></g>' if brake else
               '<path d="M-28-9v4M-28 5v4" stroke="#7a2a2a" stroke-width="2.4" stroke-linecap="round"/>'))


def waves(cls, colour):
    return f'<g class="{cls}" fill="none" stroke="{colour}" stroke-width="1.6"><circle class="w" r="46"/><circle class="w w2" r="46"/></g>'


def scene(c, sw, sh, lane, ry, vx, cw, k):
    """The road. Returns markup in a box sw wide and sh tall."""
    road, vroad = 2 * lane, 2 * lane
    ey, ox = ry + 1.5 * lane, vx + lane / 2                     # lanes: ours, theirs
    s0, s1, s2, s3 = -45 * k, vx - 40 * k, cw - 40 * k, sw + 60 * k
    brake = c.on((1.9, 5.3), (7.5, 13.0))
    ego = c.move((s1, ey), (0, s0, ey, "linear"), (1.7, s0 + .74 * (s1 - s0), ey, "cubic-bezier(.2,.7,.45,1)"), (3.0, s1, ey, ""),
                 (5.3, s1, ey, "cubic-bezier(.5,0,.8,.55)"), (6.5, s1 + .36 * (s2 - s1), ey, "linear"), (7.6, s1 + .74 * (s2 - s1), ey, "cubic-bezier(.2,.7,.45,1)"),
                 (9.0, s2, ey, ""), (13.0, s2, ey, "cubic-bezier(.5,0,.8,.55)"), (14.3, s2 + .42 * (s3 - s2), ey, "linear"), (15.4, s3, ey, ""), (T, s3, ey, ""))
    y0, y1 = -45 * k, sh + 45 * k
    other = c.move((ox, y0 + (STILL - 1) / 4 * (y1 - y0)), (0, ox, y0, ""), (1, ox, y0, "linear"), (5, ox, y1, ""), (T, ox, y1, ""))
    px, top, low = cw + 17 * k, ry - 20 * k, ry + road + 20 * k
    person = c.move((px, top), (0, px, top, ""), (9.0, px, top, "linear"), (12.3, px, low, ""), (T - .01, px, low, ""), (T, px, top, ""))
    lx, ly = cw - 14 * k, ry - 40 * k
    packet = c.move((lx, ly), (0, lx, ly, ""), (LIGHT_RED, lx, ly, "ease-in-out"), (LIGHT_RED + .9, s2 - 30 * k, ey, ""), (T, s2 - 30 * k, ey, ""))
    warn, red = c.on((HEARD, PASSED)), c.on((LIGHT_RED, LIGHT_GREEN))
    dash = f'stroke="#e3b341" stroke-opacity=".55" stroke-width="{num(2 * k)}" stroke-dasharray="{num(13 * k)} {num(11 * k)}"'

    def house(x, y, w, h):
        return (f'<rect x="{num(float(x))}" y="{num(float(y))}" width="{num(float(w))}" height="{num(float(h))}" rx="7" fill="#1c2431" stroke="#313c4b"/>'
                f'<rect x="{num(x + 7.0)}" y="{num(y + 7.0)}" width="{num(w - 14.0)}" height="{num(h - 14.0)}" rx="4" fill="none" stroke="#2a3442"/>'
                f'<path d="M{num(x + w * .3)} {num(y + h * .32)}h{num(w * .16)}v{num(h * .2)}h{num(-w * .16)}ZM{num(x + w * .6)} {num(y + h * .55)}h{num(w * .2)}" fill="#232e3d" stroke="#3a4656"/>')

    def tree(x, y, r):
        return f'<circle cx="{num(float(x))}" cy="{num(float(y))}" r="{num(r * k)}" fill="#123524" stroke="#1f5a3a"/><circle cx="{num(x - r * k * .25)}" cy="{num(y - r * k * .25)}" r="{num(r * k * .45)}" fill="#1b4a31"/>'

    m, bottom = 12 * k, ry + road
    right = vx + vroad
    label = lambda cls, x, y, s, col: (f'<g class="{cls}"><rect x="{num(float(x))}" y="{num(float(y))}" width="{num(width(s, 10) + 12)}" height="16" rx="5" fill="#0b1017" stroke="{col}" stroke-opacity=".7"/>'
                                       + text(x + 6, y + 11.4, s, 10, col, weight=600) + "</g>")
    stripes = "".join(f'<rect x="{num(float(cw))}" y="{num(ry + 4 + i * (road - 6) / 7)}" width="{num(34 * k)}" height="{num((road - 6) / 7 * .56)}" fill="#c9d1d9" fill-opacity=".75"/>' for i in range(7))
    return f'''<rect width="{sw}" height="{sh}" fill="#0f1620"/>
  {house(m, m, vx - 2.4 * m, ry - 2.6 * m)}{house(right + 1.4 * m, m, cw - right - 4.6 * m, ry - 2.6 * m)}{house(cw + 58 * k, m, sw - cw - 70 * k, ry - 2.6 * m)}
  {house(m, bottom + 1.6 * m, vx - 2.4 * m, sh - bottom - 2.6 * m)}{house(right + 1.4 * m, bottom + 1.6 * m, (cw - right) * .52, sh - bottom - 2.6 * m)}
  {tree(cw - 34 * k, bottom + 40 * k, 15) + tree(cw - 62 * k, bottom + 66 * k, 11) if k == 1 else ""}{tree(cw + 86 * k, bottom + 34 * k, 17)}{tree(cw + 122 * k, bottom + 62 * k, 12)}
  <path d="M0 {ry}H{sw}V{num(float(bottom))}H0ZM{vx} 0H{num(float(right))}V{sh}H{vx}Z" fill="#232b36"/>
  <path d="M0 {ry}H{vx}V0M{num(float(right))} 0V{ry}H{sw}M0 {num(float(bottom))}H{vx}V{sh}M{num(float(right))} {sh}V{num(float(bottom))}H{sw}" fill="none" stroke="#47525f" stroke-width="1.6"/>
  <path d="M0 {ry + lane}H{num(vx - 8 * k)}M{num(right + 8 * k)} {ry + lane}H{num(cw - 14 * k)}M{num(cw + 46 * k)} {ry + lane}H{sw}M{vx + lane} 0V{num(ry - 8 * k)}M{vx + lane} {num(bottom + 8 * k)}V{sh}" {dash}/>
  <path d="M{num(vx - 5 * k)} {num(float(ry + lane))}V{num(float(bottom))}M{num(cw - 7 * k)} {num(float(ry + lane))}V{num(float(bottom))}" stroke="#c9d1d9" stroke-opacity=".75" stroke-width="{num(3 * k)}"/>
  {stripes}
  <path class="{c.on((SEEN - .1, GONE + .2))}" d="M{num(s2 + 28 * k)} {num(float(ey))}L{num(cw + 78 * k)} {num(ry - 34 * k)}V{num(bottom + 34 * k)}Z" fill="{GREEN}" fill-opacity=".13" stroke="{GREEN}" stroke-opacity=".35"/>
  <g transform="translate({num(lx)} {num(ly)}) scale({k})"><path d="M0 16v16" stroke="#6b7684" stroke-width="3"/><rect x="-8" y="-17" width="16" height="33" rx="5" fill="#0b0f15" stroke="#6b7684"/>
    <circle cy="-8" r="5" fill="#4a1d1f"/><circle cy="7" r="5" fill="{GREEN}"/><g class="{red}"><circle cy="7" r="5.2" fill="#123d1d"/><circle cy="-8" r="12" fill="{RED}" opacity=".25"/><circle cy="-8" r="5.2" fill="{RED}"/></g></g>
  <g class="{person}"><g transform="scale({k})"><g fill="none" stroke="{WHITE}" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"><circle cy="-13" r="3.2" fill="{WHITE}" stroke="none"/><path d="M0-7V2"/>
    <path class="walk" d="M-5 11 0 2 5 11M-5.4-1.5 0-6 5.4-1.5"/><path class="walk b" d="M-1.6 11.5 0 2 2 11.5M-3 1 0-6 3.4 1"/></g>
    <g class="{c.on((SEEN, GONE))}"><path d="M-14-13v-7h7M7-20h7v7M14 10v7H7M-7 17h-7v-7" fill="none" stroke="{GREEN}" stroke-width="2.2"/><rect x="19" y="-10" width="45" height="16" rx="4" fill="{GREEN}"/>{text(23.5, 1.6, "person", 10, "#04260f", weight=700)}</g></g></g>
  <g class="{other}"><g transform="rotate(90) scale({k})">{waves(warn, ORANGE)}{car(ORANGE, "#5a3314")}</g></g>
  <g class="{ego}"><g transform="scale({k})">{waves(warn, BLUE)}{car(BLUE, "#133a73", brake)}</g></g>
  <g class="{c.on((CRITICAL, 3.9))}" transform="translate({num(float(ox))} {num(float(ey))}) scale({k})"><g class="hit"><path d="M0-17 17 0 0 17-17 0Z" fill="{RED}" fill-opacity=".25" stroke="{RED}" stroke-width="2" stroke-linejoin="round"/><path d="M0-8v9M0 6v.6" stroke="{RED}" stroke-width="3" stroke-linecap="round"/></g></g>
  <g class="{packet}"><rect class="{c.on((LIGHT_RED, LIGHT_RED + .9))}" x="-6" y="-4.5" width="12" height="9" rx="2.5" fill="{TEAL}"/></g>
  {label(warn, right + 8 * k, ry - 24 if k == 1 else ry - 21, "ESP-NOW", ORANGE)}{label(c.on((LIGHT_RED, 9.4)), lx - 62 * k - 8, ly - 9, "MQTT", TEAL)}'''


STORY = [((0, HEARD), "Cruising. Nothing on the radio."),
         ((HEARD, PASSED), "A hidden car is coming. The radio hears it."),
         ((PASSED, LIGHT_RED), "Crossing is clear. Go."),
         ((LIGHT_RED, SEEN), "The light sends RED over MQTT. Stop."),
         ((SEEN, LIGHT_GREEN), "The camera sees a person. Wait."),
         ((LIGHT_GREEN, T), "Green, and nobody on the road. Go.")]


def pill(c, right, y, options, size=10.5):
    """A status lamp whose text changes with the clock."""
    out = []
    for label, colour, spans in options:
        w = width(label, size) + 16
        out.append(f'<g class="{c.on(*spans)}"><rect x="{num(right - w)}" y="{num(y - 9.5)}" width="{num(w)}" height="19" rx="6" fill="{colour}" fill-opacity=".16" stroke="{colour}" stroke-opacity=".75"/>'
                   + text(right - w / 2, y + 3.8, label, size, colour, "middle", 700) + "</g>")
    return "".join(out)


def rows(c):
    return [("Crossing car", "V2V, ESP-NOW", [("SAFE", GREEN, [(0, HEARD), (PASSED, T)]), ("WARNING", YELLOW, [(HEARD, CRITICAL)]), ("CRITICAL", RED, [(CRITICAL, PASSED)])]),
            ("Traffic light", "V2N, MQTT", [("GREEN", GREEN, [(0, LIGHT_RED), (LIGHT_GREEN, T)]), ("RED", RED, [(LIGHT_RED, LIGHT_GREEN)])]),
            ("Pedestrian", "V2P, camera + ONNX", [("CLEAR", GREEN, [(0, SEEN), (GONE, T)]), ("PERSON", RED, [(SEEN, GONE)])]),
            ("Safety guard", "drive command", [("GO", GREEN, [(0, 1.9), (5.0, 7.5), (LIGHT_GREEN, T)]), ("BRAKE", RED, [(1.9, 5.0), (7.5, LIGHT_GREEN)])])]


def lamps(c, x, y, w):
    """The five driver-assistance modules on the STM32."""
    out, pitch = [], w / 5
    for i, name in enumerate(("FCW", "EEBL", "BSW", "DNPW", "IMA")):
        cx = x + pitch * (i + .5)
        out.append(f'<circle cx="{num(cx)}" cy="{num(float(y))}" r="4.2" fill="{GREEN}"/>')
        if name == "IMA":
            out.append(f'<circle class="{c.on((HEARD, CRITICAL))}" cx="{num(cx)}" cy="{num(float(y))}" r="4.2" fill="{YELLOW}"/><g class="{c.on((CRITICAL, PASSED))}"><circle cx="{num(cx)}" cy="{num(float(y))}" r="9" fill="{RED}" opacity=".25"/><circle cx="{num(cx)}" cy="{num(float(y))}" r="4.4" fill="{RED}"/></g>')
        out.append(text(cx, y + 18, name, 9.6, DIM, "middle"))
    return "".join(out)


PARTS = [("st", "STM32F446RE", "FreeRTOS safety core", "5 ADAS modules, 50 ms"),
         ("espressif", "2x ESP32-S3", "ESP-NOW radio bridge", "car to car, no Wi-Fi"),
         ("raspberrypi", "Raspberry Pi", "MQTT, camera, dashboard", "phone remote control")]


def part(x, y, w, h, spec):
    logo, name, a, b = spec
    iw, ih = logo_size(logo, 20)
    return (f'<rect x="{num(float(x))}" y="{num(float(y))}" width="{num(float(w))}" height="{h}" rx="9" fill="{PANEL}" stroke="{LINE}"/>'
            f'<use href="#{logo}" x="{num(x + 12.0)}" y="{num(y + 12.0)}" width="{num(iw)}" height="{num(ih)}"/>'
            + text(x + 12 + iw + 8, y + 27, name, 13, WHITE, weight=700) + text(x + 12, y + 49, a, 10.4, TEXT) + text(x + 12, y + 65, b, 10.4, DIM))


def wire(x1, y1, x2, y2, name=""):
    flat = y1 == y2
    d = f"M{num(float(x1))} {num(float(y1))}{'H' + num(float(x2)) if flat else 'V' + num(float(y2))}"
    return (f'<path d="{d}" stroke="{FAINT}" stroke-width="2"/><path class="bus" d="{d}" stroke="{BLUE}" stroke-width="3" stroke-linecap="round"/>'
            + (text((x1 + x2) / 2, y1 - 8, name, 9.4, DIM, "middle") if flat else text(x1 + 9, (y1 + y2) / 2 + 3.4, name, 9.4, DIM)))


def card(W, layout):
    c = Clock()
    pad = 20 if W == 900 else 16 if W == 600 else 12
    top = 48 if W > 400 else 44
    if layout == "side":
        g, scale, sw = WIDE, 1, 600
    elif layout == "stack":
        g, scale, sw = WIDE, (W - 2 * pad) / 600, W - 2 * pad
    else:
        g, scale, sw = SMALL, 1, 322
    sh = g["sh"] * scale
    cap = 26
    road = (f'<g transform="translate({pad} {top})"><g clip-path="url(#road)"><g transform="scale({num(scale) if scale == 1 else round(scale, 4)})">{scene(c, **g)}</g></g>'
            f'<rect y="{num(float(sh))}" width="{sw}" height="{cap}" fill="#0b1017"/><path d="M0 {num(float(sh))}H{sw}" stroke="{LINE}"/>'
            + "".join(f'<g class="{c.on(span)}">{text(12, sh + 17, s, 11 if W > 400 else 10.6, TEXT)}</g>' for span, s in STORY)
            + f'<rect width="{sw}" height="{num(sh + cap)}" rx="10" fill="none" stroke="{LINE}"/></g>')
    y = top + sh + cap
    hud, data = [], rows(c)
    if layout == "side":
        x, w, h = pad + sw + 16, W - 2 * pad - sw - 16, sh + cap
        hud.append(f'<rect x="{x}" y="{top}" width="{w}" height="{num(float(h))}" rx="10" fill="#0b1017" stroke="{LINE}"/>'
                   f'<circle class="beat" cx="{x + 17}" cy="{top + 20}" r="4" fill="{GREEN}"/>' + text(x + 28, top + 24, "safety core", 11.5, WHITE, weight=700) + text(x + w - 14, top + 24, "50 ms cycle", 10.4, DIM, "end")
                   + f'<path d="M{x} {top + 38}h{w}" stroke="{LINE}"/>')
        for i, (name, link, options) in enumerate(data):
            ry = top + 66 + i * 51
            hud.append(text(x + 14, ry - 3, name, 12, TEXT) + text(x + 14, ry + 13, link, 10, DIM) + pill(c, x + w - 14, ry + 1, options)
                       + (f'<path d="M{x + 14} {ry + 25}h{w - 28}" stroke="#1d2530"/>' if i < 3 else ""))
        hud.append(f'<path d="M{x} {top + 262}h{w}" stroke="{LINE}"/>' + text(x + 14, top + 280, "ADAS modules", 10, DIM) + lamps(c, x + 6, top + 299, w - 12))
    else:
        two = W > 400
        w, h = W - 2 * pad, 104 if two else 158
        y += 12
        hud.append(f'<rect x="{pad}" y="{num(float(y))}" width="{w}" height="{h}" rx="10" fill="#0b1017" stroke="{LINE}"/>')
        for i, (name, link, options) in enumerate(data):
            cw = w / 2 if two else w
            rx, ry = pad + (i % 2 * cw if two else 0), y + 28 + (i // 2 * 50 if two else i * 36.5)
            hud.append(text(rx + 14, ry - 3, name, 12, TEXT) + text(rx + 14, ry + 12, link, 10, DIM) + pill(c, rx + cw - 14, ry + 1, options))
        y += h
    y += 24 if W > 400 else 14
    w, chain = W - 2 * pad, []
    if W > 400:
        gap = 54 if W == 900 else 32
        bw = (w - 2 * gap) / 3
        for i, spec in enumerate(PARTS):
            chain.append(part(pad + i * (bw + gap), y, bw, 78, spec))
            if i < 2:
                chain.append(wire(pad + i * (bw + gap) + bw + 3, y + 39, pad + (i + 1) * (bw + gap) - 3, y + 39, "UART"))
        H = y + 78 + 20
    else:
        for i, spec in enumerate(PARTS):
            chain.append(part(pad, y + i * 100, w, 78, spec))
            if i < 2:
                chain.append(wire(W / 2, y + i * 100 + 80, W / 2, y + (i + 1) * 100 - 2, "UART"))
        H = y + 278 + 12
    css = "".join(c.css) + (
        ".w{animation:wave 1.1s infinite linear}.w2{animation-delay:.55s}" + keyframes("wave", 1.1, [(0, "transform:scale(.45);opacity:.9"), (1.1, "transform:scale(1.7);opacity:0")])
        + ".walk{animation:walk .5s infinite step-end}.b{opacity:0;animation-delay:.25s}" + keyframes("walk", .5, [(0, "opacity:1"), (.25, "opacity:0")])
        + ".hit{animation:hit .5s infinite alternate ease-in-out}" + keyframes("hit", 1, [(0, "transform:scale(.88)"), (1, "transform:scale(1.12)")])
        + ".beat{animation:beat 1s infinite step-end}" + keyframes("beat", 1, [(0, "opacity:1"), (.5, "opacity:.25")])
        + ".bus{stroke-dasharray:1 16;animation:bus 1s infinite linear}" + keyframes("bus", 1, [(0, "stroke-dashoffset:17"), (1, "stroke-dashoffset:0")]))
    defs = f'<clipPath id="road"><path d="M0 10a10 10 0 0 1 10-10H{sw - 10}a10 10 0 0 1 10 10V{num(float(sh))}H0Z"/></clipPath>' + symbols([p[0] for p in PARTS])
    return window(W, round(H), "./v2x --simulate", road + "".join(hud) + "".join(chain), defs, css)


def main():
    save({"v2x.svg": card(900, "side"), "v2x-medium.svg": card(600, "stack"), "v2x-mobile.svg": card(346, "phone")},
         {"v2x.svg": "Animation of my graduation project. A scaled car brakes because another car, hidden behind a building, warns it over ESP-NOW. "
                     "Further on a traffic light sends red over MQTT and the camera detects a person crossing, so it stops again. "
                     "Inside: an STM32F446RE with FreeRTOS runs five ADAS modules every 50 ms, two ESP32-S3 boards bridge the radio, and a Raspberry Pi handles MQTT, the ONNX camera and the dashboard."})


if __name__ == "__main__":
    main()
