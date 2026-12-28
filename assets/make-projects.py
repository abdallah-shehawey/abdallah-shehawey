#!/usr/bin/env python3
"""Six project cards, each with a small moving picture of what the project does.

    python3 assets/make-projects.py

400px wide on purpose: two fit side by side in GitHub's README column, one on a phone.
"""

from kit import (BLUE, DIM, FAINT, GREEN, LINE, MONO, ORANGE, PURPLE, RED, TEXT, WHITE, YELLOW, blink,
                 escape, keyframes, num, save, text, width)

W, H, ART = 400, 188, 104
LANGUAGE = {"C": "#8b9bb0", "JavaScript": "#f1e05a", "Shell": "#89e051", "Notes": "#58a6ff"}


def card(art, css, title, language, lines):
    lw = width(language, 11)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">
  <title>{escape(title)}</title>
  <defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#121820"/><stop offset="1" stop-color="#1a212b"/></linearGradient>
    <clipPath id="art"><path d="M1 13a12 12 0 0 1 12-12H{W - 13}a12 12 0 0 1 12 12V{ART}H1Z"/></clipPath></defs>
  <style>text{{font-family:{MONO};font-variant-ligatures:none;white-space:pre}}{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
  <rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="12" fill="url(#bg)"/>
  <g clip-path="url(#art)"><rect width="{W}" height="{ART}" fill="#0b1017"/>{art}</g>
  <path d="M1 {ART}H{W - 1}" stroke="{LINE}"/>
  {text(18, 131, title, 15.5, WHITE, weight=700)}
  <circle cx="{num(W - 18 - lw - 10)}" cy="126.5" r="4.6" fill="{LANGUAGE[language]}"/>{text(W - 18, 130.5, language, 11, DIM, "end")}
  {text(18, 153, lines[0], 12.6, "#b6c0cb")}{text(18, 171, lines[1], 12.6, "#b6c0cb")}
  <rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="12" fill="none" stroke="#3a4552" stroke-width="1.5"/>
</svg>
'''


def drivers():
    """GPIOA->ODR on a Nucleo-F446RE: bit 5 drives LD2."""
    out = [text(18, 30, "GPIOA->ODR", 13.5, BLUE, weight=700), text(18 + width("GPIOA->ODR ", 13.5), 30, "^=", 13.5, DIM),
           text(18 + width("GPIOA->ODR ^= ", 13.5), 30, "(1u << 5);", 13.5, TEXT)]
    for i in range(16):
        bit, x = 15 - i, 18 + i * 19.7
        hot = bit == 5
        out.append(f'<rect x="{num(x)}" y="47" width="17.4" height="23" rx="3.5" fill="{BLUE if hot else "#151c26"}" fill-opacity="{.16 if hot else 1}" stroke="{BLUE if hot else "#2b3440"}"/>'
                   + (f'<g class="off">{text(x + 8.7, 63, "0", 12.5, TEXT, "middle", 700)}</g><g class="on"><rect x="{num(x)}" y="47" width="17.4" height="23" rx="3.5" fill="{BLUE}"/>{text(x + 8.7, 63, "1", 12.5, "#04121f", "middle", 700)}</g>'
                      if hot else text(x + 8.7, 63, "0", 12.5, "#4d5866", "middle"))
                   + text(x + 8.7, 84, str(bit), 8.6, BLUE if hot else FAINT, "middle"))
    out.append(f'<rect x="349" y="42" width="34" height="32" rx="6" fill="#0d2a1c" stroke="#1d5a3b"/><circle cx="366" cy="58" r="7.5" fill="#143d26" stroke="#2b7a4e"/>'
               f'<g class="on"><circle cx="366" cy="58" r="22" fill="{GREEN}" opacity=".18"/><circle cx="366" cy="58" r="13" fill="{GREEN}" opacity=".35"/><circle cx="366" cy="58" r="7.5" fill="#7ee787"/></g>' + text(366, 88, "LD2", 9, DIM, "middle"))
    css = ".on{animation:on 1.6s infinite step-end}.off{opacity:0;animation:off 1.6s infinite step-end}" + blink("on", 1.6, [(0, .8)]) + blink("off", 1.6, [(.8, 1.6)])
    return card("".join(out), css, "Bare-metal STM32 drivers", "C", ("MCAL and HAL for the F446, F401 and F103,", "register by register, no vendor HAL."))


def rtos():
    """A schedule: whoever is ready with the highest priority runs, idle fills the gaps."""
    T, x0, w = 9, 78, 304
    names = [("task 1", RED), ("task 2", YELLOW), ("task 3", BLUE), ("idle", "#5d6877")]
    runs = [[(0, 1), (4, 5), (8, 9)], [(1, 2.5), (5, 6.5)], [(2.5, 4), (6.5, 7.2)], [(7.2, 8)]]
    out, y = [], lambda r: 15 + r * 21
    for r, (name, colour) in enumerate(names):
        out.append(text(18, y(r) + 11.5, name, 10.6, DIM) + f'<path d="M{x0} {y(r) + 14.5}h{w}" stroke="#1d2530"/>')
        out += [f'<rect x="{num(x0 + a / T * w)}" y="{y(r)}" width="{num((b - a) / T * w - 1.5)}" height="14" rx="3" fill="{colour}" fill-opacity=".85"/>' for a, b in runs[r]]
    out.append("".join(f'<path d="M{num(x0 + i / T * w)} 98v4" stroke="{FAINT}"/>' for i in range(T + 1)))
    # what has not happened yet is dimmed by a cover that follows the clock
    out.append(f'<g class="now"><rect x="{x0}" y="8" width="{w + 20}" height="90" fill="#0b1017" fill-opacity=".78"/><path d="M{x0} 8V100" stroke="{WHITE}" stroke-width="1.4"/><path d="M{x0 - 4} 6h8l-4 6Z" fill="{WHITE}"/></g>')
    css = f".now{{transform:translateX({num(w * .62)}px);animation:now {T}s infinite steps(72,end)}}" + keyframes("now", T, [(0, "transform:translateX(0)"), (T, f"transform:translateX({w}px)")])
    return card("".join(out), css, "An RTOS for AVR", "C", ("A small kernel for the ATmega32 that can", "create, suspend, resume and delete tasks."))


def notes():
    """The layers of an embedded Linux system, powering up from the bottom."""
    layers = [("SoC", "#8b949e"), ("U-Boot", ORANGE), ("kernel", YELLOW), ("root filesystem", GREEN), ("your app", BLUE)]
    T, out, css = 7, [], ""
    for i, (name, c) in enumerate(layers):
        y, x = 80 - i * 15.5, 62
        slab = lambda fill, o, s: (f'<path d="M{x} {num(y)}l34-13h118l-34 13Z" fill="{fill}" fill-opacity="{o}" stroke="{s}"/>'
                                   f'<path d="M{x} {num(y)}h118v7h-118Zm118 0l34-13v7l-34 13Z" fill="{fill}" fill-opacity="{o * .7:.2f}" stroke="{s}"/>')
        out.append(slab("#2b3440", .55, "#3a4552") + text(258, y + 1.5, name, 11, FAINT) + f'<path d="M{x + 156} {num(y - 3)}H250" stroke="{LINE}"/>')
        out.append(f'<g class="l{i}">{slab(c, .62, c)}<path d="M{x + 156} {num(y - 3)}H250" stroke="{c}"/>{text(258, y + 1.5, name, 11, TEXT)}</g>')
        css += f".l{i}{{animation:l{i} {T}s infinite step-end}}" + blink(f"l{i}", T, [(.4 + i * .75, T - .3)])
    return card("".join(out), css, "Embedded Linux notes", "Notes", ("Yocto, QEMU, Raspberry Pi and Linux admin,", "written down while I learn them."))


def shells():
    """femto < pico < nano < micro: each shell in the training does more than the last."""
    out, x, css = [], 22, ""
    for i, (name, w, h) in enumerate((("femto", 56, 36), ("pico", 70, 48), ("nano", 84, 60), ("micro", 98, 72))):
        y = 90 - h
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="#151c26" stroke="#3a4552"/><path d="M{x} {y + 13}h{w}" stroke="#3a4552"/>'
                   f'<circle cx="{x + 8}" cy="{y + 6.7}" r="2" fill="{BLUE}"/><circle cx="{x + 15}" cy="{y + 6.7}" r="2" fill="#5d6877"/>' + text(x + w - 6, y + 10, name, 8.8, DIM, "end"))
        for r in range(i):
            out.append(f'<path d="M{x + 9} {y + 25 + r * 12}h{num(w * (.62 - .12 * (r % 2)))}" stroke="#34404e" stroke-width="3.4" stroke-linecap="round"/>')
        by = y + 28 + i * 12
        out.append(text(x + 7, by, "$", 11, GREEN, weight=700) + f'<rect class="c{i}" x="{x + 17}" y="{by - 9}" width="6" height="11" fill="{TEXT}"/>')
        css += f".c{i}{{animation:c 1.1s {num(i * .22)}s infinite step-end}}"
        x += w
        if i < 3:
            out.append(text(x + 8, 74, "<", 13, FAINT, "middle"))
        x += 16
    return card("".join(out), css + blink("c", 1.1, [(0, .6)]), "System programming in Linux", "C", ("cp, mv, echo and four shells from scratch,", "during my STMicroelectronics training."))


def whatsapp():
    """Arabic on the right side of the bubble, a reply on the way, and a real notification."""
    font = "font-family:'Noto Sans Arabic','Noto Naskh Arabic','Segoe UI',Tahoma,system-ui,sans-serif"
    ar = lambda x, y, s: f'<text x="{x}" y="{y}" font-size="14.5" fill="#e9edef" direction="rtl" text-anchor="start" style="{font}">{s}</text>'
    dots = "".join(f'<circle class="d{i}" cx="{42 + i * 11}" cy="86" r="3.6" fill="#9fb0ba"/>' for i in range(3))
    out = (f'<circle cx="24" cy="26" r="0"/><path d="M22 14h118a8 8 0 0 1 8 8v14a8 8 0 0 1-8 8H30a8 8 0 0 1-8-8Z" fill="#202c33"/>{ar(138, 34, "السلام عليكم")}'
           f'<path d="M210 50H84a8 8 0 0 0-8 8v8a8 8 0 0 0 8 8h118a8 8 0 0 0 8-8Z" fill="#005c4b"/>{ar(200, 67.5, "وعليكم السلام")}<path d="m84 63 3 3 6-7M90 65l1.4 1.2 6-7" fill="none" stroke="#53bdeb" stroke-width="1.5"/>'
           f'<rect x="26" y="77" width="54" height="18" rx="9" fill="#202c33"/>{dots}'
           f'<path d="M232 0V104" stroke="{LINE}"/><rect x="233" width="167" height="17" fill="#161d27"/><g class="tray"><circle cx="372" cy="8.5" r="5" fill="#25d366"/><circle cx="377" cy="5" r="3" fill="{RED}"/></g><path d="M344 5.5h9v6h-9ZM325 11l4-6 4 6Z" fill="#5d6877"/>'
           f'<g class="toast"><rect x="246" y="32" width="142" height="48" rx="8" fill="#1f2833" stroke="#3a4552"/><circle cx="266" cy="56" r="11" fill="#25d366"/><path d="M261 57.5a5 5 0 1 1 3 3.6l-3.6 1Z" fill="none" stroke="#fff" stroke-width="1.7"/>'
           + text(284, 53, "New message", 10.8, WHITE, weight=700) + text(284, 68, "now, on Linux", 10, DIM) + "</g>")
    T = 6
    css = (f".toast{{animation:toast {T}s infinite step-end}}.tray{{animation:toast {T}s infinite step-end}}" + blink("toast", T, [(1.6, T)])
           + "".join(f".d{i}{{animation:dot 1.2s {num(i * .2)}s infinite step-end}}" for i in range(3)) + keyframes("dot", 1.2, [(0, "transform:translateY(-3px)"), (.25, "transform:none")]))
    return card(out, css, "WhatsApp Desktop for Linux", "JavaScript", ("Tray icon, calls, native notifications, and", "Arabic that reads the right way."))


def packages():
    """One command, then a normal install."""
    T, size, cmd = 8, 11.6, "sudo dnf install whatsapp-desktop"
    w = width(cmd, size)
    out = (text(18, 28, "$", size, GREEN, weight=700) + text(32, 28, cmd, size, TEXT)
           + f'<g class="type"><rect x="32" y="15" width="{num(w + 12)}" height="18" fill="#0b1017"/><rect x="32" y="18" width="7" height="13" fill="{BLUE}"/></g>'
           + f'<g class="s1">{text(18, 50, "Downloading", size, DIM)}<rect x="106" y="42" width="190" height="8" rx="4" fill="#1b222c"/><g class="bar"><rect x="106" y="42" width="190" height="8" rx="4" fill="{BLUE}"/></g></g>'
           + f'<g class="s2">{text(18, 70, "GPG signature", size, DIM)}{text(120, 70, "good", size, GREEN, weight=700)}</g>'
           + f'<g class="s3">{text(18, 90, "Complete!", size, GREEN, weight=700)}</g>')
    for i, (name, c) in enumerate((("rpm", RED), ("deb", ORANGE), ("arch", BLUE))):
        y = 14 + i * 28
        out += f'<path d="M326 {y + 6}l28-6 28 6v13l-28 6-28-6Z" fill="{c}" fill-opacity=".13" stroke="{c}" stroke-opacity=".8" stroke-linejoin="round"/>' + text(354, y + 16, name, 10.4, c, "middle", 700)
    css = (f".type{{transform:translateX({num(w)}px);animation:type {T}s infinite steps(33,end)}}" + keyframes("type", T, [(0, "transform:translateX(0)"), (2.2, f"transform:translateX({num(w)}px)"), (T, f"transform:translateX({num(w)}px)")])
           + f".bar{{transform-origin:106px 0;animation:bar {T}s infinite steps(10,end)}}" + keyframes("bar", T, [(0, "transform:scaleX(0)"), (2.6, "transform:scaleX(0)"), (4.4, "transform:scaleX(1)"), (T, "transform:scaleX(1)")])
           + "".join(f".s{i}{{animation:s{i} {T}s infinite step-end}}" + blink(f"s{i}", T, [(t, T)]) for i, t in ((1, 2.5), (2, 4.6), (3, 5.2))))
    return card(out, css, "shinux package repository", "Shell", ("My tools as signed packages for dnf, apt", "and Arch. One command adds it."))


def main():
    save({"projects/stm32-drivers.svg": drivers(), "projects/rtos-avr.svg": rtos(), "projects/embedded-linux-notes.svg": notes(),
          "projects/system-programming.svg": shells(), "projects/whatsapp-desktop.svg": whatsapp(), "projects/shinux-repo.svg": packages()})


if __name__ == "__main__":
    main()
