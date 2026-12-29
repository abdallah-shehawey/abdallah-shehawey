#!/usr/bin/env python3
"""The graduation project at work: one message on its way through the car, 28 seconds a round.

    python3 assets/make-v2x.py

It is sent over ESP-NOW, handed from the ESP32 to the STM32 over UART, checked by one of the
five modules and answered by the Raspberry Pi, eight times slower than in the car. The drawing
is assets/art/v2x-live.svg, see drawing.py. With animations off it shows second 4.3, a forward
collision being stopped.
"""

from drawing import drawing
from kit import BLUE, DIM, LINE, WHITE, blink, num, save, text, width, window

T = 28
SPECS = {
    "Project": "V2X Collision Avoidance",
    "Role": "Team lead of eight",
    "Grade": "Excellent",
    "Safety": "STM32F446RE, FreeRTOS",
    "Radio": "2x ESP32-S3, ESP-NOW",
    "Host": "Raspberry Pi, Python",
    "Light": "Traffic light over MQTT",
    "Camera": "Pedestrians, ONNX model",
    "Guard": "Blocks every unsafe move",
}
# The module at work in the drawing, and since when. The rows light up with it.
MODULES = [("FCW", "Forward collision", 0), ("EEBL", "Emergency brake light", 6.4), ("BSW", "Blind spot", 11.2),
           ("DNPW", "Do not pass", 17.6), ("IMA", "Intersection", 22.4)]


def spaced(x, y, s, size, fill, gap):
    """Small letter-spaced capitals, the way the banner names its panels."""
    return (f'<text x="{num(float(x))}" y="{num(float(y))}" font-size="{size}" fill="{fill}" letter-spacing="{gap}" '
            f'textLength="{num(width(s, size) + gap * len(s))}">{s}</text>')


def panel(x, y, w, h):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{num(float(h))}" rx="12" fill="#161b22" fill-opacity=".42" stroke="url(#edge)" stroke-opacity=".42"/>'


def heading(x, y, right, s, size, fill, weight=None):
    end = x + width(s, size) + 12
    return text(x, y, s, size, fill, weight=weight) + f'<path d="M{num(end)} {num(y - 4)}H{right}" stroke="#30363d"/>'


def row(x, y, key, value, size, column):
    """`Key: ..... value`, as in the banner."""
    start = x + max(width(key + ":", size) + 8, column * .62)
    return (text(x, y, key + ":", size, BLUE, weight=600) + text(x + column, y, value, size, "#c9d1d9")
            + f'<path d="M{num(start)} {num(y - 3)}H{num(x + column - 8.0)}" stroke="#3d4855" stroke-dasharray="1.5 3.5" stroke-linecap="round"/>')


def road(x, y, w, radius=10):
    """The drawing in its own frame. Returns markup, height and the clip it needs."""
    picture, h = drawing("v2x-live", x, y, w)
    box = f'x="{x}" y="{y}" width="{w}" height="{num(h)}" rx="{radius}"'
    edge = f'<rect {box} fill="none" stroke="{LINE}"/>' if radius else f'<path d="M{x} {num(y + h)}h{w}" stroke="{LINE}"/>'
    return f'<g clip-path="url(#road)"><rect {box} fill="#0b1017"/>{picture}</g>{edge}', h, f'<clipPath id="road"><rect {box}/></clipPath>'


def wide():
    """The car on the right, its data sheet on the left."""
    W, pad, top, side, size, step = 900, 18, 48, 388, 12, 21.6
    x = pad + side + 14
    picture, h, clip = road(x, top, W - pad - x)
    left, right, column = pad + 14, pad + side - 14, 94
    out = [panel(pad, top, side, h), spaced(left, top + 19, "V2X / GRADUATION PROJECT", 8.5, "#6e7b8b", 1.5)]
    css, y = "", top + 48.0

    def rows(names):
        nonlocal y
        for name in names:
            y += step
            out.append(row(left + 10, y, name, SPECS[name], size, column))
        y += step + 11

    out.append(heading(left, y, right, "shehawey@v2x", size, WHITE, 600))
    rows(["Project", "Role", "Grade"])
    out.append(heading(left, y, right, "- ON BOARD", 10.5, DIM))
    rows(["Safety", "Radio", "Host"])
    out.append(heading(left, y, right, "- SAFETY MODULES, EVERY 50 MS", 10.5, DIM))
    for i, (name, words, start) in enumerate(MODULES):
        y += step
        end = MODULES[i + 1][2] if i < len(MODULES) - 1 else T
        out.append(f'<g class="m{i}"><rect x="{left}" y="{num(y - 14.5)}" width="{right - left}" height="20.5" rx="5" fill="{BLUE}" fill-opacity=".13"/>'
                   f'<path d="M{left} {num(y - 10)}v11.5" stroke="{BLUE}" stroke-width="2.4" stroke-linecap="round"/></g>' + row(left + 10, y, name, words, size, column))
        css += f".m{i}{{opacity:{int(start <= 4.3 < end)};animation:m{i} {T}s infinite step-end}}" + blink(f"m{i}", T, [(start, end)])
    y += step + 11
    out.append(heading(left, y, right, "- ON THE ROAD", 10.5, DIM))
    rows(["Light", "Camera", "Guard"])
    out.append(spaced(left, top + h - 14, "ONE MESSAGE AT A TIME, SLOWED DOWN 8 TIMES", 8.5, DIM, 1.3))
    return window(W, round(top + h + pad), "./v2x --live", picture + "".join(out), clip, css)


def stacked(W, pad, top, size, step, columns, column, names):
    """The car first, what it is made of below."""
    picture, h, clip = road(pad, top, W - 2 * pad, 10 if W > 400 else 0)
    y, lines = top + h + (12 if W > 400 else 0), -(-len(names) // columns)
    x, w = max(pad, 14), W - 2 * max(pad, 14)
    ph = 30 + lines * step + 6
    out = [panel(x, round(y), w, ph) if W > 400 else ""]
    out.append(spaced(x + 14 if W > 400 else x + 4, y + 20, "V2X / GRADUATION PROJECT", 8.5, "#6e7b8b", 1.5))
    for i, name in enumerate(names):
        out.append(row(x + (16 if W > 400 else 4) + i % columns * (w / columns), y + 24 + (i // columns + .8) * step, name, SPECS[name], size, column))
    return window(W, round(y + ph + (16 if W > 400 else 10)), "./v2x --live", picture + "".join(out), clip)


def main():
    save({"v2x.svg": wide(),
          "v2x-medium.svg": stacked(600, 16, 48, 11.4, 21, 2, 74, ["Project", "Safety", "Role", "Radio", "Grade", "Host"]),
          "v2x-mobile.svg": stacked(346, 3, 32, 12, 22, 1, 84, ["Project", "Role", "Safety", "Radio", "Host"])},
         {"v2x.svg": "Animation of my graduation project, slowed down eight times to follow one message. Another car sends it over ESP-NOW, an ESP32-S3 hands it to the STM32F446RE over UART, "
                     "one of the five safety modules sets its two flag bits, the buzzer and the LEDs answer, and the Raspberry Pi blocks the unsafe move. "
                     "Forward collision, emergency brake light, blind spot, do not pass and intersection take turns."})


if __name__ == "__main__":
    main()
