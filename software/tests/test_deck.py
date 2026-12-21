"""Drives the real shell with typed keys. Run on the Pi from ~/deck:

    python3 tests/test_deck.py [--panel]     (--panel: on the real screen)

Uses temporary files, never the real notes. Pictures go to /tmp/deck-shots.
"""
import glob, json, os, queue, subprocess, sys, tempfile, threading, time
from datetime import date, datetime, timedelta

tmp = tempfile.mkdtemp()
os.environ["DECK_NOTES"], os.environ["DECK_DATA"] = tmp + "/notes", tmp + "/data"
os.environ["DECK_APPS"] = tmp + "/apps"
os.environ.pop("DECK_FLIP", None)
os.makedirs(tmp + "/apps/good")
open(tmp + "/apps/bad.py", "w").write("NAME = 'Bad'\nclass App(:\n")
open(tmp + "/apps/good/app.py", "w").write("""import appkit as kit
NAME, KEY = "Good", "g"
class App(kit.Screen):
    def draw(self):
        p = kit.Page()
        p.header(NAME, self.deck.status(), "notes")
        p.text(kit.MARGIN, 60, "Hello from an app file")
        p.footer("esc: back")
        return p.img
""")
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import apps, deck, store, ui, wifi
from apps import *

SHOTS = "/tmp/deck-shots"
os.makedirs(SHOTS, exist_ok=True)


class FakePanel:
    recent, updates, times, angle = [], 0, [], 90
    def show(self, img, full=False): self.img = img; self.updates += 1
    def strengthen(self): pass
    def sleep(self): pass
    def close(self): pass


if "--panel" in sys.argv:
    from panel import Panel
    class Timed(Panel):
        times = []
        def show(self, img, full=False):
            s = time.monotonic(); super().show(img, full); self.img = img
            if not full: self.times.append(time.monotonic() - s)
    panel = Timed()
else:
    panel = FakePanel()

today, tomorrow = date.today(), date.today() + timedelta(days=1)

# --- files and calendar sync
assert store.split_time("9.30 Dentist") == ("09:30", "Dentist")
assert store.split_time("2026 plans") == ("", "2026 plans") and store.split_time("12:30") == ("", "12:30")
text = "the quick  brown fox\n\n" * 9 + "x" * 80 + " end"
for cols in (5, 33):
    rows = ui.wrap(text, cols)
    assert all(text[s:s + len(r)] == r and len(r) <= cols for s, r in rows)
    assert "".join(text.split()) == "".join("".join(r.split()) for _, r in rows)
def ics(name, body):
    path = f"{tmp}/{name}"
    open(path, "w").write("BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:x\r\n" + body + "END:VCALENDAR\r\n")
    return "file://" + path
def ev(uid, *lines):
    return "\r\n".join(["BEGIN:VEVENT", f"UID:{uid}", "DTSTAMP:20260101T000000Z", *lines, "END:VEVENT", ""])
soon = datetime.now().replace(hour=23, minute=45)
url = ics("a.ics", ev("1", f"DTSTART:{soon:%Y%m%dT%H%M}00", f"DTEND:{soon:%Y%m%dT%H%M}30", "SUMMARY:Late tea \U0001F375")
    + ev("2", f"DTSTART;VALUE=DATE:{tomorrow:%Y%m%d}", f"DTEND;VALUE=DATE:{tomorrow + timedelta(days=3):%Y%m%d}", "SUMMARY:Trip to Tampere")
    + ev("3", "DTSTART:20260105T150000Z", "DTEND:20260105T160000Z", "RRULE:FREQ=WEEKLY", "SUMMARY:Weekly call with the whole team")
    + ev("4", f"DTSTART;VALUE=DATE:{tomorrow:%Y%m%d}", "STATUS:CANCELLED", "SUMMARY:Cancelled"))
