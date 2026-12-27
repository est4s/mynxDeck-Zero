"""Letters: find the day's five-letter word in six guesses.

After each guess every letter is marked: a black tile is in the right place, a
grey-framed tile is in the word but somewhere else, a letter with no tile is not
in the word. One word a day, the same for everyone with this deck; Tab gives
practice words once the day's word is done. Words: SCOWL (see LICENSE-SCOWL.txt).
"""
import datetime
import json
import os
import random

import appkit as kit

NAME = "Letters"
KEY = "l"
FOLDER = "Games"
ICON = """
##########
#........#
#.##..#..#
#.##.#.#.#
#........#
#........#
#.##.###.#
#.##.###.#
##########
"""

HERE = os.path.dirname(os.path.abspath(__file__))
FIRST_DAY = datetime.date(2026, 12, 27)   # puzzle 1
ROWS, LEN = 6, 5
RIGHT, ELSEWHERE, NOT = 2, 1, 0
KEYS = ("qwertyuiop", "asdfghjkl", "zxcvbnm")

TILE, PITCH = 26, 30                      # the board
BX, BY = 12, kit.HEAD + 6
KW, KP = 20, 22                           # the letter map
KX, KY = 186, kit.HEAD + 10


def words(name):
    with open(os.path.join(HERE, name)) as f:
        return [w.strip() for w in f if w.strip()]


ANSWERS = words("answers.txt")            # in daily order
ALLOWED = set(words("words.txt")) | set(ANSWERS)


def score(guess, answer):
    """RIGHT, ELSEWHERE or NOT for each letter; a letter counts as often as it is in the answer."""
    marks = [NOT] * LEN
    left = {}
    for i, (g, a) in enumerate(zip(guess, answer)):
        if g == a:
            marks[i] = RIGHT
        else:
            left[a] = left.get(a, 0) + 1
    for i, g in enumerate(guess):
        if marks[i] == NOT and left.get(g, 0):
            marks[i] = ELSEWHERE
            left[g] -= 1
    return marks


def puzzle(day):
    """The puzzle number and the word of a day."""
    n = (day - FIRST_DAY).days
    return n + 1, ANSWERS[n % len(ANSWERS)]


class Stats:
    PATH = os.path.join(kit.app_data("letters"), "stats.json")

    def __init__(self):
        self.s = {"played": 0, "won": 0, "streak": 0, "best": 0, "won_on": "", "tries": [0] * ROWS}
        try:
            self.s.update(json.loads(kit.read(self.PATH)))
        except (OSError, ValueError):
            pass

    def streak(self, today):
        won_on = self.s["won_on"]
        alive = won_on in (str(today), str(today - datetime.timedelta(days=1)))
        return self.s["streak"] if alive else 0

    def finished(self, today, tries):
        """The day's word is done: tries is 1 to 6, or 0 if it wasn't found."""
        s = self.s
        s["played"] += 1
        if tries:
            s["won"] += 1
            s["tries"][tries - 1] += 1
            s["streak"] = self.streak(today) + 1
            s["best"] = max(s["best"], s["streak"])
            s["won_on"] = str(today)
        else:
            s["streak"] = 0
        kit.write(self.PATH, json.dumps(s))


