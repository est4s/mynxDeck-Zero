"""Star Guard: hold off a marching formation from behind your shields.

Made for e-paper: the game moves in steps, about three a second, and each of your keys
is drawn at once. The formation speeds up as it thins out; each wave starts lower.
Leaving (Esc) pauses the game and keeps it for next time.

Keys: Left/Right move, Space or Up fires, Tab pauses.
"""
import json
import os
import random
import time

import appkit as kit

NAME = "Star Guard"
KEY = "u"
FOLDER = "Games"
ICON = """
....##....
...####...
..##..##..
.########.
.#.####.#.
..........
....##....
...####...
.########.
.##.##.##.
"""

TICK = 0.35                 # seconds per step
TOP = 20                    # below the score line
PX = 3                      # pixels per sprite cell
COLS, ROWS = 8, 5
AW, AH = 8 * PX, 5 * PX     # an alien's size
GAP_X, GAP_Y = 36, 22       # the formation's grid
STEP_X, STEP_Y = 8, 8       # how far the formation moves
PY, PW, PH = 214, 8 * PX, 4 * PX  # the player's ship
MOVE = 12                   # per key press
SHOT, DROP = 36, 16         # bullet speeds, per step
SHIELD_Y, BLOCK = 180, 5    # shields: 7 x 3 blocks of 5 px
SHIELDS = [(42 + i * 100, SHIELD_Y) for i in range(4)]
POINTS = [30, 20, 20, 10, 10]  # by row, top first

# 8 x 5 cells of 2 px, two frames each: our own designs
ALIENS = [
    ("...##...\n..####..\n.##..##.\n########\n.#.##.#.",
     "...##...\n..####..\n.##..##.\n########\n#..##..#"),
    ("..####..\n.######.\n##.##.##\n.######.\n#.#..#.#",
     "..####..\n.######.\n##.##.##\n.######.\n.#.##.#."),
    ("########\n#.#..#.#\n########\n.##..##.\n##....##",
     "########\n#.#..#.#\n########\n.##..##.\n..#..#.."),
]
ROW_LOOK = [0, 1, 1, 2, 2]
SHIP = "...##...\n..####..\n########\n##.##.##"


