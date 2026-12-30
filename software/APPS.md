# Making an app for the deck

An app is one Python file. Put it in `~/deck-apps/` on the Pi and restart the deck
(`systemctl --user restart deck`, or System > Restart, which restarts the whole Pi). It then appears in the home screen's
menu, in the Apps folder (or the folder its `FOLDER` names), and can be moved from there.

A bigger app can be a folder instead: `~/deck-apps/NAME/app.py`, with its other files beside it.

`~/deck/plugins/` holds the apps that come with the deck: Shell, Timer, and the games Letters, Blocks and Star Guard.
`plugins/timer.py` is a short, complete example to copy from. The games, `plugins/letters/`,
`plugins/blocks.py` and `plugins/starguard.py`, are bigger ones.

## The smallest app

```python
# ~/deck-apps/hello.py
import appkit as kit

NAME = "Hello"     # shown on the home screen; the file name is used if left out
KEY = "h"          # its shortcut on the home screen (optional; a taken key is dropped)
ICON = "notes"     # optional, see Icons
FOLDER = "Apps"    # the menu folder it first appears in; "" for the top level (optional)

class App(kit.Screen):
    def __init__(self, deck):
        super().__init__(deck)
        self.count = 0

    def draw(self):
        p = kit.Page()
        p.header(NAME, self.deck.status(), ICON)
        p.text(kit.MARGIN, 80, f"Pressed {self.count} times", "title")
        p.footer("enter: count  esc: back")
        return p.img

    def key(self, key):
        if key == kit.ESC:
            self.deck.close()
        elif key == kit.ENTER:
            self.count += 1
```

The deck makes one `App` each time the app is opened, and draws it after every key.

## A screen

- `draw()` returns the picture: a 416 x 240 black and white `PIL` image. Make it with
  `kit.Page()`: `p.img` is the image and `p.d` an `ImageDraw` for anything else
  (0 is black, 1 is white).
- `key(key)` gets each key as a number. Compare with `kit.ENTER`, `kit.ESC`, `kit.BACKSPACE`,
  `kit.TAB`, `kit.DELETE`, `kit.UP`, `kit.DOWN`, `kit.LEFT`, `kit.RIGHT`, `kit.FN_UP`,
  `kit.FN_DOWN`, `kit.FN_LEFT`, `kit.FN_RIGHT`, `kit.FN_ESC`. `kit.char(key)` is the character
  typed (or `""`), and `kit.fn_letter(key)` is the letter pressed with Fn.
- `idle(seconds)` is called often with the time since the last key: save work here.
- `leave()` is called when the screen closes, and when the deck stops.
- `every = 1` (seconds) redraws the screen that often while it is on top, for clocks and
  timers. Leave it `None` otherwise: each redraw is an e-paper update.
- Fast updates leave a faint trace behind, so after many of them the deck does a full
  refresh (2 to 3 s, the screen flashes) in the next pause of a few seconds. A game can set
  `auto_clean = False` while it is played, and ask for one at a good moment instead with
  `self.deck.clean = True`. `plugins/blocks.py` does both. A fast update takes about 0.2 s,
  so `every` much below 0.3 doesn't help.

## Drawing so that the font setting works

System > Settings chooses the font: Courier Prime or JetBrains Mono. Name fonts by role and
use the Page's parts, and your app follows it. Both fonts are 0.6 em wide, so a layout that
fits one fits the other.

| Page | What it draws |
|---|---|
| `p.header(title, self.deck.status(), icon)` | the black title bar with clock, Wi-Fi and battery |
| `p.footer(left, right="")` | the hint line at the bottom |
| `p.row(i, text, right="", selected=False)` | list row `i` under the header (`kit.LIST_ROWS` fit) |
| `p.text(x, y, text, role, fill=0, anchor="ls", width=None)` | text; `width` shortens it with … |
| `p.paragraph(x, y, text, width, role, lines)` | wrapped text |
| `p.label(x, y, text)` | a section heading |
| `p.rule(x0, y, x1)` | a dividing line |
| `p.card(box)` | a box with a white inside |
| `p.icon(icon, x, y, fill)` | a 20 x 20 icon |

Font roles: `text` (20 px, for writing), `row`, `small` (hints), `title`, `subhead`, `head`,
`label`, `name`, `big`, `clock`, `huge` (the stand-by clock), `term` (8 px wide cells,
always JetBrains Mono).

Sizes: `kit.W`, `kit.H` (416, 240), `kit.MARGIN` (8), `kit.HEAD` (header height),
`kit.FOOT` (footer line), `kit.ROW` (row height).

## Icons

`ICON` is the name of a built-in icon (`notes`, `journal`, `calendar`, `todo`, `wifi`,
`system`, `folder`, `settings`, `power`), or your own as 10 lines of 10 characters, `#` for a block:

```python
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
```

## What the deck offers

- `self.deck.close()`: close this screen. `self.deck.open(screen)`: show another on top.
- Ready-made screens: `kit.Message(deck, title, text)`, `kit.Confirm(deck, title, text, action, "delete")`,
  `kit.Prompt(deck, title, label, action)` (one line of typing, given to `action`),
  `kit.Busy(deck, title, text)`.
- `self.deck.background(job, done)`: runs `job()` in a thread, then `done(result, error)` in
  the main loop. Use it for anything slow, such as the network, so keys keep working.
- `self.deck.redraw_soon()`: draw again; safe to call from any thread.
- `self.deck.calendar`, `self.deck.battery`, `self.deck.settings`: the deck's own data.
- `kit.app_data("hello")`: a folder for the app's files, `~/deck/data/apps/hello`.
  `kit.read(path)` and `kit.write(path, text)` read and safely replace text files.
- Pure-Python libraries can go in `~/deck/lib`, which is on the import path.

## When something is wrong

An app that fails to load stays in the menu with a `!` beside it; opening it shows the error. An error while the app runs closes it with "Something went
wrong". Either way the full error is in the log:

    journalctl _SYSTEMD_USER_UNIT=deck.service -e

Apps run inside the deck, as your user, with everything that user may do. Only install app
files you trust.
