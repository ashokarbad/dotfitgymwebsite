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

def d(s):
    return datetime.date.fromisoformat(s)

def when(e):
    a, z = d(e["start"]), d(e.get("end") or e["start"])
    if a == z:
        s = a.strftime("%a %-d %b")
    elif a.month == z.month:
        s = "%s – %s" % (a.strftime("%a %-d"), z.strftime("%a %-d %b"))
    else:
        s = "%s – %s" % (a.strftime("%a %-d %b"), z.strftime("%a %-d %b"))
    return s + (" · " + e["time"] if e.get("time") else "")

def event(e, i):
    a = d(e["start"])
    msg = wa_msg("I'd like to register for *%s* (%s)." % (e["name"], when(e)),
                 asks=["How to register and the last date", "Team or player format", "Entry fee, if any",
                       "Whether non-members can join"])
    facts = "".join('<li>%s</li>' % esc(f) for f in e.get("facts", [])[:4])
    venue = '<p class="evp__venue">%s</p>' % esc(e["venue"]) if e.get("venue") else ""
    sample = ('<p class="evp__sample">Sample event: dates and details to be confirmed.</p>' if e.get("sample") else "")
    pid = "evp-" + esc(e["id"])
    return (
        '<div class="evp" data-event data-start="%(start)s" data-end="%(end)s" hidden>'
        '<button type="button" class="evp__pill" aria-expanded="false" aria-controls="%(pid)s">'
        '<span class="evp__dot" aria-hidden="true"></span>'
        '<span class="evp__up">Upcoming</span>'
        '<b class="evp__name">%(short)s</b>'
        '<span class="evp__date">%(date)s</span>'
        '<span class="evp__count" data-event-count></span>%(arrow)s</button>'
        '<div class="evp__panel" id="%(pid)s" role="region" aria-label="%(name)s" hidden>'
        '<p class="evp__tag">%(tag)s</p><h2 class="evp__title">%(name)s</h2>'
        '<p class="evp__when"><span>%(when)s</span><b data-event-count></b></p>%(venue)s'
        '<p class="evp__about">%(about)s</p><ul class="evp__facts">%(facts)s</ul>%(sample)s'
        '<div class="evp__btns"><a class="btn btn--primary btn--sm" href="#" data-wa data-wa-msg="%(msg)s">%(wa)s Register on WhatsApp</a>'
        '<a class="evp__more" href="%(link)s">Full details %(arrow)s</a></div>'
        '<button type="button" class="evp__close" aria-label="Close">×</button>'
        '</div></div>' % dict(
            start=esc(e["start"]), end=esc(e.get("end") or e["start"]), pid=pid,
            short=esc(e.get("short") or e["name"]), date=esc(a.strftime("%-d %b")), arrow=ARROW,
            name=esc(e["name"]), tag=esc(e.get("tag", "")), when=esc(when(e)), venue=venue,
            about=esc(e.get("about", "")), facts=facts, sample=sample, msg=wa_attr(msg), wa=WA,
            link=esc(e.get("link") or "activities.html")))

def main():
    with open(os.path.join(CONTENT, "events.json"), encoding="utf-8") as fh:
        events = json.load(fh)["events"]
    with open(os.path.join(CONTENT, "activities.json"), encoding="utf-8") as fh:
        pages = {a["id"]: a["page"] for a in json.load(fh)["activities"]}
    for e in events:   # "Full details" goes to the event's own activity page
        e.setdefault("link", pages.get(e.get("activity"), "activities.html") + "#ev-" + e["id"])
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
