"""Makes the drawings of docs/BUILD.md from the CAD files. See README.md.

    python make.py             all drawings
    python make.py slot join   only these
    python make.py --keep ...  use the meshes of the last run (the case has not changed)
"""
import functools
import hashlib
import http.server
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent
HARDWARE = HERE.parents[2] / "hardware"
WORK = Path(tempfile.gettempdir()) / "mynxdeck-drawings"
CHROME = os.environ.get("CHROME") or shutil.which("google-chrome") or shutil.which("chromium") or \
    r"C:\Program Files\Google\Chrome\Application\chrome.exe"
THREE = "https://cdn.jsdelivr.net/npm/three@0.147.0/"
LIBS = {"three.min.js": ("build/three.min.js", "f34446bf875b5fb0dcd93819ffe1d9e182d46634ee855f5d904c6c4ac7cdbc95"),
        "STLLoader.js": ("examples/js/loaders/STLLoader.js", "cb2e8a38636a690685d583544f2e3375c2f0545c68cd2ab3dfab51cd17f902a9")}
GAPS = ("0.00", "0.05", "0.10", "0.15")
ONE = {"Part 1": "plate", "Base": "base", "Keyboard clamp": "clamp", "Slide frame": "frame", "Left rail": "lrail",
       "Right rail": "rrail", "Screen shell": "shell", "Epaper_Panel": "panel", "Board": "dboard",
       "PinHeader_2x20_P254mm_Vertical": "header", "FCHM": "pipcb", "PCB (2)": "xpcb", "Battery_holder": "holder",
       "Cell_18650": "cell", "PCB": "kpcb", "Grove Connector (flat) v1": "grove", "Mini HDMI.stp": "metal",
       "USB_C": "xmetal", "Dupont_plugs": None, "pin_header_awl254-dg-g08d": None}  # None: not drawn


def group(body):
    """Which mesh file a body goes into: one file per colour."""
    name, box = body["name"], body["bbox"]
    x, y, z = ((a + b) / 2 for a, b in zip(box["min"], box["max"]))
    if name in ONE:
        return ONE[name]
    if name.startswith("Terminal"):  # SolidCraft 0.73.0 can't mesh some of these
        return None
    if name.startswith("Spacer"):
        return "spacers"
    if name.startswith("Standoff"):
        return "xmetal"
    if "smd-button" in name:
        return "keys"
    if name.startswith("COMPOUND"):
        return "dconn" if x > 27 and y < 26 else "dparts"
    if z > 5:
        return "dparts"
    if z > -2:
        return "kparts"
    if z < -8.5:
        if x > 26 and 11 < y < 24:
            return "sd"
        return "metal" if name.startswith("Imported") else "piparts"
    return "xparts"


def solidcraft(*args):
    done = subprocess.run(["solidcraft-cli", *map(str, args)], cwd=WORK, capture_output=True, text=True)
    if done.returncode:
        sys.exit(done.stderr or done.stdout)


def stl(path, bodies, chord):
    return {"command": "file.export_stl", "params": {"path": path, "bodies": bodies, "chord": chord,
                                                     "flat_faces": "compact", "curved_faces": "chord"}}


def parts():
    solidcraft("eval", "cyberdeck-case-assembly.sc", "--param", "travel=0", "--quiet", "--json-out", "bodies.json")
    groups = {}
    for body in json.loads((WORK / "bodies.json").read_text(encoding="utf-8"))["bodies"]:
        if group(body):
            groups.setdefault(group(body), []).append(body["name"])
    (WORK / "all.json").write_text(json.dumps([stl(f"stl/{g}.stl", b, .15) for g, b in groups.items()]))
    solidcraft("run", "all.json", "--in", "cyberdeck-case-assembly.sc", "--param", "travel=0", "--quiet")


def rail(gap):
    (WORK / f"rail-{gap}.json").write_text(json.dumps(
        [{"command": "timeline.compute_all", "params": {}}, stl(f"stl/rail-{gap}.stl", ["Right rail"], .01)]))
    solidcraft("run", f"rail-{gap}.json", "--in", "cyberdeck-case.sc", "--param", f"rail_gap={gap}", "--quiet")


def meshes():
    """Works on copies, so the designs are never touched."""
    (WORK / "stl").mkdir(parents=True, exist_ok=True)
    for name in ("cyberdeck-case.sc", "cyberdeck-case-assembly.sc"):
        shutil.copy(HARDWARE / name, WORK / name)
    with ThreadPoolExecutor(3) as pool:
        jobs = [pool.submit(parts)] + [pool.submit(rail, gap) for gap in GAPS]
    for job in jobs:
        job.result()


def libraries():
    for name, (path, digest) in LIBS.items():
        if not (WORK / name).exists():
            data = urllib.request.urlopen(THREE + path, timeout=30).read()
            if hashlib.sha256(data).hexdigest() != digest:
                sys.exit(f"{name}: not the expected file")
            (WORK / name).write_bytes(data)


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


def draw(name, port):
    shot = WORK / f"{name}.png"
    for _ in range(4):  # Chrome sometimes takes the picture too early: an empty one is small
        shot.unlink(missing_ok=True)
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
            subprocess.run([CHROME, "--headless", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
                            f"--user-data-dir={profile}", "--window-size=1600,1000", "--virtual-time-budget=20000",
                            f"--screenshot={shot}", f"http://127.0.0.1:{port}/fig.html?f={name}"],
                           capture_output=True, timeout=120)
        if shot.exists() and shot.stat().st_size > 20000:
            shutil.copy(shot, OUT / shot.name)
            return f"{name}: ok"
    return f"{name}: FAILED"


def main():
    args = [a for a in sys.argv[1:] if a != "--keep"]
    known = re.findall(r"^ (\w+):\{", (HERE / "scenes.js").read_text(encoding="utf-8"), re.M)
    if set(args) - set(known):
        sys.exit("Drawings: " + " ".join(known))
    WORK.mkdir(exist_ok=True)
    libraries()
    if "--keep" not in sys.argv:
        meshes()
    for name in ("fig.html", "scenes.js", "cables.js"):
        shutil.copy(HERE / name, WORK / name)
    shutil.copy(HERE.parents[1] / "screens" / "home.png", WORK / "screen.png")
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(WORK)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(lambda n: draw(n, server.server_port), args or known))
    print("\n".join(results))
    sys.exit(any("FAILED" in r for r in results))


if __name__ == "__main__":
    main()
