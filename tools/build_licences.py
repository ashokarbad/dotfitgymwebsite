#!/usr/bin/env python3
"""
Dotfit licences builder
=======================

    python3 tools/build_licences.py

Reads content/licences.json and writes the "Licensed & certified" cards
into docs/nutrition.html (DOTFIT:LICENCES markers). Warns about any
[placeholder] still waiting for a real number.
"""
import json, os
from _blocks import CONTENT, esc, put

ICON = {
    "fssai": '<path d="M12 3 4 6v6c0 4.5 3.4 8.3 8 9 4.6-.7 8-4.5 8-9V6z"/><path d="m8.5 12 2.5 2.5 4.5-5"/>',
    "nutritionist": '<path d="M12 21c-4 0-7-3-7-11 0-4 3-8 7-11 4 3 7 7 7 11 0 4-3 7-7 7z"/><path d="M12 21V9"/>',
    "packs": '<rect x="5" y="3" width="14" height="4" rx="1"/><path d="M6 7h12l-1 13a1 1 0 0 1-1 1H8a1 1 0 0 1-1-1z"/><path d="m9.5 13.5 2 2 3.5-4"/>',
}

def card(it, i):
    ph = lambda v: "[" in str(v)
    num = esc(it.get("number", ""))
    who = ('<p class="lic__who%s">%s</p>' % (" is-ph" if ph(it["name"]) else "", esc(it["name"]))) if it.get("name") else ""
    return ('<article class="lic rv" style="--i:%d"><span class="lic__seal"><svg viewBox="0 0 24 24" aria-hidden="true">%s</svg></span>'
            '<h3>%s</h3>%s<p class="lic__text">%s</p>'
            '<div class="lic__id"><span>%s</span><b class="%s">%s</b></div></article>'
            % (i, ICON.get(it.get("kind"), ICON["fssai"]), esc(it["title"]), who, esc(it.get("text", "")),
               esc(it.get("label", "")), "is-ph" if ph(num) else "", num))

def main():
    with open(os.path.join(CONTENT, "licences.json"), encoding="utf-8") as fh:
        items = json.load(fh)["items"]
    put("nutrition.html", "LICENCES", '<div class="lics">\n%s\n</div>' % "\n".join(card(it, i) for i, it in enumerate(items)))
    todo = [it["title"] for it in items if "[" in str(it.get("number", "")) + str(it.get("name", ""))]
    print("Licences: %d" % len(items))
    if todo:
        print("  note: placeholders still to fill in: %s" % ", ".join(todo))

if __name__ == "__main__":
    main()
