"""Makes the assembly video, docs/build/assembly.mp4, from anim.html.

    python animate.py              the whole video
    python animate.py 12 14.5 30   only pictures of these seconds, to check the poses

Uses the meshes that make.py exported, so run that first. Needs ffmpeg (or FFMPEG set to its path).
"""
import functools
import http.server
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
WORK = Path(tempfile.gettempdir()) / "mynxdeck-drawings"
OUT = Path(os.environ.get("OUT", HERE.parent))
SCREEN = Path(os.environ.get("SCREEN", HERE.parents[1] / "screens" / "home.png"))
CHROME = os.environ.get("CHROME") or shutil.which("google-chrome") or shutil.which("chromium") or \
    r"C:\Program Files\Google\Chrome\Application\chrome.exe"
FFMPEG = os.environ.get("FFMPEG") or shutil.which("ffmpeg")
SECONDS, FPS, PARTS = 118, 30, 4
encoders, done, errors = {}, set(), []


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        url = urlparse(self.path)
        if url.path == "/still":
            (OUT / f"still-{float(url.query):06.2f}.jpg").write_bytes(body)
        elif url.path == "/frame":
            encoders[url.query].stdin.write(body)
        elif url.path == "/done":
            done.add(url.query)
        elif url.path == "/error":
            errors.append(body.decode())
        self.send_response(204)
        self.end_headers()


def main():
    for name in ("anim.html", "cables.js"):
        shutil.copy(HERE / name, WORK)
    shutil.copy(SCREEN, WORK / "screen.png")
    http.server.ThreadingHTTPServer.request_queue_size = 128  # four browsers load everything at once
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(WORK)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    stills, total = sys.argv[1:], SECONDS * FPS
    cuts = [round(total * i / PARTS) for i in range(PARTS + 1)]
    jobs = [("0", "stills=" + ",".join(stills))] if stills else \
        [(str(a), f"from={a}&to={b}") for a, b in zip(cuts, cuts[1:])]
    browsers, start = [], time.time()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        for name, query in jobs:
            if not stills:
                encoders[name] = subprocess.Popen(
                    [FFMPEG, "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                     "-vf", "scale=out_range=tv:out_color_matrix=bt709,format=yuv420p", "-colorspace", "bt709", "-c:v", "libx264", "-preset", "medium", "-crf", "24", "-pix_fmt", "yuv420p", f"{tmp}/{name}.mp4"],
                    stdin=subprocess.PIPE)
            browsers.append(subprocess.Popen(
                [CHROME, "--headless", "--ignore-gpu-blocklist", "--no-first-run", "--disable-background-timer-throttling", "--remote-debugging-port=0",
                 f"--user-data-dir={tmp}/chrome{name}", f"http://127.0.0.1:{server.server_port}/anim.html?{query}"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
        while len(done) < len(jobs) and not errors and time.time() - start < 540:
            time.sleep(.2)
        for browser in browsers:
            browser.terminate()
        for encoder in encoders.values():
            encoder.stdin.close()
            encoder.wait()
        if errors or len(done) < len(jobs):
            sys.exit("\n".join(errors) or "Took too long")
        if not stills:
            Path(tmp, "list.txt").write_text("".join(f"file '{name}.mp4'\n" for name, _ in jobs))
            subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-f", "concat", "-i", f"{tmp}/list.txt", "-c", "copy",
                            "-movflags", "+faststart", str(OUT / "assembly.mp4")], check=True)
    print(f"{time.time() - start:.0f} s")


if __name__ == "__main__":
    main()
