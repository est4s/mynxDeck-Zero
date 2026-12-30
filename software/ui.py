"""Drawing: the fonts, and the parts every screen shares.

Screens draw through a Page and name fonts by role ("text", "small", "clock"...),
so the font chosen in Settings is used everywhere: Courier Prime (the deck's first
look) or JetBrains Mono. Both are 0.6 em wide, so every layout fits either.
"""
import os

from PIL import Image, ImageDraw, ImageFont

import logo

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")
W, H = 416, 240
HEAD = 24       # header height
FOOT = H - 20   # footer line
MARGIN = 8
ROW = 24        # list row height
LIST_ROWS = (FOOT - HEAD - 2) // ROW
CHAR = 12       # editor character width: the same in both fonts

COURIER, JETBRAINS = "CourierPrime-Bold.ttf", "JetBrainsMono.ttf"

# name: (label, file, weight); weight is for variable fonts
FACES = {"courier": ("Courier Prime", COURIER, None), "jetbrains": ("JetBrains Mono", JETBRAINS, 700)}
SIZES = {
    "text": 20, "row": 20, "small": 15, "head": 18, "name": 22, "clock": 62, "huge": 120,
    "day": 22, "date": 18, "title": 18, "subhead": 18, "grid": 18, "big": 30, "off": 36, "label": 15,
}
face = "courier"

_fonts = {}


def load(file, size, weight=None, **how):
    key = (file, size, weight, *how.values())
    if key not in _fonts:
        f = ImageFont.truetype(os.path.join(FONTS, file), size, **how)
        if weight:
            f.set_variation_by_axes([weight])
        _fonts[key] = f
    return _fonts[key]


def use(name):
    """Switch fonts; unknown names keep the current one."""
    global face
    face = name if name in FACES else face


def label():
    return FACES[face][0]


def font(role):
    if role == "term":  # the shell's cells: always JetBrains, for its box-drawing characters
        # Basic layout: letters exactly 8 wide. Raqm, the default on the Pi, makes them
        # 8.4, so text would run past the cursor and off the screen.
        return load(JETBRAINS, 14, 600, layout_engine=ImageFont.Layout.BASIC)
    _, file, weight = FACES[face]
    return load(file, SIZES[role], weight)


_known = {}


def clean(text):
    """Leave out characters the text font lacks, such as emoji."""
    known = _known.setdefault(face, {" ": " ", "\t": " "})
    f = font("text")
    missing = known.get("\uffff")
    if missing is None:
        missing = known["\uffff"] = bytes(f.getmask("\uffff"))
    for c in set(text):
        if c not in known:
            drawable = c.isprintable() and bytes(f.getmask(c)) != missing
            known[c] = c if drawable else ""
    return "".join(known[c] for c in text)


def width(text, role):
    return font(role).getlength(text)


def fit(text, room, role):
    """Text shortened with an ellipsis to fit a width in pixels."""
    text = clean(text)
    if width(text, role) <= room:
        return text
    while text and width(text + "…", role) > room:
        text = text[:-1]
    return text.rstrip() + "…"


def wrap(text, cols):
    """(start, row) pairs: rows of at most cols characters, broken at spaces."""
    rows, at = [], 0
    for line in text.split("\n"):
        start = at
        while len(line) > cols:
            cut = line.rfind(" ", 0, cols + 1)
            skip = 1 if cut > 0 else 0
            cut = cut if cut > 0 else cols
            rows.append((start, line[:cut]))
            line = line[cut + skip:]
            start += cut + skip
        rows.append((start, line))
        at = start + len(line) + 1
    return rows


