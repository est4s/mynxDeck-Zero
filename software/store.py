"""Everything the deck keeps: notes, to-dos, events and the battery estimate.

All of it is plain text in ~/notes and ~/deck/data, readable without the deck.
"""
import json
import logging
import os
import re
import time
from datetime import date, datetime, timedelta

HOME = os.path.expanduser("~")
HERE = os.path.dirname(os.path.abspath(__file__))
NOTES = os.environ.get("DECK_NOTES", os.path.join(HOME, "notes"))
DATA = os.environ.get("DECK_DATA", os.path.join(HERE, "data"))
CALENDARS = os.path.join(DATA, "calendars.txt")
SYNCED = os.path.join(DATA, "synced.json")


def write(path, text):
    """Replace a file in one step, so a power cut can't leave half of it."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(path + ".tmp", path)


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except FileNotFoundError:
        return ""


def unused(path):
    """The path, or with -2, -3... added when it is taken."""
    base, ext = os.path.splitext(path)
    n = 2
    while os.path.exists(path):
        path, n = f"{base}-{n}{ext}", n + 1
    return path


def long_date(day):
    return f"{day:%A} {day.day} {day:%B %Y}"


# --- settings --------------------------------------------------------------

class Settings:
    """data/settings.txt: one "key = value" per line, editable by hand.

    font = courier | jetbrains
    flip = on | off           (picture upside down)
    """
    PATH = os.path.join(DATA, "settings.txt")
    HEADER = "# The deck's settings. Changed from System > Settings, or by hand.\n"

    def __init__(self):
        self.values = {}
        for line in read(self.PATH).splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                key, value = line.split("=", 1)
                self.values[key.strip()] = value.strip()

    def get(self, key, default=None):
        return self.values.get(key, default)

    def on(self, key, default):
        value = self.values.get(key)
        return default if value not in ("on", "off") else value == "on"

    def forget(self, *starts):
        """Remove the settings whose names start with any of these."""
        old = [k for k in self.values if k.startswith(starts)]
        for k in old:
            del self.values[k]
        if old:
            self.save()

    def set(self, key, value):
        if isinstance(value, bool):
            value = "on" if value else "off"
        self.values[key] = str(value)
        self.save()

    def save(self):
        write(self.PATH, self.HEADER + "".join(f"{k} = {v}\n" for k, v in sorted(self.values.items())))


def app_data(name):
    """A folder for an app's own files: ~/deck/data/apps/NAME."""
    path = os.path.join(DATA, "apps", name)
    os.makedirs(path, exist_ok=True)
    return path


# --- notes -----------------------------------------------------------------

def notes():
    """(path, title, changed, text) of every note, the newest first."""
    found = []
    if os.path.isdir(NOTES):
        for name in os.listdir(NOTES):
            path = os.path.join(NOTES, name)
            if name.endswith(".txt") and os.path.isfile(path):
                text = read(path)
                title = next((s.strip() for s in text.split("\n") if s.strip()), "(empty)")
                found.append((path, title, os.path.getmtime(path), text))
    return sorted(found, key=lambda n: n[2], reverse=True)


def new_note_path():
    return unused(os.path.join(NOTES, f"{datetime.now():%Y-%m-%d_%H%M%S}.txt"))


def journal_path(day):
    return os.path.join(NOTES, f"journal-{day:%Y-%m-%d}.txt")


def bin_note(path):
    """Deleted notes go to ~/notes/.trash; nothing is really erased."""
    if os.path.exists(path):
        trash = os.path.join(NOTES, ".trash")
        os.makedirs(trash, exist_ok=True)
        os.replace(path, unused(os.path.join(trash, os.path.basename(path))))


# --- to-do -----------------------------------------------------------------

TODO = os.path.join(DATA, "todo.txt")


def todos():
    """[done, text] pairs in order."""
    items = []
    for line in read(TODO).splitlines():
        if line.strip():
            done = line.startswith("[x] ")
            items.append([done, line[4:] if line[:4] in ("[x] ", "[ ] ") else line])
    return items


def save_todos(items):
    write(TODO, "".join(f"[{'x' if done else ' '}] {text}\n" for done, text in items))


# --- calendar --------------------------------------------------------------

