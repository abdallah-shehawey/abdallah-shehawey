"""Everything about me that the pictures show. Fork this repo, edit this file, run `make`.

A skill is ("Label", "logo"), where logo is a file in assets/logos/. Any viewBox works,
the logo is scaled to fit. Where the logos come from: assets/logos/CREDITS.md.
"""

import os

from kit import BLUE, GREEN, ORANGE, PINK, PURPLE, RED, TEAL, YELLOW

# My GitHub username, which is also the name of this repo. The workflow knows its own.
LOGIN = os.environ.get("GITHUB_REPOSITORY_OWNER") or "abdallah-shehawey"

GROUPS = [
    ("Languages", [
        ("C", "c"), ("Embedded C", "embedded-c"), ("C++", "cplusplus"),
        ("Python", "python"), ("Assembly", "assembly"), ("Bash", "bash"),
        ("Verilog", "verilog"), ("MATLAB", "matlab"),
    ]),
    ("MCUs & RTOS", [
        ("STM32", "st"), ("ARM Cortex-M", "arm"), ("AVR", "avr"),
        ("ATmega32", "atmega"), ("PIC", "pic"), ("ESP32", "espressif"),
        ("FreeRTOS", "freertos"),
    ]),
    ("Automotive", [
        ("AUTOSAR", "autosar"), ("CAN", "can"), ("LIN", "lin"),
        ("DSRC / V2X", "v2x"),
    ]),
    ("Interfaces", [
        ("UART", "uart"), ("SPI", "spi"), ("I2C", "i2c"), ("Ethernet", "ethernet"),
    ]),
    ("PCB Design", [
        ("KiCad", "kicad"), ("Schematic Capture", "schematic"),
        ("PCB Layout & Routing", "pcb"), ("Component Selection", "component"),
        ("ERC / DRC", "erc"), ("Gerber / Drill / BOM", "gerber"),
        ("Proteus", "proteus"),
    ]),
    ("Embedded Linux", [
        ("Linux Kernel", "linux"), ("Device Drivers", "driver"),
        ("Yocto", "yocto"), ("Buildroot", "buildroot"), ("QEMU", "qemu"),
        ("systemd", "service"), ("Raspberry Pi", "raspberrypi"),
    ]),
    ("Toolchain", [
        ("GNU", "gnu"), ("GCC", "gcc"), ("arm-none-eabi-gcc", "arm"),
        ("avr-gcc", "gcc"), ("XC8", "compiler"), ("GDB", "gdb"), ("Make", "make"),
    ]),
    ("IDEs", [
        ("STM32CubeIDE", "cubeide"), ("MPLAB X", "mplab"),
        ("Atmel Studio", "atmel"), ("Keil µVision", "keil"),
        ("VS Code", "vscode"), ("Eclipse", "eclipse"),
    ]),
    ("Debug & Test", [
        ("JTAG / SWD", "jtag"), ("Logic Analyzer", "logic"),
        ("Oscilloscope", "scope"), ("Unit Testing", "test"),
    ]),
    ("OS & DevOps", [
        ("Linux", "linux"), ("Fedora", "fedora"), ("Ubuntu", "ubuntu"),
        ("zsh", "zsh"), ("Git", "git"), ("GitHub", "github"),
        ("Docker", "docker"), ("Ansible", "ansible"), ("Markdown", "markdown"),
    ]),
]

# Pin colour of each group on the chip.
COLOURS = {
    "Languages": BLUE,
    "MCUs & RTOS": ORANGE,
    "Automotive": RED,
    "Interfaces": "#79c0ff",
    "PCB Design": GREEN,
    "Embedded Linux": PURPLE,
    "Toolchain": YELLOW,
    "IDEs": "#b7db57",
    "Debug & Test": PINK,
    "OS & DevOps": TEAL,
}

