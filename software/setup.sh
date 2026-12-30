#!/bin/sh
# Run once with: sudo sh ~/deck/setup.sh
# Lets this user, without a password: manage Wi-Fi, set the clock, power off and restart.
# Also makes power off really halt the Pi (see deck-poweroff.dts).
# Undo with: sudo rm /etc/polkit-1/rules.d/50-deck.rules /boot/firmware/overlays/deck-poweroff.dtbo
# and remove the dtoverlay=deck-poweroff line from /boot/firmware/config.txt
set -e
[ "$(id -u)" = 0 ] && [ -n "$SUDO_USER" ] || { echo "Run with: sudo sh $0"; exit 1; }
mkdir -p /etc/polkit-1/rules.d
cat > /etc/polkit-1/rules.d/50-deck.rules <<RULES
polkit.addRule(function(action, subject) {
    var allowed = [
        "org.freedesktop.NetworkManager.network-control",
        "org.freedesktop.NetworkManager.enable-disable-wifi",
        "org.freedesktop.NetworkManager.settings.modify.system",
        "org.freedesktop.NetworkManager.settings.modify.own",
        "org.freedesktop.NetworkManager.wifi.scan",
        "org.freedesktop.timedate1.set-time",
        "org.freedesktop.timedate1.set-ntp",
        "org.freedesktop.login1.power-off",
        "org.freedesktop.login1.power-off-multiple-sessions",
        "org.freedesktop.login1.reboot",
        "org.freedesktop.login1.reboot-multiple-sessions"
    ];
    if (subject.user == "$SUDO_USER" && allowed.indexOf(action.id) >= 0)
        return polkit.Result.YES;
});
RULES
chmod 644 /etc/polkit-1/rules.d/50-deck.rules
systemctl restart polkit

# Power off: without this overlay the kernel can't halt a Zero 2 W, and the watchdog
# restarts it a minute later.
HERE=$(dirname "$(readlink -f "$0")")
dtc -@ -q -I dts -O dtb -o /boot/firmware/overlays/deck-poweroff.dtbo "$HERE/deck-poweroff.dts"
if ! grep -q '^dtoverlay=deck-poweroff' /boot/firmware/config.txt; then
    printf '\n[all]\n# Lets the deck power off (see ~/deck/deck-poweroff.dts)\ndtoverlay=deck-poweroff\n' \
        >> /boot/firmware/config.txt
    echo "Restart the Pi once so that power off works."
fi
echo "Done: $SUDO_USER can manage Wi-Fi, the clock and power from the deck."
