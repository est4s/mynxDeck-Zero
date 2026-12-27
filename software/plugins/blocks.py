"""Blocks: turn and steer falling shapes, fill rows to clear them.

Made for e-paper: the pieces fall one row at a time, from 0.8 s a row at level 1
to 0.3 s, and only what moved is redrawn. The game pauses itself when you leave
(Esc), and is kept for next time.

Keys: Left/Right move, Up turns (z the other way), Down drops one row,
Space or Enter drops to the bottom, Tab pauses.
"""
import json
import os
import random
import time

import appkit as kit

NAME = "Blocks"
KEY = "b"
ON = True
ICON = """
....##....
....##....
..######..
..######..
..........
##.####.##
##.####.##
##########
##########
"""

COLS, ROWS = 10, 20
C = 11                                    # cell pitch; a cell is C - 1 square
X0, Y0 = (kit.W - COLS * C) // 2, 10      # the well's top left inside corner
SIDE = X0 + COLS * C + 14                 # the right-hand panel

SHAPES = {                                # each in its own n x n box
    "I": (4, ((0, 1), (1, 1), (2, 1), (3, 1))),
    "O": (2, ((0, 0), (1, 0), (0, 1), (1, 1))),
    "T": (3, ((1, 0), (0, 1), (1, 1), (2, 1))),
    "S": (3, ((1, 0), (2, 0), (0, 1), (1, 1))),
    "Z": (3, ((0, 0), (1, 0), (1, 1), (2, 1))),
    "J": (3, ((0, 0), (0, 1), (1, 1), (2, 1))),
    "L": (3, ((2, 0), (0, 1), (1, 1), (2, 1))),
}
KICKS = ((0, 0), (-1, 0), (1, 0), (0, -1), (-2, 0), (2, 0))
CLEARED = {1: 100, 2: 300, 3: 500, 4: 800}


def cells(kind, turn):
    """The piece's cells after turning clockwise `turn` times."""
    n, shape = SHAPES[kind]
    for _ in range(turn % 4):
        shape = tuple((n - 1 - y, x) for x, y in shape)
    return shape


class Game:
    """The rules, without drawing or timing."""

    def __init__(self, rng=None):
        self.rng = rng or random.Random()
        self.board = [[0] * COLS for _ in range(ROWS)]
        self.bag, self.score, self.lines, self.over = [], 0, 0, False
        self.next = self.take()
        self.spawn()

    @property
    def level(self):
        return 1 + self.lines // 10

    def interval(self):
        return max(0.3, 0.8 - 0.06 * (self.level - 1))

    def take(self):
        if not self.bag:
            self.bag = list(SHAPES)
            self.rng.shuffle(self.bag)
        return self.bag.pop()

    def spawn(self):
        self.kind, self.next = self.next, self.take()
        self.turn = 0
        n = SHAPES[self.kind][0]
        self.x, self.y = (COLS - n) // 2, -1 if self.kind == "I" else 0
        if not self.fits(self.x, self.y, self.turn):
            self.over = True

    def piece(self, x=None, y=None, turn=None):
        x = self.x if x is None else x
        y = self.y if y is None else y
        return [(x + cx, y + cy) for cx, cy in cells(self.kind, self.turn if turn is None else turn)]

    def fits(self, x, y, turn):
        for cx, cy in self.piece(x, y, turn):
            if not 0 <= cx < COLS or cy >= ROWS or (cy >= 0 and self.board[cy][cx]):
                return False
        return True

    def move(self, dx, dy=0):
        if self.fits(self.x + dx, self.y + dy, self.turn):
            self.x += dx
            self.y += dy
            return True
        return False

    def rotate(self, way=1):
        turn = self.turn + way
        for kx, ky in KICKS:
            if self.fits(self.x + kx, self.y + ky, turn):
                self.x, self.y, self.turn = self.x + kx, self.y + ky, turn
                return True
        return False

    def landing(self):
        y = self.y
        while self.fits(self.x, y + 1, self.turn):
            y += 1
        return y

    def drop(self):
        """To the bottom, and lock. Returns the rows cleared."""
        y = self.landing()
        self.score += 2 * (y - self.y)
        self.y = y
        return self.lock()

    def fall(self):
        """One row down by itself; locks when it can't. Returns the rows cleared."""
        return 0 if self.move(0, 1) else self.lock()

    def lock(self):
        for cx, cy in self.piece():
            if cy < 0:
                self.over = True
                return 0
            self.board[cy][cx] = 1
        full = [r for r in range(ROWS) if all(self.board[r])]
        for r in full:
            del self.board[r]
            self.board.insert(0, [0] * COLS)
        if full:
            self.score += CLEARED[len(full)] * self.level
            self.lines += len(full)
        self.spawn()
        return len(full)

    def save(self):
        return {"board": ["".join(map(str, row)) for row in self.board], "bag": self.bag,
                "next": self.next, "kind": self.kind, "turn": self.turn, "x": self.x, "y": self.y,
                "score": self.score, "lines": self.lines}

    def load(self, s):
        self.board = [[int(c) for c in row] for row in s["board"]]
        assert len(self.board) == ROWS and all(len(r) == COLS for r in self.board)
        self.bag, self.next, self.kind = list(s["bag"]), s["next"], s["kind"]
        self.turn, self.x, self.y = int(s["turn"]), int(s["x"]), int(s["y"])
        self.score, self.lines = int(s["score"]), int(s["lines"])
        assert self.kind in SHAPES and self.next in SHAPES and self.fits(self.x, self.y, self.turn)


