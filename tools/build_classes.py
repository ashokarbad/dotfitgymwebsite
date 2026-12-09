#!/usr/bin/env python3
"""
Dotfit classes builder
=======================

    python3 tools/build_classes.py

Reads content/classes.json and writes the full schedule into
docs/classes.html (inside the DOTFIT:CLASSES markers), the category and
day filter pills, and a short preview into docs/index.html (inside
DOTFIT:CLASSES-PREVIEW). Safe to re-run.

Add a class or a batch: edit content/classes.json, run this script.
The Category / Day / Morning-Evening filters on classes.html read the
data straight off each card — no filter list to maintain separately.
"""

import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "docs")
DATA = os.path.join(ROOT, "content", "classes.json")

BEGIN = "<!-- DOTFIT:%s BEGIN -->"
END = "<!-- DOTFIT:%s END -->"

DAY_ORDER = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
DAY_LABEL = {"mon": "Monday", "tue": "Tuesday", "wed": "Wednesday", "thu": "Thursday",
             "fri": "Friday", "sat": "Saturday", "sun": "Sunday"}
DAY_SHORT = {"mon": "Mon", "tue": "Tue", "wed": "Wed", "thu": "Thu",
             "fri": "Fri", "sat": "Sat", "sun": "Sun"}


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def put(html, name, body):
    block = BEGIN % name + "\n" + body + "\n" + END % name
    pattern = re.compile(re.escape(BEGIN % name) + r".*?" + re.escape(END % name), re.S)
    if pattern.search(html):
        return pattern.sub(lambda _: block, html), True
    return html, False


ICONS = {
    "yoga": '<circle cx="12" cy="5" r="2"/><path d="M12 7v6M8 21l4-8 4 8M5 11h14"/>',
    "zumba": '<path d="M9 18V5l10-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="16" cy="16" r="3"/>',
    "dance-fitness": '<path d="M9 18V5l10-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="16" cy="16" r="3"/>',
    "bollywood": '<circle cx="13" cy="4" r="2"/><path d="M5 7l4 2 4-1 4-3M13 8l-1 6 3 3v4M12 14l-4 3-2 4"/><path d="M19 10l.6 1.4L21 12l-1.4.6L19 14l-.6-1.4L17 12l1.4-.6z"/>',
    "crossfit": '<path d="M3 12h18M6 8v8M18 8v8M10 5v14M14 5v14"/>',
    "hiit": '<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>',
    "cycling": '<circle cx="5.5" cy="17.5" r="3.5"/><circle cx="18.5" cy="17.5" r="3.5"/><path d="M5.5 17.5 10 7h4l4.5 10.5M9 7h6"/>',
    "weight-training": '<path d="M2 12h2M20 12h2M5 8v8M19 8v8M8 6v12M16 6v12M8 12h8"/>',
    "functional-training": '<path d="M4 9v6M20 9v6M7 6v12M17 6v12M7 12h10"/>',
    "mobility": '<path d="M6 4v7a6 6 0 0 0 12 0V4M9 20h6M12 17v3"/>',
    "circuit-training": '<path d="M4 12a8 8 0 0 1 14-5.3M20 12a8 8 0 0 1-14 5.3M18 3v4h-4M6 21v-4h4"/>',
    "group-training": '<circle cx="9" cy="7" r="3"/><circle cx="17" cy="8" r="2.2"/><path d="M3 20v-1.5A4.5 4.5 0 0 1 7.5 14h3A4.5 4.5 0 0 1 15 18.5V20M17 13.5a3.5 3.5 0 0 1 3.5 3.5V20"/>',
}
SUN = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
MOON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>'
DOT_LETTER = {"mon": "M", "tue": "T", "wed": "W", "thu": "T", "fri": "F", "sat": "S", "sun": "S"}

def is_placeholder(v):
    return not str(v).strip() or "[" in str(v)

def batch_html(b, i, cid=""):
    days_str = ", ".join(DAY_LABEL[d] for d in b["days"])
    dots = "".join('<i class="%s" data-d="%s" title="%s">%s</i>' % ("on" if d in b["days"] else "", d, DAY_LABEL[d], DOT_LETTER[d])
                   for d in DAY_ORDER)
    fee = ('<span class="ttb__fee ttb__fee--%s">%s</span>' % (esc(b["fee"]), "Paid" if b["fee"] == "paid" else "Free")) if b.get("fee") in ("paid", "free") else ""
    instr = "" if is_placeholder(b.get("instructor")) else '<p class="ttb__instr">with <b>%s</b></p>' % esc(b["instructor"])
    return (
        '<div class="ttb" data-batch="%s" data-days="%s" data-start="%s" data-end="%s">'
        '<div class="ttb__head"><span class="ttb__when">%s%s%s</span><span class="ttb__live" aria-live="polite"></span></div>'
        '<p class="ttb__time">%s <span>– %s</span></p>'
        '<div class="ttb__foot"><div class="ttb__week" role="img" aria-label="%s" style="--b:%d">%s</div>'
        '<a class="ttb__book" href="membership.html?class=%s#trial">Book <span aria-hidden="true">→</span></a></div>%s'
        "</div>" % (
            esc(b["time_of_day"]), " ".join(b["days"]), esc(b["start"]), esc(b["end"]),
            SUN if b["time_of_day"] == "morning" else MOON, esc(b["label"]), fee,
            esc(b["start"]), esc(b["end"]), esc(days_str), i, dots, esc(cid), instr))

