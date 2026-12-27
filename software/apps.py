"""The built-in apps. Each is a Screen: draw() makes the picture, key() handles a key.

self.deck is the shell (deck.py): open/close screens, status, background work.
Fonts are named by role (see ui.py), so every screen follows the theme.
"""
import os
import socket
import sys
import time
from calendar import Calendar as MonthGrid
from datetime import date, datetime, timedelta

import store
import ui
import wifi
from ui import CHAR, FOOT, H, HEAD, MARGIN, W, Page

BACKSPACE, TAB, ENTER, ESC, DELETE = 0x08, 0x09, 0x0D, 0x1B, 0x7F
LEFT, UP, DOWN, RIGHT = 0xB4, 0xB5, 0xB6, 0xB7
FN_ESC, FN_BACKSPACE = 0x80, 0x8B
FN_LEFT, FN_UP, FN_DOWN, FN_RIGHT = 0x98, 0x99, 0xA4, 0xA5
# Fn + letter, from M5Stack's CardKB firmware
FN_LETTERS = dict(zip(list(range(0x8D, 0x97)) + list(range(0x9A, 0xA3)) + list(range(0xA6, 0xAD)),
                      "qwertyuiop" "asdfghjkl" "zxcvbnm"))
ACCENTS = {"a": "ä", "q": "å", "o": "ö", "u": "ü", "s": "ş", "g": "ğ", "i": "ı", "c": "ç", "e": "é"}


def fn_letter(key):
    """'c' for Fn+C, or ''."""
    return FN_LETTERS.get(key, "")


def char(key):
    """The character a key types, or '' for other keys. Fn + a letter types an accent."""
    if 32 <= key < 127:
        return chr(key)
    return ACCENTS.get(fn_letter(key), "")


class Screen:
    every = None  # seconds: redraw this often while on top (for clocks, timers)
    auto_clean = True  # False: no full refresh to clear ghosting while on top (games)

    def __init__(self, deck):
        self.deck = deck

    def draw(self):
        raise NotImplementedError

    def key(self, key):
        if key == ESC:
            self.deck.close()

    def idle(self, seconds):
        """Called often, with the time since the last key."""

    def leave(self):
        """Called when closed, and when the deck stops."""


# --- small shared screens --------------------------------------------------

class Message(Screen):
    def __init__(self, deck, title, text, footer="any key: back"):
        super().__init__(deck)
        self.title, self.text, self.foot = title, text, footer

    def draw(self):
        p = Page()
        p.header(self.title, self.deck.status())
        p.paragraph(MARGIN, 60, self.text, W - 2 * MARGIN, lines=6)
        p.footer(self.foot)
        return p.img

    def key(self, key):
        self.deck.close()


class Busy(Message):
    """Shown during background work; Esc stops waiting for it."""

    def __init__(self, deck, title, text):
        super().__init__(deck, title, text, "esc: don't wait")

    def key(self, key):
        if key == ESC:
            self.deck.close()


