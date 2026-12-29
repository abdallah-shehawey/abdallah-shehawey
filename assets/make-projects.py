#!/usr/bin/env python3
"""Six project cards, each with the animation my portfolio shows for that project.

    python3 assets/make-projects.py

400px wide on purpose: two fit side by side in GitHub's README column, one on a phone.
"""

from kit import save
from portfolio import BACK, DIM, INK, LINE, TEAL, card, drawing, icon, label, tags

W, H = 400, 396


def project(art, logo, title, lines, tools):
    picture, ends = drawing(art, 0, 0, W)
    y = ends + 14
    body = (f'<rect width="{W}" height="{ends:g}" fill="{BACK}"/>{picture}<path d="M0 {ends:g}H{W}" stroke="{LINE}"/>'
            f'<rect x="18" y="{y:g}" width="38" height="38" rx="8" fill="{TEAL}" fill-opacity=".1"/>{icon(logo, 26, y + 8, 22)}'
            + label(68, y + 25, title, 16.5, INK) + icon("github", W - 36, y + 10, 18)
            + "".join(label(18, y + 61 + i * 18, line, 13.2, DIM) for i, line in enumerate(lines))
            + tags(18, y + 93, W - 36, tools)[0])
    return card(W, H, title, body)


def main():
    save({
        "projects/stm32-drivers.svg": project("stm32-cots", "st", "Bare-metal STM32 drivers",
            ("MCAL and HAL for the F446, F401 and F103,", "register by register, no vendor HAL."),
            [("Embedded C", "embedded-c"), ("ARM Cortex-M", "arm"), ("STM32", "st")]),
        "projects/rtos-avr.svg": project("rtos-avr", "freertos", "An RTOS for AVR",
            ("A small kernel for the ATmega32 that can", "create, suspend, resume and delete tasks."),
            [("Embedded C", "embedded-c"), ("AVR", "avr"), ("Scheduler", None)]),
        "projects/embedded-linux-notes.svg": project("embedded-linux", "linux", "Embedded Linux notes",
            ("Yocto, QEMU, Raspberry Pi and Linux admin,", "written down while I learn them."),
            [("Embedded Linux", "linux"), ("Raspberry Pi", "raspberrypi"), ("Notes", None)]),
        "projects/system-programming.svg": project("system-programming", "terminal", "System programming in Linux",
            ("cp, mv, echo and four shells from scratch,", "during my STMicroelectronics training."),
            [("C", "c"), ("Linux", "linux"), ("Syscalls", "terminal")]),
        "projects/whatsapp-desktop.svg": project("whatsapp-desktop", "whatsapp", "WhatsApp Desktop for Linux",
            ("Tray icon, calls, native notifications, and", "Arabic that reads the right way."),
            [("JavaScript", None), ("Electron", None), ("Linux", "linux")]),
        "projects/shinux-repo.svg": project("shinux-repo", "package", "shinux package repository",
            ("My tools as signed packages for dnf, apt", "and Arch. One command adds it."),
            [("Shell", "terminal"), ("Linux", "linux"), ("Packaging", None)]),
    })


if __name__ == "__main__":
    main()
