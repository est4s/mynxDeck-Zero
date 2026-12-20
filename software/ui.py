"""Drawing: fonts, icons, and the header, footer and lists all apps share."""
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "CourierPrime-Bold.ttf")
W, H = 416, 240
HEAD = 24       # header height
FOOT = H - 20   # footer line
MARGIN = 8
ROW = 24        # list row height
LIST_ROWS = (FOOT - HEAD - 2) // ROW

_fonts = {}


def font(size):
    if size not in _fonts:
        _fonts[size] = ImageFont.truetype(FONT, size)
    return _fonts[size]


TEXT, SMALL = 20, 15
CHAR = round(font(TEXT).getlength("M"))

_missing = bytes(font(TEXT).getmask("\uffff"))
_known = {" ": " ", "\t": " "}


def clean(text):
    """Leave out characters the font lacks, such as emoji."""
    for c in set(text):
        if c not in _known:
            drawable = c.isprintable() and bytes(font(TEXT).getmask(c)) != _missing
            _known[c] = c if drawable else ""
    return "".join(_known[c] for c in text)


def fit(text, width, size):
    """Text shortened with an ellipsis to fit a width in pixels."""
    text, f = clean(text), font(size)
    if f.getlength(text) <= width:
        return text
    return text[:max(0, int(width / f.getlength("M")) - 1)].rstrip() + "…"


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


class Page:
    """One 416x240 screen being drawn."""

    def __init__(self):
        self.img = Image.new("1", (W, H), 1)
        self.d = ImageDraw.Draw(self.img)

    def text(self, x, y, text, size=TEXT, fill=0, anchor="ls", width=None):
        text = fit(text, width, size) if width else clean(text)
        self.d.text((x, y), text, font=font(size), fill=fill, anchor=anchor)

    def header(self, title, status):
        """Black bar: title left; clock, Wi-Fi and battery right."""
        self.d.rectangle((0, 0, W, HEAD - 2), fill=0)
        x = self.status(W - MARGIN, 17, status, 1)
        self.text(MARGIN, 17, title, 18, 1, width=x - 2 * MARGIN)

    def status(self, right, base, status, fill):
        """Clock, Wi-Fi and battery, ending at `right`. Returns its left edge."""
        d, x = self.d, right
        if status["battery"] is not None:
            x -= 26
            d.rectangle((x, base - 11, x + 22, base), outline=fill)
            d.rectangle((x + 23, base - 8, x + 25, base - 3), fill=fill)
            level = round(18 * status["battery"] / 100)
            if level:
                d.rectangle((x + 2, base - 9, x + 1 + level, base - 2), fill=fill)
            x -= 10
        bars = status["bars"]
        x -= 18
        for i in range(4):
            box = (x + i * 5, base - 2 - i * 3, x + i * 5 + 2, base)
            if bars is not None and i < bars:
                d.rectangle(box, fill=fill)
            else:
                d.rectangle((box[0], base - 1, box[2], base), fill=fill)
        x -= 10
        self.text(x, base, status["clock"], 18, fill, "rs")
        return x - round(font(18).getlength(status["clock"]))

    def footer(self, left, right=""):
        self.d.line((0, FOOT, W, FOOT), fill=0)
        used = font(SMALL).getlength(right) + MARGIN if right else 0
        self.text(MARGIN, H - 5, left, SMALL, width=W - 2 * MARGIN - used)
        if right:
            self.text(W - MARGIN, H - 5, right, SMALL, anchor="rs")

    def row(self, i, text, right="", selected=False, struck=False, x=0, w=W, top=HEAD + 2):
        """One list row, black when selected."""
        y, ink = top + i * ROW, 1 if selected else 0
        if selected:
            self.d.rectangle((x, y, x + w - 1, y + ROW - 2), fill=0)
        used = 0
        if right:
            used = font(SMALL).getlength(clean(right)) + MARGIN
            self.text(x + w - MARGIN, y + 16, right, SMALL, ink, "rs")
        text = fit(text, w - 2 * MARGIN - used, TEXT)
        self.text(x + MARGIN, y + 17, text, TEXT, ink)
        if struck:
            length = font(TEXT).getlength(text)
            self.d.line((x + MARGIN, y + 12, x + MARGIN + length, y + 12), fill=ink)

    def paragraph(self, x, y, text, width, size=TEXT, lines=9):
        """Wrapped text from baseline y. Returns the baseline after it."""
        cols = int(width / font(size).getlength("M"))
        for _, row in wrap(clean(text), cols)[:lines]:
            self.text(x, y, row, size)
            y += size + 4
        return y

    def icon(self, name, x, y, fill):
        """A 20x20 line icon with its top left corner at x, y."""
        d = self.d
        paper = 1 - fill
        if name == "notes":
            d.rectangle((x + 3, y + 1, x + 16, y + 18), outline=fill, width=2)
            for dy in (6, 10, 14):
                d.line((x + 6, y + dy, x + 13, y + dy), fill=fill)
        elif name == "journal":
            d.rectangle((x + 2, y + 2, x + 17, y + 17), outline=fill, width=2)
            d.rectangle((x + 2, y + 2, x + 6, y + 17), fill=fill)
            d.line((x + 9, y + 7, x + 14, y + 7), fill=fill)
        elif name == "calendar":
            d.rectangle((x + 1, y + 3, x + 18, y + 18), outline=fill, width=2)
            d.rectangle((x + 1, y + 3, x + 18, y + 7), fill=fill)
            for dx in (5, 13):
                d.rectangle((x + dx, y, x + dx + 1, y + 5), fill=fill)
            for dx in (5, 9, 13):
                d.rectangle((x + dx, y + 10, x + dx + 1, y + 11), fill=fill)
                d.rectangle((x + dx, y + 14, x + dx + 1, y + 15), fill=fill)
        elif name == "todo":
            d.rectangle((x + 2, y + 2, x + 17, y + 17), outline=fill, width=2)
            d.line((x + 5, y + 9, x + 9, y + 13, x + 15, y + 5), fill=fill, width=2)
        elif name == "wifi":
            for r in (9, 6, 3):
                d.arc((x + 10 - r, y + 12 - r, x + 10 + r, y + 12 + r), 215, 325,
                      fill=fill, width=2)
            d.rectangle((x + 9, y + 14, x + 11, y + 16), fill=fill)
        elif name == "system":
            d.ellipse((x + 3, y + 3, x + 16, y + 16), fill=fill)
            for box in ((8, 0, 11, 3), (8, 16, 11, 19), (0, 8, 3, 11), (16, 8, 19, 11)):
                d.rectangle([c + (x, y)[i % 2] for i, c in enumerate(box)], fill=fill)
            d.ellipse((x + 7, y + 7, x + 12, y + 12), fill=paper)


def window(index, count, rows=LIST_ROWS):
    """First visible row so that the selected one is on screen."""
    return max(0, min(index - rows // 2, count - rows))