store.write(store.CALENDARS, "# mine\n" + url + "\n")
sync = [sys.executable, HERE + "/calsync.py"]
r = subprocess.run(sync, capture_output=True, text=True); assert r.returncode == 0, r
events = json.load(open(store.SYNCED))["events"]
calls = [e for e in events if e["title"].startswith("Weekly")]
assert len([e for e in events if "Tampere" in e["title"]]) == 3 and not any("Cancelled" == e["title"] for e in events)
local = {datetime.fromisoformat(e["day"] + "T15:00+00:00").astimezone().strftime("%H:%M") for e in calls}
assert len(calls) > 50 and {e["time"] for e in calls} == local and all(date.fromisoformat(e["day"]).weekday() == 0 for e in calls)
store.write(store.CALENDARS, "file:///nowhere/SECRET.ics\n")
r = subprocess.run(sync, capture_output=True, text=True)
assert r.returncode == 1 and "SECRET" not in r.stdout + r.stderr and json.load(open(store.SYNCED))["events"] == events
store.write(store.CALENDARS, "")
assert wifi.fields(r"*:70:WPA2:a\:b\\c", 4) == ["*", "70", "WPA2", r"a:b\c"]
print("files, wrapping, calendar sync ok")

# --- the shell
wifi.bars = lambda: 3
net = lambda n, s, **k: dict({"name": n, "signal": s, "security": "WPA2", "used": False, "uuid": None}, **k)
calls = []
NETS = [net("Home", 70, used=True, uuid="u1"), net("Café Regatta", 55, security=""), net("Library", 40), net("Phone", 30, uuid="u2")]
wifi.is_on, wifi.scan = lambda: True, lambda: [dict(n) for n in NETS]
def new(n, pw):
    calls.append((n["name"], pw))
    if pw == "bad": raise wifi.WifiError("Wrong password?")
wifi.connect_new, wifi.connect_known = new, lambda u: calls.append(u)
wifi.forget = lambda u: calls.append("forget " + u)
keys, stop, errors = queue.Queue(), threading.Event(), []
d = deck.Deck(panel, keys, stop)
def app():
    try: d.run()
    except BaseException as e: errors.append(e)
th = threading.Thread(target=app, daemon=True); th.start()
def until(cond, what, limit=20):
    end = time.monotonic() + limit
    while not cond():
        if errors: raise errors[0]
        assert time.monotonic() < end, "timed out: " + what
        time.sleep(.01)
def done():
    seen = threading.Event(); keys.put(seen.set); until(seen.is_set, "main loop"); 
    seen = threading.Event(); keys.put(seen.set); until(seen.is_set, "main loop")  # now drawn
def send(*items):
    for item in items:
        for k in ([item] if isinstance(item, int) else [ord(c) for c in item]): keys.put(k)
    done()
    assert not isinstance(top(), Message) or top().title != "Oops", "an app crashed"
def top(): return d.screens[-1]
def shot(name): done(); panel.img.save(f"{SHOTS}/{name}.png")
def is_(cls): done(); assert type(top()) is cls, type(top())
is_(Home)

send("c"); is_(CalendarApp); send("n", "14:30 Dentist", ENTER); is_(CalendarApp); send("n", "Buy milk", ENTER)
assert [e[:2] for e in d.calendar.on(today)][:1] == [("", "Buy milk")] and ("14:30", "Dentist") in [e[:2] for e in d.calendar.on(today)]
shot("calendar"); send(RIGHT); shot("calendar-tomorrow"); send(LEFT, ENTER); is_(Day); shot("day")
n = len(d.calendar.on(today)); send(BACKSPACE); is_(Confirm); shot("confirm"); send(ENTER); assert len(d.calendar.on(today)) == n - 1
send(ESC); top().day = date(2027, 1, 31); send("."); assert top().day == date(2027, 2, 28); send(",", ","); assert top().day == date(2026, 12, 28)
send("t"); assert top().day == today; send("s"); is_(Message); send(ESC, ESC); is_(Home)

send("t", "n", "Print the new base", ENTER, "n", "Order X306", ENTER, "n", "Charge", ENTER, DOWN, ENTER); shot("todo")
assert store.todos() == [[False, "Charge"], [True, "Order X306"], [False, "Print the new base"]]
send("c", ENTER); assert len(store.todos()) == 2
send(BACKSPACE, ENTER); assert len(store.todos()) == 1, store.todos()
send(ESC); is_(Home)

