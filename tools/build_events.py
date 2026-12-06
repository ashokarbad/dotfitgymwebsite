#!/usr/bin/env python3
"""Build the 'Upcoming' event pill (also run by build_activities.py) in the home page hero from
content/events.json (DOTFIT:EVENT-PILL block in index.html).

Every event is written into the page, hidden; dotfit.js shows the next one
that hasn't finished yet (Pune date) and keeps its countdown current, so a
past event never stays on the site even if nobody rebuilds. Safe to re-run."""
import datetime, json, os
from _blocks import CONTENT, esc, put, wa_msg, wa_attr

ARROW = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
WA = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15L2 22l5.2-1.4A10 10 0 1 0 12 2zm0 18.2'
      'a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-3-.2-.3A8.2 8.2 0 1 1 12 20.2z"/></svg>')

ICONS = {
    "cricket": '<path d="M20.5 3.5 17.8 6.2"/><path d="M15.6 4.4l4 4-9.9 9.9a2 2 0 0 1-2.8 0l-1.2-1.2a2 2 0 0 1 0-2.8z"/><circle cx="17.5" cy="17.5" r="2.6"/><path d="M15.9 19.3a2.6 2.6 0 0 0 3.4-3.4" opacity=".6"/>',
    "trek": '<path d="M3 20 9.5 8l4 7 2.5-4L21 20z"/><path d="m7.6 11.5 1.9 1.6 1.7-1.3"/>',
    "trophy": '<path d="M8 4h8v5a4 4 0 0 1-8 0z"/><path d="M8 6H5a3 3 0 0 0 3 4M16 6h3a3 3 0 0 1-3 4M12 13v4M8.5 20h7M10 17h4"/>',
    "people": '<circle cx="9" cy="7" r="3"/><circle cx="17" cy="8" r="2.2"/><path d="M3 20v-1.5A4.5 4.5 0 0 1 7.5 14h3A4.5 4.5 0 0 1 15 18.5V20M17 13.5a3.5 3.5 0 0 1 3.5 3.5V20"/>',
}

def icon(name, cls="ico"):
    return '<svg class="%s" viewBox="0 0 24 24" aria-hidden="true">%s</svg>' % (cls, ICONS[name]) if name in ICONS else ""

def d(s):
    return datetime.date.fromisoformat(s)

def nth(n):
    return "%d%s" % (n, "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th"))

def day(x, weekday=True, month=True, year=False):
    """Sat 5th Dec (2026)"""
    return " ".join(([x.strftime("%a")] if weekday else []) + [nth(x.day)] + ([x.strftime("%b")] if month else [])
                    + ([str(x.year)] if year else []))

def when(e):
    """Sat 5th Dec 2026 for past events; upcoming ones drop the year (Sun 20th Dec)."""
    a, z = d(e["start"]), d(e.get("end") or e["start"])
    yr = z < datetime.date.today()
    if a == z:
        s = day(a, year=yr)
    elif a.month == z.month:
        s = "%s – %s" % (day(a, month=False), day(z, year=yr))
    else:
        s = "%s – %s" % (day(a, year=yr and a.year != z.year), day(z, year=yr))
    return s + (" · " + e["time"] if e.get("time") else "")

def event(e, i):
    """The pill is a plain link straight to the event on its activity page.
    tbc events show 'Coming soon' instead of the date and countdown."""
    a = d(e["start"])
    if e.get("tbc"):
        return (
            '<div class="evp" data-event data-tbc data-start="%(start)s" data-end="%(end)s" hidden>'
            '<a class="evp__pill" href="%(link)s">'
            '<span class="evp__dot" aria-hidden="true"></span>'
            '<span class="evp__up">Upcoming</span>'
            '%(icon)s<b class="evp__name">%(short)s</b>'
            '<span class="evp__count">Coming soon</span>%(arrow)s</a>'
            '</div>' % dict(
                start=esc(e["start"]), end=esc(e.get("end") or e["start"]),
                short=esc(e.get("short") or e["name"]), arrow=ARROW,
                icon=icon(e.get("_icon"), "evp__ico"), link=esc(e.get("link") or "activities.html")))
    return (
        '<div class="evp" data-event data-start="%(start)s" data-end="%(end)s" hidden>'
        '<a class="evp__pill" href="%(link)s">'
        '<span class="evp__dot" aria-hidden="true"></span>'
        '<span class="evp__up">Upcoming</span>'
        '%(icon)s<b class="evp__name">%(short)s</b>'
        '<span class="evp__date">%(date)s</span>'
        '<span class="evp__count" data-event-count></span>%(arrow)s</a>'
        '</div>' % dict(
            start=esc(e["start"]), end=esc(e.get("end") or e["start"]),
            short=esc(e.get("short") or e["name"]), date=esc(day(a, weekday=False)), arrow=ARROW,
            name=esc(e["name"]), when=esc(when(e)), icon=icon(e.get("_icon"), "evp__ico"),
            link=esc(e.get("link") or "activities.html")))

def main():
    with open(os.path.join(CONTENT, "events.json"), encoding="utf-8") as fh:
        events = json.load(fh)["events"]
    with open(os.path.join(CONTENT, "activities.json"), encoding="utf-8") as fh:
        acts = json.load(fh)["activities"]
    pages = {a["id"]: a["page"] for a in acts}
    icons = {a["id"]: a.get("icon") for a in acts}
    for e in events:   # the pill links to the event on its own activity page
        e.setdefault("link", pages.get(e.get("activity"), "activities.html") + "#ev-" + e["id"])
        e["_icon"] = icons.get(e.get("activity"))
    events.sort(key=lambda e: e["start"])
    today = datetime.date.today()
    soon = [e for e in events if d(e.get("end") or e["start"]) >= today]   # past ones never come back
    put("index.html", "EVENT-PILL", "\n".join(event(e, i) for i, e in enumerate(soon)))
    live = [e["name"] for e in events if d(e.get("end") or e["start"]) >= today]
    print("  events  %d in file, upcoming: %s" % (len(events), ", ".join(live) or "none (pill hidden)"))
    for e in events:
        if e.get("sample"):
            print("  note: '%s' is a sample event - replace with real details" % e["name"])

if __name__ == "__main__":
    main()
