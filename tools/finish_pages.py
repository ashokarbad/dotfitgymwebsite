#!/usr/bin/env python3
"""Final pass over every page in docs/. Runs automatically after any
build script (tools/_blocks.py registers it), or by hand:
    python3 tools/finish_pages.py

1. Clean URLs: links point to /dpl, /membership#trial, ./ (home)
   instead of dpl.html, membership.html#trial, index.html. GitHub Pages
   serves dpl.html for /dpl by itself; on GoDaddy/Apache, docs/.htaccess
   does the same and redirects old .html addresses to the clean ones.
   Canonical and og:url tags and sitemap.xml get the clean form too.
2. Versioned CSS/JS links (dotfit.css?v=<hash>), so phones load the new
   file after a change instead of an old saved copy.
Safe to re-run."""
import glob, hashlib, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs")
ASSETS = ["assets/css/dotfit.css", "assets/js/dotfit.js"]
SITE_URL = "https://dotfitfitness.in/"

# href="dpl.html", href="membership.html?class=x#trial", href="index.html#about"
REL = re.compile(r'(href=")(?!https?:|//|mailto:|tel:|#)([A-Za-z0-9_-]+)\.html(?=["?#])')
ABS = re.compile(re.escape(SITE_URL) + r'([A-Za-z0-9_-]+)\.html')

def clean(html):
    html = REL.sub(lambda m: m.group(1) + ("./" if m.group(2) == "index" else m.group(2)), html)
    html = ABS.sub(lambda m: SITE_URL + ("" if m.group(1) == "index" else m.group(1)), html)
    return html

def main():
    vers = {}
    for a in ASSETS:
        with open(os.path.join(ROOT, a), "rb") as fh:
            vers[a] = hashlib.sha1(fh.read()).hexdigest()[:8]
    changed = 0
    for page in sorted(glob.glob(os.path.join(ROOT, "*.html"))):
        with open(page, encoding="utf-8") as fh:
            html = fh.read()
        new = clean(html)
        for a, v in vers.items():
            new = re.sub(r'(["\'])%s(?:\?v=[0-9a-f]*)?\1' % re.escape(a), r'\g<1>%s?v=%s\g<1>' % (a, v), new)
        if new != html:
            with open(page, "w", encoding="utf-8") as fh:
                fh.write(new)
            changed += 1
    sm = os.path.join(ROOT, "sitemap.xml")
    if os.path.exists(sm):
        with open(sm, encoding="utf-8") as fh:
            x = fh.read()
        y = clean(x)
        if y != x:
            with open(sm, "w", encoding="utf-8") as fh:
                fh.write(y)
    print("  finish  clean URLs + %s  (%d pages updated)" % ("  ".join("%s?v=%s" % (os.path.basename(a), v) for a, v in vers.items()), changed))

if __name__ == "__main__":
    main()
