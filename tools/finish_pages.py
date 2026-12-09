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
3. Footer "Last updated <date> · <code>" label (hidden from visitors; visible
   in the page source): the code is a fingerprint of
   the whole site (pages, CSS/JS, images), so it changes with every change
   and shows which version is live. The date only moves when the code does.
Safe to re-run."""
import datetime, glob, hashlib, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs")
ASSETS = ["assets/css/dotfit.css", "assets/js/dotfit.js"]
SITE_URL = "https://dotfit.in/"

# href="dpl.html", href="membership.html?class=x#trial", href="index.html#about"
REL = re.compile(r'(href=")(?!https?:|//|mailto:|tel:|#)([A-Za-z0-9_-]+)\.html(?=["?#])')
ABS = re.compile(re.escape(SITE_URL) + r'([A-Za-z0-9_-]+)\.html')

def clean(html):
    html = REL.sub(lambda m: m.group(1) + ("./" if m.group(2) == "index" else m.group(2)), html)
    html = ABS.sub(lambda m: SITE_URL + ("" if m.group(1) == "index" else m.group(1)), html)
    return html

CRIT_RE = re.compile(r'<!-- DOTFIT:CRIT BEGIN -->.*?<!-- DOTFIT:CRIT END -->\n?', re.S)
GFONT = re.compile(r'<link rel="preconnect" href="https://fonts\.g[a-z]+\.com"[^>]*>\n?|<link href="https://fonts\.googleapis\.com/css2\?[^>]*>\n?|<noscript><link href="https://fonts\.googleapis\.com[^>]*></noscript>\n?')
CSS_LINK = re.compile(r'<link rel="stylesheet" href="assets/css/dotfit\.css')
PRELOAD = "".join('<link rel="preload" href="assets/fonts/%s" as="font" type="font/woff2" crossorigin>\n' % f for f in ("archivo-latin-wdth-normal.woff2", "figtree-latin-wght-normal.woff2"))

def head_safety(html):
    """Slow-network safety: inline a tiny style so the page is readable
    before dotfit.css arrives, preload the self-hosted fonts, drop any Google Fonts link."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "critical.css"), encoding="utf-8") as fh:
        css = re.sub(r"/\*.*?\*/\s*", "", fh.read(), flags=re.S).strip()
    html = CRIT_RE.sub("", html)
    html = GFONT.sub("", html)
    block = "<!-- DOTFIT:CRIT BEGIN -->\n%s<style>%s</style>\n<!-- DOTFIT:CRIT END -->\n" % (PRELOAD, css)
    html = CSS_LINK.sub(lambda m: block + m.group(0), html, count=1)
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
        new = head_safety(clean(html))
        for a, v in vers.items():
            new = re.sub(r'(["\'])%s(?:\?v=[0-9a-f]*)?\1' % re.escape(a), r'\g<1>%s?v=%s\g<1>' % (a, v), new)
        if new != html:
            with open(page, "w", encoding="utf-8") as fh:
                fh.write(new)
            changed += 1
    changed += stamp_version()
    sm = os.path.join(ROOT, "sitemap.xml")
    if os.path.exists(sm):
        with open(sm, encoding="utf-8") as fh:
            x = fh.read()
        y = clean(x)
        if y != x:
            with open(sm, "w", encoding="utf-8") as fh:
                fh.write(y)
    print("  finish  clean URLs + %s  (%d pages updated)" % ("  ".join("%s?v=%s" % (os.path.basename(a), v) for a, v in vers.items()), changed))

STAMP = re.compile(r'<span class="foot__ver"[^>]*>[^<]*</span>')

def stamp_version():
    """Write the footer 'Last updated' label on every page (see 3. above)."""
    pages = sorted(glob.glob(os.path.join(ROOT, "*.html")))
    texts = {}
    for page in pages:
        with open(page, encoding="utf-8") as fh:
            texts[page] = fh.read()
    h = hashlib.sha1()
    for page in pages:
        h.update(STAMP.sub("", texts[page]).encode("utf-8"))
    for dirpath, _, files in sorted(os.walk(ROOT)):
        for f in sorted(files):
            if f.endswith(".html"):
                continue
            fp = os.path.join(dirpath, f)
            h.update(os.path.relpath(fp, ROOT).encode())
            with open(fp, "rb") as fh:
                h.update(hashlib.sha1(fh.read()).digest())
    code = h.hexdigest()[:7]
    old = next((m.group(1) for t in texts.values() for m in [re.search(r'data-ver="([0-9a-f]+)" data-date="([^"]+)"', t)] if m), None)
    date = None
    if old == code:
        m = next(re.search(r'data-ver="%s" data-date="([^"]+)"' % code, t) for t in texts.values() if 'data-ver="%s"' % code in t)
        date = m.group(1)
    if not date:
        date = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5, minutes=30))).strftime("%Y-%m-%d")
    d = datetime.date.fromisoformat(date)
    # hidden: not shown to visitors, but still in the page source to check which version is live
    label = '<span class="foot__ver" data-ver="%s" data-date="%s" hidden>Last updated %d %s %d · %s</span>' % (
        code, date, d.day, d.strftime("%b"), d.year, code)
    n = 0
    for page, html in texts.items():
        if STAMP.search(html):
            new = STAMP.sub(label, html, count=1)
        else:
            new = re.sub(r'(<div class="foot__base">\s*<span>[^<]*</span>)', lambda m: m.group(1) + "\n      " + label, html, count=1)
        if new != html:
            with open(page, "w", encoding="utf-8") as fh:
                fh.write(new)
            n += 1
    return n

if __name__ == "__main__":
    main()
