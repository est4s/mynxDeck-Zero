"""The Pi's clock through timedatectl. Calls can take seconds: run them in the
background. Changing anything needs the permissions from setup.sh.

The Pi has no clock chip: without internet it loses time while it is off.
"""
import os
import re
import subprocess
import time
from datetime import datetime

ENV = dict(os.environ, LC_ALL="C.UTF-8")


class ClockError(Exception):
    pass


def timedatectl(*args):
    try:
        r = subprocess.run(["timedatectl", "--no-ask-password", *args], env=ENV, capture_output=True,
                           text=True, stdin=subprocess.DEVNULL, timeout=30)
    except subprocess.TimeoutExpired:
        raise ClockError("No answer, try again") from None
    if r.returncode:
        raise ClockError(explain(r.stderr or r.stdout))
    return r.stdout


def explain(error):
    low = error.lower()
    if "authentication" in low or "access denied" in low or "not authorized" in low:
        return "Not allowed yet: run setup.sh once (see README)"
    return " ".join(error.split())[:120] or "Unknown error"


def is_auto():
    return timedatectl("show", "-p", "NTP", "--value").strip() == "yes"


def set_auto(on):
    timedatectl("set-ntp", "true" if on else "false")


def set_time(when):
    """Set the clock. Automatic time stays on if it was: the internet corrects it later."""
    auto = is_auto()
    started = time.monotonic()
    if auto:
        set_auto(False)  # the clock can't be set while it is on
    try:
        for tries_left in range(9, -1, -1):
            now = when.timestamp() + time.monotonic() - started
            try:
                timedatectl("set-time", f"{datetime.fromtimestamp(now):%Y-%m-%d %H:%M:%S}")
                return
            except ClockError as e:  # turning automatic time off takes a moment
                low = str(e).lower()
                if not tries_left or not ("synchronization is enabled" in low or "not finished" in low):
                    raise
            time.sleep(0.5)
    finally:
        if auto:
            set_auto(True)


def parse(text, now):
    """'14:05' (today) or '2026-12-30 14:05' as a datetime, or None. Dots work too."""
    m = re.fullmatch(r"(?:(\d{4})[-./](\d{1,2})[-./](\d{1,2})\s+)?(\d{1,2})[:.](\d{2})", text.strip())
    if not m:
        return None
    y, mo, d, h, mi = m.groups()
    try:
        when = datetime(int(y or now.year), int(mo or now.month), int(d or now.day), int(h), int(mi))
    except ValueError:
        return None
    return when if 2024 <= when.year < 2038 else None
