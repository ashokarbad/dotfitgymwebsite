#!/usr/bin/env python3
"""
Dotfit transformations builder
==============================

    python3 tools/build_transformations.py

Reads content/transformations.json and writes:
  docs/index.html             the home-page section (up to six stories)

Only entries with "consent": true that are not marked "sample" are published;
with none, the whole section is left out of the page. Photos go in
docs/images/transformations/ (portrait, roughly 3:4, same framing
before and after). Missing photos fall back to the brand dot pattern.
"""
import json, os
from _blocks import CONTENT, esc, put

DOCS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs")

def _bg(src):
    """Photo + dot pattern, or just the pattern when the photo isn't there yet
    (so browsers don't request missing files)."""
    if src and os.path.isfile(os.path.join(DOCS, src)):
        return "url('%s'),var(--dots)" % esc(src)
    return "var(--dots)"

def card(t):
    pane = lambda src, label, cls: (
        '<div class="tx__pane%s" style="background-image:%s" role="img" aria-label="%s, %s">'
        '<span>%s</span></div>' % (cls, _bg(src), esc(t.get("name", "Member")), label.lower(), label))
    meta = " · ".join(x for x in (t.get("duration", ""), t.get("program", "")) if x)
    return (
        '<article class="tx rv">%s<div class="tx__pair">%s%s</div><div class="tx__body">'
        '<p class="tx__res">%s</p>%s%s<p class="tx__name">— %s</p></div></article>' % (
            '<span class="tx__sample">Sample</span>' if t.get("sample") else "",
            pane(t.get("before", ""), "Before", ""), pane(t.get("after", ""), "After", " tx__pane--after"),
            esc(t.get("result", "")),
            '<p class="tx__meta">%s</p>' % esc(meta) if meta else "",
            '<p class="tx__quote">“%s”</p>' % esc(t["quote"]) if t.get("quote") else "",
            esc(t.get("name", "Dotfit member"))))

EMPTY = ('<div class="empty rv"><div class="empty__dot"></div><h3>First stories coming soon</h3>'
         '<p>Member results go up here with their permission. Train with us and yours could be next.</p>'
         '<a class="btn btn--primary" href="membership.html#trial">Book a trial</a></div>')

SECTION = ('<section class="band">\n  <div class="shell">\n<div class="head rv">\n  <p class="eyebrow">Transformations</p>\n'
           '  <h2 class="display">Real members.<br>Real results.</h2>\n'
           '  <p class="lede">Before-and-after stories from people who train here, shared with their permission.</p>\n</div>\n'
           '<div class="txgrid">\n%s\n</div>\n  </div>\n</section>')

def main():
    """The section lives on the home page only, and only shows real stories:
    consent true and not marked "sample". With none, the whole section is left out."""
    with open(os.path.join(CONTENT, "transformations.json"), encoding="utf-8") as fh:
        items = [t for t in json.load(fh).get("items", []) if t.get("consent") and not t.get("sample")]
    print("Transformations: %d real stories published" % len(items))
    put("index.html", "TX-HOME", SECTION % "\n".join(card(t) for t in items[:6]) if items else "")

if __name__ == "__main__":
    main()
