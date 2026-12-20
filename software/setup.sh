#!/bin/sh
# Run once with: sudo sh ~/deck/setup.sh
# Lets this user, without a password: manage Wi-Fi, power off and restart.
# Undo with: sudo rm /etc/polkit-1/rules.d/50-deck.rules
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
echo "Done: $SUDO_USER can manage Wi-Fi and power from the deck."
