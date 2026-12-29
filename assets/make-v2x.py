#!/usr/bin/env python3
"""The graduation project: the animation of my portfolio, in the portfolio's card.

    python3 assets/make-v2x.py

One message at a time, eight times slower than the car: sent over ESP-NOW, handed from the
ESP32 to the STM32 over UART, checked by one of the five modules, and answered by the
Raspberry Pi. With animations off it shows second 4.3, a forward collision being stopped.
"""

from kit import save
from portfolio import (BACK, BOX, DIM, GREEN, INK, LINE, SOFT, TEAL, card, drawing, icon, label, measure, pill, tags, wrap)

TITLE = "V2X Collision Avoidance System"
BADGES = [("Graduation Project", "graduation", GREEN), ("2025 – 2026", None, None), ("Graded Excellent", "award", TEAL)]
ROLE = "Graduation Project — Team Lead"
PLACE = ("Electronics & Communication Engineering,", "Al-Azhar University")
STATS = [("5", "ADAS modules"), ("50 ms", "Real-time cycle"), ("4", "V2X domains")]
POINTS = ["STM32F446RE safety core on FreeRTOS: five modules, each graded Safe, Warning or Critical every 50 ms",
          "MCAL and HAL drivers written from scratch in C",
          "Cars talk over ESP-NOW through two ESP32-S3 boards, no Wi-Fi network needed",
          "Raspberry Pi: MQTT traffic light, ONNX pedestrian camera, live dashboard, phone remote",
          "One safety guard blocks every unsafe move"]
TOOLS = [("STM32", "st"), ("FreeRTOS", "freertos"), ("Embedded C", "embedded-c"), ("ESP-NOW", "espressif"),
         ("Raspberry Pi", "raspberrypi"), ("MQTT", None), ("Python", "python"), ("ONNX / YOLO", None)]


def badges(x, y, items, size, height, pad=9, gap=6):
    out = []
    for words, logo, colour in items:
        markup, w = pill(x, y, words, logo, size, height, pad, colour or "#e2e6ea", colour or BOX, colour)
        out.append(markup)
        x += w + gap
    return "".join(out)


def stats(x, y, width, height, big, small):
    w = (width - 20) / 3
    return "".join(f'<rect x="{x + i * (w + 10):.1f}" y="{y}" width="{w:.1f}" height="{height}" rx="8" fill="{BOX}" fill-opacity=".7" stroke="{LINE}"/>'
                   + label(x + i * (w + 10) + w / 2, y + height * .46, value, big, TEAL, "middle")
                   + label(x + i * (w + 10) + w / 2, y + height * .8, name, small, DIM, "middle") for i, (value, name) in enumerate(STATS))


def button(x, y, size=13.5, height=38):
    words = "View on GitHub"
    w = measure(words, size) + 62
    return f'<rect x="{x}" y="{y:g}" width="{w:.1f}" height="{height}" rx="8" fill="{TEAL}"/>{icon("github", x + 18, y + height / 2 - 9, 18, BACK)}' + label(x + 44, y + height / 2 + size * .36, words, size, BACK)


def frame(x, y, width):
    """The drawing with the thin teal edge it has on the site."""
    picture, height = drawing("v2x-live", x, y, width)
    return (f'<g clip-path="url(#art)"><rect x="{x}" y="{y}" width="{width}" height="{height:.1f}" fill="{BACK}"/>{picture}</g>'
            f'<rect x="{x}" y="{y}" width="{width}" height="{height:.1f}" rx="11" fill="none" stroke="{TEAL}" stroke-opacity=".32"/>',
            height, f'<clipPath id="art"><rect x="{x}" y="{y}" width="{width}" height="{height:.1f}" rx="11"/></clipPath>')


def wide():
    """Text on one side, the car's inside on the other, both ending on the same line."""
    W, pad, side = 900, 28, 342
    x = pad + side + 28
    picture, height, clip = frame(x, 52, W - pad - x)
    bottom = 52 + height
    out = [label(x, 40, "// inside the car, every 50 ms", 12, DIM), picture, badges(pad, 26, BADGES, 10.6, 24, 7, 4.5),
           label(pad, 90, "V2X Collision", 33, "url(#ink)"), label(pad, 126, "Avoidance System", 33, "url(#ink)"),
           label(pad, 151, ROLE, 13, TEAL), label(pad, 169, PLACE[0], 12, DIM), label(pad, 184, PLACE[1], 12, DIM),
           stats(pad, 202, side, 52, 18, 10.8)]
    y = 278
    for point in POINTS:
        out.append(f'<path d="M{pad + 1} {y - 8}l5 3.6-5 3.6Z" fill="{GREEN}"/>')
        for line in wrap(point, 12.6, side - 16):
            out.append(label(pad + 16, y, line, 12.6, SOFT))
            y += 16.5
        y += 5
    rows, _ = tags(pad, bottom - 38 - 14 - 78, side, TOOLS, 11.6, 22)
    out += [rows, button(pad, bottom - 38)]
    return card(W, bottom + 28, TITLE, "".join(out), clip)


def medium():
    W, pad = 600, 22
    picture, height, clip = frame(pad, 146, W - 2 * pad)
    y = 146 + height + 14
    rows, end = tags(pad, y, W - 2 * pad, TOOLS, 11.4, 24)
    out = [badges(pad, 22, BADGES, 11.8, 25), label(pad, 84, TITLE, 30, "url(#ink)"), label(pad, 106, ROLE, 13.4, TEAL),
           label(pad, 126, " ".join(PLACE), 12.4, DIM), picture, rows]
    return card(W, end + 22, TITLE, "".join(out), clip)


def phone():
    """The drawing goes edge to edge, or its small print would not survive the shrinking."""
    W, pad = 346, 18
    picture, height = drawing("v2x-live", 0, 144, W)
    y = 144 + height
    out = [badges(pad, 18, [BADGES[0], BADGES[2]], 11.6, 25), label(pad, 74, "V2X Collision", 27, "url(#ink)"), label(pad, 103, "Avoidance System", 27, "url(#ink)"),
           label(pad, 126, ROLE, 13.4, TEAL), f'<rect y="144" width="{W}" height="{height:.1f}" fill="{BACK}"/>{picture}<path d="M0 144H{W}M0 {y:.1f}H{W}" stroke="{LINE}"/>',
           stats(pad, round(y + 16), W - 2 * pad, 56, 19, 11.6)]
    return card(W, y + 16 + 56 + 18, TITLE, "".join(out))


def main():
    save({"v2x.svg": wide(), "v2x-medium.svg": medium(), "v2x-mobile.svg": phone()},
         {"v2x.svg": "Animation of my graduation project, slowed down eight times to follow one message. Another car sends it over ESP-NOW, an ESP32-S3 hands it to the STM32F446RE over UART, "
                     "one of the five safety modules sets its two flag bits, the buzzer and the LEDs answer, and the Raspberry Pi blocks the unsafe move. "
                     "Forward collision, emergency brake light, blind spot, do not pass and intersection take turns."})


if __name__ == "__main__":
    main()
