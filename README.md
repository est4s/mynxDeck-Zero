# mynxDeck Zero

![mynxDeck Zero open, with its logo on the screen](docs/renders/logo.png)

A pocket computer with an e-paper screen and a tiny keyboard. The screen slides up to reveal the keys. Inside: a Raspberry Pi Zero 2 W and a single 18650 battery, in a 3D-printed case.

[Build guide](https://est4s.github.io/mynxDeck-Zero/) | [MakerWorld](https://makerworld.com/models/3985967)

![mynxDeck Zero closed](docs/renders/closed.png)

![mynxDeck Zero open, showing the keyboard](docs/renders/open.png)

| Open, seen from the front | From behind: battery and Pi header |
|---|---|
| ![Open, seen from the front](docs/renders/open-top.png) | ![From behind](docs/renders/back.png) |

*Renders of the CAD model, with the printed parts in nebula purple. The screen content was added to the renders afterwards, drawn by the deck's software: the logo, slightly enlarged, in the first picture, and the real home screen in the others.*

## What's inside

| Part | Notes |
|---|---|
| Raspberry Pi Zero 2 W with a 2x20 pin header | Runs the software |
| WeAct Studio 3.7" e-paper module, 416 x 240, black and white | SPI. Keeps its picture with the power off |
| M5Stack CardKB keyboard | I2C, address 0x5F |
| Geekworm X306 V1.5 UPS board | One 18650 cell, USB-C charging. The Pi sits on its standoffs |
| 18650 Li-ion cell | Swappable, from the open back |
| Dupont cables | Display and keyboard wiring. Nothing is soldered to the Pi |

Size closed: about 110 x 68 x 30 mm, or 37 mm deep at the battery. The Dupont plugs stick out of the open back.

## Around the deck

Left and right are as seen by the person typing. All the ports can be reached with the case closed.

### Front

![The open deck, with its screen, keyboard, ports and power button marked](docs/build/around_front.png)

Push the screen half up to uncover the keyboard, and pull it down to close the deck.

### Ports, on the front edge

![The front edge, with its four ports marked](docs/build/around_ports.png)

From left to right:

| Port | On | What it is for |
|---|---|---|
| USB-C | X306 | Charging the battery |
| Micro USB, power | Pi | Leave it empty. The X306 already powers the Pi |
| Micro USB, data | Pi | USB devices, such as a keyboard or a USB stick, with a micro USB OTG adapter. The deck's apps don't need it |
| Mini HDMI | Pi | A monitor, for the Pi's own text screen. The deck's apps only show on the e-paper |

### Power button, on the right side

![The right side, with the power button's tab marked](docs/build/around_button.png)

The button is on the X306, behind a flexible tab in the case.

- **On:** press it once.
- **Off:** choose System > Power off first. Then hold the button for 3 seconds, which cuts the power.

The button hasn't been tested in this case yet: ours arrived broken.

### Back

![The open back, with the battery, the Pi header and the charge lights marked](docs/build/around_back.png)

- **Battery:** one 18650 cell. It comes out without opening the case. Switch the deck off first, and match **+** and **-** on the holder when you put a cell in.
- **Charge lights:** four blue lights on the X306 show the charge. The case covers part of the row, so look in at an angle.
- **Pi header:** all 40 pins face out of the back. The keyboard and display use 12 of them: see the [wiring](docs/BUILD.md#3-wiring).
- **Pins for your own additions:** 7, 8, 10, 13, 15, 16, 29, 31, 32, 33, 35, 36, 37, 38 and 40 are free. Pins 2 and 4 carry 5V, and 14, 20, 25, 30, 34 and 39 are ground. Leave pin 12 alone: nothing is wired to it, but the deck's software drives it.

**The microSD card can't be reached from outside.** To take it out, you have to take the deck apart, so set up the card before you build the case.

## The case

A slider: the screen half runs on V-shaped rails along the base and opens 53 mm, enough to uncover all the keys and their labels. It stops on both sides and clicks near each end. The rails are separate parts, and the left one can be set snug against the base.

Print files are in [`hardware/print/`](hardware/print), already turned for printing. The case is also on [MakerWorld](https://makerworld.com/models/3985967). Printed in PLA on a Bambu Lab A1 mini. Only the base was printed with supports turned on.

| File | Part |
|---|---|
| `1-base.3mf` | Base: holds the keyboard, X306, Pi and battery |
| `2-slide-frame.3mf` | Back of the screen half, a flat plate |
| `3-screen-shell.3mf` | Front of the screen half, with the window |
| `4-spacers.3mf` | Three spacers that press the display forward |
| `5-fourth-spacer.3mf` | The fourth spacer, with a flat side, for the front left |
| `6-keyboard-clamp.3mf` | Clamp bar that screws down behind the keyboard |
| `7-left-rail.3mf`, `8-right-rail.3mf` | The rails, screwed to the slide frame and shell. 0.10 mm clearance |
| `rails-gap-0.00.3mf`, `rails-gap-0.05.3mf`, `rails-gap-0.10.3mf`, `rails-gap-0.15.3mf` | Both rails on one plate, in four clearances. 0.10 is the same as files 7 and 8 |
| `9-keyboard-plate.3mf` | The plate that carries the keyboard, X306 and Pi |
| `all-parts.3mf` | Bambu Studio project with all the current parts on one A1 mini plate, about 1 mm apart, with the 0.00 rails. About 2 h 40 min and 61 g of PLA. Supports are on for the base, and the spacers have a brim; don't add brims to the other parts |

Screws: six BT2 x 8 self-tapping (M2) and four M2.5 x 5 flat head, plus the four that come with the X306. See the [build guide](docs/BUILD.md#screws).

The rails come in four clearances, marked with dots on the underside. The build guide explains [how to read the marks](docs/BUILD.md#rail-clearance-marks) and which rails to pick.

### Building one

Start with the [illustrated build guide](https://est4s.github.io/mynxDeck-Zero/). The [text version](docs/BUILD.md) covers the parts and screws, wiring, software setup and assembly, step by step.

## Software

A small "operating system" for the deck: a shell with apps, written in Python, on top of Raspberry Pi OS. It runs as a user service and draws straight to the e-paper. See [`software/README.md`](software/README.md) for installing, keys and files.

Apps: notes, a daily journal, a calendar that can sync online calendars, a to-do list, a shell, a timer, three games (Letters, Blocks and Star Guard), and System, with Wi-Fi, settings and a battery estimate. You can add your own apps: see [`software/APPS.md`](software/APPS.md). Notes can be sent to a phone as a QR code, with no network needed.

| | |
|---|---|
| ![Home](docs/screens/home.png) Home | ![Stand-by clock](docs/screens/standby.png) Stand-by clock |
| ![Notes](docs/screens/notes.png) Notes | ![Writing a note](docs/screens/editor.png) Writing a note |
| ![Note as a QR code](docs/screens/phone.png) Note as a QR code for a phone | ![Journal](docs/screens/journal.png) Journal |
| ![Calendar](docs/screens/calendar.png) Calendar | ![A day in the calendar](docs/screens/day.png) A day |
| ![To-do](docs/screens/todo.png) To-do | ![Wi-Fi](docs/screens/wifi.png) Wi-Fi |
| ![Wi-Fi password](docs/screens/password.png) Joining a network | ![System](docs/screens/system.png) System |
| ![Shown while the deck is off](docs/screens/off.png) Left on the screen when the deck is off | |

The screens are drawn by the real software with sample content, on a PC instead of the Pi: [`software/tests/demo.py`](software/tests/demo.py). To make them again, install Pillow, segno, python-dateutil, recurring-ical-events and pyte, and run `python software/tests/demo.py <output folder>`.

## Folder layout

| Folder | Contents |
|---|---|
| `hardware/` | `cyberdeck-case.sc` (case parts) and `cyberdeck-case-assembly.sc` (case with all components), SolidCraft CAD files |
| `hardware/print/` | Print files |
| `hardware/parts/`, `hardware/step/` | Component models, as SolidCraft designs and STEP files |
| `hardware/reference/` | X306 drawing and the first prototype |
| `software/` | The deck's software |
| `docs/` | [Build guide](docs/BUILD.md), wiring diagram, renders and screen pictures. The scripts that draw the guide's pictures are in [`docs/build/source/`](docs/build/source) |
| `CLAUDE.md` | Detailed design notes and the print-test history |

## Status

Case version 3.0.1 is printed and works well: the keys drop in easily, the screen half stays open, and it stops firmly at both ends. Changes per version are in [`hardware/CHANGELOG.md`](hardware/CHANGELOG.md).

## Credits

- E-paper module model: [WeActStudio.EpaperModule](https://github.com/WeActStudio/WeActStudio.EpaperModule)
- X306 board drawing: [Geekworm](https://wiki.geekworm.com/X306)
- Pi Zero 2 W board model: [AndrewK0val/CAD-Models](https://github.com/AndrewK0val/CAD-Models) (no licence stated); pin header from the [KiCad 3D library](https://gitlab.com/kicad/libraries/kicad-packages3D)
- Fonts: [Courier Prime](https://github.com/quoteunquoteapps/CourierPrime) and [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono), SIL Open Font License
- Word lists in the Letters game: SCOWL, see [`LICENSE-SCOWL.txt`](software/plugins/letters/LICENSE-SCOWL.txt)
- Logo: [mynx](https://github.com/est4s/mynx), MIT
- Inspired in part by the Ohsnap MCON sliding phone controller

## Licence

[MIT](LICENSE) for the software and the case design. It does not cover other people's work in this repo, which keeps its own terms: the component models and drawings (Raspberry Pi, e-paper module, CardKB, pin header, X306 drawing), the fonts and the word lists. The Pi and e-paper models came from repos that state no licence, so ask their authors before reusing those.

This is a hobby project, not made or endorsed by the makers of these parts.
