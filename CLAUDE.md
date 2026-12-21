# Mini cyberdeck

A pocket cyberdeck: Raspberry Pi Zero 2 W, e-paper screen, small keyboard, and a single 18650 battery, in a custom sliding case.

**Status (2026-12-20):** the base and slide frame of case version 1 are printed and tried. All case parts are printed. Version 2 of the base and frame is printed too. The screwed keyboard clamp is printed and works very well. The base and slide frame with 4 more travel and the shell with the taller notch are printed and in use. Only open issue: it swings when fully open.

## Case concept

- Slider: the screen is on top, and sliding it open reveals the keyboard underneath.
- Possible inspiration: the Ohsnap MCON phone controller. Pressing two buttons together releases a hidden spring that slides the controller out and tilts the screen. It is under 1 inch (25.4 mm) thick.
- **Goal: as small as possible.**
- **Made by 3D printing** on a Bambu Lab A1 mini (180 x 180 x 180 build volume) in white PLA. PLA softens at around 55-60 C, so keep it out of hot cars.

### Layout (follows the user's working prototype)

Modelled in `archive/cyberdeck-layout-v2.sc`, which uses the prototype's keyboard base as the plate. `archive/cyberdeck-layout-v1.sc` is the older version with a plain 2 mm plate. From front (facing the user) to back:

1. Screen half, sliding up along its short side
2. CardKB
3. Printed plate: the prototype's keyboard base (2.5 thick)
4. X306 **flipped**: flat side against the plate, battery and Pi facing out of the back
5. Pi on the X306 standoffs, header pins pointing out of the back

- The back stays open at the battery and the Pi header, so the cell can be swapped and Dupont plugs can stick out.
- Wiring: the Dupont cables that came with the display and CardKB (one end cut and Dupont connectors soldered on). **No soldering directly to the Pi.**
- The battery is along the top edge, the Pi ports and X306 USB-C face the bottom edge, and the power button is on the right side seen from the front.
- Pi and X306 orientation match the prototype: its port and button cutouts line up with this layout.
- **Decided (2026-12-19): the base is 10 deeper, 68 instead of 58.** Estimated closed size: about 110 x 68 x 35. That excludes the Dupont cables: measured 20 to 22 from the Pi board including the bend, they reach about 7 to 9 past the battery. The layout model still has the plugs at an assumed 14 long.
- No collisions with the screen closed, at 24 and at 48 travel. Case walls are not modelled yet.
- Parameters: `travel`, `x306_shift`, `plate_t`, `screen_z`. `screen_z` = 8 is the plate top to the screen PCB back.
- The Grove connector is taller than the keys, so the floor of the screen half needs a slot along the slide direction on the left.
- Rail overlap: uncovering all the keys takes about 49 of travel, which leaves about 19 of overlap with the 68 deep base.
- Keyboard mounting: in the prototype it pushed in past lips on all four sides, which held the lower assembly together without extra hardware. If snap lips are used again, put them on two sides only. Snap lips are optional in the new design.

## Folder layout