class App(kit.Screen):
    every = None        # while playing: the time between rows
    auto_clean = True   # while playing: no full refresh unless we ask for one

    PATH = os.path.join(kit.app_data("blocks"), "game.json")

    def __init__(self, deck):
        super().__init__(deck)
        self.game, self.state, self.best, self.fell, self.ended = Game(), "ready", 0, 0.0, 0.0
        try:
            saved = json.loads(kit.read(self.PATH))
            self.best = int(saved.get("best", 0))
            if saved.get("game"):
                self.game.load(saved["game"])
                self.state = "paused"
        except (OSError, ValueError, KeyError, TypeError, AssertionError):
            pass

    def save(self):
        keep = self.state in ("playing", "paused") and not self.game.over
        kit.write(self.PATH, json.dumps({"best": self.best, "game": self.game.save() if keep else None}))

    def set_state(self, state):
        if state != "playing" and self.state == "playing":
            self.deck.clean = True    # a break: clear what the fast updates left behind
        self.state = state
        playing = state == "playing"
        self.every = self.game.interval() if playing else None
        self.auto_clean = not playing
        if playing:
            self.fell = time.monotonic()

    def landed(self, cleared):
        if self.game.over:
            self.ended = time.monotonic()
            self.best = max(self.best, self.game.score)
            self.set_state("over")
            self.save()
        elif cleared:
            level = self.game.level
            self.every = self.game.interval()
            if (self.game.lines - cleared) // 10 + 1 != level:
                self.deck.clean = True  # a new level: a quick clean picture

    def key(self, key):
        g = self.game
        c = kit.char(key).lower()
        if key == kit.ESC:
            if self.state == "playing":
                self.set_state("paused")
            self.save()
            self.deck.close()
        elif self.state == "playing":
            if key == kit.LEFT:
                g.move(-1)
            elif key == kit.RIGHT:
                g.move(1)
            elif key == kit.UP or c == "x":
                g.rotate(1)
            elif c == "z":
                g.rotate(-1)
            elif key == kit.DOWN:
                if g.move(0, 1):
                    g.score += 1
                    self.fell = time.monotonic()
                else:
                    self.landed(g.lock())
            elif key in (kit.ENTER,) or c == " ":
                self.landed(g.drop())
                self.fell = time.monotonic()
            elif key == kit.TAB or c == "p":
                self.set_state("paused")
                self.save()
        elif self.state == "over":
            if key == kit.ENTER and time.monotonic() - self.ended > 1:  # not a drop key still held
                self.game = Game()
                self.set_state("playing")
        elif key in (kit.ENTER, kit.TAB) or c in (" ", "p"):
            if self.state == "ready":
                self.game = Game()
            self.set_state("playing")

    def leave(self):
        if self.state == "playing":
            self.state = "paused"
        self.save()

    # drawing

    def draw(self):
        g = self.game
        now = time.monotonic()
        if self.state == "playing" and now - self.fell >= g.interval():
            self.fell = now   # one row per picture at most, even after a slow one
            self.landed(g.fall())

        p = kit.Page()
        p.card((X0 - 3, Y0 - 3, X0 + COLS * C + 2, Y0 + ROWS * C + 2), main=True)
        for r, row in enumerate(g.board):
            for c, full in enumerate(row):
                if full:
                    self.cell(p, X0 + c * C, Y0 + r * C)
        if self.state in ("playing", "paused"):
            ghost = g.landing()
            if ghost != g.y:
                for cx, cy in g.piece(y=ghost):
                    if cy >= 0:
                        x, y = X0 + cx * C, Y0 + cy * C
                        p.d.rectangle((x, y, x + C - 2, y + C - 2), outline=0)
            for cx, cy in g.piece():
                if cy >= 0:
                    self.cell(p, X0 + cx * C, Y0 + cy * C)

        # the left panel: score
        x = kit.MARGIN
        p.text(x, 30, NAME, "text" if kit.ui.theme.pixel else "big")
        for i, (label, value) in enumerate((("Score", g.score), ("Lines", g.lines), ("Level", g.level))):
            y = 64 + i * 48
            p.label(x, y, label, right=X0 - 16)
            p.text(x, y + 24, str(value), "name")
        p.text(x, kit.H - 10, f"Best {max(self.best, g.score)}", "small")

        # the right panel: the next piece, and the keys
        p.label(SIDE, 22, "Next", right=kit.W - kit.MARGIN)
        n, _ = SHAPES[g.next]
        ox = SIDE + (4 - n) * C // 2 + 8
        for cx, cy in cells(g.next, 0):
            self.cell(p, ox + cx * C, 34 + cy * C + (C // 2 if n != 4 else 0))
        self.draw_keys(p, SIDE, 104)

        if self.state != "playing":
            self.draw_box(p)
        return p.img

    def cell(self, p, x, y):
        p.d.rectangle((x, y, x + C - 2, y + C - 2), fill=0)

    def arrow(self, p, x, y, way):
        """A small solid arrow, 9 px, centred on x, y - 5."""
        y -= 5
        pts = {"left": [(x - 4, y), (x + 3, y - 4), (x + 3, y + 4)],
               "right": [(x + 4, y), (x - 3, y - 4), (x - 3, y + 4)],
               "up": [(x, y - 4), (x - 4, y + 3), (x + 4, y + 3)],
               "down": [(x, y + 4), (x - 4, y - 3), (x + 4, y - 3)]}[way]
        p.d.polygon(pts, fill=0)

    def draw_keys(self, p, x, y):
        rows = ((("left", "right"), "move"), (("up",), "turn"), (("down",), "down"),
                ("space", "drop"), ("tab", "pause"), ("esc", "leave"))
        for keys, what in rows:
            if isinstance(keys, tuple):
                for i, way in enumerate(keys):
                    self.arrow(p, x + 5 + i * 12, y, way)
                p.text(x + 30, y, what, "small")
            else:
                p.text(x, y, f"{keys} {what}", "small")
            y += 19

    def draw_box(self, p):
        g = self.game
        title, lines = {
            "ready": ("Ready?", ["enter: start"]),
            "paused": ("Paused", ["enter: go on"]),
            "over": ("Game over", [f"Score {g.score}", "enter: again"]),
        }[self.state]
        if self.state == "over" and g.score and g.score >= self.best:
            lines.insert(1, "Best yet!")
        top = kit.H // 2 - 22 - 10 * len(lines)
        box = (X0 - 10, top, X0 + COLS * C + 7, top + 44 + 20 * len(lines))
        p.card(box, main=True)
        p.text(kit.W // 2, top + 30, title, "subhead", anchor="ms")
        for i, line in enumerate(lines):
            p.text(kit.W // 2, top + 54 + 20 * i, line, "small", anchor="ms")
