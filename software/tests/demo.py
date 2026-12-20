"""Recreates the deck's screens with sample content on a PC (fake panel), for the README."""
import os, queue, sys, tempfile, threading, time, types
from datetime import date, timedelta
tmp = tempfile.mkdtemp()
os.environ["DECK_NOTES"], os.environ["DECK_DATA"] = tmp + "/notes", tmp + "/data"
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE)
import apps, deck, store, wifi
from apps import *
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
# stand-ins for what only exists on the Pi
apps.address = lambda: "192.168.1.42"; apps.uptime = lambda: 3 * 3600 + 1240
apps.temperature = lambda: "41°C"; apps.memory = lambda: "312 of 416 MB free"
_exists = os.path.exists; os.path.exists = lambda p: p.endswith("synchronized") or _exists(p)
apps.socket.gethostname = lambda: "raspi"
os.statvfs = lambda p: types.SimpleNamespace(f_bavail=21_000_000, f_frsize=1024)
class FakePanel:
    recent, updates, times = [], 0, []
    def show(self, img, full=False): self.img = img
    def strengthen(self): pass
    def sleep(self): pass
    def close(self): pass
panel = FakePanel()
wifi.bars = lambda: 3
net = lambda n, s, **k: dict({"name": n, "signal": s, "security": "WPA2", "used": False, "uuid": None}, **k)
NETS = [net("Home", 78, used=True, uuid="u1"), net("Café Regatta", 55, security=""), net("Library", 41), net("Phone hotspot", 30, uuid="u2")]
wifi.is_on, wifi.scan = lambda: True, lambda: [dict(n) for n in NETS]
today = date.today()
store.write(store.EVENTS, "".join(f"{today + timedelta(days=d)} {t}\n" for d, t in
    [(0, "14:30 Dentist"), (0, "18:00 Climbing"), (1, "Mum's birthday"), (2, "09:00 Print the new base"),
     (4, "19:30 Cinema"), (8, "Trip to Tampere"), (12, "10:00 Bike service")]))
store.write(store.TODO, "[ ] Order a new X306\n[x] Print the keyboard clamp\n[ ] Magnets for the slide\n[ ] Fix the swing when open\n[x] Calendar sync\n")
os.makedirs(store.NOTES, exist_ok=True)
store.write(store.NOTES + "/cyberdeck-ideas.txt", "Cyberdeck ideas\n\n- magnets to hold the slide open and shut\n- stronger rails on the left\n- a small strap loop\n- reading mode for long texts\n")
store.write(store.NOTES + "/shopping.txt", "Shopping\n\nmilk, bread, coffee\nM2 screws\n18650 cell\n")
store.write(store.NOTES + "/books.txt", "Books to read\n\nThe Left Hand of Darkness\nNeuromancer\nThe Dispossessed\n")
keys, stop, errors = queue.Queue(), threading.Event(), []
d = deck.Deck(panel, keys, stop)
d.battery.set_life(8); d.battery.charged(); d.battery.used = 2.5 * 3600; d.battery.save()
def app():
    try: d.run()
    except BaseException as e: errors.append(e)
threading.Thread(target=app, daemon=True).start()
def until(c):
    end = time.monotonic() + 20
    while not c():
        if errors: raise errors[0]
        assert time.monotonic() < end; time.sleep(.01)
def done():
    for _ in range(2): e = threading.Event(); keys.put(e.set); until(e.is_set)
def send(*items):
    for item in items:
        for k in ([item] if isinstance(item, int) else [ord(c) for c in item]): keys.put(k)
    done()
def shot(name): done(); panel.img.save(f"{OUT}/{name}.png"); print(name, panel.img.size, type(d.screens[-1]).__name__)
shot("home")
send("c"); shot("calendar"); send(ENTER); shot("day"); send(ESC, ESC)
send("t"); shot("todo"); send(ESC)
send("n"); shot("notes"); send(ENTER)
send("Pocket cyberdeck", ENTER, ENTER, "A Raspberry Pi Zero 2 W with a 3.7 inch e-paper screen and a tiny keyboard. The screen slides up to show the keys. It runs for hours on one 18650 cell and the text stays on the screen even with the power off.")
shot("editor"); send(ESC); d.screens[-1].at = 1; send(TAB); shot("phone"); send(ESC, ESC)
send("j", "Printed the new base today. The rails are tighter now and the keyboard clamp holds everything still."); shot("journal"); send(ESC)
send("w"); until(lambda: getattr(d.screens[-1], "nets", None)); shot("wifi"); send(DOWN, DOWN, ENTER, "hunter2"); shot("password"); send(ESC, ESC)
send("s"); shot("system"); send(ESC)
send(ESC); shot("standby"); send("x")
apps.Off(d, "poweroff").draw().save(OUT + "/off.png"); print("off")
stop.set(); print("errors", errors)
