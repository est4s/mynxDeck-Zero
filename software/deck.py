#!/usr/bin/env python3
"""The cyberdeck's shell: one screen, one keyboard, a stack of open apps.

Keys and finished background work arrive in one queue; after each batch the top
screen is drawn and only a changed picture is sent to the panel.
"""
import logging
import os
import queue
import signal
import subprocess
import sys
import threading
import time
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(HERE, "lib"))

import apps
import menu
import registry
import store
import ui
import wifi

CLEAN_EVERY, CLEAN_IDLE = 120, 4.0  # full refresh after this many updates, in a pause
SLEEP_AFTER = 120.0                 # panel to deep sleep between updates
STAND_BY_AFTER = 300.0
BOOT_HOLD = 2.0                     # extra time for the boot screen, once it is drawn
SYNC_EVERY, SYNC_RETRY = 3600.0, 300.0


class Deck:
    def __init__(self, panel, inbox, stop):
        self.panel, self.inbox, self.stop = panel, inbox, stop
        self.calendar, self.battery = store.Calendar(), store.Battery()
        self.settings = store.Settings()
        self.settings.forget("theme", "app.")  # from before fonts and the editable menu
        ui.use(self.settings.get("font", "courier"))
        self.apply_flip()
        self.apps = registry.load_all(registry.App(id, name, key, icon, opens, builtin=True)
                                      for id, name, key, icon, opens in apps.BUILTIN)
        self.menu = menu.Menu(self.apps)
        self.screens = [apps.Home(self)]
        self.clean = False  # a full refresh was asked for
        self.powering = False
        self.poked = False  # a redraw is already asked for
        self.syncing, self.next_sync = False, time.monotonic() + 20

    # apps and settings

    def launch(self, app):
        if app.error:
            self.open(apps.Message(self, app.name, f"This app file doesn't work: {app.error}. "
                                   "The log has the details."))
        else:
            self.open(app.open(self))

    def set_font(self, name):
        ui.use(name)
        self.settings.set("font", ui.face)
        self.clean = True

    def flipped(self):
        return self.settings.on("flip", os.environ.get("DECK_FLIP") == "1")

    def set_flip(self, on):
        self.settings.set("flip", on)
        self.apply_flip()
        self.clean = True

    def apply_flip(self):
        if hasattr(self.panel, "angle"):
            self.panel.angle = 270 if self.flipped() else 90

    # what apps use

    def open(self, screen):
        self.screens.append(screen)

    def close(self, screen=None):
        """Close the top screen, or the given one if it is still open."""
        screen = screen or self.screens[-1]
        if screen in self.screens[1:]:
            self.screens.remove(screen)
            screen.leave()

    def stand_by(self):
        if not isinstance(self.screens[-1], apps.StandBy):
            self.open(apps.StandBy(self))

    def status(self):
        return {"clock": f"{datetime.now():%H:%M}", "bars": wifi.bars(),
                "battery": self.battery.percent()}

    def redraw_soon(self):
        """Draw again soon; any thread may call it (an app's output arriving, say)."""
        if not self.poked:
            self.poked = True
            self.inbox.put(self._poked)

    def _poked(self):
        self.poked = False

    def background(self, job, done):
        """Run job() in a thread, then done(result, error) in the main loop."""
        def work():
            try:
                result, error = job(), None
            except Exception as e:
                logging.warning("%s: %s", type(e).__name__, e)
                result, error = None, e
            self.inbox.put(lambda: done(result, error))
        threading.Thread(target=work, daemon=True).start()

    def sync(self, show=False):
        """Fetch the online calendars, if there are any."""
        self.next_sync = time.monotonic() + SYNC_EVERY
        lines = [s.strip() for s in store.read(store.CALENDARS).splitlines()]
        if not any(s and not s.startswith("#") for s in lines):
            if show:
                self.open(apps.Message(self, "Calendar", "No online calendar yet. Put its "
                                       "secret iCal address in ~/deck/data/calendars.txt"))
            return
        if self.syncing:
            return
        self.syncing = True
        busy = apps.Busy(self, "Calendar", "Syncing…")
        if show:
            self.open(busy)

        def job():
            r = subprocess.run(["nice", sys.executable, os.path.join(store.HERE, "calsync.py")],
                               capture_output=True, text=True, timeout=300)
            if r.returncode and not r.stdout:
                logging.warning("calsync: %s", r.stderr[-2000:])
            return r.returncode == 0, (r.stdout.strip().splitlines() or ["failed"])[-1]

        def done(result, error):
            ok, text = result or (False, str(error))
            self.syncing = False
            if not ok:
                self.next_sync = time.monotonic() + SYNC_RETRY
            if busy in self.screens:
                self.close(busy)
                self.open(apps.Message(self, "Calendar", "Synced: " + text if ok
                                       else "Could not sync: " + text))
        self.background(job, done)

    def power(self, action):
        """Save, leave the goodbye picture on the glass, then shut down."""
        for screen in reversed(self.screens):
            screen.leave()
        self.battery.save(running=False)

        def failed():
            self.powering = False
            self.screens = [self.screens[0], apps.Message(
                self, "System", "Not allowed yet: run setup.sh once (see README)")]

        # Ask before drawing, so a refusal doesn't show "off" first.
        if not allowed(action):
            failed()
            return
        self.powering = True
        self.panel.show(apps.Off(self, action).draw(), full=True)
        self.panel.sleep()
        r = subprocess.run(["systemctl", "--no-ask-password", action], capture_output=True, text=True)
        if r.returncode:
            logging.warning("%s: %s", action, r.stderr.strip())
            failed()

    # main loop

    def handle(self, item):
        try:
            if callable(item):
                item()
            else:
                self.screens[-1].key(item)
        except Exception:
            logging.exception("in %s", type(self.screens[-1]).__name__)
            for screen in reversed(self.screens[1:]):
                try:
                    screen.leave()
                except Exception:
                    logging.exception("while closing")
            self.screens = [self.screens[0], apps.Message(
                self, "Oops", "Something went wrong. Your text was saved.")]

    def run(self):
        last_key, minute, drawn = time.monotonic(), None, time.monotonic()
        try:
            self.panel.show(apps.Boot(self).draw(), full=True)
            self.stop.wait(BOOT_HOLD)
        except Exception:
            logging.exception("boot screen")
        self.panel.show(self.screens[-1].draw(), full=True)
        logging.info("ready: font %s, menu %s", ui.face, [self.menu.name(i) for i in self.menu.root.items])
        try:
            while not self.stop.is_set():
                batch = []
                try:
                    batch.append(self.inbox.get(timeout=0.005 if self.panel.recent else 0.1))
                    while not self.inbox.empty():
                        batch.append(self.inbox.get_nowait())
                except queue.Empty:
                    pass
                for item in batch:
                    self.handle(item)
                if self.powering:  # the picture must stay; systemd stops us now
                    self.stop.wait()
                    break
                now = time.monotonic()
                if any(not callable(item) for item in batch):
                    last_key = now
                idle = now - last_key
                self.screens[-1].idle(idle)
                self.battery.count()
                if idle > STAND_BY_AFTER:
                    self.stand_by()
                    last_key = now  # an hour on stand-by is not idling again
                if now > self.next_sync:
                    self.sync()
                clock = datetime.now().strftime("%H:%M")
                every = self.screens[-1].every
                if batch or clock != minute or self.clean or (every and now - drawn >= every):
                    minute, drawn = clock, now
                    self.panel.show(self.screens[-1].draw(), full=self.clean)
                    self.clean = False
                elif self.panel.recent:
                    self.panel.strengthen()
                elif self.panel.updates >= CLEAN_EVERY and idle > CLEAN_IDLE and self.screens[-1].auto_clean:
                    self.panel.show(self.screens[-1].draw(), full=True)  # clears ghosting
                elif idle > SLEEP_AFTER:
                    self.panel.sleep()
        finally:
            if not self.powering:
                for screen in reversed(self.screens):
                    screen.leave()
                self.battery.save(running=False)


def allowed(action):
    """Ask the login manager whether we may power off or restart."""
    method = {"poweroff": "CanPowerOff", "reboot": "CanReboot"}[action]
    r = subprocess.run(["busctl", "call", "org.freedesktop.login1", "/org/freedesktop/login1",
                        "org.freedesktop.login1.Manager", method], capture_output=True, text=True)
    return '"yes"' in r.stdout


def main():
    from panel import Panel, read_keys
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    stop, inbox = threading.Event(), queue.Queue()
    for sig in (signal.SIGTERM, signal.SIGINT):
        signal.signal(sig, lambda *_: stop.set())
    threading.Thread(target=read_keys, args=(inbox, stop), daemon=True).start()
    panel = Panel()
    try:
        Deck(panel, inbox, stop).run()
    finally:
        panel.close()


if __name__ == "__main__":
    main()
