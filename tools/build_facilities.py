#!/usr/bin/env python3
"""Build the Facilities list on index.html and contact.html from
content/facilities.json (DOTFIT:FACILITIES block). Safe to re-run."""
import json, os
from _blocks import CONTENT, esc, put

ICONS = {
    "water": '<path d="M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.5 6-11 6-11z"/><path d="M9 14.5a3 3 0 0 0 3 3"/>',
    "washroom": '<rect x="5" y="3" width="6" height="7" rx="1"/><path d="M4 10h15a6 6 0 0 1-6 6h-3a6 6 0 0 1-6-6z"/><path d="M9 16l-1 5h8l-1-5"/>',
    "changing": '<circle cx="7" cy="4.5" r="1.8"/><path d="M5 8h4v6H8v7H6v-7H5z"/><path d="M12 3v18"/><circle cx="17" cy="4.5" r="1.8"/><path d="M15.5 8h3l2 7h-2v6h-3v-6h-2z"/>',
    "shower": '<path d="M4 21V8a5 5 0 0 1 5-5 5 5 0 0 1 5 5v1"/><path d="M10 9h8"/><path d="M11 13v.01M14 13v.01M17 13v.01M12.5 16.5v.01M15.5 16.5v.01M14 20v.01M17 20v.01"/>',
}

def item(f):
    note = '<small>%s</small>' % esc(f["note"]) if f.get("note") else ""
    return ('<li><span class="fac__ico"><svg viewBox="0 0 24 24" aria-hidden="true">%s</svg></span>'
            '<span class="fac__txt">%s %s</span></li>' % (ICONS.get(f.get("icon"), ICONS["water"]), esc(f["name"]), note)).replace(" </span>", "</span>")

def main():
    with open(os.path.join(CONTENT, "facilities.json"), encoding="utf-8") as fh:
        items = json.load(fh)["items"]
    body = ('<div class="fac" id="facilities">\n<p class="eyebrow fac__eyebrow">Facilities</p>\n'
            '<ul class="fac__list rv" aria-label="Facilities">\n' + "\n".join(item(f) for f in items) + '\n</ul>\n</div>')
    for page in ("index.html", "contact.html"):
        put(page, "FACILITIES", body)

if __name__ == "__main__":
    main()
