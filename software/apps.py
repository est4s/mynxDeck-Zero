"""The built-in apps. Each is a Screen: draw() makes the picture, key() handles a key.

self.deck is the shell (deck.py): open/close screens, status, background work.
Fonts are named by role (see ui.py), so every screen follows the font chosen in Settings.
"""
import os
import socket
import sys
import time
from calendar import Calendar as MonthGrid
from datetime import date, datetime, timedelta

import clock
import menu as menu_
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
        p.text(MARGIN, 60, self.label, "small", width=W - 2 * MARGIN)
        cols = (W - 4 * MARGIN) // CHAR
        rows = ui.wrap(self.value + "_", cols)[-4:]
        p.card((MARGIN, 72, W - MARGIN, 72 + 24 * len(rows) + 8))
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
    """The clock and what's coming up, beside the menu of apps and folders.

    Tab turns on editing: move items (Fn+Up/Down, and out of a folder at its ends),
    cut and paste them into other folders, and make, rename and delete folders.
    """
    EDIT_KEYS = [("up/down", "choose"), ("enter/esc", "in/out of folder"), ("fn+up/down", "move"),
                 ("x", "cut"), ("v", "paste here"),
                 ("n", "new folder"), ("r", "rename folder"), ("bksp", "delete folder"),
                 ("tab", "done")]

    def __init__(self, deck):
        super().__init__(deck)
        self.at = 0
        self.path = []        # (folder, at) of each folder we came through
        self.editing, self.cut, self.note = False, None, ""

    @property
    def folder(self):
        return self.path[-1][0] if self.path else self.deck.menu.root

    def items(self):
        return self.folder.items

    def selected(self):
        items = self.items()
        return items[self.at] if items else None

    # drawing

    def draw(self):
        p, now, split = Page(), datetime.now(), 238
        if self.editing:
            self.draw_help(p, split)
        else:
            self.draw_day(p, now, split)
        p.d.line((split, 0, split, H), fill=0)

        menu, items = self.deck.menu, self.items()
        y0 = 0
        if self.path:  # a folder: its name on top
            y0 = 26
            p.text(split + 10, 18, "‹ " + self.folder.name, "title", width=W - split - 18)
            p.d.line((split, y0 - 2, W, y0 - 2), fill=0)
        self.at = max(0, min(self.at, len(items) - 1))
        tall = max(30, min(40, (H - y0) // max(1, len(items))))
        rows = (H - y0) // tall
        top = ui.window(self.at, len(items), rows)
        keys = menu.keys(items)
        for i, item in enumerate(items[top:top + rows]):
            n = top + i
            y = y0 + i * tall
            ink = p.bar(y, n == self.at, split + 1, W - split - 1, tall - 1)
            folder = isinstance(item, menu_.Folder)
            app = None if folder else menu.apps[item]
            p.icon("folder" if folder else app.icon or "notes", split + 14, y + (tall - 20) // 2, ink)
            p.text(split + 46, y + tall // 2 + 7, menu.name(item), "name", ink, width=W - split - 70)
            if self.editing:
                right = "›" if folder else ""
            else:
                right = "!" if app and app.error else keys[n]
            p.text(W - 10, y + tall // 2 + 6, right, "small", ink, "rs")
            if self.cut is not None and item is self.cut:
                for x in range(split + 4, W - 4, 6):  # a dashed line under the cut item
                    p.d.line((x, y + tall - 4, x + 2, y + tall - 4), fill=ink)
        if not items:
            p.text(split + 14, y0 + 24, "Empty folder", "small")
        if top + rows < len(items):
            p.d.polygon([(W - 14, H - 6), (W - 6, H - 6), (W - 10, H - 2)], fill=0)
        return p.img

    def draw_day(self, p, now, split):
        p.text(MARGIN, 54, f"{now:%H:%M}", "clock")
        p.text(MARGIN + 2, 80, f"{now:%A}", "day")
        p.text(MARGIN + 2, 102, f"{now.day} {now:%B %Y}", "date")
        p.rule(MARGIN, 114, split - 14)
        y, step, gap = 133, 42, 19
        events = self.deck.calendar.upcoming(now, 2, days=7)
        for day, at, title in events:
            p.text(MARGIN, y, when(day, at, now.date()), "small")
            p.text(MARGIN, y + gap, title, "title", width=split - 22)
            y += step
        if not events:
            p.text(MARGIN, y, "Nothing this week", "small")
        left = sum(not done for done, _ in store.todos())
        p.text(MARGIN, H - 6, f"{left} to do" if left else "All done", "small")
        p.status(split - 12, H - 6, dict(self.deck.status(), clock=""), 0)

    def draw_help(self, p, split):
        p.d.rectangle((0, 0, split, HEAD - 2), fill=0)
        p.text(MARGIN, 17, "Editing the menu", "head", 1)
        for i, (keys, what) in enumerate(self.EDIT_KEYS):
            y = 44 + i * 19
            p.text(MARGIN, y, keys, "small")
            p.text(112, y, what, "small")
        note = self.note or (f"Cut: {self.deck.menu.name(self.cut)}" if self.cut is not None else "")
        if note:
            p.rule(MARGIN, 200, split - 14)
            p.text(MARGIN, 222, note, "small", width=split - 2 * MARGIN)

    # keys

    def key(self, key):
        items, item = self.items(), self.selected()
        c = char(key).lower()
        self.note = ""
        if key == UP and items:
            self.at = (self.at - 1) % len(items)
        elif key == DOWN and items:
            self.at = (self.at + 1) % len(items)
        elif key in (ENTER, RIGHT) and isinstance(item, menu_.Folder):
            self.path.append((item, self.at))
            self.at = 0
        elif key in (ESC, LEFT) and self.path:
            _, self.at = self.path.pop()
        elif key == TAB:
            self.editing, self.cut = not self.editing, None
        elif self.editing:
            if key == ESC:
                self.editing, self.cut = False, None
            else:
                self.edit(key, c, item)
        elif key == ESC:
            self.deck.stand_by()
        elif key in (ENTER, RIGHT) and item is not None:
            self.deck.launch(self.deck.menu.apps[item])
        elif c and c in self.deck.menu.keys(items):
            self.at = self.deck.menu.keys(items).index(c)
            item = items[self.at]
            if isinstance(item, menu_.Folder):
                self.path.append((item, self.at))
                self.at = 0
            else:
                self.deck.launch(self.deck.menu.apps[item])

    def edit(self, key, c, item):
        menu, folder = self.deck.menu, self.folder
        folder_item = isinstance(item, menu_.Folder)
        if key in (FN_UP, FN_DOWN) and item is not None:
            step = -1 if key == FN_UP else 1
            if menu.fixed(item):
                self.note = "System stays where it is"
                return
            to = menu.move(folder, self.at, step)
            if to is not None:
                self.at = to
            elif self.path:  # at the end of a folder: out of it
                parent = self.path[-2][0] if len(self.path) > 1 else menu.root
                self.path.pop()
                self.at = menu.move_out(folder, self.at, parent, step)
        elif c == "x" and item is not None:
            if menu.fixed(item):
                self.note = "System can't be moved"
            else:
                self.cut = item
        elif c == "v" and self.cut is not None:
            if menu.inside(folder, self.cut):
                self.note = "A folder can't go inside itself"
                return
            self.at = menu.put(self.cut, folder, self.at + 1 if self.items() else 0)
            self.cut = None
        elif c == "n":
            at = self.at + 1 if self.items() else 0
            self.deck.open(Prompt(self.deck, "New folder", "Name of the new folder",
                                  lambda name: setattr(self, "at", menu.new_folder(folder, at, name))))
        elif c == "r":
            if folder_item:
                def rename(name):
                    item.name = name.strip()
                    menu.save()
                self.deck.open(Prompt(self.deck, "Rename folder", "New name", rename, value=item.name))
            else:
                self.note = "Only folders can be renamed"
        elif key == BACKSPACE:
            if folder_item:
                at = self.at
                n = len(item.items)
                text = (f"Delete the folder {item.name}?" +
                        (f" The {n} item{'s' if n != 1 else ''} in it will go where it is." if n else ""))

                def remove():
                    if self.cut is item:
                        self.cut = None
                    menu.remove_folder(folder, at)
                self.deck.open(Confirm(self.deck, "Delete folder", text, remove, "delete"))
            elif item is not None:
                self.note = "Only folders can be deleted"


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
        p.text(W // 2, 92, f"{now:%H:%M}", "huge", anchor="ms")
        p.text(W // 2, 124, store.long_date(now), "day", anchor="ms")
        p.rule(60, 138, W - 60)
        y, events = 161, self.deck.calendar.upcoming(now, 3, days=7)
        for day, at, title in events:
            p.text(MARGIN, y, when(day, at, now.date()), "small")
            p.text(160, y, title, "title", width=W - 160 - MARGIN)
            y += 23
        if not events:
            p.text(W // 2, y + 10, "Nothing this week", "title", anchor="ms")
        p.status(W - MARGIN, H - 5, dict(self.deck.status(), clock=""), 0)
        p.text(MARGIN, H - 5, "any key: wake", "small")
        return p.img

    def key(self, key):
        self.deck.close()


class Boot(Screen):
    """Shown while the deck starts."""

    def draw(self):
        p = Page()
        w, h = p.logo((W - 404 * 0.5) / 2, 42, 0.5)
        p.text(W // 2, 42 + h + 30, "mynxDeck Zero", "day", anchor="ms")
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
        p.header(f"{self.day:%B %Y}", self.deck.status(), "calendar")
        for i, name in enumerate("MTWTFSS"):
            p.text(4 + i * self.CELL_W + 16, 38, name, "small", anchor="ms")
        for w, week in enumerate(MonthGrid().monthdatescalendar(self.day.year, self.day.month)):
            for i, day in enumerate(week):
                if day.month != self.day.month:
                    continue
                x, y = 4 + i * self.CELL_W, 43 + w * self.CELL_H
                ink = 0
                if day == self.day:
                    p.d.rectangle((x + 1, y, x + self.CELL_W - 2, y + self.CELL_H - 2), fill=0)
                    ink = 1
                elif day == today:
                    p.d.rectangle((x + 1, y, x + self.CELL_W - 2, y + self.CELL_H - 2), outline=0)
                p.text(x + 16, y + 17, str(day.day), "grid", ink, "ms")
                count = min(3, len(cal.on(day)))
                for n in range(count):
                    left = x + 15 - 3 * (count - 1) + n * 6
                    p.d.rectangle((left, y + 20, left + 2, y + 22), fill=ink)
        p.d.line((self.SPLIT, HEAD, self.SPLIT, FOOT), fill=0)
        x, width = self.SPLIT + 8, W - self.SPLIT - 12
        p.text(x, 42, f"{self.day:%A} {self.day.day}", "subhead")
        events, y = cal.on(self.day), 62
        per_row = width // 11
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
                   else "from your online calendar", "small")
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
            p.d.rectangle((MARGIN, y + 4, MARGIN + 14, y + 18), outline=ink, width=2)
            if done:
                p.d.line((MARGIN + 3, y + 10, MARGIN + 6, y + 14, MARGIN + 12, y + 6), fill=ink, width=2)
            text = ui.fit(text, W - 36 - MARGIN, "row")
            p.text(36, y + 17, text, "row", ink)
            if done:
                p.d.line((36, y + 12, 36 + ui.width(text, "row"), y + 12), fill=ink)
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
    ROWS = ["Wi-Fi", "Settings", "Battery is charged now", "Battery life", "Clean the screen",
            "Restart", "Power off"]

    def __init__(self, deck):
        super().__init__(deck)
        self.at = 0

    def draw(self):
        p, b = Page(), self.deck.battery
        p.header("System", self.deck.status(), "system")
        row = self.ROWS[self.at]
        for i, name in enumerate(self.ROWS):
            right = {"Wi-Fi": wifi_state(),
                     "Settings": ui.label(),
                     "Battery is charged now": f"{store.hours(b.used)} ago" if b.counting else "not set",
                     "Battery life": f"‹ {b.life:g} h ›" if b.life else "‹ not set ›"}.get(name, "")
            p.row(i, name, right, i == self.at)
        if row == "Battery life" and b.cut:
            note = f"Power last ran out after {store.hours(b.cut)}"
        elif row.startswith("Battery"):
            note = "Charge is estimated from running time"
        else:
            synced = os.path.exists("/run/systemd/timesync/synchronized")
            note = socket.gethostname() + "  " + address() + ("" if synced else "  clock may be wrong")
        p.text(MARGIN, 212, note, "small", width=W - 2 * MARGIN)
        hint = {"Battery is charged now": "enter: start counting from full",
                "Battery life": "left/right: change" + ("  enter: use last run" if b.cut else "")}.get(row)
        if not hint:
            s = os.statvfs(store.HERE)
            hint = (f"up {store.hours(uptime())}  {temperature()}  {memory()}  "
                    f"{s.f_bavail * s.f_frsize / 1e9:.0f} GB free")
        p.footer(hint)
        return p.img

    def key(self, key):
        b, row = self.deck.battery, self.ROWS[self.at]
        if key == ESC:
            self.deck.close()
        elif key == UP:
            self.at = (self.at - 1) % len(self.ROWS)
        elif key == DOWN:
            self.at = (self.at + 1) % len(self.ROWS)
        elif row == "Battery life" and key in (LEFT, RIGHT):
            b.set_life(round(b.life * 2) / 2 + (0.5 if key == RIGHT else -0.5))
        elif key in (ENTER, RIGHT) and row in ("Wi-Fi", "Settings"):
            self.deck.open(Wifi(self.deck) if row == "Wi-Fi" else Settings(self.deck))
        elif key == ENTER:
            if row == "Battery is charged now":
                b.charged()
            elif row == "Battery life" and b.cut:
                b.set_life(round(b.cut / 360) / 10)
            elif row == "Clean the screen":
                self.deck.clean = True
            elif row == "Restart":
                self.deck.open(Confirm(self.deck, "Restart", "Restart the deck?",
                                       lambda: self.deck.power("reboot"), "restart"))
            elif row == "Power off":
                self.deck.open(Confirm(self.deck, "Power off", "Shut down? To start again, "
                                       "switch the power off and on.",
                                       lambda: self.deck.power("poweroff"), "power off"))


def wifi_state():
    return "not connected" if wifi.bars() is None else "connected"


class Settings(Screen):
    """The font, which way up the screen is, and the clock."""
    ROWS = ["Font", "Screen", "Automatic time", "Date and time"]

    def __init__(self, deck):
        super().__init__(deck)
        self.at = 0
        self.auto = None  # not known yet
        self.look()

    def look(self):
        def found(auto, error):
            self.auto = None if error else auto
        self.deck.background(clock.is_auto, found)

    def draw(self):
        p, now = Page(), datetime.now()
        p.header("Settings", self.deck.status(), "settings")
        auto = {None: "…", True: "‹ on ›", False: "‹ off ›"}[self.auto]
        for i, right in enumerate([f"‹ {ui.label()} ›",
                                   "‹ upside down ›" if self.deck.flipped() else "‹ normal ›",
                                   auto, f"{now:%Y-%m-%d %H:%M}"]):
            p.row(i, self.ROWS[i], right, i == self.at)
        if self.at < 2:
            p.paragraph(MARGIN, 160, "The quick brown fox jumps over the lazy dog. 0123456789",
                        W - 2 * MARGIN, "text", 3)
        else:
            p.paragraph(MARGIN, 160, "Automatic time needs internet. Offline, set the clock "
                        "after each start.", W - 2 * MARGIN, "text", 3)
        p.footer("enter: set the clock" if self.at == 3 else "left/right: change")
        return p.img

    def key(self, key):
        if key == ESC:
            self.deck.close()
        elif key in (UP, DOWN):
            self.at = (self.at + (1 if key == DOWN else -1)) % len(self.ROWS)
        elif self.at == 3:
            if key in (ENTER, RIGHT):
                self.ask(f"{datetime.now():%Y-%m-%d %H:%M}")
        elif key not in (LEFT, RIGHT, ENTER):
            pass
        elif self.at == 0:
            names = list(ui.FACES)
            self.deck.set_font(names[(names.index(ui.face) + (-1 if key == LEFT else 1)) % len(names)])
        elif self.at == 1:
            self.deck.set_flip(not self.deck.flipped())
        elif self.auto is not None:
            on = not self.auto
            self.work(lambda: clock.set_auto(on))

    def ask(self, value, label="Year-month-day hour:minute, or only 14:05"):
        self.deck.open(Prompt(self.deck, "Date and time", label, self.set_time,
                              "enter: set  shift+bksp: clear  esc: cancel", value))

    def set_time(self, text):
        when = clock.parse(text, datetime.now())
        if when:
            self.work(lambda: clock.set_time(when))
        else:
            self.ask(text, "Not a time. Try 2026-12-30 14:05 or 14:05")

    def work(self, job):
        busy = Busy(self.deck, "Date and time", "Changing the clock…")
        self.deck.open(busy)

        def done(_, error):
            self.deck.close(busy)
            if error and self in self.deck.screens:
                self.deck.open(Message(self.deck, "Date and time", str(error)))
            self.look()
        self.deck.background(job, done)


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
        p.d.rectangle((0, 0, W, 78), fill=0)
        p.text(W // 2, 48, "deck is off", "off", 1, "ms")
        y, step = 104, 24
        events, x = self.deck.calendar.upcoming(now, 4), 172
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
    ("system", "System", "s", "system", System),
]