class Confirm(Message):
    def __init__(self, deck, title, text, action, yes):
        super().__init__(deck, title, text, f"enter: {yes}   esc: cancel")
        self.action = action

    def draw(self):
        p = Page()
        p.header(self.title, self.deck.status())
        if p.t.pixel:
            rows = ui.wrap(ui.clean(self.text), (W - 48) // 9)[:3]
            p.card((MARGIN, 44, W - 12, 64 + 24 * len(rows)), main=True)
            for i, (_, row) in enumerate(rows):
                p.text(20, 72 + 24 * i, row, "title")
        else:
            p.paragraph(MARGIN, 60, self.text, W - 2 * MARGIN, lines=6)
        p.footer(self.foot)
        return p.img

    def key(self, key):
        if key in (ENTER, ESC):
            self.deck.close()
        if key == ENTER:
            self.action()


class Prompt(Screen):
    """One line of typing, given to `action`."""

    def __init__(self, deck, title, label, action, hint="enter: ok   esc: cancel", value=""):
        super().__init__(deck)
        self.title, self.label, self.action = title, label, action
        self.hint, self.value = hint, value

    def draw(self):
        p = Page()
        p.header(self.title, self.deck.status())
        p.text(MARGIN, 60, self.label, "label" if p.t.pixel else "small", width=W - 2 * MARGIN)
        cols = (W - 4 * MARGIN) // CHAR
        rows = ui.wrap(self.value + "_", cols)[-4:]
        p.card((MARGIN, 72, W - MARGIN - (4 if p.t.pixel else 0), 72 + 24 * len(rows) + 8), main=True)
        for i, (_, row) in enumerate(rows):
            p.text(2 * MARGIN, 94 + 24 * i, row)
        p.footer(self.hint)
        return p.img

    def key(self, key):
        if key == ESC:
            self.deck.close()
        elif key == ENTER:
            if self.value.strip():
                self.deck.close()
                self.action(self.value)
        elif key == BACKSPACE:
            self.value = self.value[:-1]
        elif key == DELETE:
            self.value = ""
        else:
            self.value += char(key)


# --- home ------------------------------------------------------------------

class Home(Screen):
    def __init__(self, deck):
        super().__init__(deck)
        self.at = 0

    def draw(self):
        p, now, split = Page(), datetime.now(), 236 if ui.theme.pixel else 238
        if p.t.pixel:
            p.text(6, 60, f"{now:%H:%M}", "clock")
            p.text(8, 90, f"{now:%a} {now.day} {now:%B}", "day")
            p.rule(MARGIN, 104, split - 12)
            y, step, gap = 132, 44, 18
        else:
            p.text(MARGIN, 54, f"{now:%H:%M}", "clock")
            p.text(MARGIN + 2, 80, f"{now:%A}", "day")
            p.text(MARGIN + 2, 102, f"{now.day} {now:%B %Y}", "date")
            p.rule(MARGIN, 114, split - 14)
            y, step, gap = 133, 42, 19
        events = self.deck.calendar.upcoming(now, 2)
        for day, at, title in events:
            p.text(MARGIN, y, when(day, at, now.date()), "small")
            p.text(MARGIN, y + gap, title, "title", width=split - 22)
            y += step
        if not events:
            p.text(MARGIN, y, "Nothing coming up", "small")
        left = sum(not done for done, _ in store.todos())
        p.text(MARGIN, H - 6, f"{left} to do" if left else "All done", "small")
        p.status(split - 12, H - 6, dict(self.deck.status(), clock=""), 0)
        p.d.line((split, 0, split, H), fill=0, width=p.t.line)
        apps = self.deck.shown_apps()
        self.at = min(self.at, len(apps) - 1)
        tall = max(30, min(40, H // max(1, len(apps))))
        rows = H // tall
        top = ui.window(self.at, len(apps), rows)
        for i, app in enumerate(apps[top:top + rows]):
            y = i * tall + (1 if p.t.pixel else 0)
            ink = p.bar(y, top + i == self.at, split + 1, W - split - 1, tall - 1)
            p.icon(app.icon or "notes", split + (12 if p.t.pixel else 14), y + (tall - 20) // 2, ink)
            p.text(split + (42 if p.t.pixel else 46), y + tall // 2 + 7, app.name, "name", ink,
                   width=W - split - 66)
            p.text(W - 10, y + tall // 2 + 6, app.key, "small", ink, "rs")
        if top + rows < len(apps):
            p.d.polygon([(W - 14, H - 6), (W - 6, H - 6), (W - 10, H - 2)], fill=0)
        return p.img

    def key(self, key):
        apps = self.deck.shown_apps()
        letters = [a.key for a in apps]
        if key == UP:
            self.at = (self.at - 1) % len(apps)
        elif key == DOWN:
            self.at = (self.at + 1) % len(apps)
        elif key == ESC:
            self.deck.stand_by()
        elif key in (ENTER, RIGHT):
            self.deck.launch(apps[self.at])
        elif char(key) and char(key).lower() in letters:
            self.at = letters.index(char(key).lower())
            self.deck.launch(apps[self.at])


def when(day, at, today):
    if day == today:
        name = "Today"
    elif day == today + timedelta(days=1):
        name = "Tomorrow"
    else:
        name = f"{day:%a} {day.day} {day:%b}"
    return f"{name} {at}".strip()


class StandBy(Screen):
    """Desk clock for when the deck is closed or left alone. Any key returns."""

    def draw(self):
        p, now = Page(), datetime.now()
        pixel = p.t.pixel
        p.text(W // 2, 96 if pixel else 92, f"{now:%H:%M}", "huge", anchor="ms")
        p.text(W // 2, 126 if pixel else 124, store.long_date(now), "day", anchor="ms")
        p.rule(60, 138, W - 60)
        y, events = 162 if pixel else 161, self.deck.calendar.upcoming(now, 3)
        for day, at, title in events:
            p.text(MARGIN, y, when(day, at, now.date()), "small")
            p.text(150 if pixel else 160, y, title, "title", width=W - 160 - MARGIN)
            y += 20 if pixel else 23
        if not events:
            p.text(W // 2, y + 10, "Nothing coming up", "title", anchor="ms")
        p.status(W - MARGIN, H - 5, dict(self.deck.status(), clock=""), 0)
        p.text(MARGIN, H - 5, "any key: wake", "small")
        return p.img

    def key(self, key):
        self.deck.close()


class Boot(Screen):
    """Shown while the deck starts."""

    def draw(self):
        p = Page()
        if p.t.pixel:
            w, h = p.logo((W - 404 * 0.5) / 2, 42, 0.5)
            p.text(W // 2, 42 + h + 30, "d e c k   m i n i", "day", anchor="ms")
        else:
            p.text(W // 2, 110, "deck", "off", anchor="ms")
        version = store.read("/etc/debian_version").strip().split(".")[0]
        s = os.statvfs(store.HERE)
        parts = [f"Debian {version}" if version else "", f"{s.f_bavail * s.f_frsize / 1e9:.0f} GB free",
                 "starting"]
        p.text(W // 2, 206, " · ".join(filter(None, parts)), "small", anchor="ms")
        return p.img


# --- notes -----------------------------------------------------------------

class Notes(Screen):
    """All notes. Typing searches them; the first row makes a new one."""

    def __init__(self, deck):
        super().__init__(deck)
        self.find, self.at = "", 0
        self.load()

    def load(self):
        self.all = store.notes()

    def shown(self):
        words = self.find.lower().split()
        return [n for n in self.all if all(w in n[3].lower() for w in words)]

    def draw(self):
        p, notes = Page(), self.shown()
        p.header(f"Find: {self.find}_" if self.find else "Notes", self.deck.status(), "notes")
        new = f"+ New: {self.find}" if self.find else "+ New note"
        rows = [(new, "")] + [(title, age(changed)) for _, title, changed, _ in notes]
        self.at = min(self.at, len(rows) - 1)
        top = ui.window(self.at, len(rows))
        for i, (title, right) in enumerate(rows[top:top + ui.LIST_ROWS]):
            p.row(i, title, right, top + i == self.at)
        p.footer("type: search  tab: to phone  bksp: delete")
        return p.img

    def key(self, key):
        notes = self.shown()
        note = notes[self.at - 1] if 0 < self.at <= len(notes) else None
        if key == UP:
            self.at = (self.at - 1) % (len(notes) + 1)
        elif key == DOWN:
            self.at = (self.at + 1) % (len(notes) + 1)
        elif key == ESC and self.find:
            self.find, self.at = "", 0
        elif key == ESC:
            self.deck.close()
        elif key in (ENTER, RIGHT):
            if note:
                self.edit(note[0])
            else:
                self.edit(store.new_note_path(), self.find and self.find + "\n")
            self.find = ""
        elif key == TAB and note:
            self.deck.open(ToPhone(self.deck, note[1], note[3]))
        elif key == BACKSPACE and self.find:
            self.find = self.find[:-1]
            self.at = 1 if self.find and self.shown() else 0
        elif key == BACKSPACE and note:
            self.deck.open(Confirm(self.deck, "Delete note", note[1],
                                   lambda: self.remove(note[0]), "delete"))
        elif char(key):
            self.find += char(key)
            self.at = 1 if self.shown() else 0

    def edit(self, path, start=""):
        self.deck.open(Editor(self.deck, path, start, self.load))

    def remove(self, path):
        store.bin_note(path)
        self.load()


def age(changed):
    then = datetime.fromtimestamp(changed)
    if then.date() == date.today():
        return f"{then:%H:%M}"
    return f"{then.day} {then:%b}" + (f" {then:%Y}" if then.year != date.today().year else "")


def journal(deck, day=None):
    day = day or date.today()
    return Editor(deck, store.journal_path(day), store.long_date(day) + "\n\n")


def open_journal(deck, day):
    deck.open(journal(deck, day))


class Editor(Screen):
    """The typewriter, with a cursor that can go back into the text."""
    ROWS, COLS = 9, (W - 2 * MARGIN) // CHAR
    SAVE_AFTER, SAVE_AT_LEAST = 1.0, 10.0  # seconds: after a pause / while typing on

    def __init__(self, deck, path, start="", closed=None):
        super().__init__(deck)
        self.path, self.start, self.closed = path, start, closed
        existing = store.read(path)
        self.text = existing or start
        self.template = "journal-" in path  # its first line is not worth saving alone
        self.saved = self.text if self.template else existing
        self.saved_at = time.monotonic()
        self.pos, self.top = len(self.text), 0

    def place(self):
        """(rows, row, column) of the cursor."""
        rows = ui.wrap(self.text, self.COLS)
        row = max(i for i, (start, _) in enumerate(rows) if start <= self.pos)
        return rows, row, self.pos - rows[row][0]

    def draw(self):
        rows, at, col = self.place()
        self.top = max(0, min(max(self.top, at - self.ROWS + 1), at, len(rows) - 1))
        p = Page()
        for i, (_, row) in enumerate(rows[self.top:self.top + self.ROWS]):
            # every character keeps its place, also ones the font lacks
            row = "".join(ui.clean(c) or "?" for c in row)
            p.d.text((MARGIN, 20 + i * 24), row, font=ui.font("text"), fill=0, anchor="ls")
        x, y = MARGIN + col * CHAR, 2 + (at - self.top) * 24
        p.d.rectangle((x, y + 19, x + CHAR - 2, y + 21), fill=0)
        words = len(self.text.split())
        status = self.deck.status()
        place = f"  line {at + 1} of {len(rows)}" if at < len(rows) - 1 else ""
        p.footer(f"{words} word{'' if words == 1 else 's'}{place}", status["clock"])
        return p.img

    def key(self, key):
        if key == ESC:
            self.deck.close()
        elif key == LEFT:
            self.pos = max(0, self.pos - 1)
        elif key == RIGHT:
            self.pos = min(len(self.text), self.pos + 1)
        elif key in (UP, DOWN, FN_UP, FN_DOWN):
            rows, at, col = self.place()
            step = {UP: -1, DOWN: 1, FN_UP: 1 - self.ROWS, FN_DOWN: self.ROWS - 1}[key]
            to = min(len(rows) - 1, max(0, at + step))
            if to == at:  # already at the edge: go to the very start or end
                self.pos = 0 if step < 0 else len(self.text)
            else:
                self.pos = rows[to][0] + min(col, len(rows[to][1]))
        elif key == FN_LEFT:
            self.pos = self.text.rfind("\n", 0, self.pos) + 1
        elif key == FN_RIGHT:
            end = self.text.find("\n", self.pos)
            self.pos = end if end >= 0 else len(self.text)
        elif key == BACKSPACE:
            if self.pos:
                self.text = self.text[:self.pos - 1] + self.text[self.pos:]
                self.pos -= 1
        elif key == DELETE:
            self.text = self.text[:self.pos] + self.text[self.pos + 1:]
        else:
            new = {ENTER: "\n", TAB: "    "}.get(key) or char(key)
            self.text = self.text[:self.pos] + new + self.text[self.pos:]
            self.pos += len(new)

    def save(self):
        if self.text != self.saved:
            store.write(self.path, self.text)
            self.saved = self.text
        self.saved_at = time.monotonic()

    def idle(self, seconds):
        if self.text == self.saved:
            self.saved_at = time.monotonic()
        elif seconds > self.SAVE_AFTER or time.monotonic() - self.saved_at > self.SAVE_AT_LEAST:
            self.save()

    def leave(self):
        self.save()
        if self.text.strip() in ("", self.start.strip() if self.template else ""):
            store.bin_note(self.path)  # nothing was written
        if self.closed:
            self.closed()


class ToPhone(Screen):
    """A note as a QR code: the phone's camera reads it, no network needed."""

    def __init__(self, deck, title, text):
        super().__init__(deck)
        sys.path.append(os.path.join(store.HERE, "lib"))
        import segno
        self.title, self.matrix, self.scale = title, None, 0
        try:
            qr = segno.make(text, error="l", micro=False, boost_error=False)
            size = len(qr.matrix)
            self.scale = H // (size + 4)
            self.matrix = qr.matrix if self.scale >= 2 else None
        except segno.DataOverflowError:
            pass

    def draw(self):
        p = Page()
        if not self.matrix:
            p.header(self.title, self.deck.status(), "notes")
            p.paragraph(MARGIN, 60, "This note is too long for one code. "
                        "About 1100 characters fit.", W - 2 * MARGIN)
            p.footer("any key: back")
            return p.img
        s, size = self.scale, len(self.matrix)
        edge = (H - s * size) // 2
        for y, row in enumerate(self.matrix):
            for x, dark in enumerate(row):
                if dark:
                    left, top = edge + x * s, edge + y * s
                    p.d.rectangle((left, top, left + s - 1, top + s - 1), fill=0)
        x = H + 6
        y = p.paragraph(x, 40, self.title, W - x - 4, "subhead", 4)
        p.paragraph(x, y + 12, "Point your phone's camera at the code", W - x - 4, "small")
        p.text(x, H - 8, "any key: back", "small")
        return p.img

    def key(self, key):
        self.deck.close()


# --- calendar --------------------------------------------------------------

class CalendarApp(Screen):
    CELL_W, CELL_H, SPLIT = 32, 27, 232

    def __init__(self, deck, day=None):
        super().__init__(deck)
        self.day = day or date.today()

    def draw(self):
        p, cal, today = Page(), self.deck.calendar, date.today()
        pixel = p.t.pixel
        p.header(f"{self.day:%B %Y}", self.deck.status(), "calendar")
        for i, name in enumerate("MTWTFSS"):
            p.text(4 + i * self.CELL_W + 16, 40 if pixel else 38, name, "label" if pixel else "small",
                   anchor="ms")
        for w, week in enumerate(MonthGrid().monthdatescalendar(self.day.year, self.day.month)):
            for i, day in enumerate(week):
                if day.month != self.day.month:
                    continue
                x, y = 4 + i * self.CELL_W, 43 + w * self.CELL_H
                ink = 0
                if day == self.day:
                    if pixel:
                        p.checker((x + 5, y + 4, x + self.CELL_W + 1, y + self.CELL_H + 1))
                    p.d.rectangle((x + 1, y, x + self.CELL_W - 2, y + self.CELL_H - 2), fill=0)
                    ink = 1
                elif day == today:
                    p.d.rectangle((x + 1, y, x + self.CELL_W - 2, y + self.CELL_H - 2), outline=0,
                                  width=p.t.line)
                p.text(x + 16, y + 17, str(day.day), "grid", ink, "ms")
                count = min(3, len(cal.on(day)))
                for n in range(count):
                    left = x + 15 - 3 * (count - 1) + n * 6
                    p.d.rectangle((left, y + 20, left + 2, y + 22), fill=ink)
        p.d.line((self.SPLIT, HEAD, self.SPLIT, FOOT), fill=0, width=p.t.line)
        x, width = self.SPLIT + 8, W - self.SPLIT - 12
        p.text(x, 44 if pixel else 42, f"{self.day:%a} {self.day.day}" if pixel
               else f"{self.day:%A} {self.day.day}", "subhead")
        events, y = cal.on(self.day), 64 if pixel else 62
        per_row = width // (10 if pixel else 11)
        for n, (at, title, _) in enumerate(events):
            rows = ui.wrap(ui.clean(title), per_row)
            if len(rows) > 2:
                rows = [rows[0], (0, rows[1][1][:per_row - 1] + "…")]
            if y + (19 if at else 0) + 17 * (len(rows) - 1) > FOOT - 6:
                p.text(x, FOOT - 5, f"+ {len(events) - n} more", "small")
                break
            if at:
                p.text(x, y, at, "small")
                y += 17
            for _, row in rows:
                p.text(x, y, row, "title")
                y += 17
            y += 6
        if not events:
            p.text(x, y, "Nothing planned", "small")
        p.footer("n: new  enter: day  t: today  ,.: month")
        return p.img

    def key(self, key):
        steps = {LEFT: -1, RIGHT: 1, UP: -7, DOWN: 7}
        if key in steps:
            self.day += timedelta(days=steps[key])
        elif key == ESC:
            self.deck.close()
        elif key == ENTER:
            self.deck.open(Day(self.deck, self.day))
        elif char(key) in (",", "."):
            first = self.day.replace(day=1)
            month = first - timedelta(days=1) if char(key) == "," else first + timedelta(days=31)
            for day in range(self.day.day, 0, -1):  # the 31st may not exist there
                try:
                    self.day = month.replace(day=day)
                    break
                except ValueError:
                    pass
        elif char(key).lower() == "t":
            self.day = date.today()
        elif char(key).lower() == "n":
            new_event(self.deck, self.day)
        elif char(key).lower() == "j":
            open_journal(self.deck, self.day)
        elif char(key).lower() == "s":
            self.deck.sync(show=True)


def new_event(deck, day):
    deck.open(Prompt(deck, f"{day:%a} {day.day} {day:%B}", "New event, for example: 14:30 Dentist",
                     lambda text: deck.calendar.add(day, text)))


class Day(Screen):
    """One day's events in full."""

    def __init__(self, deck, day):
        super().__init__(deck)
        self.day, self.at = day, 0

    def draw(self):
        p, events = Page(), self.deck.calendar.on(self.day)
        p.header(f"{self.day:%A} {self.day.day} {self.day:%B}", self.deck.status(), "calendar")
        self.at = max(0, min(self.at, len(events) - 1))
        top = ui.window(self.at, len(events), 5)
        for i, (at, title, _) in enumerate(events[top:top + 5]):
            p.row(i, f"{at} {title}".strip(), "", top + i == self.at)
        if events:
            p.rule(0, HEAD + 122, W)
            p.paragraph(MARGIN, HEAD + 140, events[self.at][1], W - 2 * MARGIN, "title", 2)
            p.text(MARGIN, FOOT - 6, "your own event" if events[self.at][2]
                   else "from your online calendar", "label" if p.t.pixel else "small")
        else:
            p.text(MARGIN, 60, "Nothing planned")
        p.footer("n: new  j: journal  bksp: delete")
        return p.img

    def key(self, key):
        events = self.deck.calendar.on(self.day)
        if key == ESC:
            self.deck.close()
        elif key == UP:
            self.at = max(0, self.at - 1)
        elif key == DOWN:
            self.at = min(max(0, len(events) - 1), self.at + 1)
        elif key == BACKSPACE and events:
            _, title, line = events[min(self.at, len(events) - 1)]
            if line:
                self.deck.open(Confirm(self.deck, "Delete event", title,
                                       lambda: self.deck.calendar.remove(line), "delete"))
            else:
                self.deck.open(Message(self.deck, "Calendar", "This one comes from your online "
                                       "calendar. Delete it there."))
        elif char(key).lower() == "n":
            new_event(self.deck, self.day)
        elif char(key).lower() == "j":
            open_journal(self.deck, self.day)


# --- to-do -----------------------------------------------------------------

class Todo(Screen):
    def __init__(self, deck):
        super().__init__(deck)
        self.items, self.at = store.todos(), 0

    def draw(self):
        p = Page()
        left = sum(not done for done, _ in self.items)
        p.header(f"To-do: {left} left" if self.items else "To-do", self.deck.status(), "todo")
        self.at = max(0, min(self.at, len(self.items) - 1))
        top = ui.window(self.at, len(self.items))
        for i, (done, text) in enumerate(self.items[top:top + ui.LIST_ROWS]):
            selected = top + i == self.at
            y = HEAD + 2 + i * ui.ROW
            ink = p.bar(y, selected)
            if p.t.pixel:
                p.d.rectangle((MARGIN, y + 4, MARGIN + 14, y + 18), outline=ink, width=2)
                if done:
                    p.d.rectangle((MARGIN + 4, y + 8, MARGIN + 10, y + 14), fill=ink)
            else:
                p.d.rectangle((MARGIN, y + 4, MARGIN + 14, y + 18), outline=ink, width=2)
                if done:
                    p.d.line((MARGIN + 3, y + 10, MARGIN + 6, y + 14, MARGIN + 12, y + 6), fill=ink, width=2)
            text = ui.fit(text, W - 36 - MARGIN, "row")
            p.text(36, y + (16 if p.t.pixel else 17), text, "row", ink)
            if done:
                end = 36 + ui.width(text, "row")
                mid = y + (11 if p.t.pixel else 12)
                p.d.line((36, mid, end, mid), fill=ink, width=p.t.line)
        if not self.items:
            p.text(MARGIN, 60, "Nothing to do. Press n to add.", "row")
        p.footer("n: new  enter: done  c: clear", "bksp: delete")
        return p.img

    def key(self, key):
        if key == ESC:
            self.deck.close()
        elif key == UP:
            self.at = max(0, self.at - 1)
        elif key == DOWN:
            self.at = min(max(0, len(self.items) - 1), self.at + 1)
        elif key in (ENTER, 32) and self.items:
            self.items[self.at][0] = not self.items[self.at][0]
            store.save_todos(self.items)
        elif key == BACKSPACE and self.items:
            item = self.items[self.at]
            self.deck.open(Confirm(self.deck, "Delete to-do", item[1],
                                   lambda: self.keep(lambda i: i is not item), "delete"))
        elif char(key).lower() == "c" and any(done for done, _ in self.items):
            self.deck.open(Confirm(self.deck, "To-do", "Remove everything that is done?",
                                   lambda: self.keep(lambda i: not i[0]), "remove"))
        elif char(key).lower() == "n":
            self.deck.open(Prompt(self.deck, "To-do", "What needs doing?", self.add))

    def add(self, text):
        self.items.insert(0, [False, text.strip()])
        self.at = 0
        store.save_todos(self.items)

    def keep(self, test):
        self.items = [i for i in self.items if test(i)]
        store.save_todos(self.items)


# --- Wi-Fi -----------------------------------------------------------------

class Wifi(Screen):
    def __init__(self, deck):
        super().__init__(deck)
        self.nets, self.at, self.on = [], 0, True
        self.note = "Looking for networks…"
        self.look()

    def look(self):
        self.note = "Looking for networks…"
        self.deck.background(lambda: (wifi.is_on(), wifi.scan()), self.found)

    def found(self, result, error):
        if error:
            self.note = str(error)
        else:
            self.on, self.nets = result
            self.note = "" if self.nets else "No networks found" if self.on else "Wi-Fi is off"

    def draw(self):
        p = Page()
        p.header("Wi-Fi", self.deck.status(), "wifi")
        self.at = max(0, min(self.at, len(self.nets) - 1))
        top = ui.window(self.at, len(self.nets))
        for i, net in enumerate(self.nets[top:top + ui.LIST_ROWS]):
            right = ("connected" if net["used"] else "saved" if net["uuid"]
                     else "locked" if net["security"] else "open")
            p.row(i, net["name"], f"{right} {net['signal']:3}%", top + i == self.at)
        if not self.nets and self.note:
            p.paragraph(MARGIN, 60, self.note, W - 2 * MARGIN)
        p.footer(self.note if self.nets and self.note else
                 f"enter: join  r: rescan  o: {'off' if self.on else 'on'}  bksp: forget")
        return p.img

    def key(self, key):
        net = self.nets[self.at] if self.nets else None
        if key == ESC:
            self.deck.close()
        elif key == UP:
            self.at = max(0, self.at - 1)
        elif key == DOWN:
            self.at = min(max(0, len(self.nets) - 1), self.at + 1)
        elif char(key).lower() == "r":
            self.look()
        elif char(key).lower() == "o":
            on = not self.on
            self.nets, self.note = [], f"Turning Wi-Fi {'on' if on else 'off'}…"
            self.deck.background(lambda: self.switch(on), self.found)
        elif key == ENTER and net and not net["used"]:
            self.join(net)
        elif key == BACKSPACE and net and net["uuid"]:
            self.deck.open(Confirm(self.deck, "Forget network", net["name"],
                                   lambda: self.work(f"Forgetting {net['name']}…",
                                                     lambda: wifi.forget(net["uuid"])), "forget"))

    def switch(self, on):
        wifi.turn(on)
        if on:
            time.sleep(4)  # the first scan needs a moment
        return on, wifi.scan() if on else []

    def join(self, net):
        text = f"Joining {net['name']}…"
        if net["uuid"]:
            self.work(text, lambda: wifi.connect_known(net["uuid"]))
        elif "802.1X" in net["security"]:
            self.deck.open(Message(self.deck, "Wi-Fi", "This network needs a user name and "
                                   "certificate settings, which the deck can't do."))
        elif net["security"]:
            self.deck.open(Prompt(self.deck, net["name"], "Password",
                                  lambda pw: self.work(text, lambda: wifi.connect_new(net, pw))))
        else:
            self.work(text, lambda: wifi.connect_new(net, ""))

    def work(self, text, job):
        busy = Busy(self.deck, "Wi-Fi", text)
        self.deck.open(busy)

        def done(_, error):
            self.deck.close(busy)
            if error and self in self.deck.screens:
                self.deck.open(Message(self.deck, "Wi-Fi", str(error)))
            self.look()
            if not error:
                self.deck.sync()
        self.deck.background(job, done)


# --- system and settings ---------------------------------------------------

class System(Screen):
    ROWS = ["Settings", "Battery is charged now", "Battery life", "Clean the screen", "Restart",
            "Power off"]

    def __init__(self, deck):
        super().__init__(deck)
        self.at = 0

    def draw(self):
        p, b = Page(), self.deck.battery
        p.header("System", self.deck.status(), "system")
        for i, name in enumerate(self.ROWS):
            right = ""
            if i == 0:
                right = f"{ui.theme.label} theme"
            if i == 1:
                right = f"{store.hours(b.used)} ago" if b.counting else "not set"
            if i == 2:
                right = f"‹ {b.life:g} h ›" if b.life else "‹ not set ›"
            p.row(i, name, right, i == self.at)
        if self.at == 2 and b.cut:
            note = f"Power last ran out after {store.hours(b.cut)}"
        elif self.at in (1, 2):
            note = "Charge is estimated from running time"
        else:
            synced = os.path.exists("/run/systemd/timesync/synchronized")
            note = socket.gethostname() + "  " + address() + ("" if synced else "  clock may be wrong")
        p.text(MARGIN, 186, note, "small", width=W - 2 * MARGIN)
        s = os.statvfs(store.HERE)
        p.text(MARGIN, 204, f"up {store.hours(uptime())}  {temperature()}  {memory()}  "
               f"{s.f_bavail * s.f_frsize / 1e9:.0f} GB free", "small", width=W - 2 * MARGIN)
        p.footer({1: "enter: start counting from full",
                  2: "left/right: change" + ("  enter: use last run" if b.cut else "")}
                 .get(self.at, "enter: choose"))
        return p.img

    def key(self, key):
        b = self.deck.battery
        if key == ESC:
            self.deck.close()
        elif key == UP:
            self.at = (self.at - 1) % len(self.ROWS)
        elif key == DOWN:
            self.at = (self.at + 1) % len(self.ROWS)
        elif self.at == 2 and key in (LEFT, RIGHT):
            b.set_life(round(b.life * 2) / 2 + (0.5 if key == RIGHT else -0.5))
        elif key == ENTER:
            if self.at == 0:
                self.deck.open(Settings(self.deck))
            elif self.at == 1:
                b.charged()
            elif self.at == 2 and b.cut:
                b.set_life(round(b.cut / 360) / 10)
            elif self.at == 3:
                self.deck.clean = True
            elif self.at == 4:
                self.deck.open(Confirm(self.deck, "Restart", "Restart the deck?",
                                       lambda: self.deck.power("reboot"), "restart"))
            elif self.at == 5:
                self.deck.open(Confirm(self.deck, "Power off", "Shut down? To start again, "
                                       "switch the power off and on.",
                                       lambda: self.deck.power("poweroff"), "power off"))


class Settings(Screen):
    """Theme, screen direction, and which apps are on the home screen."""

    def __init__(self, deck):
        super().__init__(deck)
        self.at = 0

    def rows(self):
        """(kind, value) for each row; 'label' rows can't be chosen."""
        apps = [a for a in self.deck.apps if a.id != "system"]
        return [("theme", None), ("flip", None), ("label", "Apps")] + [("app", a) for a in apps]

    def draw(self):
        p, rows, s = Page(), self.rows(), self.deck.settings
        p.header("Settings", self.deck.status(), "settings")
        self.at = max(0, min(self.at, len(rows) - 1))
        top = ui.window(self.at, len(rows))
        for i, (kind, value) in enumerate(rows[top:top + ui.LIST_ROWS]):
            selected = top + i == self.at
            if kind == "theme":
                p.row(i, "Theme", f"‹ {ui.theme.label} ›", selected)
            elif kind == "flip":
                p.row(i, "Screen", "‹ upside down ›" if self.deck.flipped() else "‹ normal ›", selected)
            elif kind == "label":
                p.label(MARGIN, HEAD + 2 + i * ui.ROW + 17, value)
            else:
                state = "broken" if value.error else "on" if self.deck.app_on(value) else "off"
                p.row(i, value.name, state, selected)
        kind, value = rows[self.at]
        if kind == "app" and value.error:
            hint = value.error
        elif kind == "app":
            hint = "enter: on/off" + ("" if value.builtin else "  (app file)")
        else:
            hint = "left/right: change"
        p.footer(hint)
        return p.img

    def key(self, key):
        rows = self.rows()
        kind, value = rows[self.at]
        if key == ESC:
            self.deck.close()
        elif key in (UP, DOWN):
            step = -1 if key == UP else 1
            self.at = (self.at + step) % len(rows)
            if rows[self.at][0] == "label":
                self.at = (self.at + step) % len(rows)
        elif kind == "theme" and key in (LEFT, RIGHT, ENTER):
            names = list(ui.THEMES)
            index = names.index(ui.theme.name) + (-1 if key == LEFT else 1)
            self.deck.set_theme(names[index % len(names)])
        elif kind == "flip" and key in (LEFT, RIGHT, ENTER):
            self.deck.set_flip(not self.deck.flipped())
        elif kind == "app" and key == ENTER and not value.error:
            self.deck.set_app(value, not self.deck.app_on(value))


def address():
    """This machine's address on the network; sends nothing."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("192.0.2.1", 9))
            return s.getsockname()[0]
        except OSError:
            return "offline"


def uptime():
    with open("/proc/uptime") as f:
        return float(f.read().split()[0])


def temperature():
    return f"{int(store.read('/sys/class/thermal/thermal_zone0/temp') or 0) / 1000:.0f}°C"


def memory():
    info = dict(line.split(":") for line in store.read("/proc/meminfo").splitlines())
    free, total = (int(info[k].split()[0]) // 1024 for k in ("MemAvailable", "MemTotal"))
    return f"{free} of {total} MB free"


class Off(Screen):
    """Left on the glass while there is no power: e-paper keeps it."""

    def __init__(self, deck, action):
        super().__init__(deck)
        self.action = action

    def draw(self):
        p, now = Page(), datetime.now()
        if self.action == "reboot":
            p.text(W // 2, 120, "Restarting…", "big", anchor="ms")
            return p.img
        if p.t.pixel:
            p.d.rectangle((0, 0, W, 56), fill=0)
            name = "deck mini"
            w = 404 * 0.35
            x = (W - w - 10 - ui.width(name, "off")) / 2
            _, h = p.logo(x, 28 - 88 * 0.35 / 2, 0.35, shadow=False, fill=1)
            p.text(x + w + 10, 28 + h / 2 - 2, name, "off", 1)
            p.icon("power", 12, 68, 0)
            p.text(42, 86, "is off", "off")
            p.checker((42 + ui.width("is off", "off") + 12, 78, W - MARGIN, 80))
            y, step = 116, 24
        else:
            p.d.rectangle((0, 0, W, 78), fill=0)
            p.text(W // 2, 48, "deck is off", "off", 1, "ms")
            y, step = 104, 24
        events, x = self.deck.calendar.upcoming(now, 4), 160 if p.t.pixel else 172
        for day, at, title in events:  # full dates: nobody knows when this is read
            p.text(MARGIN, y, f"{day:%a} {day.day} {day:%b} {at}", "small")
            p.text(x, y, title, "title", width=W - x - MARGIN)
            y += step
        if not events:
            p.text(W // 2, y + 30, "Nothing coming up", "text", anchor="ms")
        p.text(W // 2, H - 8, "Wait for the green light to go out", "small", anchor="ms")
        return p.img


BUILTIN = [  # (id, name, key, icon, opens)
    ("notes", "Notes", "n", "notes", Notes),
    ("journal", "Journal", "j", "journal", journal),
    ("calendar", "Calendar", "c", "calendar", CalendarApp),
    ("todo", "To-do", "t", "todo", Todo),
    ("wifi", "Wi-Fi", "w", "wifi", Wifi),
    ("system", "System", "s", "system", System),
]
