"""The home screen's menu: apps and folders, kept in data/menu.txt.

The file has one entry per line; two spaces of indent put an entry in the folder
above it:

    notes
    folder: Games
      blocks
      letters
    system

An entry is an app's id or "folder: NAME". System is always there, last at the top
level, and can't be moved, renamed or deleted. Every app is in the menu once: one
that's missing (a new app file, say) goes into the folder its file names with
FOLDER (made if needed), or at the top for the built-in ones. Wi-Fi lives in System.
"""
import os

import store

PATH = os.path.join(store.DATA, "menu.txt")
HEADER = ("# The home screen's menu. Change it from the home screen (Tab), or here while the\n"
          "# deck is stopped. Indent two spaces to put an entry in the folder above it.\n")
SYSTEM = "system"
NOT_IN_MENU = {"wifi"}  # opened from System


class Folder:
    def __init__(self, name, items=None):
        self.name, self.items = name, items if items is not None else []

    def __repr__(self):
        return f"<folder {self.name} {self.items}>"


def parse(text):
    root = Folder("Home")
    stack = [root]   # stack[d] holds the entries at depth d
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        depth = min((len(line) - len(line.lstrip(" "))) // 2, len(stack) - 1)
        del stack[depth + 1:]
        entry = line.strip()
        if entry.lower().startswith("folder:"):
            folder = Folder(entry.split(":", 1)[1].strip() or "Folder")
            stack[depth].items.append(folder)
            stack.append(folder)
        else:
            stack[depth].items.append(entry.lower())
    return root


def dump(folder, depth=0):
    out = []
    for item in folder.items:
        if isinstance(item, Folder):
            out.append("  " * depth + f"folder: {item.name}\n")
            out += dump(item, depth + 1)
        else:
            out.append("  " * depth + item + "\n")
    return out


class Menu:
    def __init__(self, apps, path=PATH):
        self.apps = {a.id: a for a in apps}
        self.path = path
        text = store.read(path)
        self.root = parse(text)
        self.tidy(list(apps))
        if not text or dump(self.root) != dump(parse(text)):
            self.save()

    def tidy(self, apps):
        """Drop unknown and repeated entries, then add the apps that are missing."""
        seen = set()

        def keep(folder, top):
            items = []
            for item in folder.items:
                if isinstance(item, Folder):
                    keep(item, False)
                    items.append(item)
                elif item in self.apps and item not in seen and item not in NOT_IN_MENU \
                        and (item != SYSTEM or top):
                    seen.add(item)
                    items.append(item)
            folder.items = [i for i in items if i != SYSTEM]
        keep(self.root, True)
        # the built-in apps first, then the Apps folder, then any other folders
        order = lambda a: 0 if not getattr(a, "folder", None) else 1 if a.folder.lower() == "apps" else 2
        for app in sorted(apps, key=order):
            if app.id in seen or app.id in NOT_IN_MENU or app.id == SYSTEM:
                continue
            target = self.root
            if getattr(app, "folder", None):
                target = next((f for f in self.root.items if isinstance(f, Folder)
                               and f.name.lower() == app.folder.lower()), None)
                if target is None:
                    target = Folder(app.folder)
                    self.root.items.append(target)
            target.items.append(app.id)
        self.root.items.append(SYSTEM)

    def save(self):
        store.write(self.path, HEADER + "".join(dump(self.root)))

    # finding and changing

    def where(self, item, folder=None):
        """The folder holding item, or None."""
        folder = folder or self.root
        for i in folder.items:
            if i is item or (not isinstance(i, Folder) and i == item):
                return folder
            if isinstance(i, Folder):
                found = self.where(item, i)
                if found:
                    return found
        return None

    def inside(self, folder, item):
        """True if folder is item itself, or somewhere inside it."""
        if folder is item:
            return True
        return isinstance(item, Folder) and any(self.inside(folder, i) for i in item.items)

    def fixed(self, item):
        return item == SYSTEM

    def move(self, folder, at, step):
        """Move folder.items[at] one place up or down. Returns its new index, or None at
        an end of the folder (the home screen then takes it out with move_out)."""
        items = self.items_movable(folder)
        to = at + step
        if not 0 <= to < len(items):
            return None
        folder.items[at], folder.items[to] = folder.items[to], folder.items[at]
        self.save()
        return to

    def items_movable(self, folder):
        """The places an item may take: never past System."""
        return folder.items[:-1] if folder is self.root else folder.items

    def move_out(self, folder, at, parent, step):
        """Take folder.items[at] out into parent, just before (step < 0) or after the folder."""
        item = folder.items.pop(at)
        place = parent.items.index(folder) + (0 if step < 0 else 1)
        parent.items.insert(place, item)
        self.save()
        return place

    def put(self, item, folder, at):
        """Move item from wherever it is to folder, at index `at` (before System at the top)."""
        old = self.where(item)
        index = old.items.index(item)
        old.items.pop(index)
        if old is folder and index < at:
            at -= 1
        at = min(at, len(self.items_movable(folder)))
        folder.items.insert(at, item)
        self.save()
        return at

    def new_folder(self, folder, at, name):
        new = Folder(name.strip())
        at = min(at, len(self.items_movable(folder)))
        folder.items.insert(at, new)
        self.save()
        return at

    def remove_folder(self, folder, at):
        """Delete folder.items[at]; what was in it takes its place."""
        gone = folder.items[at]
        folder.items[at:at + 1] = gone.items
        self.save()

    # what the home screen shows

    def name(self, item):
        if isinstance(item, Folder):
            return item.name
        return self.apps[item].name

    def keys(self, items):
        """The shortcut letter of each item in one list; '' where none is free."""
        taken, keys = set(), []
        apps = {self.apps[i].key for i in items if not isinstance(i, Folder)}  # apps keep theirs
        for item in items:
            key = ""
            if isinstance(item, Folder):
                for c in item.name.lower():
                    if c.isalnum() and c not in taken and c not in apps:
                        key = c
                        break
            else:
                key = self.apps[item].key
                if key in taken:
                    key = ""
            taken.add(key)
            keys.append(key)
        return keys
