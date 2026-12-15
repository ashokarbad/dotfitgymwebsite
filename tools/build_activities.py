#!/usr/bin/env python3
"""Build one dedicated page per activity from content/activities.json and
content/events.json:

    dpl.html  trekking.html  fitness-challenges.html  community-events.html

Each page: header, upcoming events (with countdown), how it works, who can
join / what to bring, past events with photo galleries, FAQs, other activities.

The pages are generated whole from activities.html (same head, menu and
footer), so edit activities.html for shared parts and re-run this script.
Upcoming/past is re-checked by dotfit.js on every visit (Pune date), so an
event moves to "Past events" by itself once it's over.
Also rebuilds the hero pill on index.html (build_events.py). Safe to re-run."""
import datetime, glob, json, os, re
from _blocks import CONTENT, SITE, esc, wa_msg, wa_attr, _finish_later
import build_events

ARROW = build_events.ARROW
WA = build_events.WA
CAM = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/></svg>')
d = build_events.d
when = build_events.when
icon = build_events.icon
TODAY = datetime.date.today()

def photos(ev):
    p = ev.get("photos")
    if not p:
        return []
    if isinstance(p, list):
        return [{"src": x["src"], "alt": x.get("alt") or ev["name"], "overlay": x.get("overlay", "")} for x in p
                if os.path.exists(os.path.join(SITE, x["src"])) or print("  ! missing photo %s" % x["src"])]
    files = sorted(f for f in glob.glob(os.path.join(SITE, p, "*"))
                   if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp")))
    names = {}
    for f in files:   # prefer the .jpg/.png when a .webp twin exists
        stem, ext = os.path.splitext(f)
        if stem not in names or ext.lower() != ".webp":
            names[stem] = f
    return [{"src": os.path.relpath(f, SITE).replace(os.sep, "/"),
             "alt": "%s, photo %d" % (ev["name"], i + 1)} for i, f in enumerate(sorted(names.values()))]

def date_block(ev):
    """20th / DEC. Past events also show the year (they span seasons);
    upcoming ones don't need it. tbc events: 'Coming soon'."""
    if ev.get("tbc"):
        return ('<div class="ev__date ev__date--tbc"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="5" width="17" height="15" rx="2.5"/>'
                '<path d="M3.5 10h17M8 3v4M16 3v4"/><path d="M12 13.2v2.6l1.6 1"/></svg><span>Coming<br> soon</span></div>')
    a = d(ev["start"])
    n = build_events.nth(a.day)
    past = d(ev.get("end") or ev["start"]) < TODAY
    return ('<div class="ev__date" aria-hidden="true"><b>%s<sup>%s</sup></b><span>%s</span>%s</div>'
            % (n[:-2], n[-2:], a.strftime("%b"), "<small>%s</small>" % a.strftime("%Y") if past else ""))

def gallery(ev, gid):
    ph = photos(ev)
    if ph:
        shown, more = ph[:9], len(ph) - 9
        tiles = "".join(
            '<a class="gal__tile%s" href="%s" data-lb="%s" data-cap="%s"%s%s><img src="%s" alt="%s" loading="lazy" decoding="async">%s</a>'
            % (" gal__tile--more" if (more > 0 and i == 8) else "", esc(p["src"]), gid, esc(p["alt"]),
               ' style="--more:\'+%d\'"' % more if (more > 0 and i == 8) else "",
               ' data-over="%s"' % esc(p["overlay"]) if p.get("overlay") else "", esc(p["src"]), esc(p["alt"]),
               '<span class="gal__more"><b>+%d</b><small>more photos</small></span>' % more if (more > 0 and i == 8) else "")
            for i, p in enumerate(shown))
        hidden = "".join('<a href="%s" data-lb="%s" data-cap="%s"%s hidden></a>' % (esc(p["src"]), gid, esc(p["alt"]),
                         ' data-over="%s"' % esc(p["overlay"]) if p.get("overlay") else "") for p in ph[9:])
        view_all = ('<a class="gal__all" href="%s" data-lb-all="%s">View all<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg></a>'
                    % (esc(ph[0]["src"]), gid)) if len(ph) > 1 else ""
        return ('<div class="gal" data-gallery="%s"><p class="gal__count"><span>%s %d photo%s</span>%s</p><div class="gal__grid">%s</div>%s</div>'
                % (gid, CAM, len(ph), "" if len(ph) == 1 else "s", view_all, tiles, hidden))
    if ev.get("sample"):
        return ('<div class="gal gal--empty"><div class="gal__grid">%s</div>'
                '<!-- Photo gallery: put this event\'s photos in docs/%s and rebuild. -->'
                '<p class="gal__hint">Photos coming soon.</p></div>'
                % ("".join('<span class="gal__ph">%s</span>' % CAM for _ in range(5)), esc(ev.get("photos") or "images/activities/…")))
    return '<p class="gal__soon">%s Photos coming soon.</p>' % CAM

FACT_ICONS = [  # first keyword match wins
    (("cricket",), build_events.ICONS["cricket"]),
    (("team",), '<circle cx="9" cy="8" r="3"/><circle cx="17" cy="9" r="2.3"/><path d="M3 20v-1a5 5 0 0 1 5-5h2a5 5 0 0 1 5 5v1M16 14h1a4 4 0 0 1 4 4v2"/>'),
    (("₹", "entry", "fee"), '<path d="M4 8a2 2 0 0 0 2-2h12a2 2 0 0 0 2 2v2a2 2 0 0 0 0 4v2a2 2 0 0 0-2 2H6a2 2 0 0 0-2-2v-2a2 2 0 0 0 0-4z"/><path d="M14 6v12" stroke-dasharray="1.5 2"/>'),
    (("member", "open"), '<path d="M12 3 4 6.5V12c0 4.5 3.4 8 8 9 4.6-1 8-4.5 8-9V6.5z"/><path d="m8.5 12 2.5 2.5 4.5-5"/>'),
    (("week", "day", "trainer", "level", "trek", "challenge"), '<path d="m5 12.5 4.2 4.2L19 7"/>'),
]

def fact_icon(f):
    low = f.lower()
    for keys, path in FACT_ICONS:
        if any(k in low for k in keys):
            return '<svg viewBox="0 0 24 24" aria-hidden="true">%s</svg>' % path
    return '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m5 12.5 4.2 4.2L19 7"/></svg>'

def venue_map(up):
    """Small Google map of the next upcoming event's venue (venue_embed)."""
    ev = next((e for e in up if e.get("venue_embed")), None)
    if not ev:
        return ""
    from urllib.parse import quote_plus
    return ('<div class="ev-map rv"><div class="ev-map__head"><p><b>Venue</b> %s</p>%s</div>'
            '<iframe title="Map: %s" src="https://www.google.com/maps?q=%s&amp;output=embed" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>' % (
        esc(ev["venue"]), '<a href="%s" target="_blank" rel="noopener">Open in Google Maps →</a>' % esc(ev["venue_map"]) if ev.get("venue_map") else "",
        esc(ev["venue"]), quote_plus(ev["venue_embed"])))

def event_card(ev, act):
    end = ev.get("end") or ev["start"]
    sample = '<span class="ev__sample">Sample</span>' if ev.get("sample") else ""
    facts = "".join('<li class="%s" style="--k:%d">%s<span>%s</span></li>' % (
        "is-key" if "₹" in f or "entry" in f.lower() else "", k, fact_icon(f), esc(f)) for k, f in enumerate(ev.get("facts", [])[:4]))
    PIN = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg>'
    venue = ('<span class="ev__venue">%s<b>Venue</b>%s</span>' % (PIN, ('<a href="%s" target="_blank" rel="noopener">%s</a>' % (esc(ev["venue_map"]), esc(ev["venue"])))
             if ev.get("venue_map") else esc(ev["venue"]))) if ev.get("venue") else ""
    directions = ('<a class="btn btn--ghost btn--sm ev__dir" href="%s" target="_blank" rel="noopener">%s Get directions</a>' % (esc(ev["venue_map"]), PIN)
                  if ev.get("venue_map") else "")
    tbc = bool(ev.get("tbc"))
    if tbc:   # date, time and venue not decided: keep them out of the page
        venue = directions = ""
    msg = (wa_msg("I'd like to register for *%s*." % ev["name"], asks=act["wa_asks"]) if tbc else
           wa_msg("I'd like to register for *%s* (%s)." % (ev["name"], when(ev)), asks=act["wa_asks"][1:] or act["wa_asks"]))
    hl = "".join("<li>%s</li>" % esc(h) for h in ev.get("highlights", []))
    return (
        '<article class="ev rv" id="ev-%(id)s" data-ev%(tbcattr)s data-start="%(start)s" data-end="%(end)s">%(wm)s%(date)s'
        '<div class="ev__body">'
        '<p class="ev__tag">%(icon)s%(tag)s %(sample)s<span class="ev__count"%(countattr)s>%(count)s</span></p>'
        '<h3 class="ev__title">%(name)s%(local)s</h3>'
        '<p class="ev__when"><span>%(when)s</span>%(venue)s</p>'
        # shown while upcoming
        '<div class="ev__up">%(about)s<ul class="ev__facts">%(facts)s</ul>'
        '<div class="btnrow ev__btns"><a class="btn btn--primary btn--sm" href="#" data-wa data-wa-msg="%(msg)s">%(wa)s Register on WhatsApp</a>%(directions)s</div></div>'
        # shown once past
        '<div class="ev__past"><p class="ev__about">%(summary)s</p>%(hl)s%(gal)s</div>'
        '</div></article>' % dict(
            id=esc(ev["id"]), start=esc(ev["start"]), end=esc(end), date=date_block(ev),
            wm=('<svg class="ev__wm" viewBox="0 0 24 24" aria-hidden="true">%s</svg>' % build_events.ICONS[act["icon"]]) if act.get("icon") in build_events.ICONS else "", tag=esc(ev.get("tag") or act["short"]),
            sample=sample, icon=icon(act.get("icon"), "ev__ico"), name=esc(ev["name"]),
            local='<span class="ev__local" lang="mr">%s</span>' % esc(ev["name_local"]) if ev.get("name_local") else "",
            when="Date &amp; venue to be announced" if tbc else esc(when(ev)), venue=venue,
            tbcattr=" data-tbc" if tbc else "", count="",
            countattr="" if tbc else " data-event-count", about='<p class="ev__about">%s</p>' % esc(ev["about"]) if ev.get("about") else "",
            facts=facts, msg=wa_attr(msg), wa=WA, directions=directions, summary=esc(ev.get("summary", "")),
            hl='<ul class="ev__hl">%s</ul>' % hl if hl else "", gal=gallery(ev, "g-" + esc(ev["id"]))))

SHIELD = ('<svg viewBox="0 0 64 72" aria-hidden="true"><path class="sh" d="M32 3 6 12v20c0 17 11 30 26 37 15-7 26-20 26-37V12z"/>'
          '<path class="sh2" d="M32 10 13 17v15c0 13 8 23 19 29 11-6 19-16 19-29V17z"/>'
          '<text x="32" y="44" text-anchor="middle">%s</text></svg>')

def teams_section(act):
    """'The 10 teams' block for the DPL page (content/dpl-teams.json)."""
    if act["id"] != "dpl":
        return ""
    path = os.path.join(CONTENT, "dpl-teams.json")
    if not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8") as fh:
        t = json.load(fh)
    teams = t.get("teams", [])
    if not teams:
        return ""
    cards = []
    for i, tm in enumerate(teams):
        name = (tm.get("name") or "").strip()
        logo = (tm.get("logo") or "").strip()
        has_logo = bool(logo) and os.path.exists(os.path.join(SITE, logo))
        art = ('<img src="%s" alt="%s logo" loading="lazy" decoding="async">' % (esc(logo), esc(name or "Team %d" % (i + 1)))
               if has_logo else SHIELD % (i + 1))
        bg = (tm.get("bg") or "").strip() if has_logo else ""
        cards.append('<li class="dteam rv%s%s" style="--i:%d"><div class="dteam__logo"%s>%s</div><p class="dteam__name">%s</p>%s</li>' % (
            "" if name else " dteam--tbc", " dteam--img" if has_logo else "", i % 5,
            ' style="background:%s"' % esc(bg) if bg else "", art, esc(name or "Team %d" % (i + 1)),
            '<p class="dteam__cap">Captain: %s</p>' % esc(tm["captain"]) if tm.get("captain") else ""))
    pending = sum(1 for tm in teams if not (tm.get("name") or "").strip())
    note = '<p class="dteams__note">Team names and logos for %s will be added soon.</p>' % esc(t.get("season", "this season")) if pending else ""
    return '''
<section class="band dteams" id="teams">
  <div class="shell">
    <div class="head rv"><p class="eyebrow">%(season)s</p><h2 class="display">The %(n)s teams.</h2>
      <p class="lede">Every DPL side is made up of Dotfit members. Find your team, then come and play.</p></div>
    <ul class="dteams__grid">%(cards)s</ul>
    %(note)s
  </div>
</section>
''' % {"season": esc(t.get("season", "")), "n": {10: "10"}.get(len(teams), str(len(teams))), "cards": "".join(cards), "note": note}

def page_main(act, events, acts):
    mine = [e for e in events if e.get("activity") == act["id"]]
    up = sorted([e for e in mine if e.get("tbc") or d(e.get("end") or e["start"]) >= TODAY], key=lambda e: e["start"])
    past = sorted([e for e in mine if not e.get("tbc") and d(e.get("end") or e["start"]) < TODAY], key=lambda e: e["start"], reverse=True)
    msg = wa_attr(wa_msg(act["wa_intro"], asks=act["wa_asks"]))
    wa_btn = '<a class="btn btn--ghost" href="#" data-wa data-wa-msg="%s">%s Ask on WhatsApp</a>' % (msg, WA)
    facts = "".join("<li>%s</li>" % esc(f) for f in act["facts"])
    how = "".join('<li><b>%02d</b><div><h3>%s</h3><p>%s</p></div></li>' % (i + 1, esc(h), esc(t))
                  for i, (h, t) in enumerate(act["how"]))
    bring = "".join("<li>%s</li>" % esc(b) for b in act.get("bring", []))
    gets = "".join("<li>%s</li>" % esc(b) for b in act.get("get", []))
    fee = str(act.get("fee", "")).strip()
    fee_html = ('<p class="awho__fee"><span>Entry</span><b>₹%s</b><small>per player</small></p>' % (
        "{:,}".format(int(fee)) if fee.isdigit() else esc(fee))) if fee else ""
    extra = ('<div class="awho__col awho__col--get rv"><h3>What you get</h3><ul class="ticks">%s</ul></div>' % gets if gets else "") + \
            ('<div class="awho__col rv"><h3>What to bring</h3><ul class="ticks">%s</ul></div>' % bring if bring else "")
    faq = "".join('<details class="faq__item rv"><summary>%s</summary><p>%s</p></details>' % (esc(q), esc(a)) for q, a in act["faq"])
    others = "".join(
        '<a class="aother rv" href="%s" style="background-image:linear-gradient(180deg,rgba(11,12,8,.15),rgba(11,12,8,.85)),var(%s),var(--dots)">'
        '<span class="aother__eb">%s%s</span><b>%s</b><span class="aother__go">Explore %s</span></a>'
        % (esc(o["page"]), esc(o["img"]), icon(o.get("icon"), "aother__ico"), esc(o["eyebrow"]), esc(o["name"]), ARROW)
        for o in acts if o["id"] != act["id"])
    ico = icon(act.get("icon"), "ahero__ico")
    return '''
<section class="phero phero--act">
  <div class="ahero__bg" style="background-image:var(%(img)s)" data-wait aria-hidden="true"></div>
  <noscript><style>.ahero__bg[data-wait]{opacity:1;animation-play-state:running}</style></noscript>
  <div class="shell phero__in">
    <p class="crumb"><a href="index.html">Home</a> · <a href="activities.html">Activities</a> · %(short)s</p>
    <p class="eyebrow ahero__eb">%(ico)s%(eyebrow)s</p>
    <h1 class="display">%(title)s</h1>
    <p class="lede" style="margin-top:1.25rem">%(lede)s</p>
    <ul class="ahero__facts">%(facts)s</ul>
    <div class="btnrow" style="margin-top:1.8rem"><a class="btn btn--primary" href="%(next_href)s" data-ev-next-btn>%(next_txt)s</a>%(wa_btn)s</div>
  </div>
</section>

<nav class="asub" aria-label="On this page"><div class="shell asub__in">
  <a href="#upcoming" data-ev-up-link%(up_hidden)s>Upcoming</a><a href="#how" data-ev-how-link%(how_hidden)s>How it works</a>%(teams_link)s<a href="#past">Past events &amp; photos</a><a href="#faq">FAQs</a>
</div></nav>

<section class="band evs ahow" id="how">
  <div class="shell ahow__grid">
    <div class="ahow__up" id="upcoming" data-ev-up-sec%(up_hidden)s>
      <h2 class="eyebrow rv">Upcoming</h2>
      <div class="evlist" data-ev-up>%(up)s</div>
    </div>
    <div class="ahow__steps">
      <div class="head rv"><p class="eyebrow">How it works</p><h2 class="display">From sign-up<br>to the finish.</h2></div>
      <ol class="ahow__list rv">%(how)s</ol>
    </div>
  </div>
  <div class="shell awho">
    <div class="awho__col rv"><h3>Who can join</h3><p>%(who)s</p></div>
    %(extra)s
  </div>
</section>

%(teams)s
<section class="band evs" id="past">
  <div class="shell">
    <div class="head rv"><p class="eyebrow">Past events</p><h2 class="display">The story so far.</h2>
      <p class="lede">Results, highlights and photos from earlier %(short_l)s.</p></div>
    <div class="evlist evlist--past" data-ev-past>%(past)s</div>
    <div class="ev-empty rv" data-ev-past-empty%(past_hidden)s><p><b>The first one is still ahead.</b> Photos and results will appear here after it.</p></div>
  </div>
</section>

<section class="band band--mist" id="faq">
  <div class="shell faq">
    <div class="head rv"><p class="eyebrow">FAQs</p><h2 class="display">Good questions.</h2></div>
    <div class="faq__list">%(faq)s</div>
  </div>
</section>

<section class="band">
  <div class="shell">
    <div class="head rv"><p class="eyebrow">More activities</p><h2 class="display">There's more<br>than one way in.</h2></div>
    <div class="aothers">%(others)s</div>
  </div>
</section>

<section class="cta">
  <div class="shell">
    <h2 class="display">Come to the next one.</h2>
    <p>Members hear about every %(short_l1)s first. Start with a trial session.</p>
    <div class="btnrow">
      <a class="btn btn--dark" href="membership.html#trial">Book a trial</a>
      <a class="btn btn--ghost" href="#" data-wa>Chat on WhatsApp</a>
    </div>
    <a class="hashtag" href="https://www.instagram.com/dotfit.fitness/" target="_blank" rel="noopener">#stayfitwithdotfit</a>
  </div>
</section>
''' % dict(img=esc(act["img"]), short=esc(act["short"]), eyebrow=esc(act["eyebrow"]), title=act["title"],
           lede=esc(act["lede"]), facts=facts, wa_btn=wa_btn, ico=ico,
           up="\n".join(event_card(e, act) for e in up), up_hidden="" if up else " hidden", how_hidden=" hidden" if up else "",
           next_href="#upcoming" if up else "#past", next_txt="See what's next" if up else "See past events",
           how=how, who=esc(act["who"]), extra=extra,
           short_l={"dpl": "seasons", "trekking": "treks", "challenges": "challenges", "community": "events"}.get(act["id"], "events"),
           short_l1={"dpl": "season", "trekking": "trek", "challenges": "challenge", "community": "event"}.get(act["id"], "event"),
           past="\n".join(event_card(e, act).replace('class="ev rv"', 'class="ev rv is-past"', 1) for e in past), past_hidden=" hidden" if past else "",
           faq=faq, others=others, teams=teams_section(act), teams_link='<a href="#teams">Teams</a>' if act["id"] == "dpl" else "")

def set_meta(html, page, title, desc):
    url = "https://dotfit.in/" + page
    html = re.sub(r"<title>.*?</title>", "<title>%s</title>" % esc(title), html, count=1, flags=re.S)
    html = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + esc(desc), html, count=1)
    html = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + esc(desc), html, count=1)
    html = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + esc(title), html, count=1)
    html = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + url, html, count=1)
    html = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + url, html, count=1)
    return html

