"""Fetch the calendars in data/calendars.txt and write data/synced.json.

Run as its own process by the deck, so the calendar libraries only use memory
while syncing. The last printed line is the result.
calendars.txt has one iCal address per line; lines starting with # are skipped.
"""
import json
import os
import sys
import urllib.request
from datetime import date, datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.append(os.path.join(HERE, "lib"))

import store

BEFORE, AFTER = timedelta(days=62), timedelta(days=400)


def addresses():
    lines = (s.strip() for s in store.read(store.CALENDARS).splitlines())
    return [s for s in lines if s and not s.startswith("#")]


def days(event):
    """(day, time) for each day an event covers; time is '' for all-day parts."""
    start = event["DTSTART"].dt
    end = event["DTEND"].dt if "DTEND" in event else None
    if end is None and "DURATION" in event:
        end = start + event["DURATION"].dt
    if not isinstance(start, datetime):
        last = end - timedelta(days=1) if end and end > start else start
        at = ""
    else:
        local = start.astimezone()  # times without a zone count as local
        last = (end.astimezone() - timedelta(seconds=1)).date() if end and end > start else local.date()
        start, at = local.date(), f"{local:%H:%M}"
    day = start
    while day <= last:
        yield day, at
        day, at = day + timedelta(days=1), ""


def main():
    import icalendar
    import recurring_ical_events
    first, last = date.today() - BEFORE, date.today() + AFTER
    events = set()
    for n, url in enumerate(addresses(), 1):
        # The address is a secret, so errors name only its line.
        try:
            if url.startswith("webcal://"):
                url = "https://" + url[9:]
            if not url.startswith(("https://", "http://", "file://")):
                raise ValueError("not a web address")
            request = urllib.request.Request(url, headers={"User-Agent": "calendar"})
            with urllib.request.urlopen(request, timeout=30) as r:
                calendar = icalendar.Calendar.from_ical(r.read())
            for event in recurring_ical_events.of(calendar).between(first, last):
                if str(event.get("STATUS", "")).upper() == "CANCELLED":
                    continue
                title = " ".join(str(event.get("SUMMARY", "(no title)")).split())
                for day, at in days(event):
                    if first <= day <= last:
                        events.add((day.isoformat(), at, title))
        except Exception as e:
            reason = getattr(e, "code", None) or type(e).__name__
            print(f"calendar {n}: {reason}")
            return 1  # keep what was synced before
    store.write(store.SYNCED, json.dumps({
        "at": f"{datetime.now():%Y-%m-%d %H:%M}",
        "events": [{"day": d, "time": t, "title": s} for d, t, s in sorted(events)]}))
    print(f"{len(events)} events")
    return 0


if __name__ == "__main__":
    sys.exit(main())
