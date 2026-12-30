# Drawings of the build guide

These scripts make the pictures in `docs/build/` and the wiring diagram, `docs/wiring.svg`. The parts come from the CAD files in `hardware/`, so run them again when the case changes.

Needed: Python 3.10 or newer, `solidcraft-cli`, Google Chrome (or set `CHROME` to its path), and internet the first time, for three.js.

    python make.py             # all drawings
    python make.py slot join   # only these
    python make.py --keep slot # the same, with the meshes of the last run
    python wiring.py           # the wiring diagram

| File | What it does |
|---|---|
| `make.py` | Exports the parts from copies of the designs and takes the pictures |
| `scenes.js` | One entry per picture: camera, parts, screws, arrows and labels |
| `fig.html` | Draws a scene. The cable routes are here |
| `wiring.py` | Wire colours and pins of the wiring diagram |

The cables are not in the CAD model: their routes are drawn by hand. The meshes stay in the temporary folder and are not in the repo, because the Pi model has no stated licence.