def preload_hero(html, css, var):
    """Fetch the header photo early (high priority) so it is ready to fade in."""
    html = re.sub(r'\n<link rel="preload" as="image" [^>]*data-hero>', "", html)
    m = re.search(r"%s:url\('([^']+)'\)" % re.escape(var), css)
    if not m:
        return html
    return re.sub(r'(<link rel="stylesheet" href="assets/css/dotfit\.css[^"]*">)',
                  lambda k: k.group(1) + '\n<link rel="preload" as="image" href="%s" fetchpriority="high" data-hero>' % m.group(1),
                  html, count=1)

def main():
    _finish_later()
    with open(os.path.join(CONTENT, "activities.json"), encoding="utf-8") as fh:
        acts = json.load(fh)["activities"]
    with open(os.path.join(CONTENT, "events.json"), encoding="utf-8") as fh:
        events = json.load(fh)["events"]
    ids = {a["id"] for a in acts}
    for e in events:
        if e.get("activity") not in ids:
            print("  ! event %s has unknown activity %r" % (e["id"], e.get("activity")))
    with open(os.path.join(SITE, "activities.html"), encoding="utf-8") as fh:
        tpl = fh.read()
    head, rest = tpl.split('<main id="main">', 1)
    _, tail = rest.split("</main>", 1)
    tail = tail.replace('href="#activities"', 'href="activities.html"')
    with open(os.path.join(SITE, "assets", "css", "dotfit.css"), encoding="utf-8") as fh:
        css = fh.read()
    for a in acts:
        html = set_meta(head, a["page"], "%s | Dotfit Fitness, Baner, Pune" % a["name"], a["meta"])
        html = preload_hero(html, css, a["img"])
        html += '<main id="main">\n' + page_main(a, events, acts) + "\n</main>" + tail
        with open(os.path.join(SITE, a["page"]), "w", encoding="utf-8") as fh:
            fh.write(html)
        mine = [e for e in events if e.get("activity") == a["id"]]
        n_ph = sum(len(photos(e)) for e in mine)
        print("  %-24s %d events, %d photos" % (a["page"], len(mine), n_ph))
    build_events.main()

if __name__ == "__main__":
    main()
