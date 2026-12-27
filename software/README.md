# Deck

The cyberdeck's small "operating system": a shell with apps on top of Raspberry Pi OS,
for the WeAct 3.7" e-paper and the M5Stack CardKB. Runs on the Pi from `~/deck` as the user service `deck`.

## Install or update

From this folder, on the PC (Git Bash):

    tar cz --exclude=__pycache__ . | ssh est4s@raspi.local 'mkdir -p ~/deck && cd ~/deck && tar xz && sh install.sh'

Once, on the Pi, so the deck may manage Wi-Fi and power off without a password:

    sudo sh ~/deck/setup.sh

Not in this folder: `~/deck/lib`, the pip packages `segno`, `recurring-ical-events` and `pyte`
(pure Python; `pip install --target lib ...` on any computer, then copy the folder over).
`python3-dateutil`, `python3-pil`, `python3-smbus2`, `python3-spidev` and `python3-lgpio` come
from the system. The fonts are in `fonts/`, each with its licence (SIL OFL 1.1).

## Themes, settings and apps

System > Settings switches the theme (Classic, or Pixel in mynx's style), turns the picture
upside down, and turns apps on and off; an app that is off is left off the home screen.
The choices are kept in `~/deck/data/settings.txt`, which can also be edited by hand.

Two games come on: Letters (a word a day) and Blocks. Shell and Timer are off at first. Your own apps go in `~/deck-apps/`: see [APPS.md](APPS.md).

## Online calendar

Put a secret iCal address on its own line in `~/deck/data/calendars.txt` on the Pi.
In Google Calendar: Settings, your calendar, "Secret address in iCal format". Read-only, synced hourly.
Anyone with that address can read the calendar, so treat it like a password.

## Keys

| Where | Keys |
|---|---|
| Everywhere | Esc back (on the home screen: stand-by clock) |
| Home | arrows + Enter, or the letter beside the app |
| Writing | arrows, Fn+Up/Down page, Fn+Left/Right line start/end, Shift+Backspace delete forward |
| Accents | Fn + a q o u s g i c e = ä å ö ü ş ğ ı ç é |
| Notes list | type to search, Tab = QR code for your phone, Backspace deletes (to `~/notes/.trash`) |
| Calendar | arrows day/week, `,` `.` month, t today, n new, Enter day, j journal, s sync |
| Shell | Fn + a letter = Ctrl + it (Fn+C stops a command), Esc goes to the program, Fn+Esc leaves (the shell keeps running), Fn+Up/Down scroll back, `exit` ends it |
| Timer | Up/Down minutes, Enter start/pause, Backspace reset |
| Letters | type a five-letter word, Enter guesses; black = right place, grey frame = elsewhere, no tile = not in it; Tab = practice word when done |
| Blocks | Left/Right move, Up turn (z the other way), Down one row, Space/Enter drop, Tab pause, Esc leaves (the game is kept) |

## Files on the Pi

`~/notes/*.txt` (journal days are `journal-DATE.txt`), and in `~/deck/data`: `events.txt`, `todo.txt`,
`calendars.txt`, `battery.json`, `settings.txt`, and `apps/` for app files' data. Plain text;
safe to edit while the deck is stopped.

## Battery

The X306 can't report its charge, so the percentage is an estimate from running time:
System > "Battery is charged now" after charging, and set the battery life there. If the power
ran out, the System screen shows after how long, and Enter on "Battery life" uses that.

## Test

On the Pi: `python3 ~/deck/tests/test_deck.py`. With `systemctl --user stop deck` first,
add `--panel` to run it on the real screen.
Log: `journalctl _SYSTEMD_USER_UNIT=deck.service`.
