"""Drawing: the themes, and the parts every screen shares.

Screens draw through a Page and name fonts by role ("text", "small", "clock"...),
so the chosen theme decides how everything looks:

    classic  Courier Prime, thin lines: the deck's first look
    pixel    mynx's style: Pixelify Sans and JetBrains Mono, block icons,
             a checker "shadow" on a screen's main box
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
CHAR = 12       # editor character width: the same in both themes

COURIER, PIXELIFY, JETBRAINS = "CourierPrime-Bold.ttf", "PixelifySans.ttf", "JetBrainsMono.ttf"

_fonts = {}


def load(file, size, weight=None):
    key = (file, size, weight)
    if key not in _fonts:
        f = ImageFont.truetype(os.path.join(FONTS, file), size)
        if weight:
            f.set_variation_by_axes([weight])
        _fonts[key] = f
    return _fonts[key]


class Theme:
    name = label = ""
    pixel = False
    line = 1                     # width of rules and dividers
    roles = {}                   # role: (file, size, weight)

    def font(self, role):
        return load(*self.roles[role])


class Classic(Theme):
    name, label = "classic", "Classic"
    roles = {
        "text": (COURIER, 20), "row": (COURIER, 20), "small": (COURIER, 15),
        "head": (COURIER, 18), "name": (COURIER, 22), "clock": (COURIER, 62),
        "huge": (COURIER, 120), "day": (COURIER, 22), "date": (COURIER, 18),
        "title": (COURIER, 18), "subhead": (COURIER, 18), "grid": (COURIER, 18),
        "big": (COURIER, 30), "off": (COURIER, 36), "label": (COURIER, 15),
        "term": (JETBRAINS, 14, 600),
    }


class Pixel(Theme):
    name, label = "pixel", "Pixel"
    pixel, line = True, 2
    roles = {
        "text": (JETBRAINS, 20, 700), "row": (JETBRAINS, 16, 700), "small": (JETBRAINS, 13, 600),
        "head": (PIXELIFY, 20, 700), "name": (PIXELIFY, 20, 700), "clock": (PIXELIFY, 60, 700),
        "huge": (PIXELIFY, 100, 700), "day": (PIXELIFY, 20, 700), "date": (JETBRAINS, 15, 700),
        "title": (JETBRAINS, 16, 700), "subhead": (PIXELIFY, 20, 700), "grid": (PIXELIFY, 16, 700),
        "big": (PIXELIFY, 24, 700), "off": (PIXELIFY, 24, 700), "label": (PIXELIFY, 16, 700),
        "term": (JETBRAINS, 14, 600),
    }


THEMES = {t.name: t for t in (Classic(), Pixel())}
theme = THEMES["classic"]


def use(name):
    """Switch themes; unknown names keep the current one."""
    global theme
    theme = THEMES.get(name, theme)


def font(role):
    return theme.font(role)


_known = {}


def clean(text):
    """Leave out characters the text font lacks, such as emoji."""
    known = _known.setdefault(theme.name, {" ": " ", "\t": " "})
    f = font("text")
    missing = known.get("\uffff")
    if missing is None:
        missing = known["\uffff"] = bytes(f.getmask("\uffff"))
    for c in set(text):
        if c not in known:
            drawable = c.isprintable() and bytes(f.getmask(c)) != missing
            known[c] = c if drawable else ""
    return "".join(known[c] for c in text)


def _spaced(f):
    """Pixelify's space is narrow: such text is drawn word by word."""
    return f.path.endswith(PIXELIFY)


def gap(f):
    return f.getlength(" ") + round(f.size * 0.15)