- `CLAUDE.md`: these notes
- `software/`: the deck's software (see `software/README.md`)
- `hardware/`: everything for the case and the components
  - `cyberdeck-case.sc`: case parts only, current design (53 travel, keyboard clamp, tighter rail ends)
  - `cyberdeck-case-assembly.sc`: the same case with all the components, for collision checks (`travel` 0 to 53)
  - `print/`: print files for the case, already in print orientation, matching the printed and working case. `cyberdeck-case-assembly-m2 bambu project.3mf` is the user's own Bambu Studio project and holds older versions of some parts.
  - `parts/`: editable SolidCraft designs (`.sc`), one per component
  - `step/`: STEP files of the components for other CAD programs
  - `tests/`: rail test prints
  - `reference/`: source drawings; `reference/prototype/`: STEP files of the first prototype
  - `archive/`: superseded designs: `cyberdeck-case-v2.sc` (base with flexible arms), `cyberdeck-case-v3-clamp.sc` (clamp, 49 travel), `cyberdeck-case-assembly-v1.sc` (before the M2 screw change), `cyberdeck-layout-v1.sc` (plain 2 mm plate) and `cyberdeck-layout-v2.sc` (prototype's keyboard base as plate)
- Paths below without `software/` are inside `hardware/`.

## Components

All sizes in mm, taken from the models unless noted.

| Component | Model | Overall size |
|---|---|---|
| WeAct 3.7" e-paper module, 240 x 416, black/white | `parts/epaper-3.7.sc` | PCB 105.79 x 53.8 x 1.69 |
| M5Stack CardKB keyboard | `parts/cardkb.sc` | 84 x 54 x 6 |
| Geekworm X306 V1.5 UPS with one 18650 cell | `parts/geekworm-x306-v1.5.sc` | PCB 52 x 78; 21.1 tall with cell |
| Raspberry Pi Zero 2 W with 2x20 header | `parts/pi-zero-2w-with-header.sc` | 65 x 30 x 1.6; header reaches 8.54 above and 1.4 below the PCB |

### E-paper module
- Panel block 92.99 x 53 x 0.95, centred on the bare side of the PCB. PCB plus panel is 2.64 thick.
- Visible area 81.54 x 47.04, **off-centre**: 2.75 from the PCB centre, away from the header. Margins to the PCB edge are 3.38 on each long side, 9.38 at the far end and 14.87 at the ribbon/header end.
- Suggested window 82.54 x 48.04 (the datasheet's border size). Use the `Visible area` sketch.
- Mounting holes: four, 3.2 dia, 100.19 x 48.2 apart.
- Header pins stick out 1.31 on the display side, 0.36 past the panel face. On the back they stand 8.5 above the PCB; the next tallest part is the cable connector at 3.6.
- **The 2x4 header is not soldered on the user's module**, although the model shows it. Wiring uses the white cable connector, so the tallest part on the back is 3.6.
- Connections: VCC, GND, SDA (MOSI), SCL (SCK), CS, D/C, RES, BUSY.
- Not modelled: mounting tape under the panel, and the folded ribbon cable.

### CardKB
- PCB 1 thick, key tops 1.8 above it. The Grove connector, 5 above the PCB, is the tallest part and exits on the short left side.
- One hole in the top left corner; no other mounting holes.
- I2C address 0x5F, powered from the Grove 5V pin. Logic level not confirmed, so check before wiring it to the Pi's 3.3V pins.
- **Size conflict:** the model is 84 x 54, but M5Stack lists 88 x 54 x 5. The prototype's base and case were drawn for 84 x 54, and the real keyboard fitted (a bit snug), so 84 x 54 is right. Add a little more clearance.

### X306
- X/Y positions come from Geekworm's DXF. **Heights are estimates**: parameters starting with `est_`, plus `pcb_t` (1.6).
- Cell modelled at the maximum allowed size, 18.5 x 65.3.
- Four standoffs for the Pi, 4 tall, 5 OD, spaced 23 x 58. Threads not modelled; the 2.5 bore assumes M2.5.
- Must stay reachable: USB-C (sticks out 1.3) and the power button (sticks out 2.95). Charge and battery LEDs should be visible.

### Pi Zero 2 W
- Mounts on the X306 standoffs. Holes 58 x 23 apart.
- Mini HDMI and micro USB ports really stick out about 0.6 further than modelled (scaled from the official drawing).
- The board model has no stated licence. Check before publishing files that contain it.

## First prototype

STEP files in `reference/prototype/`. The assembly leaves out the X306, Pi, display and fasteners.

- **Keyboard base** (`keyboard-base.step`): 84.3 x 54.2 plate, 2.5 thick, 3.5 with the peg for the CardKB's corner hole. It has no side walls.
  - Four 3 mm countersunk holes, 58 x 23 apart, line up with the X306 standoffs when `x306_shift` = -1.05.
  - Four 4 mm holes sit near the X306 battery holder's peg and pin holes, but 0.85 to 1.3 off the DXF positions. The real X306 fitted, so keep them as they are.
- **Lower case:** 88.3 x 58.2 x 24 outside, 2 thick walls, with port cutouts and an open back at the battery.
- **Screen lid:** 102 x 59 x 17 outside, plus two tabs with 4.2 holes and hex nut pockets. **Too short for the 105.79 wide 3.7" display.**
- **Reuse:** the keyboard base can be the slider's inner plate. The lower case is a reference for cutouts only, as it has no rails. The lid must be redesigned.

## Case, version 1

Coordinates: x left-right, y away from the user, z toward the user, z = 0 at the top of the keyboard plate. `travel` (0 to 53, was 49) moves the screen half; `rail_gap` is 0.1.

- Size closed: 110.4 x 68. From the front face, 29.8 deep to the case back, 37.1 to the battery, 45.7 to the Dupont cables.
- **Base** (97 x 68 x 18.5): the prototype's keyboard base drops in from the front with the X306 and Pi screwed to it. Two flexible arms with lips hold it on the short sides. Grooves are on the outside. The power button is pressed through a flexible tab on the right.
- **Slide frame**: back of the screen half, with the rail tongues. Slides on from the top end. A slot on the left clears the Grove connector; a slot on the right passes the display cable.
- **Screen shell**: front and window. Pins locate the display, three loose spacers press it forward. There is no spacer at the front left because the Grove slot is there.
- **Screws (changed 2026-12-19): M2 self-tapping from the user's kit**, which has M2 x 6/8/10, M3 x 8/10/12/16 and M4. Four M2 x 10 (frame to shell) and one M2 x 6 (holds the stop key). Pilot holes 1.7, clearance holes 2.4.
- **Stop key**: a small printed key on the right side runs in the base's channel and stops the slide at 53 (49 before the third print round). It replaced a stop screw, because a pointed self-tapping tip would barely catch. Insert it after the frame is on the base.
- The prototype's machine screws are reused for the plate into the X306 standoffs. Never put self-tapping screws in those: the standoffs have machine threads.
- The base did not change with the M2 revision.
- Display cable: from the connector, through the frame slot, down behind the keyboard plate (y 56 to 64), then to the Pi header. Slack folds up inside the screen half.
- Keyboard cable: goes down through the opening beside the Grove connector, inside the base.
- Checked in the model at travel 0, 12, 25, 37 and 49: no collisions except with the 8-pin display header, which is not fitted, and the Dupont plugs on their own pins. Not printed, and strength was not analysed.

## Print feedback, version 1 (2026-12-20)

All parts printed. Points below are not changed in the model unless they say so.

- **Keyboard wire gap too small** (`Keyboard cable passage`, left side of the base; confirmed by the user). Measured 2.65 on the print, modelled 3 (x -45 to -42). The user wants 1 to 1.5 more. The rail groove bottom is at x -46.9, so widening outward by 1 to 1.5 leaves only 0.4 to 0.9 of wall there.
- **Lips don't hold the keyboard.** They don't click. With the cable connected the keyboard sits 0.1 to 0.2 too high; without it, it goes under the lips but still moves around.
  - Cause in the model: the lips stick out 0.5 from the base wall, but the keyboard has 0.35 of free space on each side, so they overlap it by only 0.15 when centred. Pushed to one side, the other lip misses it completely. Height play under the lips is 0.15.
  - The cable probably pushes the keyboard up because its gap is too small.
  - Keyboard PCB measured 1 thick, same as the model, so thickness is not the cause.
  - For the next version: less side play, and lips that overlap more.
- **Slide is really good.** Keep the 0.10 gap; it works at full width.
- **Ports line up really well.** Keep the cutouts.
- **Power button can't be tested yet.** The user's X306 arrived with the button broken: the plastic cylinder you press is missing. A new X306 will be ordered. Keep the button tab design as it is until then, and measure the button on the new board (its size and height in the model are not confirmed).
- **Display lines up great with the window and sits flat, but moves a bit.** The user thinks it needs the 4th spacer (front left). The spacers only press on the display when the shell is fully closed, so the gap below may be part of it. A full round spacer would overlap the Grove slot in the frame by about 1.3, so it needs a flat side or similar.
- **M2 screws are too tight.** They grip well but were hard to drive and could not be tightened fully, so the shell does not close against the frame. Pilot holes are 1.7 and should be larger. Possible second cause, not confirmed: the 2.4 holes in the frame printed small, so the threads bite there too and hold the parts apart.
- **Stop key works great.** Tight to push in at first, then it holds without its screw. Keep its fit; the M2 x 6 can be optional.
- **Display cable moves freely through the full slide.**
- **The shell closes fully after reassembly.** The user doesn't want to change the screw holes for now.
- **Slide frame too flexible. Changed in the model 2026-12-20, not printed yet:** added `Rear stiffener`, a strip under the frame floor along the top edge (y 56 to 65.8, full width). It is 1.7 thick, 2.9 with the floor, and reduces the visible gap above the base from 2.1 to 0.4. The front part of the floor has to stay 1.2 thick because it passes over the keys. `print/2-slide-frame.3mf` is updated; the Bambu project still holds the old frame.

Changed in the model 2026-12-20, not printed yet (the base must be reprinted; shell, spacers 1 to 3 and stop key are unchanged):

- **Keyboard wire gap:** 1.1 wider, from x -46.1 to -42, above z -5.5. Leaves a 0.8 wall at the rail groove, so don't widen it further.
- **Keyboard hold:** the arms now press lightly on the plate (0.15 each side) and touch the keyboard edges. The lips overlap the keyboard by 0.55 instead of 0.15, have a sloped underside that pushes it down, and are 5.2 long (y 22.4 to 27.6) to fit between the keys on the right. New front locators at x 36 to 42.6 on both sides and rear locators moved in by 0.1 cut the front-to-back play of the plate from about 0.9 to 0.25. The overlap between base and plate in the collision check is this intended press.
- **4th spacer** (front left): a block with a flat side beside the Grove slot and a blind hole for the short display pin. Print file `print/5-fourth-spacer.3mf`, hole facing up.

## Print feedback, version 2 (2026-12-20)

Base, slide frame and 4th spacer were reprinted and assembled. The user says it is almost there, with two main problems:

- **The keyboard connector hit the screen shell.** The user cut a 2.5 opening in the shell with flush cutters and it now passes. In the model the notch in the shell's front wall is now 2.5 taller (top at z 8.9). No need to reprint the shell.
- **The keyboard and X306 were loose in all directions.** The lips on flexible arms did not hold them. **Don't use snap lips again for this.**

Changed in the model, not printed yet (print `1-base.3mf` and `6-keyboard-clamp.3mf`):

- Arms, side lips and rear locators removed. The side walls are solid, with two small ribs per side (y 20 and 49) that press 0.15 on the plate.
- Rigid lip along the front wall (x -40 to 40), 45 degree underside, 0.9 over the keyboard edge. Top at z 2.7, under the frame floor at 3.4.
- **Keyboard clamp**: a new bar behind the keyboard, with a 45 degree lip 1 over its rear edge. Two M2 x 8 screws go into posts in the base (1.8 pilots, deep enough for M2 x 10 too). It wedges the keyboard, plate and X306 down and forward. It rests on a raised heel at the rear, so the front presses down; 0.15 of nominal press on the keyboard edge. Top at z 1.3, 0.4 under the slide frame's stiffener.
- The display cable passes to the right of the clamp (x 33 to 42).
- Assembly: lower the stack about 1 further back, slide it forward under the front lip, then fit the clamp. Checked in the model: path clear, no unwanted collisions at travel 0, 12, 25, 37 and 49.
- Overlaps of the base ribs with the plate, and of the clamp with the keyboard PCB, are intended.

## Print feedback, version 3 (2026-12-20)

- **The screwed keyboard clamp works very well.** Keep it.
- The user wants 4 more travel, to read the button names on the keyboard PCB and make room for fingers.
- Fully open, the left side (no stop key) swings. General wobble is fine.

Changed in the model, not printed yet (print `1-base.3mf` and `2-slide-frame.3mf`; everything else is unchanged):

- **Travel 53:** stop channel in the base 4 longer, display cable slot in the frame 4 longer at the front (y 4 to 62). Rail overlap when open drops from 16.8 to 12.8.
- **Rails tighten near the open position**, both sides, parameter `rail_tight` (0.05 per surface). The front of the tongues is thicker (full to y 12.8, half to y 16) and the rear of the grooves narrower (full from y 53, half from y 50). Nominal gap: 0.05 closed, 0 when fully open. Tightening starts at about 34 of travel and is full-strength from about 40, growing in length to 53. If it is too tight, sand the front 13 of the frame's tongues or lower `rail_tight`.
- No second stop key: its channel would cut through the 0.8 wall beside the keyboard wires.
- Checked in the model at travel 0, 12, 25, 37, 49 and 53: no unwanted collisions.

## Print feedback, version 4 (2026-12-20)

Base and slide frame with 53 travel and tighter rail ends are printed and assembled.

- **Sliding is good, but it still swings when open.** Parked by the user, to continue later.
- **Display is the wrong way round, and the shell's keyboard notch is on the wrong side.** **Solved, confirmed by the user:** the screen shell was mounted turned by 180 degrees. Its screw holes are symmetric, so it fits both ways. The print file is right: notch at the front left, wide window border (16.7) on the right, narrow one (11.2) on the left. The user then printed the new shell with the 2.5 taller notch (top at z 8.9) and it is better: the old notch was a little too short. **Keep the taller notch.** The user is happy with the case and wants no design changes for now; the swing is the only open issue.

## Rail test piece

- First round: `tests/rail-test.sc` (assembled, parametric) and `tests/rail-test-print.3mf` (laid out for printing, no supports).
- **Result (2026-12-19): the 0.2 sleeve slides well but rocks a little too much.**
- Second round: `tests/rail-test-2.sc` and `tests/rail-test-2-print.3mf`, sleeves only, for the bar already printed. Gaps 0.10 (one square hole) and 0.15 (two square holes). **Result: 0.10 slides well and barely rocks. Use 0.10.**
- One 68 long bar and three 19 long sleeves: the base depth and the rail overlap when fully open.
- V rails, 2 deep with 45 degree faces. Gap per face: 0.2 (one hole), 0.3 (two holes), 0.4 (three holes).
- Planned position: in the space beside the base, under the overhanging screen half.

## Design constraints found so far

- The screen (53.8) and keyboard (54) are almost the same depth, so fully exposing the keyboard needs about 54 of travel, with no overlap left for the rails. Partial exposure, longer rails or a deeper base are needed.
- The screen moves relative to the rest, so its 8 connections need a flexible cable with slack for the full travel.

## Decisions (2026-12-19)

- Manual slide. Magnets for the open and closed positions may be added later.
- The screen stays flat, no tilt.
- The Dupont cables stick out of the open back, as in the prototype. No right-angle plugs.
- Reachable with the case closed: X306 USB-C, both Pi micro USB ports and mini HDMI. All are on the bottom edge. SD card access was not asked for.

## Measured on the real parts (2026-12-19)

- X306 total height with cell: 21 (model 21.1).
- X306 board thickness: 2. The X306 part and the case assembly use it. The two archived `cyberdeck-layout` files still have 1.6.
- X306 battery holder pegs stick out 1.5 to 2 on the flat side, so the plate needs holes for them. The X306 fitted the prototype's keyboard base, so keep its four 4 mm holes where they are.
- Display: about 3 including the board (model 2.64). Use 3 for the case.
- Display cable connector with cable plugged in: 4 from the back of the board (model 3.6).
- Dupont plugs with cable bend: 20 to 22 from the Pi board.

## Software

In `software/`, installed on the Pi (`raspi.local`, user `est4s`) in `~/deck`. See `software/README.md`.

- A Python shell with apps: Notes, Journal, Calendar, To-do, Wi-Fi, System, and a stand-by clock. It replaced the typewriter script in `~/typewriter` (service disabled, files kept).
- Two themes (2026-12-21): Classic (Courier Prime) and Pixel (mynx's style: Pixelify Sans, JetBrains Mono, block icons, checker shadow, the mynx logo on boot and off screens; layouts kept as Classic's, "option B"). Chosen in System > Settings.
- Apps can be added as files: `plugins/` holds Shell and Timer (both off by default), the user's own go in `~/deck-apps/` on the Pi. `APPS.md` is the guide; `appkit.py` is what apps import.
- **The X306 has no data connection to the Pi**, so battery charge is only estimated from running time. A real gauge would need an extra chip on I2C, such as a MAX17048.
- The panel's chip swaps its old and new image memories after every refresh. `panel.py` tracks this; don't simplify it away.

## Open questions

- How far the keyboard's Grove plug sticks out to the left: the case allows about 6 from the connector
- Something to hold the slide open and closed (magnets later)
- Still to measure: X306 USB-C and button heights, panel position on the display PCB

## Working notes

- CAD is done in SolidCraft. Its agent tools can only read and write their own temp folder, so copy designs in and out.
- A `.~name.sc.lock` file means that design is open. Don't overwrite or move a design while it exists.
- Keep estimated dimensions in named parameters so they are easy to correct.

## Sources

- E-paper module: https://github.com/WeActStudio/WeActStudio.EpaperModule
- X306: https://wiki.geekworm.com/X306 (DXF in `reference/`)
- CardKB: https://docs.m5stack.com/en/unit/cardkb_1.1
- Pi Zero 2 W drawing: https://datasheets.raspberrypi.com/rpizero2/raspberry-pi-zero-2-w-mechanical-drawing.pdf
- Pi board model: https://github.com/AndrewK0val/CAD-Models
- Pin header model: https://gitlab.com/kicad/libraries/kicad-packages3D
- MCON: https://www.designboom.com/technology/mcon-attachable-smartphone-controller-slides-up-buttons-on-the-go-gaming-ohsnap-09-13-2025/