def overlap(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


class Game:
    """The rules, without drawing or timing. Coordinates are screen pixels."""

    def __init__(self, rng=None):
        self.rng = rng or random.Random()
        self.score, self.lives, self.wave, self.over = 0, 3, 0, False
        self.x = (kit.W - PW) // 2
        self.shields = {(i, c, r) for i in range(len(SHIELDS)) for c in range(7) for r in range(3)
                        if not (r == 2 and c in (2, 3, 4))}   # an arch at the bottom
        self.next_wave()

    def next_wave(self):
        self.wave += 1
        self.alive = [[True] * COLS for _ in range(ROWS)]
        self.fx = 40
        self.fy = TOP + 10 + min(self.wave - 1, 5) * STEP_Y
        self.dir, self.frame, self.ticks = 1, 0, 0
        self.shot, self.drops = None, []

    # where things are

    def aliens(self):
        """(row, col, box) of each living alien."""
        for r in range(ROWS):
            for c in range(COLS):
                if self.alive[r][c]:
                    x, y = self.fx + c * GAP_X, self.fy + r * GAP_Y
                    yield r, c, (x, y, x + AW, y + AH)

    def count(self):
        return sum(map(sum, self.alive))

    def pace(self):
        """Steps between formation moves: 3 when full, 1 near the end; faster from wave 4."""
        n = self.count()
        pace = 3 if n > 26 else 2 if n > 10 else 1
        return max(1, pace - 1) if self.wave > 3 else pace

    def block_box(self, i, c, r):
        x, y = SHIELDS[i]
        return (x + c * BLOCK, y + r * BLOCK, x + (c + 1) * BLOCK, y + (r + 1) * BLOCK)

    def ship_box(self):
        return (self.x, PY, self.x + PW, PY + PH)

    # what the player does

    def move(self, dx):
        self.x = max(4, min(kit.W - PW - 4, self.x + dx))

    def fire(self):
        if self.shot is None:
            self.shot = (self.x + PW // 2, PY - 2)
            return True
        return False

    # one step

    def step(self):
        """Returns what happened: 'hit' (you were hit), 'wave' (all gone), or ''."""
        self.ticks += 1
        self.move_shot()
        if not self.count():
            self.score += 50 * self.wave
            self.next_wave()
            return "wave"
        if self.ticks % self.pace() == 0:
            self.march()
        if self.over:
            return ""
        hit = self.move_drops()
        self.alien_fire()
        return "hit" if hit else ""

    def move_shot(self):
        if self.shot is None:
            return
        x, y = self.shot
        path = (x - 1, y - SHOT, x + 1, y)                  # where it goes this step
        hits = [(box[3], r, c) for r, c, box in self.aliens() if overlap(path, box)]
        blocks = [(self.block_box(*b)[3], b) for b in self.shields if overlap(path, self.block_box(*b))]
        drops = [d for d in self.drops if abs(d[0] - x) <= 3 and y - SHOT <= d[1] + 9 and d[1] <= y]
        first = max([(h[0], "alien", h) for h in hits] + [(b[0], "block", b) for b in blocks]
                    + [(d[1] + 9, "drop", d) for d in drops], default=None)
        if first is None:
            self.shot = (x, y - SHOT) if y - SHOT > TOP else None
            return
        _, kind, what = first
        if kind == "alien":
            _, r, c = what
            self.alive[r][c] = False
            self.score += POINTS[r]
        elif kind == "block":
            self.shields.discard(what[1])
        else:
            self.drops.remove(what)
        self.shot = None

    def march(self):
        boxes = [box for _, _, box in self.aliens()]
        left, right = min(b[0] for b in boxes), max(b[2] for b in boxes)
        if (self.dir > 0 and right + STEP_X > kit.W - 4) or (self.dir < 0 and left - STEP_X < 4):
            self.fy += STEP_Y
            self.dir = -self.dir
        else:
            self.fx += self.dir * STEP_X
        self.frame = 1 - self.frame
        for _, _, box in self.aliens():
            self.shields -= {b for b in self.shields if overlap(box, self.block_box(*b))}
            if box[3] >= PY:
                self.over = True

    def move_drops(self):
        hit, keep = False, []
        for x, y in self.drops:
            path = (x - 2, y, x + 2, y + 9 + DROP)
            blocks = [b for b in self.shields if overlap(path, self.block_box(*b))]
            if blocks:
                self.shields.discard(min(blocks, key=lambda b: self.block_box(*b)[1]))
            elif overlap(path, self.ship_box()):
                hit = True
            elif y + DROP < kit.H:
                keep.append((x, y + DROP))
        self.drops = keep
        if hit:
            self.lives -= 1
            self.drops, self.shot = [], None
            self.over = self.lives <= 0
        return hit

    def alien_fire(self):
        if len(self.drops) >= 1 + min(self.wave, 3) or self.rng.random() > 0.3:
            return
        bottoms = {}
        for r, c, box in self.aliens():
            bottoms[c] = box  # the lowest in each column
        box = self.rng.choice(list(bottoms.values()))
        self.drops.append(((box[0] + box[2]) // 2, box[3]))

    # keeping a game

    def save(self):
        return {"score": self.score, "lives": self.lives, "wave": self.wave, "x": self.x,
                "alive": ["".join("1" if a else "0" for a in row) for row in self.alive],
                "fx": self.fx, "fy": self.fy, "dir": self.dir, "frame": self.frame, "ticks": self.ticks,
                "shot": self.shot, "drops": self.drops, "shields": sorted(self.shields)}

    def load(self, s):
        self.score, self.lives, self.wave, self.x = int(s["score"]), int(s["lives"]), int(s["wave"]), int(s["x"])
        self.alive = [[c == "1" for c in row] for row in s["alive"]]
        assert len(self.alive) == ROWS and all(len(r) == COLS for r in self.alive) and self.count()
        self.fx, self.fy, self.dir = int(s["fx"]), int(s["fy"]), int(s["dir"])
        self.frame, self.ticks = int(s["frame"]), int(s["ticks"])
        self.shot = tuple(s["shot"]) if s["shot"] else None
        self.drops = [tuple(d) for d in s["drops"]]
        self.shields = {tuple(b) for b in s["shields"]}
        assert self.lives > 0


class App(kit.Screen):
    every = None
    auto_clean = True

    PATH = os.path.join(kit.app_data("starguard"), "game.json")

    def __init__(self, deck):
        super().__init__(deck)
        self.game, self.state, self.best = Game(), "ready", 0
        self.stepped, self.ended, self.flash = 0.0, 0.0, ""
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
            self.deck.clean = True   # a break: clear what the fast updates left behind
        self.state = state
        playing = state == "playing"
        self.every = TICK if playing else None
        self.auto_clean = not playing
        if playing:
            self.stepped = time.monotonic()

    def key(self, key):
        g, c = self.game, kit.char(key).lower()
        if key == kit.ESC:
            if self.state == "playing":
                self.set_state("paused")
            self.save()
            self.deck.close()
        elif self.state == "playing":
            if key == kit.LEFT:
                g.move(-MOVE)
            elif key == kit.RIGHT:
                g.move(MOVE)
            elif key == kit.UP or c == " ":
                g.fire()
            elif key == kit.TAB or c == "p":
                self.set_state("paused")
                self.save()
        elif self.state == "over":
            if key == kit.ENTER and time.monotonic() - self.ended > 1:
                self.game = Game()
                self.set_state("playing")
        elif key in (kit.ENTER, kit.TAB) or c in (" ", "p"):
            if self.state == "ready":
                self.game = Game()
            self.flash = ""
            self.set_state("playing")

    def leave(self):
        if self.state == "playing":
            self.state = "paused"
        self.save()

    def tick(self):
        g = self.game
        happened = g.step()
        if g.over:
            self.ended = time.monotonic()
            self.best = max(self.best, g.score)
            self.set_state("over")
            self.save()
        elif happened == "wave":
            self.flash = f"Wave {g.wave}"
            self.set_state("paused")   # a moment to breathe, and a clean screen
            self.save()
        elif happened == "hit":
            self.flash = "Hit! " + ("1 ship left" if g.lives == 1 else f"{g.lives} ships left")
            self.set_state("paused")
            self.save()

    # drawing

    def draw(self):
        now = time.monotonic()
        if self.state == "playing" and now - self.stepped >= TICK:
            self.stepped = now   # one step per picture at most, even after a slow one
            self.tick()
        g = self.game
        p = kit.Page()
        p.text(kit.MARGIN, 14, f"Score {g.score}", "small")
        p.text(kit.W // 2, 14, f"Wave {g.wave}", "small", anchor="ms")
        best = max(self.best, g.score)
        p.text(kit.W - kit.MARGIN - 3 * 20 - 8, 14, f"Best {best}", "small", anchor="rs")
        for i in range(g.lives):  # the ships left, small
            self.sprite(p, SHIP, kit.W - kit.MARGIN - 16 - i * 20, 5, 2)
        p.d.line((0, TOP - 2, kit.W, TOP - 2), fill=0)

        for r, c, box in g.aliens():
            self.sprite(p, ALIENS[ROW_LOOK[r]][g.frame], box[0], box[1])
        for b in g.shields:
            x0, y0, x1, y1 = g.block_box(*b)
            p.d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=0)
        if g.shot:
            x, y = g.shot
            p.d.rectangle((x - 1, y - 9, x, y), fill=0)
        for x, y in g.drops:
            p.d.line((x, y, x - 2, y + 3, x + 2, y + 6, x, y + 9), fill=0, width=2)
        if self.state != "over" or g.lives:
            self.sprite(p, SHIP, g.x, PY)
        p.d.line((0, kit.H - 2, kit.W, kit.H - 2), fill=0)

        if self.state != "playing":
            self.draw_box(p)
        return p.img

    def sprite(self, p, art, x, y, scale=PX):
        for j, row in enumerate(art.split("\n")):
            for i, ch in enumerate(row):
                if ch == "#":
                    p.d.rectangle((x + i * scale, y + j * scale, x + (i + 1) * scale - 1,
                                   y + (j + 1) * scale - 1), fill=0)

    def draw_box(self, p):
        g = self.game
        title, lines = {
            "ready": ("Star Guard", ["left/right: move", "space: fire", "enter: start"]),
            "paused": (self.flash or "Paused", ["enter: go on", "esc: leave (kept)"]),
            "over": ("Game over", [f"Score {g.score}", "enter: again"]),
        }[self.state]
        if self.state == "over" and g.score and g.score >= self.best:
            lines.insert(1, "Best yet!")
        w, top = 200, 70
        box = ((kit.W - w) // 2, top, (kit.W + w) // 2, top + 44 + 20 * len(lines))
        p.card(box)
        p.text(kit.W // 2, top + 30, title, "subhead", anchor="ms")
        for i, line in enumerate(lines):
            p.text(kit.W // 2, top + 54 + 20 * i, line, "small", anchor="ms")
