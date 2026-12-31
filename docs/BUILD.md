# Building the mynxDeck Zero

From printed parts to a working deck. Set up the software and test the electronics on the table first (steps 2 to 4), then build them into the case.

1. [Print the parts](#1-print-the-parts)
2. [Prepare the keyboard cable](#2-prepare-the-keyboard-cable)
3. [Wiring](#3-wiring)
4. [Install the software and test](#4-install-the-software-and-test)
5. [Assemble the case](#5-assemble-the-case)

## What you need

### Electronics

| Part | Qty | Notes |
|---|---|---|
| Raspberry Pi Zero 2 W | 1 | With a 2x20 pin header soldered on |
| microSD card | 1 | For Raspberry Pi OS |
| [WeAct Studio 3.7" e-paper module](https://github.com/WeActStudio/WeActStudio.EpaperModule), 416 x 240, black and white | 1 | Comes with its cable. Leave the separate pin header off: the case has no room for it |
| [M5Stack CardKB](https://docs.m5stack.com/en/unit/cardkb_1.1) | 1 | Comes with its cable |
| [Geekworm X306 V1.5](https://wiki.geekworm.com/X306) | 1 | Comes with four M2.5 x 5 screws, used for the Pi |
| 18650 Li-ion cell | 1 | Flat top, without a built-in protection circuit, as Geekworm asks for. We use an Aspilsan A28 |
| Dupont cables with a female end | 4 | For the keyboard cable |

### Screws

| Screw | Qty | Used for |
|---|---|---|
| [M2.5 x 5 flat head (FHCS)](https://eu.store.bambulab.com/products/m2-5-flat-head-cap-machine-screws-fhcs-1?id=48691725042012), Bambu Lab | 4 | Keyboard plate to the X306 |
| [BT2 x 8 socket head, self-tapping (SHCS)](https://eu.store.bambulab.com/products/bt2-socket-head-cap-self-tapping-screws-shcs), Bambu Lab | 6 | Four for the rails and screen half, two for the keyboard clamp |
| M2.5 x 5, included with the X306 | 4 | Pi to the X306 |

The length of a flat head screw includes its head: an M2.5 x 5 has about 4 mm of thread below it.

**Never put the self-tapping screws in the X306.** Its standoffs have machine threads.

### Tools

Hex keys for the screws, a soldering iron, solder, heat-shrink tube, and a wire cutter and stripper.

## 1. Print the parts

[`hardware/print/all-parts.3mf`](../hardware/print/all-parts.3mf) is a Bambu Studio project with every part on one A1 mini plate: about 2 h 40 min and 61 g of PLA. Supports are already on for the base, and a brim for the spacers.

For another printer, use the separate files in [`hardware/print/`](../hardware/print). They are already turned for printing. Only the base needs supports.

The project has the rails with 0.00 mm clearance, which work best on our printer. If they are too tight on yours, print the next step up: see below.

PLA softens at about 55 to 60 °C, so don't leave the deck in a hot car.

### Rail clearance marks

The clearance is the gap between a rail and the base, on each sliding face. A smaller gap means less wobble but a tighter slide. There are four versions, `rails-gap-0.00.3mf` to `rails-gap-0.15.3mf`, that look the same except for small marks on the underside. You can read them with the deck assembled.

![Undersides of four right rails with their marks: 0.00, 0.05, 0.10 and 0.15 mm](build/marks.png)

Read the marks like a decimal number, starting at the bar:

- **The bar** is the decimal point. Every rail has it.
- **The row next to the bar** is the tenths: count the dots.
- **The far row** is the hundredths.
- **A row without dots** is a zero.

So one dot next to the bar and five dots in the far row is 0.15 mm, and a bar alone is 0.00 mm. The picture shows right rails. On a left rail the marks are mirrored, so always start at the bar.

Which one to use:

- Start with 0.00.
- If the slide is too tight, go up one step. If it is too loose, go down one.
- Always use two rails with the same marks.

### Which rail goes on the right

The right rail has a small raised key on top. It fits into a hole in the slide frame, on the right side. The left rail has no key.

![The key on top of the right rail, below the matching hole in the slide frame](build/railkey.png)

The key keeps the right rail from going on turned around or on the left side. If the frame doesn't sit flat on the rails, check the key first. A left rail can still be put on the right by mistake, so look for the key before you start.

## 2. Prepare the keyboard cable

The display's cable plugs onto the Pi as it is. The keyboard's cable needs Dupont ends:

1. Cut the connector off **one** end of the CardKB cable. The other end stays as it is and plugs into the keyboard.
2. Cut the four Dupont cables, keeping the female ends.
3. Slide heat-shrink tube over each wire, solder one Dupont end to each of the four wires, and shrink the tube over the joint.
4. Check with a multimeter, if you have one, that no two wires touch.

Nothing gets soldered to the Pi's pins.

## 3. Wiring

**Take the battery out and unplug USB-C before connecting or moving any wire.**

![Wiring diagram: the Pi's pins 1 to 26 with the keyboard and display wires](wiring.svg)

Pin 1 is at the SD card end, in the row nearer the middle of the board. Odd pins are in that row, even pins along the board's edge.

### Keyboard (CardKB)

| Wire | Signal | Pi pin | |
|---|---|---|---|
| Red | VCC | **1** | 3.3V |
| Yellow | SDA | **3** | GPIO 2 |
| White | SCL | **5** | GPIO 3 |
| Black | GND | **9** | Ground |

**Red goes to pin 1 (3.3V), never to pin 2 or 4.** Those are 5V, which could put too much voltage on the Pi's data pins.

### Display (e-paper)

| Wire | Signal | Pi pin | |
|---|---|---|---|
| Black | GND | **6** | Ground |
| Orange | RES | **11** | GPIO 17 |
| Red | VCC | **17** | 3.3V |
| Purple | BUSY | **18** | GPIO 24 |
| Yellow | SDA | **19** | GPIO 10 (MOSI) |
| White | D/C | **22** | GPIO 25 |
| Green | SCL | **23** | GPIO 11 (SCLK) |
| Blue | CS | **24** | GPIO 8 (CE0) |

Both cables have a red, a black, a yellow and a white wire, so keep the two apart. If the colours of your cable are different, go by the signal names printed on the module.

### Power

There is no power cable. The X306 feeds the Pi through spring pins that press on its underside once the Pi is screwed on.

- Check **+** and **-** on the battery holder before you put the cell in.
- Put the cell in before you connect a charger.
- Charge through the X306's USB-C port. Don't power the Pi through its own micro USB port.

## 4. Install the software and test

New to this? The [build guide page](https://est4s.github.io/mynxDeck-Zero/#software) has the same steps with every choice, what you should see, and copy buttons.

### Set up the Pi

1. Write **Raspberry Pi OS Lite (64-bit)** to the microSD card with [Raspberry Pi Imager](https://www.raspberrypi.com/software/). It is under **Raspberry Pi OS (other)**. In the next screens, set the host name to `raspi`, choose a user name and password, enter your Wi-Fi (2.4 GHz), and turn on SSH with password authentication.
2. Put the card in the Pi.

   ![microSD card in front of the Pi's card slot](build/sdcard.png)

3. Connect all 12 wires as shown under [Wiring](#3-wiring), then screw the Pi onto the X306's standoffs with the four screws that came with it. Plug in the keyboard and the display, put the cell in and press the X306's button once. The display stays blank until the deck is installed.

   ![Everything connected on the table](build/bench.png)

4. Wait about five minutes for the first start, then log in from your computer. Replace `<user>` with your user name:

       ssh <user>@raspi.local

### Install the deck

Run these three commands on the Pi, one at a time.

1. Turn on SPI (display) and I2C (keyboard), and install what the deck needs:

       sudo raspi-config nonint do_spi 0 && sudo raspi-config nonint do_i2c 0 && sudo apt update && sudo apt install -y python3-dateutil python3-pil python3-smbus2 python3-spidev python3-lgpio python3-pip device-tree-compiler i2c-tools && python3 -m pip install --target ~/deck/lib segno recurring-ical-events pyte

2. Download the deck and start it:

       curl -fL https://github.com/est4s/mynxDeck-Zero/archive/refs/heads/main.tar.gz | tar xz -C ~/deck --strip-components=2 mynxDeck-Zero-main/software && sh ~/deck/install.sh && echo "Deck installed"

3. Let the deck manage Wi-Fi, the clock and power off, and start it at boot. Then the Pi restarts:

       sudo sh ~/deck/setup.sh && sudo loginctl enable-linger $USER && sudo reboot

### Test before you build it in

The home screen should appear after the restart, and the keys should move the selection. If not:

| Problem | Check |
|---|---|
| Nothing on the display | `ls /dev/spidev0.0` should find the file. If not, SPI is off: run the first install command again. If it does, check the display's wires |
| Log says "the e-paper stays busy" | The display's wires, purple (BUSY, pin 18) first |
| Keys do nothing | `i2cdetect -y 1` should show `5f`. If not, check yellow (pin 3), white (pin 5) and the keyboard's power |
| The Pi never joins your Wi-Fi, or the deck says "Wrong password?" for a right password | The router may use mixed WPA2/WPA3 security. Our Pi got no answer from a router like that, but joined a WPA2-only network. Set its 2.4 GHz Wi-Fi to WPA2 only, or use another WPA2-only network. If you can't log in yet, write the card again with that network, and connect your computer to it too. Some guest networks keep devices apart, and then the login can't work |
| Anything else | The log: `journalctl _SYSTEMD_USER_UNIT=deck.service` |

When it works, choose System > Power off. Once the Pi is off, hold the X306's button for 3 seconds, then take the cell out. Unplug the cables from the keyboard and the display, but leave the Dupont plugs on the Pi: the pins are hard to reach once it is in the case.

More about the software: [`software/README.md`](../software/README.md).

## 5. Assemble the case

[Watch the assembly as an animation](build/assembly.mp4) (1:58, no sound). Its step numbers match the steps below.

![All the parts, pulled apart from top to bottom](build/hero.png)

Front is the side facing you when you type. Left and right are seen from there.

### Base

1. **Wires onto the Pi.** Push all 12 Dupont plugs onto the Pi's pins first, while the Pi is still loose: see [Wiring](#3-wiring). They are hard to reach later. Leave both white plugs loose. If you tested the electronics, steps 1 and 2 are already done.

   ![The Pi on a table with all 12 wires on its pins](build/piwires.png)

2. **Pi onto the X306.** Set the Pi on the four standoffs, header pins facing away from the X306. Fix it with the four M2.5 x 5 screws from the X306 box.

   ![The Pi with its wires above the four standoffs of the X306](build/x306.png)

3. **Wires into the gap.** Lead the keyboard wires around the left end of the battery holder and the display wires around the right end. Then press all of them into the narrow gap between the Pi's header and the battery holder. It is tight, but it keeps them tidy. No wire crosses the battery, so the cell can always come out.

   ![The wires go around both ends of the battery holder and lie in the gap beside the Pi](build/wires.png)

4. **Keyboard plate.** Turn the stack over and lay the plate on the flat side of the X306. The battery holder's pegs must sit freely in the plate's large holes. Fix it with the four **M2.5 x 5** Bambu screws, from the keyboard side.

   ![Keyboard plate and four screws above the X306](build/plate.png)

5. **Keyboard.** Push the white plug all the way into the CardKB. Then lay the keyboard on the plate, with the peg in its corner hole.

   ![Keyboard above the plate, its plug pushed in](build/kb.png)

6. **Into the base.** Bring the white plug up through the base's rear right corner. Lower the stack about 1 mm back from the front wall, with the battery at the rear and the ports at the front, and guide the keyboard wires into the opening in the left wall. Then slide it forward under the front lip.

   **Careful with the power button.** It sticks out on the right side of the X306. Don't let it catch on the base, and don't force the stack in. We haven't tested the button in this case yet: ours arrived broken. Before you go on, check that it clicks when you press the tab on the base's right side.

   ![The wired stack above the base](build/lower.png)

7. **Keyboard clamp.** Fit it behind the keyboard, with its short end on the right beside the display cable, using two **BT2 x 8** screws. Don't pinch the cable. Tighten the screws a little at a time, in turn, until nothing moves.

   ![Keyboard clamp and two screws above the base](build/clamp.png)

8. **Check the wires** from the open back: no loose plugs, right colours, all wires in the gap, nothing across the battery.

   ![Back of the base, with nothing across the battery holder](build/kbroute.png)

### Screen half

From here on, everything lies face down on the table, front edge away from you. Left and right stay the same.

9. **Display.** Lay the screen shell face down, on a soft cloth. Set the display on its four pins, screen down, with its white socket on the right. Put the four spacers on top. The one with the flat side goes at the front left, beside the notch for the keyboard connector.

   ![Shell face down on a table, with the display and four spacers above it](build/shell.png)

### Joining the halves

10. **Rails.** Turn the base over, keyboard facing the table. Set both rails against its sides, lined up with each other.

    ![Base upside down with a rail on either side](build/rails.png)

11. **Display cable.** Put the base to the right of the screen half. Bring the white plug through the slot in the slide frame and push it all the way into the display's socket, from the left. Feed the spare cable into the gap behind the display, in a flat loop beside the plug. Then lay the frame flat on the shell, with no wire trapped under its edges.

    ![Display cable going through the slot of the slide frame](build/slot.png)

    ![Close-up without the frame: plug in from the left, spare cable behind the display](build/slotzoom.png)

12. **Base onto the screen half.** Leave the screen half on the table. Hold both rails against the base and lower it from above, still upside down. Guide the cable from the slot into the base's rear right corner.

    ![Base with rails above the screen half](build/join.png)

13. **Screws.** Drive the four **BT2 x 8** screws down through the rails. Tighten the two on the right first. Then push the left rail snug against the base and tighten its two. Turn the deck over.

    ![Deck face down with a screw above each corner](build/screws.png)

14. **Slide test.** Open and close it slowly. It should move 53 mm, click near each end and stop firmly, and the display cable should never pull tight.
15. **Battery.** Put the cell in and press the power button on the right.

**If a part doesn't sit flat, don't force it with the screws.** It is turned around or on the wrong side: keys on the right rail and in the shell only fit one way. The shell's notch goes at the front left.

### How the display cable moves

The cable always enters the base at the rear right corner, and the screen slides past that point. The spare cable stays in the gap behind the display.

| Closed | Open |
|---|---|
| ![Closed deck, see-through](build/closed.png) | ![Open deck, see-through](build/open.png) |

## Everyday use

[Around the deck](../README.md#around-the-deck) shows where every port, the button and the lights are.

- **On:** press the button once.
- **Off:** choose System > Power off first. Then hold the button for 3 seconds, which cuts the power.
- **Charging:** USB-C on the X306. The four blue lights show the charge.
