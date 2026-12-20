#!/bin/sh
# Run on the Pi from ~/deck: installs and (re)starts the deck for this user.
set -e
mkdir -p ~/.config/systemd/user ~/notes ~/deck/data
if [ ! -f ~/deck/data/calendars.txt ]; then
    printf '# One secret iCal address per line.\n' > ~/deck/data/calendars.txt
    chmod 600 ~/deck/data/calendars.txt
fi
cp ~/deck/deck.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable deck
systemctl --user restart deck
