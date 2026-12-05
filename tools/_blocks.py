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

# ── WhatsApp messages: one consistent, readable format ──────────────
def wa_msg(intro, asks=(), details=(), ask_title="Could you please share:", close="Thank you!"):
    """Greeting / intro / optional detail bullets / questions / sign-off.
    *bold* renders bold in WhatsApp."""
    parts = ["Hi Dotfit Fitness 👋", intro]
    if details:
        parts.append("\n".join("• " + d for d in details))
    if asks:
        parts.append(ask_title + "\n" + "\n".join("• " + a for a in asks))
    parts.append(close)
    return "\n\n".join(parts)

def wa_attr(msg):
    """Safe for an HTML attribute; newlines kept as &#10;."""
    return esc(msg).replace("\n", "&#10;")
