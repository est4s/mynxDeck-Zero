"""Wi-Fi through NetworkManager's nmcli. Every call can take seconds: run it
in the background. Needs the permissions from setup.sh."""
import os
import re
import subprocess

ENV = dict(os.environ, LC_ALL="C.UTF-8")


class WifiError(Exception):
    pass


def nmcli(*args, timeout=70):
    try:
        r = subprocess.run(["nmcli", *args], env=ENV, capture_output=True, text=True,
                           errors="replace", stdin=subprocess.DEVNULL, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise WifiError("No answer, try again") from None
    if r.returncode:
        raise WifiError(explain(r.stderr or r.stdout))
    return r.stdout


def explain(error):
    low = error.lower()
    if "not authorized" in low or "insufficient privileges" in low:
        return "Not allowed yet: run setup.sh once (see README)"
    if "secrets were required" in low or "802-11-wireless-security.psk" in low:
        return "Wrong password?"
    if "no network with ssid" in low or "could not be found" in low:
        return "Network not found"
    if "timeout" in low or "timed out" in low:
        return "The network didn't answer"
    return " ".join(error.split())[:120] or "Unknown error"


def fields(line, count):
    """Split nmcli's terse output, where colons inside values are escaped."""
    parts = re.split(r"(?<!\\):", line, maxsplit=count - 1)
    return [re.sub(r"\\(.)", r"\1", p) for p in parts]


def is_on():
    return nmcli("radio", "wifi").strip() == "enabled"


def turn(on):
    nmcli("radio", "wifi", "on" if on else "off")


def known():
    """{network name: profile uuid} of the saved networks."""
    found = {}
    for line in nmcli("-t", "-f", "UUID,TYPE", "con", "show").splitlines():
        uuid, kind = fields(line, 2)
        if kind == "802-11-wireless":
            # -g escapes colons too
            name = nmcli("-g", "802-11-wireless.ssid", "con", "show", uuid).rstrip("\n")
            found[re.sub(r"\\(.)", r"\1", name)] = uuid
    return found


def scan():
    """Networks as dicts: the connected one first, then by signal."""
    saved = known()
    try:
        out = nmcli("-t", "-f", "IN-USE,SIGNAL,SECURITY,SSID", "dev", "wifi", "list",
                    "--rescan", "yes")
    except WifiError:  # scanning again too soon is refused
        out = nmcli("-t", "-f", "IN-USE,SIGNAL,SECURITY,SSID", "dev", "wifi", "list",
                    "--rescan", "no")
    best = {}
    for line in out.splitlines():
        used, signal, security, name = fields(line, 4)
        if not name:
            continue
        net = {"name": name, "signal": int(signal or 0), "security": security,
               "used": used == "*", "uuid": saved.get(name)}
        old = best.get(name)
        if not old or (net["used"], net["signal"]) > (old["used"], old["signal"]):
            best[name] = net
    return sorted(best.values(), key=lambda n: (not n["used"], -n["signal"]))


def connect_known(uuid):
    nmcli("-w", "45", "con", "up", "uuid", uuid)


def connect_new(net, password):
    """Save the network and join it; forget it again if that fails."""
    security = []
    if password:
        sae = "WPA3" in net["security"] and "WPA2" not in net["security"]
        security = ["wifi-sec.key-mgmt", "sae" if sae else "wpa-psk", "wifi-sec.psk", password]
    out = nmcli("con", "add", "type", "wifi", "ifname", "wlan0", "con-name", net["name"],
                "autoconnect", "no", "ssid", net["name"], *security)
    uuid = re.search(r"[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}", out)[0]
    try:
        connect_known(uuid)
        nmcli("con", "modify", "uuid", uuid, "connection.autoconnect", "yes")
    except WifiError:
        forget(uuid)
        raise


def forget(uuid):
    nmcli("con", "delete", "uuid", uuid)


def bars():
    """Signal 0-4, or None when not connected. Cheap: no nmcli."""
    try:
        with open("/proc/net/wireless") as f:
            for line in f.readlines()[2:]:
                level = float(line.split()[3])
                with open("/sys/class/net/wlan0/operstate") as state:
                    if state.read().strip() != "up":
                        return None
                return 1 + (level > -80) + (level > -70) + (level > -60)
    except (OSError, ValueError, IndexError):
        pass
    return None
