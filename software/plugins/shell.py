"""Shell: a Linux terminal on the deck (bash, as the deck's user).

The CardKB has no Ctrl key, so here Fn + a letter is Ctrl + that letter.
Esc goes to the program (vim, less); Fn+Esc leaves the shell, which keeps
running until you come back or type `exit`. Fn+Up/Down scroll back.
"""
import atexit
import fcntl
import os
import pty
import signal
import struct
import subprocess
import termios
import threading

import appkit as kit

NAME = "Shell"
KEY = "x"
ON = False  # turn it on in System > Settings
ICON = """
##########
#........#
#.#......#
#..#.....#
#...#....#
#..#.....#
#.#..###.#
#........#
##########
"""

COLS, ROWS = 52, 13          # 8 x 16 px cells: JetBrains Mono 14
CELL_W, CELL_H = 8, 16
KEYS = {kit.ENTER: b"\r", kit.BACKSPACE: b"\x7f", kit.TAB: b"\t", kit.ESC: b"\x1b",
        kit.DELETE: b"\x1b[3~", kit.FN_LEFT: b"\x1b[H", kit.FN_RIGHT: b"\x1b[F",
        0x8B: b"\x17"}  # Fn+Backspace: delete the word before
ARROWS = {kit.UP: "A", kit.DOWN: "B", kit.RIGHT: "C", kit.LEFT: "D"}

session = None


class Session:
    """bash on a pseudo-terminal; pyte keeps the screen it would show."""

    def __init__(self, changed):
        import pyte
        self.pyte = pyte
        self.screen = pyte.HistoryScreen(COLS, ROWS, history=1000, ratio=0.5)
        self.stream = pyte.ByteStream(self.screen)
        self.lock = threading.Lock()
        self.changed = changed
        master, slave = pty.openpty()
        fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", ROWS, COLS, 0, 0))
        env = dict(os.environ, TERM="xterm", COLUMNS=str(COLS), LINES=str(ROWS))
        # setsid -c: its own session, with the terminal as the controlling one (job control)
        self.proc = subprocess.Popen(["setsid", "-c", "bash", "-l"], stdin=slave, stdout=slave,
                                     stderr=slave, cwd=os.path.expanduser("~"), env=env)
        os.close(slave)
        self.fd, self.alive = master, True
        threading.Thread(target=self.read, daemon=True).start()

    def read(self):
        while True:
            try:
                data = os.read(self.fd, 4096)
            except OSError:
                data = b""
            if not data:
                break
            with self.lock:
                self.stream.feed(data)
            self.changed()
        self.alive = False
        self.proc.wait()
        self.changed()

    def write(self, data):
        with self.lock:
            while self.screen.history.position < self.screen.history.size:
                self.screen.next_page()  # typing returns to the bottom
        try:
            os.write(self.fd, data)
        except OSError:
            pass

    def scroll(self, up):
        with self.lock:
            if up:
                self.screen.prev_page()
            else:
                self.screen.next_page()

    def scrolled(self):
        return self.screen.history.position < self.screen.history.size

    def cursor_keys(self):
        """Programs such as less ask for the other arrow-key codes."""
        return self.pyte.modes.DECCKM in self.screen.mode  # stored shifted, as the constant is

    def close(self):
        if self.alive:
            try:
                os.killpg(self.proc.pid, signal.SIGHUP)
            except OSError:
                pass


@atexit.register
def _stop():
    if session:
        session.close()


class App(kit.Screen):
    def __init__(self, deck):
        super().__init__(deck)
        global session
        if not session or not session.alive:
            session = Session(self.output)
        session.changed = self.output
        self.session = session

    def output(self):
        """From the reader thread: draw again, or close once bash has ended."""
        if not self.session.alive:
            self.deck.inbox.put(self.ended)
        self.deck.redraw_soon()

    def ended(self):
        if self in self.deck.screens:
            self.deck.close(self)

    def key(self, key):
        s = self.session
        if key == kit.FN_ESC:
            self.deck.close()
        elif key in (kit.FN_UP, kit.FN_DOWN):
            s.scroll(key == kit.FN_UP)
        elif key in ARROWS:
            s.write(("\x1bO" if s.cursor_keys() else "\x1b[").encode() + ARROWS[key].encode())
        elif key in KEYS:
            s.write(KEYS[key])
        elif kit.fn_letter(key):
            s.write(bytes([ord(kit.fn_letter(key)) & 0x1F]))  # Fn+C = Ctrl+C
        elif 32 <= key < 127:
            s.write(bytes([key]))

    def draw(self):
        p = kit.Page()
        f = kit.ui.font("term")
        s = self.session
        with s.lock:
            screen = s.screen
            for y in range(ROWS):
                line = screen.buffer[y]
                base = 13 + y * CELL_H
                x = 0
                while x < COLS:  # runs of normal and reversed cells
                    rev = line[x].reverse
                    end = x
                    while end < COLS and line[end].reverse == rev:
                        end += 1
                    text = "".join(line[i].data or " " for i in range(x, end))
                    left = 2 + x * CELL_W
                    if rev:
                        p.d.rectangle((left, base - 12, left + (end - x) * CELL_W - 1, base + 3), fill=0)
                    if text.strip():
                        p.d.text((left, base), text, font=f, fill=1 if rev else 0, anchor="ls")
                    x = end
            c = screen.cursor
            if not c.hidden and not s.scrolled() and c.y < ROWS and c.x < COLS:
                left, base = 2 + c.x * CELL_W, 13 + c.y * CELL_H
                p.d.rectangle((left, base - 12, left + CELL_W - 1, base + 3), fill=0)
                ch = screen.buffer[c.y][c.x].data
                if ch.strip():
                    p.d.text((left, base), ch, font=f, fill=1, anchor="ls")
            scrolled = s.scrolled()
        line = 2 if p.t.pixel else 1
        p.d.line((0, 212, kit.W, 212), fill=0, width=line)
        hints = [("fn+c", "ctrl-c"), ("fn+d", "ctrl-d"), ("fn+↑↓", "scroll"), ("fn+esc", "leave")]
        if scrolled:
            hints = [("fn+↓", "back down"), ("any key", "type")]
        x = 6
        for key, what in hints:
            kw = kit.ui.width(key, "small")
            if p.t.pixel:
                p.d.rectangle((x, 218, x + kw + 7, 235), fill=0)
                p.text(x + 4, 231, key, "small", 1)
                x += kw + 11
            else:
                p.text(x, 233, key, "small")
                x += kw + 6
            p.text(x, 231 if p.t.pixel else 233, what, "small")
            x += kit.ui.width(what, "small") + (9 if p.t.pixel else 14)
        return p.img
