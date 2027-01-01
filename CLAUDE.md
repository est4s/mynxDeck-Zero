# mynxDeck Zero

A pocket cyberdeck: Raspberry Pi Zero 2 W, e-paper screen, small keyboard, and a single 18650 battery, in a custom sliding case.

**Status (2027-01-01):** case `cad-v3.0.1` is printed, assembled and works well, with the 0.00 rails. Fully open, the screen no longer swings (confirmed by the user).

## Case concept

- Slider: the screen is on top, and sliding it open reveals the keyboard underneath.
- Possible inspiration: the Ohsnap MCON phone controller. Pressing two buttons together releases a hidden spring that slides the controller out and tilts the screen. It is under 1 inch (25.4 mm) thick.
- **Goal: as small as possible.**
- **Made by 3D printing** on a Bambu Lab A1 mini (180 x 180 x 180 build volume) in white PLA. PLA softens at around 55-60 C, so keep it out of hot cars.

### Layout (follows the user's working prototype)

Modelled in `archive/cyberdeck-layout-v2.sc` (removed, see Folder layout), which uses the prototype's keyboard base as the plate. `archive/cyberdeck-layout-v1.sc` is the older version with a plain 2 mm plate. From front (facing the user) to back:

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

## Public repo

- Named **mynxDeck Zero** (2026-12-30), before that "mini cyberdeck". The repo is `mynxDeck-Zero`. File names such as `cyberdeck-case.sc` stay as they are.
- It is made to be public: never commit email addresses, account IDs, Wi-Fi names, passwords, calendar addresses or paths with a user name. Commits are made as `est4s` with GitHub's no-reply address.
- The build guide page is `docs/index.html`, served by GitHub Pages from `docs/` at https://est4s.github.io/mynxDeck-Zero/. Its setup steps match `docs/BUILD.md`: change both together. Its install command downloads `software/` from `main`, so what is pushed there is what people install.
- **`main` is protected (2026-12-31)** by the ruleset "Protect main": changes go in through a pull request (no approval needed), and force pushes and deleting `main` are blocked. Work on a branch and open a PR. The repo admin (the user) can bypass it; don't push to `main` directly unless the user asks. `main` has a straight history: merge PRs with a rebase merge. `gh pr edit` and `gh pr merge` can fail with a "Projects (classic)" GraphQL error; use `gh api` on `repos/est4s/mynxDeck-Zero/pulls/N` instead.
- Also on MakerWorld (2026-12-31): https://makerworld.com/models/3985967. When a printed part changes, tell the user that the files there need updating too.
- MIT licence for our own work. The component models keep their own terms (see the README).
- The older repo, `mini-cyberdeck`, is a private backup with the uncleaned history. **Never push it, or its tags or branches, here.**

## Folder layout

