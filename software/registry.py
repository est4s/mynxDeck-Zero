"""Which apps there are: the built-in ones, and app files found in

    ~/deck/plugins/   apps that come with the deck (Shell, Timer)
    ~/deck-apps/      your own; a file here wins over a same-named one above

An app file is NAME.py, or a folder NAME/ with app.py in it. See APPS.md.
"""
import importlib.util
import logging
import os
import sys
import traceback

import store

PLUGINS = os.path.join(store.HERE, "plugins")
USER_APPS = os.environ.get("DECK_APPS", os.path.join(store.HOME, "deck-apps"))


class App:
    """One app: what Home lists and opens."""

    def __init__(self, id, name, key="", icon=None, open=None, error="", builtin=False, folder=None):
        self.id, self.name, self.key, self.icon = id, name, key, icon
        self.open, self.error, self.builtin = open, error, builtin
        self.folder = folder  # where a new app goes in the menu (None: the top level)

    def __repr__(self):
        return f"<app {self.id}{' broken' if self.error else ''}>"


def find_files():
    """{id: path}; the user's folder after the deck's, so it wins."""
    found = {}
    for folder in (PLUGINS, USER_APPS):
        if not os.path.isdir(folder):
            continue
        for name in sorted(os.listdir(folder)):
            path = os.path.join(folder, name)
            if name.endswith(".py") and not name.startswith(("_", ".")):
                found[name[:-3]] = path
            elif os.path.isfile(os.path.join(path, "app.py")) and not name.startswith((".", "_")):
                found[name] = os.path.join(path, "app.py")
    return found


def load(id, path):
    """An App from a file. Errors don't stop the deck: the app is listed as broken."""
    try:
        spec = importlib.util.spec_from_file_location(f"deck_app_{id}", path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        if not hasattr(module, "App"):
            raise TypeError("it has no App class")
        return App(id, getattr(module, "NAME", id.replace("_", " ").title()),
                   str(getattr(module, "KEY", ""))[:1].lower(), getattr(module, "ICON", None),
                   module.App, folder=str(getattr(module, "FOLDER", "Apps")) or None)
    except Exception as e:
        logging.warning("app %s is broken:\n%s", id, traceback.format_exc())
        line = ""
        if isinstance(e, SyntaxError) and e.lineno:
            line = f", line {e.lineno}"
        return App(id, id.replace("_", " ").title(), error=f"{type(e).__name__}{line}: {e}", folder="Apps")


def load_all(builtin):
    """The built-in apps, then the app files; a taken shortcut key is dropped."""
    apps = list(builtin)
    names = {a.id for a in apps}
    for id, path in find_files().items():
        if id in names:
            logging.warning("app %s: the name is taken by a built-in app", id)
            continue
        apps.insert(len(apps) - 1, load(id, path))  # System stays last
    taken = set()
    for a in apps:
        if a.key in taken or not a.key.isalnum():
            a.key = ""
        taken.add(a.key)
    return apps
