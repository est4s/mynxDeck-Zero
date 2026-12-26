# CAD changelog

Versions of the 3D models, tagged `cad-vMAJOR.MINOR.PATCH`. The rules are in `CLAUDE.md`, under "CAD versioning". Only the user confirms print and fit results.

Print status: `untested`, `printed` or `fit confirmed`.

## Unreleased

- **Changed parts:** none in the case. New test piece `tests/left-rail-test.sc`: separate left rail, stops on both sides, click. Revised before printing: overhangs sloped 45° so it needs no supports, entry notch added for the right stop
- **Reprint needed:** no (test piece only)
- **Compatible software version:** TBD
- **Print status:** test piece printed, the user confirmed it works well (2026-12-26)

## cad-v1.0.0 (baseline, not tagged yet)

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