- `CLAUDE.md`: these notes
- `software/`: the deck's software (see `software/README.md`)
- `hardware/`: everything for the case and the components
  - `cyberdeck-case.sc`: case parts only, current design (53 travel, keyboard clamp, two separate rails)
  - `cyberdeck-case-assembly.sc`: the same case with all the components, for collision checks (`travel` 0 to 53). The slide is a working joint
  - `print/`: print files for the case, already in print orientation. **Only finished parts, the rail options and an up-to-date `all-parts.3mf` belong here (the user, 2026-12-29)**; put test plates and old versions somewhere else.
  - `parts/`: editable SolidCraft designs (`.sc`), one per component
  - `step/`: STEP files of the components for other CAD programs
  - `reference/`: source drawings; `reference/prototype/`: STEP files of the first prototype
  - `tests/`: test pieces. `keyboard-plate-fit-test.sc` and `-print.3mf` (2026-12-30, printed, it fits): the bottom 1.2 of the keyboard plate, to check its holes on the X306
  - Removed on 2026-12-29 at the user's request: the old `tests/` (rail test pieces) and `archive/` (superseded designs). Where these notes name files in them, get them from the tag: `git show "cad-v3.0.0:hardware/tests/rail-test.sc" > rail-test.sc`. The archive had `cyberdeck-case-v2.sc` (base with flexible arms), `cyberdeck-case-v3-clamp.sc` (clamp, 49 travel), `cyberdeck-case-assembly-v1.sc` (before the M2 screw change), `cyberdeck-layout-v1.sc` (plain 2 mm plate) and `cyberdeck-layout-v2.sc` (prototype's keyboard base as plate)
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
- I2C address 0x5F. Powered from the Pi's 3.3V (pin 1), never 5V (the user, 2026-12-30). All wiring is in `docs/BUILD.md`.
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
  - Four 4 mm holes sit near the X306 battery holder's peg and pin holes, but 0.85 to 1.3 off the DXF positions. **They broke the holder's pegs (the user, 2026-12-30)**, so the current plate, `parts/keyboard-plate.sc`, has larger holes on the DXF positions: pegs 6.6 (right) and 5.7 (left, limited by the plate's edge), solder joints 6.5. The fit test piece fits (the user, 2026-12-30); the full plate is printed and fits too (the user, 2027-01-01). The assembly has the same cuts (`X306 peg hole` and `X306 solder hole` features): change both files together. Export the plate as modelled.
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

### Separate left rail test (2026-12-26, printed, works well)

`tests/left-rail-test.sc` (parameters `travel`, `rail_gap`, `click`) and `tests/left-rail-test-print.3mf`. A narrow slider, 40 wide instead of 97, with the real rail profile, depth and 53 travel. It tests the next rail design:

- The left rail is a separate bar, squeezed between two M2 x 8 screw heads and the frame. Its 2.8 holes let it be pushed snug against the base before tightening. Small lips on the frame limit slipping to 0.3.
- Solid stops on both sides, at 0 and 53. Left: a hook under the rail against blocks on the base's sloped side, so the wall beside the keyboard wires stays as it is. Right: like the old stop key, but part of the frame. It only goes into the base at the entry notch in the right groove, about 24 mm open.
- Prints without supports: the right stop, the roof of its channel, and the bar's ledges and the frame's lips are sloped 45°. Keep this in the full case.
- Click: a finger in the left bar (14 long, 1.4 thick) lifts 0.5 over a ridge on top of the base near each end.
- Rails run the full depth, so 15 overlap when open instead of 12.8. No `rail_tight` taper.
- Too narrow to show the swing of the full-size case.
- For the real case: the click finger passes 1.3 over the left wall's top, where the keyboard's Grove plug may stick out (measure first), and the frame's rear stiffener must be trimmed to clear the ridge.

## Version 2: two separate rails (2026-12-26, printed)

**Result (2026-12-27, confirmed by the user):** fully open, the screen doesn't swing at all. The click with two 1.1 thick fingers is good, and both stops feel solid. Keep the rails and stops as they are.

**After some use (2026-12-27, the user):** the click is too soft; held upright while open, the screen half slides shut after a while. Fingers made 1.4 thick (`click_finger`) and 1 shorter, about 2.6 times as stiff by calculation. **Printed (2026-12-29, the user): it stays open.** If still too soft: raise `click_finger` (at most 1.5, the gap below is then 0.4) before raising `click`, which needs a new base.

**Tighter rails (2026-12-28, printed):** the user saw a little swing after all, so rails with `rail_gap` 0.05 and then 0.00 were made. **The user: 0.05 slides easily**, and later "this clearance works great", without saying which of the two. These rails had no key and no marks.

**Assembly keys and clearance marks (2026-12-29, printed):**

**Result (2026-12-29, confirmed by the user):** the keys drop in easily, the slide stays open, and the 0.00 rails are the best for the user's setup. Keep the keys and `click_finger` 1.4.

- **Rail key:** on top of the right rail, x 50 to 53.4, y 42 to 48, 1 tall, with a 45° slope on the side facing the print bed. It goes through a hole in the slide frame. The screw holes are symmetric, so before this a rail turned 180° fitted the wrong side, with its stops about 2.8 off. Only the right rail has a key: it is the fixed one, and the left one has to move sideways. A left rail alone still fits on the right.
- **Shell key:** a post inside the shell's rear wall, x -20 to -14, reaching 0.9 into a pocket in the frame above the rear stiffener. It stops the shell going on turned 180°, which happened once.
- **`key_gap`** 0.3 on every side: the keys only prevent mistakes, the screws and lips still set the position.
- **Fit:** the old rails and shell fit the new frame. The new right rail and new shell don't fit the old frame.
- **Clearance marks:** on the underside of both rails, 0.6 deep, readable with the case assembled. The user's idea: a bar for the decimal point, then a row of dots for tenths, then one for hundredths. The dots follow `rail_gap` through `mark_tenths` and `mark_hundredths`, so never set those by hand. A row with zero dots gives the warning "the cut removes no material"; that is expected.
- **Options:** `print/rails-gap-0.00.3mf`, `-0.05`, `-0.10` and `-0.15`, both rails on one plate, the right one moved 20 in x. The design stays at 0.10. Export all four again whenever a rail changes (`--param rail_gap=0.05` and so on).
- The first print used a temporary plate, `new-parts-plate.3mf` (frame, shell, 0.00 and 0.05 rails). It was removed on 2026-12-29 and is in the Git history.

The user's design, after the left rail test piece worked well: symmetrical, with the stop slots in the rails instead of the base. Where older sections disagree, this one is right.

- **Parts:** base, flat slide frame (1.2 plate with the rear stiffener), left rail, right rail, screen shell. No stop key, no `rail_tight` taper.
- **Rails:** mirrored, bottom at z -4.4 so the power button stays clear. Each is held by two M2 x 8 screws through the frame into the shell. Heads seat at z 1.2.
- **Stops, 0 and 53:** a solid stop on each side of the base, in the groove at y 57.2 to 62.2 (behind the keyboard wire opening), runs in a closed slot in the rail (frame y 4.2 to 62.2). 45° underside, prints without supports. A slot in the base is not possible on the left: only 0.8 of wall to the wires.
- **Click:** a finger in each rail and ridges on both sides of the base, `click` 0.5. Fingers were 1.1 thick in 2.0.0; now 1.4 (`click_finger`) and 1 shorter.
- **Sideways fit:** right rail close (holes 2.4, 0.1 to the frame's lips), left rail adjustable (holes 2.8, 0.3).
- **Assembly:** set both rails on the base from the sides, lower the screen half onto them, tighten the right screws first, push the left rail snug, tighten the left screws. The frame's lips hang outside the rails, so the rails can't be slid in under a mounted frame.
- **Screws:** six M2 x 8, all the same. Boss pilots in the shell 1.7 -> 1.8. The shell has no other change, so the printed one still fits.
- **Base edges:** front upright corners R3, rear R1.5 (smaller, to keep rail contact when open), bottom 0.8 chamfer (the walls around the back opening are too thin for the test piece's 1), top 0.4, port cutouts and front lip 0.5, back opening 0.3.
- **Rail corners:** R2 like the shell, easing into a 45° flat on the outer face, which prints on the bed. Outer lower edges 0.55 chamfer.
- **Button finger space** (outside only): starts 1 further back, to keep the rounded corner beside it solid. The button tab is unchanged.
- The user confirmed that the keyboard's Grove plug doesn't reach over the left wall, so the click finger is clear of it.
- Checked in the model: collisions at 0, 12, 25, 37, 49 and 53, both stops, both clicks, and the assembly path. Strength was not analysed.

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
- X306 battery holder pegs stick out 1.5 to 2 on the flat side, so the plate needs holes for them. The prototype plate's four 4 mm holes were too tight and broke the pegs; see First prototype for the new ones.
- Display: about 3 including the board (model 2.64). Use 3 for the case.
- Display cable connector with cable plugged in: 4 from the back of the board (model 3.6).
- Dupont plugs with cable bend: 20 to 22 from the Pi board.

## Software

In `software/`, installed on the Pi (`raspi.local`, user `est4s`) in `~/deck`. See `software/README.md`.

- A Python shell with apps: Notes, Journal, Calendar, To-do, Wi-Fi, System, and a stand-by clock. It replaced the typewriter script in `~/typewriter` (service disabled, files kept).
- **One look, a choice of font (decided 2026-12-27):** the themes are gone. The layout is the old Classic one; System > Settings picks Courier Prime or JetBrains Mono. Pixelify Sans was dropped: its B reads as G at every size. The mynx logo shows on the boot screen only.
- **The home menu is editable like a file manager (2026-12-27):** apps and folders, kept in `data/menu.txt` (`menu.py`). Tab edits: Fn+Up/Down move (out of a folder at its ends), x/v cut and paste, n new folder, r rename, Backspace deletes a folder and its items take its place. System is last, fixed, and not editable; Wi-Fi is inside it. Items can't be deleted, only folders. The apps' on/off switches are gone.
- Apps can be added as files: `plugins/` holds Shell, Timer, and the games Letters, Blocks and Star Guard (added 2026-12-27, our own versions of the word-a-day, falling-blocks and fixed-shooter genres, with our own names and art, not copies of named games); the user's own go in `~/deck-apps/` on the Pi. A file's `FOLDER` says which menu folder it first appears in. `APPS.md` is the guide; `appkit.py` is what apps import.
- **The X306 has no data connection to the Pi**, so battery charge is only estimated from running time. A real gauge would need an extra chip on I2C, such as a MAX17048.
- The panel's chip swaps its old and new image memories after every refresh. `panel.py` tracks this; don't simplify it away.

## Open questions

- How far the keyboard's Grove plug sticks out to the left: the case allows about 6 from the connector
- Something to hold the slide open and closed (magnets later)
- Still to measure: X306 USB-C and button heights, panel position on the display PCB

## CAD versioning

Rules for every change to the 3D models. Follow them without asking, except where a step says to wait for the user. Paths are inside `hardware/`; run the commands from there. Commands were tested with SolidCraft 0.73.0.

### Source of truth

- `cyberdeck-case.sc` is the source of the printed parts. `cyberdeck-case-assembly.sc` holds its own copy of the same parts plus the components: **make every case change in both files**, then check that each part's volume is the same in both.
- The slide works differently in the two files. The case file has a `Slide` move feature. The assembly has two components, `Base half` (grounded) and `Screen half` (with `Display` fixed to it), and a slider joint `Slide`, limits 0 to 53, whose value follows `travel`. New moving parts go into `Screen half`, fixed ones into `Base half`. The motion study `Open and close` plays the slide.
- **Dragging the screen half or playing the study cuts the joint's link to `travel`.** If that gets saved, `--param travel=` no longer moves anything and the collision checks test one position only. Before checking, confirm that `Screen shell` moves in the report when `travel` changes; if not, restore the file from Git or set the joint's value to `travel` again.
- `parts/*.sc` are the component models.
- STEP, STL and 3MF files made from these are exports. Never edit them by hand; change the source and export again.
- Exceptions, which are inputs and not exports: everything in `reference/`, and supplier models in `step/`. `print/all-parts.3mf` (all current parts on one plate, with the user's print profile) is the user's own file: never change, regenerate or release it without asking. Saving it in Bambu Studio can put the user's Bambu account ID back into it: before each commit, check that `DesignerUserId` in `3D/3dmodel.model` is empty, and ask the user before blanking it.

### File names

- Keep names stable. No `_v2`, `-new` or `_final`: Git holds the history.
- No archive folder: old designs stay in Git only.

### Version numbers

CAD has its own versions, separate from the software: tags `cad-vMAJOR.MINOR.PATCH`.

- **MAJOR**: breaks the fit with parts already printed or with existing hardware
- **MINOR**: new part or feature, still compatible
- **PATCH**: small fix with no fit or interface change

If unsure between two levels, propose the higher one and say why. "Version 1" to "version 4" elsewhere in this file are print rounds from before this scheme, not CAD versions.

### Every CAD change

1. Check that no `.~name.sc.lock` file exists for the design, and that `git status` shows no changes you didn't make.
2. Change the source files. In the assembly, editing a rail feature (SolidCraft 0.73.0) drops the frame, shell, spacers, base and clamp out of their components, so they stop moving with `travel`. Put them back with `component.move_bodies` (`Base half`, `Screen half`) in the same script, then check that the parts move. Any edit before the `BodyTransfer` features can do this, and not always to the same parts: check all ten. Each part needs exactly one `BodyTransfer`: a second one fails on a full rebuild. If parts drop out, run `timeline.compute_all` first; that alone put them back on 2026-12-29.
3. Rebuild and check for errors. Exit status 1 means a feature failed. Exit status 0 only means that it built, so also compare volumes and sizes in the report with what you expected.
   ```bash
   solidcraft-cli eval cyberdeck-case.sc --quiet --json-out /tmp/case.json
   solidcraft-cli eval cyberdeck-case-assembly.sc --quiet --json-out /tmp/assembly.json
   ```
4. Check interference at travel 0, 12, 25, 37, 49 and 53 (about 20 s each; run them one at a time). `--param` does not change the file.
   ```bash
   echo '[{"command":"timeline.compute_all","params":{}},{"command":"inspect.interference","params":{"bodies":["Base","Slide frame","Screen shell","Spacer 1","Spacer 2","Spacer 3","Spacer 4","Keyboard clamp","Left rail","Right rail"],"against":"*"}}]' > /tmp/interference.json
   solidcraft-cli run /tmp/interference.json --in cyberdeck-case-assembly.sc --param travel=0 --results --quiet --json-out /tmp/interference-0.json
   ```
   Keep `timeline.compute_all` first: with `--param rail_gap=` the spacers otherwise stay at travel 0 and give false overlaps with the shell. The check is complete only if `unchecked` is empty and `truncated` is false. Add new parts to the list. Known overlaps, in mm³ (anything else, or a larger one, is a problem):
   - Base and `Part 1` (keyboard plate) 1.01, and Keyboard clamp and `PCB` (CardKB) 0.85: intended press
   - Slide frame 3.93, Right rail 3.38 (3.82 at `rail_gap` 0.00, 3.60 at 0.05, 3.16 at 0.15), and Base up to 0.39, with `pin_header_awl254-dg-g08d`: display header that is not fitted
   - Base and each rail 0.06 at travel 0 and 53: click finger resting against its ridge
5. Export the affected print files again, in print orientation. The slide frame and screen shell are turned 180 degrees about Y, the left rail -90 and the right rail +90 (outer face down); the other parts are exported as modelled. Nothing here saves the design. Keep only the entries for parts that changed:
   ```bash
   solidcraft-cli run - --in cyberdeck-case.sc --quiet <<'JSON'
   [{"command":"file.export_3mf","params":{"path":"print/1-base.3mf","bodies":["Base"]}},
    {"command":"file.export_3mf","params":{"path":"print/4-spacers.3mf","bodies":["Spacer 1","Spacer 2","Spacer 3"]}},
    {"command":"file.export_3mf","params":{"path":"print/5-fourth-spacer.3mf","bodies":["Spacer 4"]}},
    {"command":"file.export_3mf","params":{"path":"print/6-keyboard-clamp.3mf","bodies":["Keyboard clamp"]}},
    {"command":"solid.move","params":{"bodies":["Slide frame","Screen shell"],"axis":[0,1,0],"angle":180}},
    {"command":"file.export_3mf","params":{"path":"print/2-slide-frame.3mf","bodies":["Slide frame"]}},
    {"command":"file.export_3mf","params":{"path":"print/3-screen-shell.3mf","bodies":["Screen shell"]}},
    {"command":"solid.move","params":{"bodies":["Left rail"],"axis":[0,1,0],"angle":-90}},
    {"command":"file.export_3mf","params":{"path":"print/7-left-rail.3mf","bodies":["Left rail"]}},
    {"command":"solid.move","params":{"bodies":["Right rail"],"axis":[0,1,0],"angle":90}},
    {"command":"file.export_3mf","params":{"path":"print/8-right-rail.3mf","bodies":["Right rail"]}}]
   JSON
   ```
   `print/all-parts.3mf` is a Bambu Studio project made from the other print files (0.2 mm, 3 walls, gyroid, textured PEI), then adjusted by the user: supports on the base, brim on the spacers (set per part, so the project-wide settings still say off). When any part changes it is out of date: tell the user and ask before replacing it, and keep their settings. Some parts are only 1 mm apart, but the base needs about 13 behind it for its supports (at 1 mm they ran into the slide frame), so keep the positions and check the gaps and a test slice. Updated 2026-12-29 with the user's approval: new frame, shell and the 0.00 rails, put into the existing project so its settings stayed. The wider right rail needed room, so the clamp, left rail and spacers moved 1 mm. Test slice passed: 2 h 42 min, 61 g. Updated again 2026-12-30 with the user's approval: only the keyboard plate's mesh was swapped (turned +90 about Z in the project); test slice passed, 2 h 42 min, 60 g. Its preview picture is still the old one until it is saved in Bambu Studio. The Bambu Studio on the Windows PC (2.6) is older than the file (2.8), so slicing from the command line needs `--allow-newer-file`.
6. Update `CHANGELOG.md`, and `bom.csv` if parts changed.
7. Commit source, exports, changelog and BOM together.

**Never say a check passed if it wasn't run.** Report each check as passed, failed or not run, with the reason.

### Commits

- Prefix `cad(<part>):`, for example `cad(base):`. Use `cad(case):` when several parts change.
- The message says which dimensions changed (old -> new, in mm), why, and which parts need reprinting.
- Don't mix CAD and software changes unless they depend on each other.

```text
cad(base): widen keyboard wire gap

Keyboard cable passage: 3.0 -> 4.1 mm
Why: the cable pushed the keyboard up
Reprint: base
Checks: rebuild passed, interference passed at travel 0/12/25/37/49/53
```

### Comparing designs in Git

- `.sc` files are binary to Git and can't be merged: SolidCraft 0.73.0 has no merge command. Change a design on one branch at a time. If a conflict happens, stop and ask the user which version to keep.
- To read a change as text (needs bash):
  ```bash
  git show HEAD:./cyberdeck-case.sc > /tmp/old.sc
  diff <(solidcraft-cli textconv /tmp/old.sc) <(solidcraft-cli textconv cyberdeck-case.sc)
  ```
- SolidCraft can also save a design as plain JSON (`solidcraft-cli run --in design.sc --save design.json`). The repo stays on `.sc`; don't convert without the user's approval.
- A newer SolidCraft can rewrite unrelated fields on the first save. Mention it in the commit message.

### Changelog and BOM

- `CHANGELOG.md`: per version, the changed parts, reprint needed (yes/no), compatible software version, and print status: `untested`, `printed` or `fit confirmed`. New work goes under `Unreleased`.
- **Only the user can confirm print or fit results.** A new or changed part starts as `untested` and stays so until the user says otherwise.
- `bom.csv`: part, quantity, material or supplier, source file. Update it whenever a part or fastener is added, removed or changed. Write `TBD` for anything unknown; don't guess.

### Releases

1. Propose the version number with a reason, and **wait for the user's approval before tagging or pushing.**
2. After approval, move `Unreleased` in the changelog to the new version, commit, tag it (`git tag -a cad-vX.Y.Z`) and push.
3. Make the STEP file from the tagged source, outside the repo: `solidcraft-cli run --in cyberdeck-case.sc --out /tmp/cyberdeck-case-X.Y.Z.step --quiet`
4. Create the GitHub release with that STEP file and `print/1-*.3mf` to `print/9-*.3mf`, and `print/rails-gap-*.3mf`. Don't attach `all-parts.3mf` (the user's own file), the assembly or the Pi model: the Pi board model has no stated licence.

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
