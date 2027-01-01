# CAD changelog

Versions of the 3D models, tagged `cad-vMAJOR.MINOR.PATCH`. The rules are in `CLAUDE.md`, under "CAD versioning". Only the user confirms print and fit results.

Print status: `untested`, `printed` or `fit confirmed`.

## Unreleased

Nothing yet.

## cad-v3.0.1 (2027-01-01)

Patch version: only the holes in the keyboard plate changed, and everything still fits together.

- **Removed folders:** the old `tests/` (rail test pieces) and `archive/` (superseded designs). Both are in the tag `cad-v3.0.0`. No part changed, no reprint needed. `tests/` now holds only the new keyboard plate test piece, below
- **Keyboard plate:** larger holes for the X306's battery holder, now centred on the positions in Geekworm's drawing. The four screw holes are unchanged
  - Pegs: 4 -> 6.6 (right) and 4 -> 5.7 (left, limited by the plate's edge)
  - Solder joints: 4 -> 6.5, both
  - **Why:** the old holes were 0.85 to 1.3 off centre, and the plate was breaking the pegs
  - Clearance in the model: at least 1.0 around the pegs and 1.45 around the solder pads
- **New source file:** `parts/keyboard-plate.sc`
- **Test piece:** `tests/keyboard-plate-fit-test-print.3mf`, the bottom 1.2 of the new plate, to check the holes on the X306. **Fit confirmed by the user (2026-12-30)**
- **Reprint needed:** keyboard plate only
- **Compatible software version:** TBD
- **Result (2027-01-01, confirmed by the user):** the full plate is printed and fits
- **`print/all-parts.3mf`:** has the new plate; positions and print settings unchanged. Test-sliced, not printed in this form

| Part | Print file | Print status |
|---|---|---|
| Keyboard plate | `print/9-keyboard-plate.3mf` | fit confirmed |

## cad-v3.0.0 (2026-12-29)

Major version: the new right rail and screen shell don't fit slide frames printed before.

- **Why:** the rails could be mounted on the wrong side and the shell the wrong way round; pairs of rails with different clearances looked the same; and in use the click was too soft, so held upright while open, the screen half slid shut after a while
- **Right rail:** new key on top, 3.4 x 6 x 1
- **Screen shell:** new key inside the rear wall, 5 x 2.3, reaching 0.9 into the frame
- **Slide frame:** a hole for the rail key and a pocket for the shell key, 0.3 larger on every side (new parameter `key_gap`)
- **Both rails:** clearance mark on the underside, 0.6 deep: a bar for the decimal point, then dots for tenths and hundredths of `rail_gap`
- **Both rails:** click fingers 1.1 -> 1.4 thick (new parameter `click_finger`) and 1 shorter: about 2.6 times as stiff (calculated, not tested). The lift stays 0.5
- **Clearance options:** both rails on one plate with `rail_gap` 0.00, 0.05, 0.10 and 0.15. The design itself stays at 0.10
- **Assembly file:** removed eight leftover `BodyTransfer` features that failed on every rebuild
- **Added print file:** `print/9-keyboard-plate.3mf`, the first prototype's keyboard plate, unchanged
- **Added print file:** `print/all-parts.3mf`, all 11 parts on one A1 mini plate, with the user's print profile and the 0.00 rails. Test-sliced, not printed in this form
- **Reprint needed:** slide frame and both rails. Screen shell optional: the old one still fits, but can be mounted the wrong way round. The old rails also fit the new frame. Everything else: no
- **Compatible software version:** TBD
- **Result (2026-12-29, confirmed by the user):** printed from a temporary plate with the frame, shell and the 0.00 and 0.05 rails. The keys drop in easily, the screen half stays open, and the 0.00 rails are the best on the user's printer. With them the screen no longer swings when fully open (2026-12-30)
- **Removed print files:** `full print(0.2mm, PLA silk).3mf`, replaced by `all-parts.3mf`; `cyberdeck-case-assembly-m2 bambu project.3mf`, which held parts from 2026-12-19; `7-left-rail-tight.3mf`, `8-right-rail-tight.3mf`, `rails-tight.3mf` and `rails-zero-gap.3mf`, replaced by the `rails-gap` files. The 0.05 rails without key and marks were printed and slid easily

| Part | Print file | Print status |
|---|---|---|
| Slide frame | `print/2-slide-frame.3mf` | fit confirmed |
| Screen shell | `print/3-screen-shell.3mf` | fit confirmed |
| Left rail | `print/7-left-rail.3mf` | untested |
| Right rail | `print/8-right-rail.3mf` | untested |
| Both rails, 0.00 | `print/rails-gap-0.00.3mf` | fit confirmed |
| Both rails, 0.05 | `print/rails-gap-0.05.3mf` | printed |
| Both rails, 0.10 and 0.15 | `print/rails-gap-0.10.3mf`, `-0.15` | untested |
| Keyboard plate | `print/9-keyboard-plate.3mf` | file untested, the part itself is in use |

## cad-v2.0.0 (2026-12-27)

Major version: the new base, slide frame and rails don't fit the old ones.

- **Changed parts:** base (a stop on each side, click ridges, softened edges), slide frame (now a flat plate), left rail and right rail (new, with stop slots and click fingers), screen shell (screw pilots 1.7 -> 1.8 only)
- **Removed:** stop key
- **Screws:** six M2 x 8 replace four M2 x 10, two M2 x 8 and one M2 x 6
- **Reprint needed:** yes: base, slide frame and both rails. Screen shell optional, the old one still fits. Spacers and keyboard clamp: no
- **Compatible software version:** TBD
- **Result (2026-12-27, confirmed by the user):** no swing when fully open, good click, solid stops on both sides
- **Test piece:** `tests/left-rail-test.sc`, printed, the user confirmed it works well (2026-12-26)

| Part | Print file | Print status |
|---|---|---|
| Base | `print/1-base.3mf` | fit confirmed |
| Slide frame | `print/2-slide-frame.3mf` | fit confirmed |
| Left rail | `print/7-left-rail.3mf` | fit confirmed |
| Right rail | `print/8-right-rail.3mf` | fit confirmed |
| Screen shell | `print/3-screen-shell.3mf` | untested |
| Spacers 1 to 4, keyboard clamp | `print/4-spacers.3mf`, `5-fourth-spacer.3mf`, `6-keyboard-clamp.3mf` | unchanged, fit confirmed |

## cad-v1.0.0 (2026-12-26, baseline)

First versioned state of the case: the design that is printed, assembled and in use. Earlier print rounds are described in `CLAUDE.md`.

- **Changed parts:** none; this is the baseline
- **Reprint needed:** no
- **Compatible software version:** TBD (the software has no version numbers yet)

| Part | Print file | Print status |
|---|---|---|
| Base | `print/1-base.3mf` | fit confirmed |
| Slide frame | `print/2-slide-frame.3mf` | fit confirmed |
| Screen shell | `print/3-screen-shell.3mf` | fit confirmed |
| Spacers 1 to 3, stop key | `print/4-spacers-and-stop-key.3mf` | fit confirmed |
| Spacer 4 | `print/5-fourth-spacer.3mf` | fit confirmed |
| Keyboard clamp | `print/6-keyboard-clamp.3mf` | fit confirmed |

Known issues:

- Fully open (53 mm), the screen half swings on the left side, the side without the stop key.
- The power button tab has not been tested: the button on the X306 was broken.
