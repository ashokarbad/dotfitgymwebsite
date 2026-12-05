"""Shared helpers for the Dotfit build scripts: fenced block replacement."""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "docs")
CONTENT = os.path.join(ROOT, "content")

def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))

def put(page, name, body):
    """Replace <!-- DOTFIT:name BEGIN --> ... END in docs/page. Returns True if found."""
    path = os.path.join(SITE, page)
    with open(path, encoding="utf-8") as fh:
        html = fh.read()
    begin, end = "<!-- DOTFIT:%s BEGIN -->" % name, "<!-- DOTFIT:%s END -->" % name
    pat = re.compile(re.escape(begin) + r".*?" + re.escape(end), re.S)
    if not pat.search(html):
        print("  ! no DOTFIT:%s markers in %s — skipped" % (name, page))
        return False
    html = pat.sub(lambda _: begin + "\n" + body + "\n" + end, html)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(html)
    print("  %-22s %s" % (page, name))
    return True
