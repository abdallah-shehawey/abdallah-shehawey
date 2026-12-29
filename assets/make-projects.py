#!/usr/bin/env python3
"""Six project cards, each with a moving picture of what the project's code does.

    python3 assets/make-projects.py

400px wide on purpose: two fit side by side in GitHub's README column, one on a phone.
The pictures are in assets/art, see drawing.py.
"""

from drawing import drawing
from kit import DIM, LINE, MONO, WHITE, escape, num, save, text, width

W, H, ART = 400, 334, 250
LANGUAGE = {"C": "#8b9bb0", "JavaScript": "#f1e05a", "Shell": "#89e051", "Notes": "#58a6ff"}


def card(art, title, language, lines):
    lw = width(language, 11)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">
  <title>{escape(title)}</title>
  <defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#121820"/><stop offset="1" stop-color="#1a212b"/></linearGradient>
    <clipPath id="art"><path d="M1 13a12 12 0 0 1 12-12H{W - 13}a12 12 0 0 1 12 12V{ART}H1Z"/></clipPath></defs>
  <style>text{{font-family:{MONO};font-variant-ligatures:none;white-space:pre}}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
  <rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="12" fill="url(#bg)"/>
  <g clip-path="url(#art)"><rect width="{W}" height="{ART}" fill="#0b1017"/>{drawing(art, 0, 0, W)[0]}</g>
  <path d="M1 {ART}H{W - 1}" stroke="{LINE}"/>
  {text(18, ART + 27, title, 15.5, WHITE, weight=700)}
  <circle cx="{num(W - 18 - lw - 10)}" cy="{ART + 22.5}" r="4.6" fill="{LANGUAGE[language]}"/>{text(W - 18, ART + 26.5, language, 11, DIM, "end")}
  {text(18, ART + 49, lines[0], 12.6, "#b6c0cb")}{text(18, ART + 67, lines[1], 12.6, "#b6c0cb")}
  <rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="12" fill="none" stroke="#3a4552" stroke-width="1.5"/>
</svg>
'''


def main():
    save({
        "projects/stm32-drivers.svg": card("stm32-cots", "Bare-metal STM32 drivers", "C",
            ("MCAL and HAL for the F446, F401 and F103,", "register by register, no vendor HAL.")),
        "projects/rtos-avr.svg": card("rtos-avr", "An RTOS for AVR", "C",
            ("A small kernel for the ATmega32 that can", "create, suspend, resume and delete tasks.")),
        "projects/embedded-linux-notes.svg": card("embedded-linux", "Embedded Linux notes", "Notes",
            ("Yocto, QEMU, Raspberry Pi and Linux admin,", "written down while I learn them.")),
        "projects/system-programming.svg": card("system-programming", "System programming in Linux", "C",
            ("cp, mv, echo and four shells from scratch,", "during my STMicroelectronics training.")),
        "projects/whatsapp-desktop.svg": card("whatsapp-desktop", "WhatsApp Desktop for Linux", "JavaScript",
            ("Tray icon, calls, native notifications, and", "Arabic that reads the right way.")),
        "projects/shinux-repo.svg": card("shinux-repo", "shinux package repository", "Shell",
            ("My tools as signed packages for dnf, apt", "and Arch. One command adds it.")),
    })


if __name__ == "__main__":
    main()
