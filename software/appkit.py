"""What an app file needs from the deck, in one import. See APPS.md.

    import appkit as kit

    NAME = "Hello"          # shown on the home screen
    KEY = "h"               # its shortcut there (optional)
    ICON = "notes"          # a built-in icon's name, or 10 lines of 10 '#'/'.' blocks
    FOLDER = "Apps"         # the menu folder it first appears in ("" for the top level)

    class App(kit.Screen):
        def draw(self):
            p = kit.Page()
            p.header(NAME, self.deck.status(), ICON)
            p.text(kit.MARGIN, 60, "Hello!")
            p.footer("esc: back")
            return p.img
"""
import os
import sys

import store
import ui
from apps import (BACKSPACE, DELETE, DOWN, ENTER, ESC, FN_DOWN, FN_ESC, FN_LEFT, FN_RIGHT, FN_UP,
                  LEFT, RIGHT, TAB, UP, Busy, Confirm, Message, Prompt, Screen, char, fn_letter)
from ui import FOOT, H, HEAD, LIST_ROWS, MARGIN, ROW, W, Page

sys.path.append(os.path.join(store.HERE, "lib"))

read, write, app_data = store.read, store.write, store.app_data
