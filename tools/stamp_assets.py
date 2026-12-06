#!/usr/bin/env python3
"""Add a version to the CSS/JS links in every page (dotfit.css?v=1a2b3c4d).

Phones, Safari especially, keep an old copy of the stylesheet and script for
a while. A changed ?v= makes them fetch the new file straight away. The
version is a hash of the file, so it only changes when the file changes.

Run after editing docs/assets/css/dotfit.css or docs/assets/js/dotfit.js:
    python3 tools/stamp_assets.py
Safe to re-run.
"""
import glob, hashlib, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs")
ASSETS = ["assets/css/dotfit.css", "assets/js/dotfit.js"]

def main():
    vers = {}
    for a in ASSETS:
        with open(os.path.join(ROOT, a), "rb") as fh:
            vers[a] = hashlib.sha1(fh.read()).hexdigest()[:8]
    changed = 0
    for page in sorted(glob.glob(os.path.join(ROOT, "*.html"))):
        with open(page, encoding="utf-8") as fh:
            html = fh.read()
        new = html
        for a, v in vers.items():
            new = re.sub(r'(["\'])%s(?:\?v=[0-9a-f]*)?\1' % re.escape(a), r'\g<1>%s?v=%s\g<1>' % (a, v), new)
        if new != html:
            with open(page, "w", encoding="utf-8") as fh:
                fh.write(new)
            changed += 1
    print("  assets  %s  (%d pages updated)" % ("  ".join("%s?v=%s" % (os.path.basename(a), v) for a, v in vers.items()), changed))

if __name__ == "__main__":
    main()