# The chip's pins, counter-clockwise from pin 1, the way a datasheet counts them.
# A group name stands for all of its skills; anything else is a supply or system pin.
PINS = [
    ["VBAT", "Languages", "MCUs & RTOS", "NRST", "BOOT0"],                   # left, going down
    ["OS & DevOps", "Toolchain", "VSS", "VDD"],                              # bottom, going right
    ["PCB Design", "Embedded Linux", "VSSA", "VDDA", "OSC_IN", "OSC_OUT"],   # right, going up
    ["Debug & Test", "Interfaces", "Automotive", "IDEs"],                    # top, going left
]
FUNCTION = {"VDD": "caffeine", "VBAT": "passion", "NRST": "sleep", "BOOT0": "curiosity", "VSS": "patience"}

# Shorter names for the phone, where a label has 14 characters.
SHORT = {
    "PCB Layout & Routing": "PCB Layout", "Component Selection": "Components",
    "Gerber / Drill / BOM": "Gerber / BOM", "Schematic Capture": "Schematics",
    "arm-none-eabi-gcc": "arm-eabi-gcc",
}

LINKS = [
    ("Portfolio", "portfolio"), ("Blog", "blog"), ("LinkedIn", "linkedin"),
    ("WhatsApp", "whatsapp"), ("Facebook", "facebook"), ("Gmail", "gmail"),
]

# The LCD: (seconds on screen, up to four lines of up to 20 characters). * is a star.
SCREENS = [
    (2.6, ["Hello, world!", "I'm Abdallah.", "", ">"]),
    (6.4, ["650+ training hours", "20+  embedded builds", "5*   C on HackerRank"]),
    (5.0, ["Right now:", "work  NiroTronix", "learn AUTOSAR, Yocto", "write shinux blog"]),
]

# The career graph: (branch, colour, row it was cut from, row that merged it), trunk first.
# Rows count from the top, newest first, the way `git log` prints them. `kind` is the badge.
BRANCHES = [
    ("main", BLUE, None, None),
    ("university", PURPLE, 14, 1),
    ("training", GREEN, 14, 0),
    ("community", ORANGE, 14, None),
]
CAREER = [
    dict(branch="main", when="2026-06 .. now", kind="full-time", title="NiroTronix", note="Embedded Software Engineer & PCB Designer", head=True),
    dict(branch="main", when="2026-05", kind="degree", title="Graduated from Al-Azhar", note="Very Good, V2X project: Excellent", tag=True),
    dict(branch="university", when="2025 .. 2026", kind="project", title="V2X Collision Avoidance", note="graduation project, team lead of eight"),
    dict(branch="training", when="2025-07 .. 2026-02", kind="training", title="STMicroelectronics", note="8 months of Linux system programming"),
    dict(branch="training", when="2025-07 .. now", kind="self-study", title="Embedded Linux", note="boot, toolchains, kernel basics"),
    dict(branch="training", when="2025-07 .. 2025-08", kind="training", title="ITI", note="Embedded Systems ARM track, 150 hours"),
    dict(branch="community", when="2024-10 .. 2025-05", kind="team", title="AZEX", note="Vice Head of Embedded"),
    dict(branch="main", when="2024-08", kind="open source", title="Joined GitHub", note="first repos: ATmega32 drivers in C"),
    dict(branch="training", when="2024-07 .. now", kind="diploma", title="Advanced Embedded Diploma", note="STM32 and ARM Cortex-M, 268 hours"),
    dict(branch="community", when="2024-04 .. 2024-09", kind="team", title="Google Developer Groups (GDSC)", note="Embedded Core Team, Al-Azhar"),
    dict(branch="community", when="2024-03 .. 2024-09", kind="team", title="AZEX", note="Embedded Instructor"),
    dict(branch="training", when="2024-03 .. 2024-07", kind="course", title="NTI", note="Embedded Software Programming, AVR"),
    dict(branch="training", when="2023-07 .. 2024-01", kind="diploma", title="Embedded Systems Diploma", note="C, AVR and RTOS basics, 230 hours"),
    dict(branch="university", when="2022-10", kind="major", title="Electronics & Communication", note="my department after the prep year"),
    dict(branch="main", when="2021-10", kind="university", title="Initial commit", note="Faculty of Engineering, Al-Azhar University"),
]

# The blog list in README.md: where the posts come from, and how many to show.
FEED = "https://shinux.vercel.app/rss.xml"
POSTS = 5
