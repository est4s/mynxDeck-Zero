"""Timer: count down from a few minutes. An example of an app file (see APPS.md).

Up/Down set the minutes, Enter starts and pauses, Backspace resets.
"""
import time

import appkit as kit

NAME = "Timer"
KEY = "m"
ON = False  # an example: turn it on in System > Settings
ICON = """
...####...
....##....
..######..
.##....##.
##...#..##
##...#..##
##..##..##
.##....##.
..######..
"""


class App(kit.Screen):
    every = None  # set to 1 while running: the deck then redraws every second

    def __init__(self, deck):
        super().__init__(deck)
        self.minutes = 25
        self.ends = None    # time.monotonic() when it rings, while running
        self.left = None    # seconds left, while paused

    def remaining(self):
        if self.ends is not None:
            return max(0, self.ends - time.monotonic())
        return self.left if self.left is not None else self.minutes * 60

    def draw(self):
        p = kit.Page()
        p.header(NAME, self.deck.status(), ICON)
        left = self.remaining()
        if self.ends is not None and left <= 0:
            self.ends, self.every, self.left = None, None, 0
        m, s = divmod(int(left + 0.999), 60)
        p.text(kit.W // 2, 150, f"{m:02}:{s:02}", "huge", anchor="ms")
        state = ("running" if self.ends is not None else "Time's up!" if left <= 0
                 else "paused" if self.left is not None else "ready")
        p.text(kit.W // 2, 190, state, "subhead", anchor="ms")
        p.footer("up/down: time  enter: start/pause  bksp: reset")
        return p.img

    def key(self, key):
        if key == kit.ESC:
            self.deck.close()
        elif key in (kit.UP, kit.DOWN) and self.ends is None and self.left is None:
            self.minutes = max(1, min(180, self.minutes + (1 if key == kit.UP else -1)))
        elif key == kit.ENTER:
            if self.ends is not None:                     # pause
                self.left, self.ends, self.every = self.remaining(), None, None
            elif self.remaining() > 0:                    # start or go on
                self.ends, self.left, self.every = time.monotonic() + self.remaining(), None, 1
        elif key == kit.BACKSPACE:
            self.ends, self.left, self.every = None, None, None
