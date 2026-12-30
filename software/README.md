# Deck

The cyberdeck's small "operating system": a shell with apps on top of Raspberry Pi OS,
for the WeAct 3.7" e-paper and the M5Stack CardKB. Runs on the Pi from `~/deck` as the user service `deck`.

## Install or update

To set up a new deck, follow the [build guide](../docs/BUILD.md#4-install-the-software-and-test): it
installs the packages below on the Pi, downloads this folder from GitHub, runs `setup.sh` and
starts the deck at boot.

To copy your own changes over from a PC instead, from this folder (Git Bash):

    tar cz --exclude=__pycache__ . | ssh <user>@raspi.local 'mkdir -p ~/deck && cd ~/deck && tar xz && sh install.sh'

Once, on the Pi, so the deck may manage Wi-Fi, set the clock and power off without a password
(run it again after an update that changes `setup.sh`):

    sudo sh ~/deck/setup.sh

It also installs a small device tree overlay, `deck-poweroff.dts`, so that power off really halts
the Pi. Restart the Pi once after the first run. For the deck to start at boot without a login, also
run `sudo loginctl enable-linger $USER` once.

Not in this folder: `~/deck/lib`, the pip packages `segno`, `recurring-ical-events` and `pyte`
(pure Python; `python3 -m pip install --target ~/deck/lib ...` on the Pi, or `--target lib` on any
computer and copy the folder over). `python3-dateutil`, `python3-pil`, `python3-smbus2`,
`python3-spidev` and `python3-lgpio` come from the system (`apt`), and `setup.sh` needs
`device-tree-compiler`. The fonts are in `fonts/`, each with its licence (SIL OFL 1.1).

## The menu

The home screen's menu starts as Notes, Journal, Calendar, To-do, the folders Apps (Shell,
Timer) and Games (Letters, Blocks, Star Guard), and System, which holds Wi-Fi, Settings, the battery,
Clean the screen (a full refresh), Restart (the Pi) and Power off.

**Tab** on the home screen edits the menu, like a file manager:

| Key | Does |
|---|---|
| Fn+Up/Down | move the item; at the top or bottom of a folder, out of it |
| x, then v | cut the item, then paste it after the one chosen (open a folder first to put it inside) |
| n | new folder |
| r | rename a folder |
| Backspace | delete a folder; what was in it goes where the folder was |
| Tab or Esc | done |

System stays last and can't be moved, renamed or changed. Items can be moved but not deleted.
The menu is kept in `~/deck/data/menu.txt`, which can be edited by hand while the deck is stopped.
New app files appear in the Apps folder (see [APPS.md](APPS.md) for your own).

## Settings

System > Settings chooses the font (Courier Prime or JetBrains Mono) and turns the picture
upside down. These choices are kept in `~/deck/data/settings.txt`, which can also be edited by hand.

It also has the clock. With "Automatic time" on, the Pi takes the time from the internet. "Date and
time" sets it by hand (`2026-12-30 14:05`, or only `14:05`); if automatic time is on, the internet
corrects it at the next connection. The Pi has no clock chip, so without internet the time must be
set again after the power was off. The time zone is the Pi's own: `sudo raspi-config` changes it.

## Online calendar

Put a secret iCal address on its own line in `~/deck/data/calendars.txt` on the Pi.
In Google Calendar: Settings, your calendar, "Secret address in iCal format". Read-only, synced hourly.
Anyone with that address can read the calendar, so treat it like a password.

## Keys

| Where | Keys |
|---|---|
| Everywhere | Esc back (on the home screen: stand-by clock) |
| Home | arrows + Enter, or the letter beside the item; Left/Esc leaves a folder; Tab edits the menu |
| Writing | arrows, Fn+Up/Down page, Fn+Left/Right line start/end, Shift+Backspace delete forward |
| Accents | Fn + a q o u s g i c e = ä å ö ü ş ğ ı ç é |
| Notes list | type to search, Tab = QR code for your phone, Backspace deletes (to `~/notes/.trash`) |
| Calendar | arrows day/week, `,` `.` month, t today, n new, Enter day, j journal, s sync |
| Shell | Fn + a letter = Ctrl + it (Fn+C stops a command), Esc goes to the program, Fn+Esc leaves (the shell keeps running), Up/Down bring back earlier commands, Fn+Up/Down scroll, `exit` ends it |
| Timer | Up/Down minutes, Enter start/pause, Backspace reset |
| Letters | type a five-letter word, Enter guesses; black = right place, grey frame = elsewhere, no tile = not in it; Tab = practice word when done |
| Blocks | Left/Right move, Up turn (z the other way), Down one row, Space/Enter drop, Tab pause, Esc leaves (the game is kept) |
| Star Guard | Left/Right move, Space or Up fires, Tab pause, Esc leaves (the game is kept); after a hit or a cleared wave, Enter goes on |

## Files on the Pi

`~/notes/*.txt` (journal days are `journal-DATE.txt`), and in `~/deck/data`: `events.txt`, `todo.txt`,
`calendars.txt`, `battery.json`, `settings.txt`, `menu.txt`, and `apps/` for app files' data. Plain text;
safe to edit while the deck is stopped.

## Battery

The X306 can't report its charge, so the percentage is an estimate from running time:
System > "Battery is charged now" after charging, and set the battery life there. If the power
ran out, the System screen shows after how long, and Enter on "Battery life" uses that.

## Test

On the Pi: `python3 ~/deck/tests/test_deck.py`. With `systemctl --user stop deck` first,
add `--panel` to run it on the real screen.
Log: `journalctl _SYSTEMD_USER_UNIT=deck.service`.
