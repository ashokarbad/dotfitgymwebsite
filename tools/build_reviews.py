#!/usr/bin/env python3
"""
Dotfit reviews builder
======================

    python3 tools/build_reviews.py

Reads content/reviews.json and writes the "What our members say" cards and
the Google buttons into docs/index.html (DOTFIT:REVIEWS markers).
"""
import json, os
from _blocks import CONTENT, esc, put

G = ('<svg class="rcard__g" viewBox="0 0 24 24" aria-hidden="true">'
     '<path fill="#4285F4" d="M22.6 12.3c0-.8-.1-1.5-.2-2.3H12v4.3h5.9a5 5 0 0 1-2.2 3.3v2.7h3.6c2.1-1.9 3.3-4.8 3.3-8z"/>'
     '<path fill="#34A853" d="M12 23c3 0 5.5-1 7.3-2.7l-3.6-2.7c-1 .7-2.2 1-3.7 1-2.9 0-5.3-1.9-6.2-4.5H2.1v2.8A11 11 0 0 0 12 23z"/>'
     '<path fill="#FBBC05" d="M5.8 14.1a6.6 6.6 0 0 1 0-4.2V7.1H2.1a11 11 0 0 0 0 9.8z"/>'
     '<path fill="#EA4335" d="M12 5.4c1.6 0 3.1.6 4.2 1.7l3.2-3.2A11 11 0 0 0 2.1 7.1l3.7 2.8C6.7 7.3 9.1 5.4 12 5.4z"/></svg>')

def card(r, i):
    n = max(0, min(5, int(r.get("stars", 5))))
    return ('<article class="rcard rv" style="--i:%d">'
            '<div class="rcard__st" role="img" aria-label="%d out of 5 stars">%s<span class="rcard__off">%s</span></div>'
            '<p>“%s”</p>'
            '<footer><b>%s</b><span>%s Google review</span></footer>'
            '</article>' % (i, n, "★" * n, "★" * (5 - n), esc(r["text"]), esc(r["name"]), G))

def main():
    with open(os.path.join(CONTENT, "reviews.json"), encoding="utf-8") as fh:
        d = json.load(fh)
    cards = "\n".join(card(r, i) for i, r in enumerate(d["reviews"]))
    bar = ('<div class="rcta rv"><div><b>See every review on Google</b>'
           '<p>Read what members say about Dotfit Fitness, Baner.</p></div>'
           '<div class="btnrow"><a class="btn btn--dark" href="%s" target="_blank" rel="noopener">%s Read reviews on Google</a>'
           '<a class="btn btn--ghost" href="%s" target="_blank" rel="noopener">Leave a review</a></div></div>'
           % (esc(d["read_reviews_url"]), G, esc(d["leave_review_url"])))
    put("index.html", "REVIEWS", '<div class="rgrid">\n%s\n</div>\n%s' % (cards, bar))
    print("Reviews: %d" % len(d["reviews"]))

if __name__ == "__main__":
    main()