send("n"); is_(Notes); send(ENTER); is_(Editor)
send("Hello wrld", LEFT, LEFT, LEFT, "o", ENTER, UP, FN_RIGHT, "!", 0x9A); assert top().text == "Hello wo!ä\nrld", repr(top().text)
send(BACKSPACE, FN_LEFT, DELETE, "J"); assert top().text == "Jello wo!\nrld"
path = top().path; until(lambda: store.read(path) == "Jello wo!\nrld", "autosave"); send(ESC); is_(Notes)
send(UP) ; d.screens[-1].at = 0; send(ENTER, ESC); assert len(store.notes()) == 1  # empty ones aren't kept
send("Shopping", ENTER); assert top().text == "Shopping\n"; send(ESC); assert len(store.notes()) == 2
send("jel", ENTER); assert top().path == path
send(DOWN, DOWN, ENTER, "A longer line of text, so that it has to wrap around. " * 9)
before = panel.img.tobytes(); shot("editor"); send(FN_UP, FN_UP, UP, UP, UP); shot("editor-up"); assert panel.img.tobytes() != before
send(UP, UP, UP, UP, UP, UP, UP); assert top().pos == 0
for k in (DOWN, UP, RIGHT, LEFT): send(*[k] * 60)
send(ESC); shot("notes"); send(UP, DOWN, TAB); is_(ToPhone); assert top().matrix; shot("phone"); send(ESC)
send("shop"); shot("find"); send(BACKSPACE, BACKSPACE, BACKSPACE, BACKSPACE); top().at = 1; send(BACKSPACE); is_(Confirm); send(ENTER)
assert len(store.notes()) == 1 and os.listdir(store.NOTES + "/.trash"); send(ESC)

send("j"); is_(Editor); send(ESC); is_(Home); assert not os.path.exists(store.journal_path(today))
send("j", "It works."); shot("journal"); send(ESC); assert store.read(store.journal_path(today)).endswith("\n\nIt works.")

send("w"); until(lambda: top().nets, "scan"); shot("wifi")
send(DOWN, DOWN, ENTER); is_(Prompt); send("bad"); shot("password"); send(ENTER); until(lambda: type(top()) is Message, "refusal"); shot("wrong")
send(ESC); is_(Wifi); send(ENTER, "good", ENTER); until(lambda: type(top()) is Wifi, "join")
send(DOWN, ENTER); until(lambda: type(top()) is Wifi, "known"); send(UP, UP, ENTER); until(lambda: type(top()) is Wifi, "open")
assert calls == [("Library", "bad"), ("Library", "good"), "u2", ("Café Regatta", "")], calls
send(ESC); is_(Home)

send("s", DOWN, ENTER, DOWN, *[RIGHT] * 16); assert d.battery.life == 8; d.battery.used = 3 * 3600; d.battery.save(); shot("system")
assert d.battery.percent() in (62, 63); send(DOWN, ENTER); done(); assert not d.clean; send(ESC)
shot("home"); send(ESC); is_(StandBy); shot("standby"); send("x"); is_(Home); assert type(top()) is Home
b = store.Battery(); assert b.cut > 3 * 3600 - 5 and b.percent() in (62, 63)  # as after a power cut

# --- settings, themes and app files
send("s", ENTER); is_(apps.Settings); shot("settings")
ids = [a.id for a in d.apps]
assert ids[:5] == ["notes", "journal", "calendar", "todo", "wifi"] and ids[-1] == "system", ids
assert {"shell", "timer", "good", "bad"} <= set(ids), ids
app = {a.id: a for a in d.apps}
assert "SyntaxError, line 2" in app["bad"].error and not app["good"].error and app["good"].key == "g"
shown = [a.id for a in d.shown_apps()]
assert "good" in shown and not {"shell", "timer", "bad"} & set(shown), shown
def goto(app_id):
    top().at = next(i for i, (k, v) in enumerate(top().rows()) if k == "app" and v.id == app_id); done()
goto("bad"); shot("settings-broken"); send(ENTER); assert not d.app_on(app["bad"])
goto("shell"); send(ENTER); assert d.app_on(app["shell"])
goto("timer"); send(ENTER); assert d.app_on(app["timer"])
top().at = 0; send(RIGHT); assert ui.theme.name == "pixel"
assert "theme = pixel" in store.read(store.Settings.PATH) and "app.shell = on" in store.read(store.Settings.PATH)
shot("settings-pixel")
send(DOWN, ENTER); assert panel.angle == 270 and d.flipped(); send(ENTER); assert panel.angle == 90
send(UP, UP); assert top().at == len(top().rows()) - 1  # wraps, skipping the label
send(ESC, ESC); is_(Home); shot("home-pixel")
assert [a.key for a in d.shown_apps()] == ["n", "j", "c", "t", "w", "g", "x", "m", "s"], [a.key for a in d.shown_apps()]
send("g"); assert type(top()).__module__ == "deck_app_good"; shot("good"); send(ESC); is_(Home)