def width(text, role):
    f = font(role)
    if _spaced(f):
        return sum(f.getlength(w) for w in text.split(" ")) + gap(f) * text.count(" ")
    return f.getlength(text)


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
    """One 416x240 screen being drawn, in the current theme."""

    def __init__(self):
        self.img = Image.new("1", (W, H), 1)
        self.d = ImageDraw.Draw(self.img)
        self.t = theme

    # text

    def text(self, x, y, text, role="text", fill=0, anchor="ls", width=None):
        text = fit(text, width, role) if width else clean(text)
        f = font(role)
        if _spaced(f) and " " in text:
            x -= {"l": 0, "m": globals()["width"](text, role) / 2,
                  "r": globals()["width"](text, role)}[anchor[0]]
            for word in text.split(" "):
                self.d.text((x, y), word, font=f, fill=fill, anchor="l" + anchor[1])
                x += f.getlength(word) + gap(f)
            return
        self.d.text((x, y), text, font=f, fill=fill, anchor=anchor)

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
        """A dividing line: thin, or a checker band in the pixel theme."""
        if self.t.pixel:
            self.checker((x0, y, x1, y + 2))
        else:
            self.d.line((x0, y, x1, y), fill=0)

    def card(self, box, main=False):
        """A box; the screen's main one gets mynx's hard shadow in the pixel theme."""
        x0, y0, x1, y1 = box
        if main and self.t.pixel:
            self.checker((x0 + 4, y0 + 4, x1 + 5, y1 + 5))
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
        x = MARGIN
        if icon and self.t.pixel:
            self.icon(icon, x, 1, 1)
            x += 28
        self.text(x, 17, title, "head", 1, width=right - x - MARGIN)

    def status(self, right, base, status, fill):
        """Clock, Wi-Fi and battery, ending at `right`. Returns its left edge."""
        d, x = self.d, right
        if status.get("battery") is not None:
            x -= 26
            if self.t.pixel:
                d.rectangle((x, base - 11, x + 20, base), outline=fill, width=2)
                d.rectangle((x + 21, base - 7, x + 23, base - 4), fill=fill)
                for k in range(round(4 * status["battery"] / 100)):
                    d.rectangle((x + 3 + 4 * k, base - 8, x + 5 + 4 * k, base - 3), fill=fill)
            else:
                d.rectangle((x, base - 11, x + 22, base), outline=fill)
                d.rectangle((x + 23, base - 8, x + 25, base - 3), fill=fill)
                level = round(18 * status["battery"] / 100)
                if level:
                    d.rectangle((x + 2, base - 9, x + 1 + level, base - 2), fill=fill)
            x -= 10
        bars = status.get("bars")
        x -= 18
        for i in range(4):
            if self.t.pixel:
                h = 3 + 3 * i
                box = (x + 5 * i, base - h + 1, x + 5 * i + 2, base)
                if bars is not None and i < bars:
                    d.rectangle(box, fill=fill)
                else:
                    d.rectangle((box[0], base - 1, box[2], base), fill=fill)
            else:
                box = (x + i * 5, base - 2 - i * 3, x + i * 5 + 2, base)
                if bars is not None and i < bars:
                    d.rectangle(box, fill=fill)
                else:
                    d.rectangle((box[0], base - 1, box[2], base), fill=fill)
        clock = status.get("clock", "")
        if clock:
            role = "small" if self.t.pixel else "head"
            x -= 8 if self.t.pixel else 10
            self.text(x, base, clock, role, fill, "rs")
            x -= round(font(role).getlength(clock))
        return x

    def footer(self, left, right=""):
        self.d.line((0, FOOT, W, FOOT), fill=0, width=self.t.line)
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
        """One list row: black when selected (and marked with ▶ in the pixel theme)."""
        y = top + i * ROW
        ink = self.bar(y, selected, x, w)
        base = y + (16 if self.t.pixel else 17)
        if selected and self.t.pixel:
            self.text(x + 4, base - 1, "▶", "small", ink)
        left = x + (20 if self.t.pixel else MARGIN) + indent
        used = 0
        if right:
            used = width(clean(right), "small") + MARGIN
            self.text(x + w - MARGIN, base - 1, right, "small", ink, "rs")
        text = fit(text, x + w - MARGIN - used - left, "row")
        self.text(left, base, text, "row", ink)
        if struck:
            length = width(text, "row")
            mid = base - (5 if self.t.pixel else 5)
            self.d.line((left, mid, left + length, mid), fill=ink, width=self.t.line)
        return left

    def label(self, x, y, text, right=W - MARGIN):
        """A section label: spaced capitals and a checker rule in the pixel theme."""
        if self.t.pixel:
            text = " ".join(text.upper())
            self.text(x, y, text, "label")
            self.checker((x + width(text, "label") + 6, y - 6, right, y - 4))
        else:
            self.text(x, y, text, "small")
            self.d.line((x + width(text, "small") + 6, y - 5, right, y - 5), fill=0)

    def icon(self, name, x, y, fill):
        """A 20x20 icon with its top left corner at x, y: a built-in name or block art."""
        art = BLOCKS.get(name, name) if self.t.pixel or name not in LINE_ICONS else None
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


LINE_ICONS = {"notes": _notes, "journal": _journal, "calendar": _calendar, "todo": _todo,
              "wifi": _wifi, "system": _system}

# 10 x 10 cells of 2 px: mynx's block icons (a 20-unit grid, filled, no curves)
BLOCKS = {
    "notes": """
.########.
.#......#.
.#.####.#.
.#......#.
.#.####.#.
.#......#.
.#.##...#.
.#......#.
.########.
""",
    "journal": """
.########.
.###....#.
.###.##.#.
.###....#.
.###.##.#.
.###....#.
.###....#.
.###....#.
.########.
""",
    "calendar": """
..#....#..
##########
##########
#........#
#.##.##..#
#........#
#.##.##.##
#.......##
##########
""",
    "todo": """
#########.
#.......#.
#......###
#.....##.#
#.#..##..#
#.####...#
#..##....#
#........#
##########
""",
    "wifi": """
..........
..######..
.##....##.
##..##..##
...####...
..##..##..
..........
....##....
....##....
""",
    "system": """
....##....
.#.####.#.
..######..
.###..###.
####..####
.###..###.
..######..
.#.####.#.
....##....
""",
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