def window(index, count, rows=LIST_ROWS):
    """First visible row so that the selected one is on screen."""
    return max(0, min(index - rows // 2, count - rows))


CHECKER = Image.new("1", (W, H), 0)
CHECKER.putdata([255 if (x + y) % 2 == 0 else 0 for y in range(H) for x in range(W)])


class Page:
    """One 416x240 screen being drawn."""

    def __init__(self):
        self.img = Image.new("1", (W, H), 1)
        self.d = ImageDraw.Draw(self.img)

    # text

    def text(self, x, y, text, role="text", fill=0, anchor="ls", width=None):
        text = fit(text, width, role) if width else clean(text)
        self.d.text((x, y), text, font=font(role), fill=fill, anchor=anchor)

    def paragraph(self, x, y, text, room, role="text", lines=9):
        """Wrapped text from baseline y. Returns the baseline after it."""
        f = font(role)
        cols = max(1, int(room / f.getlength("M")))
        for _, row in wrap(clean(text), cols)[:lines]:
            self.text(x, y, row, role)
            y += f.size + 4
        return y

    # shapes

    def checker(self, box, fill=0):
        x0, y0, x1, y1 = [int(v) for v in box]
        self.img.paste(fill, (x0, y0, x1, y1), CHECKER.crop((x0, y0, x1, y1)))

    def rule(self, x0, y, x1):
        """A thin dividing line."""
        self.d.line((x0, y, x1, y), fill=0)

    def card(self, box, main=False):
        """A box with a white inside. (main is kept for app files written for the old themes.)"""
        self.d.rectangle(box, fill=1, outline=0, width=2)

    def logo(self, x, y, scale, shadow=True, fill=0):
        """The mynx logo, top left at x, y; scale = pixels per svg unit."""
        def box(r):
            rx, ry, rw, rh = r
            return [round(x + rx * scale), round(y + ry * scale),
                    round(x + (rx + rw) * scale), round(y + (ry + rh) * scale)]
        if shadow:
            for r in logo.SHADOW:
                self.checker(box(r), fill)
        for r in logo.SOLID:
            b = box(r)
            self.d.rectangle((b[0], b[1], b[2] - 1, b[3] - 1), fill=fill)
        return logo.WIDTH * scale, logo.HEIGHT * scale

    # parts

    def header(self, title, status, icon=None):
        """Black bar: title left; clock, Wi-Fi and battery right."""
        self.d.rectangle((0, 0, W, HEAD - 2), fill=0)
        right = self.status(W - MARGIN, 17, status, 1)
        self.text(MARGIN, 17, title, "head", 1, width=right - 2 * MARGIN)

    def status(self, right, base, status, fill):
        """Clock, Wi-Fi and battery, ending at `right`. Returns its left edge."""
        d, x = self.d, right
        if status.get("battery") is not None:
            x -= 26
            d.rectangle((x, base - 11, x + 22, base), outline=fill)
            d.rectangle((x + 23, base - 8, x + 25, base - 3), fill=fill)
            level = round(18 * status["battery"] / 100)
            if level:
                d.rectangle((x + 2, base - 9, x + 1 + level, base - 2), fill=fill)
            x -= 10
        bars = status.get("bars")
        x -= 18
        for i in range(4):
            box = (x + i * 5, base - 2 - i * 3, x + i * 5 + 2, base)
            if bars is not None and i < bars:
                d.rectangle(box, fill=fill)
            else:
                d.rectangle((box[0], base - 1, box[2], base), fill=fill)
        clock = status.get("clock", "")
        if clock:
            x -= 10
            self.text(x, base, clock, "head", fill, "rs")
            x -= round(font("head").getlength(clock))
        return x

    def footer(self, left, right=""):
        self.d.line((0, FOOT, W, FOOT), fill=0)
        used = width(right, "small") + MARGIN if right else 0
        self.text(MARGIN, H - 5, left, "small", width=W - 2 * MARGIN - used)
        if right:
            self.text(W - MARGIN, H - 5, right, "small", anchor="rs")

    def bar(self, y, selected, x=0, w=W, h=ROW - 1):
        """A row's background. Returns the ink to write on it with."""
        if not selected:
            return 0
        self.d.rectangle((x, y, x + w - 1, y + h - 1), fill=0)
        return 1

    def row(self, i, text, right="", selected=False, struck=False, x=0, w=W, top=HEAD + 2, indent=0):
        """One list row: black when selected."""
        y = top + i * ROW
        ink = self.bar(y, selected, x, w)
        base = y + 17
        left = x + MARGIN + indent
        used = 0
        if right:
            used = width(clean(right), "small") + MARGIN
            self.text(x + w - MARGIN, base - 1, right, "small", ink, "rs")
        text = fit(text, x + w - MARGIN - used - left, "row")
        self.text(left, base, text, "row", ink)
        if struck:
            length = width(text, "row")
            self.d.line((left, base - 5, left + length, base - 5), fill=ink)
        return left

    def label(self, x, y, text, right=W - MARGIN):
        """A section label with a thin rule after it."""
        self.text(x, y, text, "small")
        self.d.line((x + width(text, "small") + 6, y - 5, right, y - 5), fill=0)

    def icon(self, name, x, y, fill):
        """A 20x20 icon with its top left corner at x, y: a built-in name or block art."""
        art = None if name in LINE_ICONS else BLOCKS.get(name, name)
        if art is None:
            LINE_ICONS[name](self.d, x, y, fill)
        elif "\n" in art:
            for j, row in enumerate(art.strip("\n").split("\n")[:10]):
                for i, c in enumerate(row[:10]):
                    if c == "#":
                        self.d.rectangle((x + 2 * i, y + 2 * j, x + 2 * i + 1, y + 2 * j + 1), fill=fill)


# --- icons -----------------------------------------------------------------

def _notes(d, x, y, fill):
    d.rectangle((x + 3, y + 1, x + 16, y + 18), outline=fill, width=2)
    for dy in (6, 10, 14):
        d.line((x + 6, y + dy, x + 13, y + dy), fill=fill)


def _journal(d, x, y, fill):
    d.rectangle((x + 2, y + 2, x + 17, y + 17), outline=fill, width=2)
    d.rectangle((x + 2, y + 2, x + 6, y + 17), fill=fill)
    d.line((x + 9, y + 7, x + 14, y + 7), fill=fill)


def _calendar(d, x, y, fill):
    d.rectangle((x + 1, y + 3, x + 18, y + 18), outline=fill, width=2)
    d.rectangle((x + 1, y + 3, x + 18, y + 7), fill=fill)
    for dx in (5, 13):
        d.rectangle((x + dx, y, x + dx + 1, y + 5), fill=fill)
    for dx in (5, 9, 13):
        d.rectangle((x + dx, y + 10, x + dx + 1, y + 11), fill=fill)
        d.rectangle((x + dx, y + 14, x + dx + 1, y + 15), fill=fill)


def _todo(d, x, y, fill):
    d.rectangle((x + 2, y + 2, x + 17, y + 17), outline=fill, width=2)
    d.line((x + 5, y + 9, x + 9, y + 13, x + 15, y + 5), fill=fill, width=2)


def _wifi(d, x, y, fill):
    for r in (9, 6, 3):
        d.arc((x + 10 - r, y + 12 - r, x + 10 + r, y + 12 + r), 215, 325, fill=fill, width=2)
    d.rectangle((x + 9, y + 14, x + 11, y + 16), fill=fill)


def _system(d, x, y, fill):
    d.ellipse((x + 3, y + 3, x + 16, y + 16), fill=fill)
    for bx0, by0, bx1, by1 in ((8, 0, 11, 3), (8, 16, 11, 19), (0, 8, 3, 11), (16, 8, 19, 11)):
        d.rectangle((x + bx0, y + by0, x + bx1, y + by1), fill=fill)
    d.ellipse((x + 7, y + 7, x + 12, y + 12), fill=1 - fill)


def _folder(d, x, y, fill):
    d.polygon((x + 1, y + 4, x + 7, y + 4, x + 9, y + 6, x + 18, y + 6, x + 18, y + 17, x + 1, y + 17),
              outline=fill, width=2)
    d.line((x + 2, y + 9, x + 17, y + 9), fill=fill, width=2)


LINE_ICONS = {"notes": _notes, "journal": _journal, "calendar": _calendar, "todo": _todo,
              "wifi": _wifi, "system": _system, "folder": _folder}

# 10 x 10 cells of 2 px, for icons without a line drawing
BLOCKS = {
    "settings": """
##########
..........
#####.####
....#.....
##########
..........
###.######
...#......
##########
""",
    "power": """
....##....
.#..##..#.
##..##..##
#...##...#
#........#
#........#
##......##
.##....##.
..######..
""",
}
