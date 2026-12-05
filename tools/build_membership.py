#!/usr/bin/env python3
"""
Dotfit membership builder
=========================

    python3 tools/build_membership.py

Reads content/membership.json and writes:
  docs/membership.html   plans, add-ons, fine print, trial types and trial slots
  docs/index.html        plan preview on the home page

Prices: write them as plain numbers ("2499") or with the symbol ("₹2,499").
Leave a price empty ("") and the card says "Ask for price".
"""
import json, os, re
from _blocks import CONTENT, esc, put

WA = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15L2 '
      '22l5.2-1.4A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-3-.2-.3A8.2 8.2 0 1 1 12 20.2z"/></svg>')

def inr(price):
    """'2499' -> '₹2,499' (Indian grouping). Anything non-numeric is returned as written."""
    p = str(price).strip()
    digits = p.replace("₹", "").replace(",", "").strip()
    if not digits.isdigit():
        return p
    s = digits
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        head = re.sub(r"(\d)(?=(\d\d)+$)", r"\1,", head)
        s = head + "," + tail
    return "₹" + s

def plan_card(p, trial_href):
    hi = bool(p.get("highlight"))
    price = str(p.get("price", "")).strip()
    price_html = ('<p class="plan__price">%s</p><span class="plan__per">%s</span>' % (esc(inr(price)), esc(p.get("period", "")))
                  if price else
                  '<p class="plan__price plan__price--ask">Ask for price</p><span class="plan__per">%s</span>' % esc(p.get("period", "")))
    feats = "".join("<li>%s</li>" % esc(f) for f in p.get("features", []))
    msg = "Hi Dotfit Fitness, I'm interested in the %s membership plan." % p["name"]
    return (
        '<article class="plan rv%s" id="plan-%s">%s'
        '<h3 class="plan__name">%s</h3><p class="plan__tag">%s</p>%s'
        '<ul class="ticks">%s</ul>'
        '<div class="btnrow" style="flex-direction:column">'
        '<a class="btn %s" href="#" data-wa data-wa-msg="%s">%s Enquire on WhatsApp</a>'
        '<a class="btn btn--ghost" href="%s">Book a trial first</a></div>'
        "</article>" % (
            " plan--hi" if hi else "", esc(p["id"]),
            '<span class="plan__badge">%s</span>' % esc(p["highlight"]) if hi else "",
            esc(p["name"]), esc(p.get("tagline", "")), price_html, feats,
            "btn--primary" if hi else "btn--dark", esc(msg), WA, trial_href)
    )

def main():
    with open(os.path.join(CONTENT, "membership.json"), encoding="utf-8") as fh:
        d = json.load(fh)
    plans = d["plans"]
    print("Membership:")

    grid = '<div class="plans">\n%s\n</div>' % "\n".join(plan_card(p, "#trial") for p in plans)
    addons = ""
    if d.get("addons"):
        addons = '\n<div class="addons rv">%s</div>' % "".join(
            '<div class="addon"><h3>%s</h3><p>%s</p><b>%s</b></div>' % (
                esc(a["name"]), esc(a.get("text", "")),
                esc(inr(a["price"]) + " " + a.get("period", "")) if str(a.get("price", "")).strip() else "Ask for price")
            for a in d["addons"])
    fine = '\n<p class="small rv" style="margin-top:1.6rem;max-width:64ch">%s</p>' % esc(d["fine_print"]) if d.get("fine_print") else ""
    put("membership.html", "PLANS", grid + addons + fine)

    put("index.html", "PLANS-PREVIEW",
        '<div class="plans">\n%s\n</div>' % "\n".join(plan_card(p, "membership.html#trial") for p in plans))

    t = d["trial"]
    put("membership.html", "TRIAL-HEAD",
        '<p class="eyebrow">Trial</p>\n<h2 class="display">%s</h2>\n<p class="lede" style="margin-top:1.15rem">%s</p>'
        % (esc(t.get("title", "Book your trial")), esc(t.get("note", ""))))
    put("membership.html", "TRIAL-TYPES",
        '<option value="" selected disabled>Select one</option>' +
        "".join("<option>%s</option>" % esc(x) for x in t.get("types", [])))
    cfg = {"daysAhead": int(t.get("days_ahead", 7)), "slots": t.get("slots", {})}
    put("membership.html", "TRIAL-CONFIG",
        '<script type="application/json" id="trialConfig">%s</script>' % json.dumps(cfg, separators=(",", ":")))

    missing = [p["name"] for p in plans if not str(p.get("price", "")).strip()]
    missing += [a["name"] for a in d.get("addons", []) if not str(a.get("price", "")).strip()]
    if missing:
        print("\n  note: no price set for %s — showing 'Ask for price'." % ", ".join(missing))

if __name__ == "__main__":
    main()