EVENTS = os.path.join(DATA, "events.txt")  # "2026-12-21 14:30 Dentist" per line
TIME = re.compile(r"([01]?\d|2[0-3])[:.]([0-5]\d)(?=\s|$)")


def split_time(text):
    """'9.30 Dentist' -> ('09:30', 'Dentist'); no time -> ('', text)."""
    text = text.strip()
    m = TIME.match(text)
    if m and text[m.end():].strip():
        return f"{int(m[1]):02}:{m[2]}", text[m.end():].strip()
    return "", text


class Calendar:
    """Own events and synced ones, by day. Reloads when the files change."""

    def __init__(self):
        self.stamp, self.days = None, {}

    def load(self):
        stamp = [os.stat(p).st_mtime_ns if os.path.exists(p) else 0
                 for p in (EVENTS, SYNCED)]
        if stamp == self.stamp:
            return
        self.stamp, self.days = stamp, {}
        for line in read(EVENTS).splitlines():
            try:
                date.fromisoformat(line[:10])
            except ValueError:
                continue
            at, title = split_time(line[11:])
            self.days.setdefault(line[:10], []).append((at, title, line))
        try:
            synced = json.loads(read(SYNCED) or "{}").get("events", [])
        except ValueError:
            synced = []
        for e in synced:
            self.days.setdefault(e["day"], []).append((e["time"], e["title"], None))
        for events in self.days.values():
            events.sort(key=lambda e: (e[0], e[1]))

    def on(self, day):
        """(time, title, line) for a day; line is None for synced events."""
        self.load()
        return self.days.get(day.isoformat(), [])

    def upcoming(self, now, count, days=None):
        """The next events as (date, time, title), today's finished ones left out.

        With days, only those at most that many days ahead."""
        self.load()
        today, found = now.date().isoformat(), []
        last = (now.date() + timedelta(days=days)).isoformat() if days is not None else "9999"
        for key in sorted(k for k in self.days if today <= k <= last):
            for at, title, _ in self.days[key]:
                if key == today and at and at < f"{now:%H:%M}":
                    continue
                found.append((date.fromisoformat(key), at, title))
                if len(found) == count:
                    return found
        return found

    def add(self, day, text):
        at, title = split_time(text)
        line = " ".join(filter(None, (day.isoformat(), at, title)))
        write(EVENTS, "\n".join(sorted(read(EVENTS).splitlines() + [line])) + "\n")

    def remove(self, line):
        lines = read(EVENTS).splitlines()
        if line in lines:
            lines.remove(line)
            write(EVENTS, "".join(s + "\n" for s in lines))


# --- battery ---------------------------------------------------------------

class Battery:
    """An estimate: the X306 has no way to tell the Pi its charge.

    Counts running time since the user said "just charged". With a battery
    life set, that gives a percentage.
    """
    PATH = os.path.join(DATA, "battery.json")

    def __init__(self):
        try:
            self.state = json.loads(read(self.PATH) or "{}")
        except ValueError:
            self.state = {}
        self.used = float(self.state.get("used", 0))       # seconds since charging
        self.life = float(self.state.get("life", 0))       # hours; 0 = not known
        self.counting = bool(self.state.get("counting"))   # has been charged once
        self.cut = float(self.state.get("cut", 0))         # used when power last died
        if self.state.get("running") and self.counting and self.used > 1800:
            self.cut = self.used
            logging.info("the last run ended without a shutdown")
        self.at = self.saved = time.monotonic()
        self.save()

    def count(self):
        now = time.monotonic()
        if self.counting:
            self.used += now - self.at
        self.at = now
        if now - self.saved > 300:
            self.save()

    def save(self, running=True):
        self.saved = time.monotonic()
        write(self.PATH, json.dumps({
            "used": round(self.used), "life": self.life, "counting": self.counting,
            "cut": round(self.cut), "running": running}))

    def charged(self):
        self.used, self.counting = 0.0, True
        self.save()

    def set_life(self, hours):
        self.life = min(48.0, max(0.0, hours))
        self.save()

    def percent(self):
        if not (self.life and self.counting):
            return None
        return max(0, min(100, round(100 - self.used / 36 / self.life)))


def hours(seconds):
    return f"{int(seconds // 3600)}h {int(seconds % 3600 // 60):02}m"
