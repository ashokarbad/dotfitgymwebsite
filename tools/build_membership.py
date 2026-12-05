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

CHECK = ('<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10"/>'
         '<path d="m7.5 12.5 3 3 6-6.5"/></svg>')

def num(price):
    d = str(price).replace("₹", "").replace(",", "").strip()
    return int(d) if d.isdigit() else None

def plan_card(p, trial_href, i=0, base_monthly=None):
    """base_monthly: price of the 1-month plan, for the 'save' line."""
    hi = bool(p.get("highlight"))
    amount, months = num(p.get("price", "")), int(p.get("months") or 0)
    if amount:
        price_html = ('<div class="plan__price"><span class="plan__cur">₹</span>'
                      '<span class="plan__amt" data-price="%d">%s</span></div>' % (amount, inr(amount)[1:]))
        per = esc(p.get("period", ""))
        if months > 1:
            per += ' <b>· %s/mo</b>' % inr(round(amount / months))
        price_html += '<p class="plan__per">%s</p>' % per
        if base_monthly and months > 1 and base_monthly * months > amount:
            saved = base_monthly * months - amount
            price_html += ('<span class="plan__save">Save %s <i>· %d%%</i></span>'
                           % (inr(saved), round(saved * 100 / (base_monthly * months))))
        else:
            price_html += '<span class="plan__save plan__save--none">Pay month to month</span>'
    else:
        price_html = ('<div class="plan__price plan__price--ask">Ask for price</div>'
                      '<p class="plan__per">%s</p>' % esc(p.get("period", "")))
    feats = "".join("<li>%s<span>%s</span></li>" % (CHECK, esc(f)) for f in p.get("features", []))
    msg = "Hi Dotfit Fitness, I'm interested in the %s membership plan." % p["name"]
    return (
        '<article class="plan%s" id="plan-%s" style="--i:%d">%s'
        '<div class="plan__glow" aria-hidden="true"></div>'
        '<h3 class="plan__name">%s</h3><p class="plan__tag">%s</p>%s'
        '<ul class="plan__feats">%s</ul>'
        '<div class="plan__ctas">'
        '<a class="btn %s" href="#" data-wa data-wa-msg="%s">%s Enquire now</a></div>'
        "</article>" % (
            " plan--hi" if hi else "", esc(p["id"]), i,
            '<span class="plan__badge"><span>%s</span></span>' % esc(p["highlight"]) if hi else "",
            esc(p["name"]), esc(p.get("tagline", "")), price_html, feats,
            "btn--primary plan__cta" if hi else "plan__cta", esc(msg), WA)
    )

def grid(plans, trial_href, trial_note=False):
    base = next((num(p.get("price")) for p in plans if int(p.get("months") or 0) == 1), None)
    note = ('\n<p class="plans__trial">Not sure yet? <a href="%s">Book a trial first →</a></p>' % trial_href) if trial_note else ""
    return ('<div class="plans" data-plans>\n%s\n</div>\n<p class="plans__hint">Swipe to compare plans →</p>%s'
            % ("\n".join(plan_card(p, trial_href, i, base) for i, p in enumerate(plans)), note))

def main():
    with open(os.path.join(CONTENT, "membership.json"), encoding="utf-8") as fh:
        d = json.load(fh)
    plans = d["plans"]
    print("Membership:")

    plans_html = grid(plans, "#trial", trial_note=True)
    addons = ""
    if d.get("addons"):
        addons = '\n<div class="addons">%s</div>' % "".join(
            '<div class="addon"><h3>%s</h3><p>%s</p><b>%s</b></div>' % (
                esc(a["name"]), esc(a.get("text", "")),
                esc(inr(a["price"]) + " " + a.get("period", "")) if str(a.get("price", "")).strip() else "Ask for price")
            for a in d["addons"])
    fine = '\n<p class="small rv" style="margin-top:1.6rem;max-width:64ch">%s</p>' % esc(d["fine_print"]) if d.get("fine_print") else ""
    put("membership.html", "PLANS", plans_html + addons + fine)

    put("index.html", "PLANS-PREVIEW", grid(plans, "membership.html#trial"))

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
