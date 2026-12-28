# CAD changelog

Versions of the 3D models, tagged `cad-vMAJOR.MINOR.PATCH`. The rules are in `CLAUDE.md`, under "CAD versioning". Only the user confirms print and fit results.

Print status: `untested`, `printed` or `fit confirmed`.

## Unreleased

Proposed version: `cad-v2.1.0` (was 2.0.1; the optional tighter rails are a new, compatible part option).

- **Why:** in use, the click was too soft: held upright while open, the screen half slid shut after a while
- **Changed parts:** left rail and right rail. Click fingers 1.1 -> 1.4 thick (new parameter `click_finger`) and 1 shorter: about 2.6 times as stiff (calculated, not tested). The lift stays 0.5
- **Added option:** tighter rails, `rail_gap` 0.10 -> 0.05 per face, because the user still sees a little swing (2026-12-27). Print files `print/7-left-rail-tight.3mf` and `print/8-right-rail-tight.3mf`, or both on one plate in `print/rails-tight.3mf`, with the same click fingers. They replace the standard rails and fit the same base, slide frame and shell. The design itself stays at 0.10
- **Added option:** both rails with `rail_gap` 0.00, `print/rails-zero-gap.3mf`, because the 0.05 rails slide easily and the user wants less clearance (2026-12-28)
- **Added print file:** `print/9-keyboard-plate.3mf`, the first prototype's keyboard plate, unchanged
- **Added print file:** `print/all-parts.3mf`, all 11 current parts on one A1 mini plate. The user adjusted its print profile (supports on the base, brim on the spacers). The slide frame sits 13 behind the base to leave room for the supports. Test-sliced without conflicts, not printed
- **Reprint needed:** yes: both rails, either standard or tight. Everything else: no
- **Compatible software version:** TBD
- **Removed print file:** `print/full print(0.2mm, PLA silk).3mf`, replaced by `all-parts.3mf`

| Part | Print file | Print status |
|---|---|---|
| Left rail | `print/7-left-rail.3mf` | untested |
| Right rail | `print/8-right-rail.3mf` | untested |
| Left rail, tight (option) | `print/7-left-rail-tight.3mf` | printed, slides easily |
| Right rail, tight (option) | `print/8-right-rail-tight.3mf` | printed, slides easily |
| Both rails, zero gap (option) | `print/rails-zero-gap.3mf` | untested |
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