# the shell: a real bash
send("x"); sh = sys.modules["deck_app_shell"]
def term(): 
    with sh.session.lock: return "\n".join(sh.session.screen.display)
send("echo hi-$((6*7))\r"); until(lambda: "hi-42" in term(), "shell output"); shot("shell")
send("sleep 30\r"); time.sleep(.5); send(0xA8, "echo after-$((1+1))\r")  # Fn+C stops sleep
until(lambda: "after-2" in term(), "ctrl-c", 10)
send("seq 1 40\r"); until(lambda: "40" in term().split(), "seq"); send(FN_UP); assert sh.session.scrolled()
shot("shell-scrolled"); send(FN_DOWN); assert not sh.session.scrolled()
send("printf 'a\\tb|c'\r"); until(lambda: "a       b|c" in term(), "tab and pipe")
send(FN_ESC); is_(Home); send("x"); assert "40" in term().split(), "the session went on"
send("exit\r"); until(lambda: type(top()) is Home, "exit closes the shell")
assert not sh.session.alive

# the timer: redraws every second by itself
send("m"); t = top(); send(*[DOWN] * 24); assert t.minutes == 1; send(ENTER); assert t.every == 1
n = panel.updates; time.sleep(2.6); assert panel.updates >= n + 2, (n, panel.updates)
shot("timer"); send(ENTER); assert t.every is None and t.left is not None; send(BACKSPACE, ESC); is_(Home)

send("n"); panel.img = None
def boom(key): raise RuntimeError("test")
top().key = boom; keys.put(65); done(); assert top().title == "Oops"; shot("oops"); send(ESC); is_(Home)
panel.img = apps.Off(d, "poweroff").draw(); panel.img.save(SHOTS + "/off.png")
deck.allowed = lambda action: False; send("s", UP, ENTER, ENTER); is_(Message); send(ESC); is_(Home)

send("n", ENTER, "Typed just before the end"); d.battery.state = {}; stop.set(); th.join(20)
assert not errors and not th.is_alive(), errors
assert any(n[3] == "Typed just before the end" for n in store.notes())
assert not json.load(open(store.Battery.PATH))["running"]
panel.close()

# every screen, in both themes
from PIL import Image, ImageDraw
d.screens = d.screens[:1]
w = Wifi.__new__(Wifi); Screen.__init__(w, d); w.nets, w.at, w.on, w.note = [dict(n) for n in NETS], 2, True, ""
for name in ui.THEMES:
    ui.use(name)
    screens = [("boot", apps.Boot(d)), ("home", Home(d)), ("notes", Notes(d)), ("editor", apps.journal(d)),
               ("calendar", CalendarApp(d)), ("day", Day(d, today)), ("todo", Todo(d)), ("wifi", w),
               ("password", Prompt(d, "Library", "Password", None, value="correct-horse")),
               ("delete", Confirm(d, "Delete note", "Shopping", None, "delete")),
               ("system", System(d)), ("settings", apps.Settings(d)), ("standby", StandBy(d)),
               ("off", Off(d, "poweroff")), ("restart", Off(d, "reboot")),
               ("timer", sys.modules["deck_app_timer"].App(d))]
    imgs = [(n, s.draw()) for n, s in screens]
    for k in range(0, len(imgs), 8):
        sheet = Image.new("L", (852, 4 * 274 + 10), 150); dr = ImageDraw.Draw(sheet)
        for i, (n, img) in enumerate(imgs[k:k + 8]):
            x, y = 10 + (i % 2) * 426, 10 + (i // 2) * 274
            dr.text((x, y + 4), n, fill=0); sheet.paste(img.convert("L"), (x, y + 20))
        sheet.save(f"{SHOTS}/gallery-{name}-{k // 8 + 1}.png")
print("both themes drawn")
if panel.times: print(f"{len(panel.times)} updates, avg {sum(panel.times)/len(panel.times):.2f}s, max {max(panel.times):.2f}s")
print("ALL PASSED")
