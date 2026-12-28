# Assembly instructions

How to put the mini cyberdeck together. Left, right, front and back are as you see them when using the deck: the ports are at the front, facing you.

![Exploded view of the printed parts](renders/exploded.png)

*The printed parts. The keyboard plate, electronics and screws are not shown.*

## What you need

**Printed parts** (files in [`hardware/print/`](../hardware/print)): base, slide frame, screen shell, spacers 1 to 4, keyboard clamp, keyboard plate, and **one** pair of rails:

| Rails | Gap per face |
|---|---|
| `7-left-rail.3mf` and `8-right-rail.3mf` | 0.10 mm |
| `rails-tight.3mf` | 0.05 mm |
| `rails-zero-gap.3mf` | 0.00 mm |

Start with the pair you prefer. If it slides too stiffly, use a pair with a larger gap.

**Electronics:** Raspberry Pi Zero 2 W with pin header, Geekworm X306, 18650 cell, WeAct 3.7" e-paper module, M5Stack CardKB, Dupont cables.

**Screws:**

- Six M2 x 8 self-tapping: two for the keyboard clamp, four for the rails
- Machine screws that fit the X306 standoffs, for the keyboard plate and the Pi

**Tools:** a small screwdriver, and fine sandpaper in case the rails are stiff.

## Before you start

- **Leave the battery out until the last step.** Unplug USB-C too. Never connect wires with the power on.
- Put the software on the SD card and insert it now. The case was not designed for reaching the card later. See [`software/README.md`](../software/README.md).
- Remove supports and loose strands from the base, above all in the rail grooves.
- Never put self-tapping screws into the X306 standoffs. They have machine threads.
- Self-tapping screws hold in plastic, so stop when they are snug.

## 1. Keyboard and electronics

1. Screw the X306 to the keyboard plate, with its flat side against the plate and the battery holder facing away.
2. Screw the Pi onto the X306 standoffs, with the header pins facing away from the plate.
3. Place the CardKB on the other side of the plate, with its corner hole over the peg.

## 2. Wiring

The signal pins below are the ones the software uses.

| From | Signal | Pi GPIO | Header pin |
|---|---|---|---|
| Display | SDA (MOSI) | GPIO 10 | 19 |
| Display | SCL (SCK) | GPIO 11 | 23 |
| Display | CS | GPIO 8 | 24 |
| Display | D/C | GPIO 25 | 22 |
| Display | RES | GPIO 17 | 11 |
| Display | BUSY | GPIO 24 | 18 |
| Keyboard | SDA | GPIO 2 | 3 |
| Keyboard | SCL | GPIO 3 | 5 |

Power and ground (VCC and GND) are not in the table because the project files don't record which pins this deck uses. Check the voltage each module needs before connecting it. The Pi's signal pins only tolerate 3.3 V.

Connect the keyboard now. The display follows in section 4.

## 3. Base

1. Feed the keyboard wires through the opening on the left of the base.
2. Lower the keyboard, plate and X306 into the base, about 1 mm back from the front wall. Then slide them forward, under the front lip.
3. Lay the keyboard clamp behind the keyboard, with its lip over the keyboard's rear edge.
4. Fit two M2 x 8 screws. Tighten them in turns, a little at a time, until nothing moves.

**Check:** the keyboard doesn't move, no wire is pinched, and the ports line up with their openings.

## 4. Screen half

1. Lay the screen shell face down on a soft cloth.
2. Find the notch for the keyboard connector. It belongs at the **front left** of the finished deck. The shell also fits turned around, so check this now.
3. Put the display on the four pins, screen facing the window, with the wider border of the window on the right of the finished deck.
4. Put a spacer on each pin. Spacer 4, with the flat side, goes at the front left, beside the notch.
5. Pass the display cable through the long slot on the right of the slide frame, then lay the frame on the back of the shell.
6. Lead the cable down behind the keyboard plate, on the right of the clamp, and connect it to the Pi header. Leave enough slack for the full 53 mm of travel.

**Check:** the display sits flat in the window.

## 5. Rails

1. Set both rails on the base from the sides, with the click fingers toward the front and level with each other.
2. Lower the screen half onto the rails.
3. From the back, fit the four M2 x 8 screws through the rails and slide frame into the shell. Leave them loose.
4. Tighten the two screws on the **right**.
5. Push the left rail snug against the base, then tighten the two screws on the **left**.

**Check:** slide it open and closed a few times. It should click near each end and stop firmly at both, and the display cable must not catch.

## 6. First start

1. Check the wiring once more, especially power and ground.
2. Insert the battery from the back, matching the + and - marks on the holder. A reversed cell can damage the board.
3. Press the power button on the right side.

## If something is wrong

| Problem | Try |
|---|---|
| It slides stiffly | Loosen the left rail and set it again with less pressure. Then slide it back and forth to wear it in, or lightly sand the sloped faces |
| It swings when open | Loosen the left rail, push it snug and tighten it again. If that doesn't help, use rails with a smaller gap |
| The keyboard connector hits the shell | The shell is on the wrong way round: its notch goes at the front left |
| The shell doesn't close against the frame | Check that the spacers sit fully on their pins and that no cable is trapped |
| The keyboard is loose | Tighten the two clamp screws evenly |

Keep the deck out of hot cars: PLA softens at around 55 to 60 °C.