def class_card(c, i):
    all_days = sorted({d for b in c["batches"] for d in b["days"]}, key=DAY_ORDER.index)
    icon = ICONS.get(c["category"], ICONS["group-training"])
    return (
        '<article class="ttc rv" data-cat="%s" data-days="%s" style="--i:%d">'
        '<div class="ttc__top"><span class="ttc__ico"><svg viewBox="0 0 24 24" aria-hidden="true">%s</svg></span>'
        '<div><h3>%s</h3><span class="ttc__level">%s</span><span class="ttc__today">On today</span></div></div>'
        '<div class="ttc__batches">%s</div>'
        '</article>' % (esc(c["category"]), " ".join(all_days), i % 3, icon, esc(c["name"]), esc(c["level"]),
                        "".join(batch_html(b, k, c["id"]) for k, b in enumerate(c["batches"]))))

def filter_pills(categories):
    days = ''.join('<button type="button" class="tt-day" data-classday="%s" aria-pressed="false"><b>%s</b><small></small></button>'
                   % (d, DAY_SHORT[d]) for d in DAY_ORDER)
    cats = ['<button type="button" class="filter" data-classcat="all" aria-pressed="true">All classes</button>']
    cats += ['<button type="button" class="filter" data-classcat="%s" aria-pressed="false">%s</button>' % (esc(k), esc(v))
             for k, v in categories]
    return (
        '<div class="tt-bar rv">'
        '<div class="tt-days" id="classDayFilters" role="group" aria-label="Day">'
        '<button type="button" class="tt-day tt-day--all" data-classday="all" aria-pressed="true"><b>All</b><small>week</small></button>%s</div>'
        '<div class="tt-seg" id="classTimeFilters" role="group" aria-label="Batch"><span class="tt-seg__ind" aria-hidden="true"></span>'
        '<button type="button" data-classtime="all" aria-pressed="true">Any time</button>'
        '<button type="button" data-classtime="morning" aria-pressed="false">%s Morning</button>'
        '<button type="button" data-classtime="evening" aria-pressed="false">%s Evening</button></div>'
        '</div>'
        '<div class="tt-cats filters rv" id="classCatFilters" role="group" aria-label="Class">%s</div>'
        % (days, SUN, MOON, "".join(cats)))

def preview_bar(total):
    """Home page: the timetable's dark bar, cut down to today + a link."""
    return (
        '<div class="tt-bar tt-bar--mini rv">'
        '<div class="tt-mini"><span class="tt-mini__day" data-tt-today>Today</span>'
        '<span class="tt-mini__count" data-tt-count>%d classes every week, morning and evening</span></div>'
        '<a class="btn btn--primary btn--sm" href="classes.html#timetable">Full timetable <span aria-hidden="true">→</span></a>'
        '</div>' % total)


def main():
    with open(DATA, encoding="utf-8") as fh:
        data = json.load(fh)
    classes = data["classes"]
    categories = data["categories"]

    # classes.html — filters + full grid
    grid = "\n".join(class_card(c, i) for i, c in enumerate(classes))
    body = (filter_pills(categories) + '\n<div class="ttgrid" id="classGrid">\n' + grid + '\n</div>\n'
            '<div class="tt-empty" id="classEmpty" hidden><p><b>No classes match those filters.</b> Try another day or batch.</p>'
            '<button type="button" class="btn btn--ghost btn--sm" id="classReset">Show all classes</button></div>')

    path = os.path.join(SITE, "classes.html")
    with open(path, encoding="utf-8") as fh:
        html = fh.read()
    html, found = put(html, "CLASSES", body)
    if not found:
        raise SystemExit("No DOTFIT:CLASSES markers in docs/classes.html")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(html)
    print("  classes.html   %d classes, %d categories" % (len(classes), len(categories)))
    ph = sum(1 for c in classes for b in c["batches"] if is_placeholder(b.get("instructor")))
    if ph:
        print("  note: %d batches have no real instructor name yet (hidden on the page)" % ph)

    # index.html — short preview (first 3 classes, same cards as the timetable)
    preview = classes[:3]
    if preview:
        # Same cards as classes.html (live status, week dots, Book links)
        preview_grid = (preview_bar(len(classes)) + '\n<div class="ttgrid ttgrid--preview">\n'
                        + "\n".join(class_card(c, i) for i, c in enumerate(preview)) + "\n</div>")
        path = os.path.join(SITE, "index.html")
        with open(path, encoding="utf-8") as fh:
            html = fh.read()
        html, found = put(html, "CLASSES-PREVIEW", preview_grid)
        if found:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(html)
            print("  index.html     %d preview classes" % len(preview))
        else:
            print("  ! no DOTFIT:CLASSES-PREVIEW markers in index.html — skipped")


if __name__ == "__main__":
    main()
    import build_faq; build_faq.main()          # FAQ quotes class names
    import finish_pages; finish_pages.main()   # clean URLs + versioned CSS/JS
