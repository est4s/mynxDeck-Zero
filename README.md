# mynxDeck Zero

A pocket computer with an e-paper screen and a tiny keyboard. The screen slides up to reveal the keys. Inside: a Raspberry Pi Zero 2 W and a single 18650 battery, in a 3D-printed case.

![mynxDeck Zero closed](docs/renders/closed.png)

![mynxDeck Zero open, showing the keyboard](docs/renders/open.png)

| Open, seen from the front | From behind: battery and Pi header |
|---|---|
| ![Open, seen from the front](docs/renders/open-top.png) | ![From behind](docs/renders/back.png) |

*Renders of the CAD model, with the printed parts in nebula purple. The screen content was added to the renders afterwards: it is the real home screen, drawn by the software.*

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

USB-C charging, both micro USB ports and mini HDMI can be reached with the case closed.

## The case

A slider: the screen half runs on V-shaped rails along the base and opens 53 mm, enough to uncover all the keys and their labels. It stops on both sides and clicks near each end. The rails are separate parts, and the left one can be set snug against the base.

Print files are in [`hardware/print/`](hardware/print), already turned for printing. Printed in PLA on a Bambu Lab A1 mini. Only the base was printed with supports turned on.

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

Screws: M2 self-tapping. Six M2 x 8: four join the screen shell, slide frame and rails, and two hold the keyboard clamp. The X306 standoffs have machine threads: fix the keyboard plate to them with machine screws, never self-tapping ones.

### Rail clearance marks

If the slide is too loose or too tight, try rails with another clearance. Always use two rails with the same mark. It is on the underside, so you can read it with the case assembled:

- **The bar** is the decimal point.
- **The row next to the bar** is tenths, and **the far row** is hundredths. An empty row is a zero.

| Clearance (mm) | Row next to the bar | Far row |
|---|---|---|
| 0.00 | none | none |
| 0.05 | none | 5 dots |
| 0.10 | 1 dot | none |
| 0.15 | 1 dot | 5 dots |

On our A1 mini, 0.00 works best. That depends on the printer: if the rails are too tight on yours, go up one step.

### Assembly

1. Screw the X306 to the keyboard plate, and the Pi onto the X306's standoffs. Connect the wiring.
2. Feed the keyboard wires through the opening on the left of the base.
3. Lower the keyboard, plate and X306 into the base about 1 mm back from the front wall, then slide them forward under the front lip.
4. Fit the keyboard clamp with two M2 x 8 screws. Tighten them a little at a time until nothing moves.
5. Put the display in the screen shell, on its four pins, then the spacers: the flat-sided one at the front left, beside the notch for the keyboard connector.
6. Run the display cable through the slot on the right of the slide frame, and lay the frame on the back of the shell.
7. Set both rails on the base from the sides, lined up with each other, and lower the screen half onto them.
8. Tighten the two screws on the right. Push the left rail snug against the base, then tighten its two screws.

Two small keys stop you from mixing up the parts: one on top of the right rail and one inside the screen shell, each with its own opening in the slide frame. If a part doesn't sit flat, it is turned around or on the wrong side; don't force it with the screws. The shell's notch for the keyboard connector goes at the front left, the side facing you when the deck is open.

## Software

A small "operating system" for the deck: a shell with apps, written in Python, on top of Raspberry Pi OS. It runs as a user service and draws straight to the e-paper. See [`software/README.md`](software/README.md) for installing, keys and files.

Apps: notes, a daily journal, a calendar that can sync online calendars, a to-do list, Wi-Fi, and system settings with a battery estimate. Notes can be sent to a phone as a QR code, with no network needed.

| | |
|---|---|
| ![Home](docs/screens/home.png) Home | ![Stand-by clock](docs/screens/standby.png) Stand-by clock |
| ![Notes](docs/screens/notes.png) Notes | ![Writing a note](docs/screens/editor.png) Writing a note |
| ![Note as a QR code](docs/screens/phone.png) Note as a QR code for a phone | ![Journal](docs/screens/journal.png) Journal |
| ![Calendar](docs/screens/calendar.png) Calendar | ![A day in the calendar](docs/screens/day.png) A day |
| ![To-do](docs/screens/todo.png) To-do | ![Wi-Fi](docs/screens/wifi.png) Wi-Fi |
| ![Wi-Fi password](docs/screens/password.png) Joining a network | ![System](docs/screens/system.png) System |
| ![Shown while the deck is off](docs/screens/off.png) Left on the screen when the deck is off | |

The screens are drawn by the real software with sample content, on a PC instead of the Pi: [`software/tests/demo.py`](software/tests/demo.py). To make them again, put `CourierPrime-Bold.ttf` in `software/`, install Pillow, segno, python-dateutil and recurring-ical-events, and run `python software/tests/demo.py <output folder>`.

## Folder layout

| Folder | Contents |
|---|---|
| `hardware/` | `cyberdeck-case.sc` (case parts) and `cyberdeck-case-assembly.sc` (case with all components), SolidCraft CAD files |
| `hardware/print/` | Print files |
| `hardware/parts/`, `hardware/step/` | Component models, as SolidCraft designs and STEP files |
| `hardware/reference/` | X306 drawing and the first prototype |
| `software/` | The deck's software |
| `docs/` | Renders and screen pictures for this README |
| `CLAUDE.md` | Detailed design notes and the print-test history |

## Status

Case version 3.0.0 is printed and works well: the keys drop in easily, the screen half stays open, and it stops firmly at both ends. Changes per version are in [`hardware/CHANGELOG.md`](hardware/CHANGELOG.md).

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
