# Drawings of the build guide

These scripts make the pictures in `docs/build/` (also used by "Around the deck" in the main README) and the wiring diagram, `docs/wiring.svg`. The parts come from the CAD files in `hardware/`, so run them again when the case changes.

Needed: Python 3.10 or newer, `solidcraft-cli`, Google Chrome (or set `CHROME` to its path), and internet the first time, for three.js.

    python make.py             # all drawings
    python make.py slot join   # only these
    python make.py --keep slot # the same, with the meshes of the last run
    python wiring.py           # the wiring diagram
    python animate.py          # the assembly video, after make.py; needs ffmpeg
    python animate.py 12 30.5  # only pictures of these seconds, to check it

| File | What it does |
|---|---|
| `make.py` | Exports the parts from copies of the designs and takes the pictures |
| `scenes.js` | One entry per picture: camera, parts, screws, arrows and labels |
| `fig.html` | Draws a scene |
| `cables.js` | The routes of both cables, for the pictures and the video |
| `anim.html` | The assembly video: every movement, on one timeline in seconds |
| `animate.py` | Films `anim.html` and makes `docs/build/assembly.mp4` |
| `wiring.py` | Wire colours and pins of the wiring diagram |

The cables are not in the CAD model: their routes are drawn by hand. The meshes stay in the temporary folder and are not in the repo, because the Pi model has no stated licence.