class App(kit.Screen):
    def __init__(self, deck):
        super().__init__(deck)
        self.today = datetime.date.today()
        self.number, self.answer = puzzle(self.today)
        self.practice = False
        self.guesses, self.typed, self.note = [], "", ""
        self.stats = Stats()
        self.path = os.path.join(kit.app_data("letters"), "today.json")
        try:
            saved = json.loads(kit.read(self.path))
            if saved.get("day") == str(self.today):
                self.guesses = [g for g in saved["guesses"] if len(g) == LEN][:ROWS]
        except (OSError, ValueError, KeyError):
            pass

    # the game

    def won(self):
        return bool(self.guesses) and self.guesses[-1] == self.answer

    def over(self):
        return self.won() or len(self.guesses) == ROWS

    def guess(self):
        word = self.typed
        if len(word) < LEN:
            self.note = "Five letters, please"
            return
        if word not in ALLOWED:
            self.note = f"{word.upper()} is not in the word list"
            return
        self.guesses.append(word)
        self.typed = ""
        if not self.practice:
            kit.write(self.path, json.dumps({"day": str(self.today), "guesses": self.guesses}))
            if self.over():
                self.stats.finished(self.today, len(self.guesses) if self.won() else 0)

    def new_practice(self):
        _, today = puzzle(self.today)
        self.practice = True
        self.answer = random.choice([w for w in ANSWERS if w != today])
        self.guesses, self.typed, self.note = [], "", "A practice word: it doesn't count"

    def key(self, key):
        c = kit.char(key).lower()
        self.note = ""
        if key == kit.ESC:
            self.deck.close()
        elif self.over():
            if key == kit.TAB:
                self.new_practice()
        elif key == kit.ENTER:
            self.guess()
        elif key == kit.BACKSPACE:
            self.typed = self.typed[:-1]
        elif "a" <= c <= "z" and len(c) == 1 and len(self.typed) < LEN:
            self.typed += c

    # drawing

    def letters(self):
        """The best mark found so far for each letter guessed."""
        best = {}
        for g in self.guesses:
            for ch, m in zip(g, score(g, self.answer)):
                best[ch] = max(best.get(ch, NOT), m)
        return best

    def tile(self, p, x, y, size, ch, mark, role):
        box = (x, y, x + size - 1, y + size - 1)
        ink = 0
        if mark == RIGHT:
            p.d.rectangle(box, fill=0)
            ink = 1
        elif mark == ELSEWHERE:
            p.checker(box)
            p.d.rectangle(box, outline=0, width=2)
            inset = 5 if size > 22 else 4
            p.d.rectangle((x + inset, y + inset, x + size - 1 - inset, y + size - 1 - inset), fill=1)
        elif mark == NOT:
            p.d.line((x + 4, y + size - 2, x + size - 5, y + size - 2), fill=0)
        else:  # not guessed yet
            p.d.rectangle(box, outline=0, width=1)
        if ch:
            p.text(x + size / 2, y + size / 2 + 1, ch.upper(), role, ink, anchor="mm")

    def draw(self):
        p = kit.Page()
        title = "Letters: practice" if self.practice else f"Letters #{self.number}"
        p.header(title, self.deck.status(), ICON)

        # the board: guesses, the row being typed, and dashes for the rows to come
        for r in range(ROWS):
            y = BY + r * PITCH
            for i in range(LEN):
                x = BX + i * PITCH
                if r < len(self.guesses):
                    g = self.guesses[r]
                    self.tile(p, x, y, TILE, g[i], score(g, self.answer)[i], "text")
                elif r == len(self.guesses) and not self.over():
                    self.tile(p, x, y, TILE, self.typed[i] if i < len(self.typed) else "", None, "text")
                else:
                    p.d.line((x + 6, y + TILE - 2, x + TILE - 7, y + TILE - 2), fill=0)

        # the letter map: what each letter turned out to be; a dot for letters not in the word
        best = self.letters()
        for row, keys in enumerate(KEYS):
            x0 = KX + row * KP // 2 + (KP if row == 2 else 0)
            for i, ch in enumerate(keys):
                x, y = x0 + i * KP, KY + row * 26
                mark = best.get(ch)
                if mark == NOT:
                    p.d.rectangle((x + KW // 2 - 1, y + 11, x + KW // 2 + 1, y + 13), fill=0)
                else:
                    self.tile(p, x, y, KW, ch, mark, "small")

        if self.over():
            self.draw_stats(p)
        else:
            self.draw_legend(p)

        if self.note:
            p.footer(self.note)
        elif self.over():
            p.footer("tab: a practice word", "esc: back")
        else:
            p.footer("type a word  enter: guess  bksp: delete")
        return p.img

    def draw_legend(self, p):
        y = KY + 3 * 26 + 12
        for mark, text in ((RIGHT, "right place"), (ELSEWHERE, "elsewhere"), (NOT, "not in it")):
            self.tile(p, KX, y, 22, "a", mark, "small")
            p.text(KX + 32, y + 17, text, "small")
            y += 28

    def result(self):
        if self.won():
            return ["Genius!", "Brilliant!", "Great!", "Nice!", "Good!", "Phew!"][len(self.guesses) - 1]
        return f"It was {self.answer.upper()}"

    def draw_stats(self, p):
        s = self.stats.s
        y = KY + 3 * 26 + 20
        p.text(KX, y, self.result(), "title")
        if self.practice:
            p.text(KX, y + 22, "Practice words don't count.", "small")
            p.text(KX, y + 40, "Tab gives another.", "small")
            return
        p.text(KX, y + 22, f"Played {s['played']}  Won {s['won']}", "small")
        p.text(KX, y + 40, f"Streak {self.stats.streak(self.today)}  Best {s['best']}", "small")
        # how many tries the wins took: a small bar for each of 1 to 6
        top, base = y + 46, kit.FOOT - 18
        most = max(s["tries"]) or 1
        for i, n in enumerate(s["tries"]):
            x = KX + i * 36
            h = round((base - top) * n / most)
            mine = self.won() and len(self.guesses) == i + 1
            if h:
                if mine:
                    p.d.rectangle((x, base - h, x + 22, base), fill=0)
                else:
                    p.checker((x, base - h, x + 23, base + 1))
                    p.d.rectangle((x, base - h, x + 22, base), outline=0)
            else:
                p.d.line((x, base, x + 22, base), fill=0)
            p.text(x + 11, base + 15, str(i + 1), "small", anchor="ms")
