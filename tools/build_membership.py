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
from _blocks import CONTENT, esc, put, wa_msg, wa_attr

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

def plan_card(p, trial_href, i=0, base_monthly=None, offer=None):
    """base_monthly: price of the 1-month plan, for the 'save' line."""
    hi = bool(p.get("highlight"))
    amount, months = num(p.get("price", "")), int(p.get("months") or 0)
    if amount:
        was = num(p.get("was", ""))
        was = was if was and was > amount else 0
        price_html = ('%s<div class="plan__price"><span class="plan__cur">₹</span>'
                      '<span class="plan__amt" data-price="%d"%s>%s</span>%s</div>' % (
                          '<p class="plan__was"><s>%s</s><span>%d%% off</span></p>' % (inr(was), round((was - amount) * 100 / was)) if was else "",
                          amount, ' data-from="%d"' % was if was else "", inr(amount)[1:], ""))
        per = esc(p.get("period", ""))
        if months > 1:
            per += ' <b>· %s/mo</b>' % inr(round(amount / months))
        price_html += '<p class="plan__per">%s</p>' % per
    else:
        price_html = ('<div class="plan__price plan__price--ask">Ask for price</div>'
                      '<p class="plan__per">%s</p>' % esc(p.get("period", "")))
    feats = "".join("<li>%s<span>%s</span></li>" % (CHECK, esc(f)) for f in p.get("features", []))
    if offer:
        price_html += ('<a class="plan__offer" href="#offer-%s">%s: +%d months →</a>'
                       % (esc(offer.get("id", "offer")), esc(offer.get("tag", "Offer")), int(offer.get("extra_months") or 0)))
    price_line = (" (%s %s)" % (inr(amount), p.get("period", ""))) if amount else ""
    msg = wa_msg("I'm interested in the *%s membership*%s." % (p["name"], price_line),
                 asks=["Any current offers", "What's included in this plan", "How to join and what to bring"])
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
            "btn--primary plan__cta" if hi else "plan__cta", wa_attr(msg), WA)
    )


def offers_html(d, plans, trial_href):
    """Offer banners, worked out from the plan prices so they never drift."""
    out = []
    base = next((num(p.get("price")) for p in plans if int(p.get("months") or 0) == 1), None)
    for o in d.get("offers", []):
        plan = next((p for p in plans if p["id"] == o.get("plan")), None)
        if not plan or not num(plan.get("price")):
            print("  ! offer %s skipped: plan %r has no price" % (o.get("id"), o.get("plan")))
            continue
        price, m1, m2 = num(plan["price"]), int(plan.get("months") or 0), int(o.get("extra_months") or 0)
        total, months = price * 2, m1 + m2
        per = round(total / months)
        days = int(o.get("window_days") or 30)
        compare = ""
        longest = max((p for p in plans if num(p.get("price"))), key=lambda p: int(p.get("months") or 0))
        if int(longest.get("months") or 0) == months and longest["id"] != plan["id"]:
            lp = num(longest["price"])
            if lp == total:
                compare = "The %s rate — without committing to a full year on day one." % longest["name"]
            elif lp > total:
                compare = "%s less than the %s plan." % (inr(lp - total), longest["name"])
        save = ""
        if base and base * months > total:
            save = '<span class="plan__save">Save %s vs paying monthly</span>' % inr(base * months - total)
        msg = wa_msg("I'd like to claim the *%s → %d-month upgrade offer*." % (plan["name"], months),
                     details=["Pay %s now for %d months" % (inr(price), m1),
                              "Pay %s again within %d days for %d more months" % (inr(price), days, m2)],
                     asks=["The offer terms", "When the %d extra months start" % m2, "How to join"],
                     ask_title="Could you please confirm:")
        out.append(
            '<div class="offer rv" id="offer-%s">'
            '<div class="offer__copy"><span class="offer__tag"><i></i>%s</span>'
            '<h3 class="offer__title">%s</h3><p class="offer__text">%s</p>%s</div>'
            '<ol class="offer__steps" aria-label="How the offer works">'
            '<li><span class="offer__when">Day 1</span><b>Pay %s</b><span>%d months</span></li>'
            '<li><span class="offer__when">Within %d days</span><b>Pay %s again</b><span>+%d months, not %d</span></li>'
            '<li class="offer__total"><span class="offer__when">Total</span><b>%d months · %s</b><span>%s/mo</span></li>'
            '<span class="offer__track" aria-hidden="true"><span class="offer__fill"></span></span></ol>'
            '<div class="offer__side">%s<p class="offer__compare">%s</p>'
            '<a class="btn btn--primary plan__cta" href="#" data-wa data-wa-msg="%s">%s Claim this offer</a>'
            '<p class="offer__terms">%s</p></div></div>' % (
                esc(o.get("id", "offer")), esc(o.get("tag", "Offer")), esc(o["title"]), esc(o.get("text", "")),
                "",
                inr(price), m1, days, inr(price), m2, m1,
                months, inr(total), inr(per),
                save, esc(compare), wa_attr(msg), WA, esc(o.get("terms", ""))))
    return "\n".join(out)

def grid(plans, trial_href, trial_note=False, offers=()):
    base = next((num(p.get("price")) for p in plans if int(p.get("months") or 0) == 1), None)
    by_plan = {o.get("plan"): o for o in offers}
    note = '\n<p class="plans__offers">For current offers, please contact the front desk.</p>'
    if trial_note:
        note += '\n<p class="plans__trial">Not sure yet? <a href="%s">Book a trial first →</a></p>' % trial_href
    return ('<div class="plans" data-plans>\n%s\n</div>\n<p class="plans__hint">Swipe to compare plans →</p>%s'
            % ("\n".join(plan_card(p, trial_href, i, base, by_plan.get(p["id"])) for i, p in enumerate(plans)), note))

def main():
    with open(os.path.join(CONTENT, "membership.json"), encoding="utf-8") as fh:
        d = json.load(fh)
    plans = d["plans"]
    print("Membership:")

    plans_html = grid(plans, "#trial", trial_note=True, offers=d.get("offers", []))
    addons = ""
    if d.get("addons"):
        addons = '\n<div class="addons">%s</div>' % "".join(
            '<div class="addon"><h3>%s</h3><p>%s</p><b>%s</b></div>' % (
                esc(a["name"]), esc(a.get("text", "")),
                esc(inr(a["price"]) + " " + a.get("period", "")) if str(a.get("price", "")).strip() else "Ask for price")
            for a in d["addons"])
    fine = '\n<p class="small rv" style="margin-top:1.6rem;max-width:64ch">%s</p>' % esc(d["fine_print"]) if d.get("fine_print") else ""
    offers = offers_html(d, plans, "#trial")
    nut = [a for a in d.get("addons", []) if a["name"].lower().startswith("nutrition")]
    if nut:
        cards = []
        for i, a in enumerate(nut):
            per = a.get("period", "")
            cards.append(
                '<div class="nfee%s"><p class="nfee__tag">%s</p><h3>%s</h3><p class="nfee__txt">%s</p>'
                '<p class="nfee__price"><span>\u20b9</span>%s<small>%s</small></p></div>'
                % (" nfee--star" if i == len(nut) - 1 and len(nut) > 1 else "",
                   "Single session" if i == 0 else "Full program",
                   esc(a["name"]), esc(a.get("text", "")),
                   "{:,}".format(int(a["price"])), esc(per)))
        put("services.html", "NUTRITION_FEES", '<div class="nfees rv">%s</div>' % "".join(cards))
    put("membership.html", "PLANS", plans_html + ("\n" + offers if offers else "") + addons + fine)

    # Home shows the plans only; the upgrade offer lives on membership.html
    put("index.html", "PLANS-PREVIEW", grid(plans, "membership.html#trial"))

    t = d["trial"]
    put("membership.html", "TRIAL-HEAD",
        '<p class="eyebrow">Trial</p>\n<h2 class="display">%s</h2>\n<p class="lede" style="margin-top:1.15rem">%s</p>'
        % (esc(t.get("title", "Book your trial")), esc(t.get("note", ""))))
    # Group classes come straight from content/classes.json, so booking a
    # class only offers that class's real batch days and start times.
    classes = []
    if t.get("class_types"):
        with open(os.path.join(CONTENT, "classes.json"), encoding="utf-8") as fh:
            classes = json.load(fh)["classes"]
    def to24(x):
        m = re.match(r"\s*(\d{1,2}):(\d{2})\s*(AM|PM)", x, re.I)
        h = int(m.group(1)) % 12 + (12 if m.group(3).upper() == "PM" else 0)
        return "%02d:%s" % (h, m.group(2))
    cls_cfg = {}
    for c in classes:
        slots, labels, fees = {}, {}, {}
        for b in c["batches"]:
            hm = to24(b["start"])
            labels[hm] = "%s · till %s" % (b["label"], b["end"])
            if b.get("fee") in ("paid", "free"): fees[hm] = b["fee"].capitalize()
            for dkey in b["days"]:
                slots.setdefault(dkey, [])
                if hm not in slots[dkey]: slots[dkey].append(hm)
        for dkey in slots: slots[dkey].sort()
        cls_cfg[c["id"]] = {"name": c["name"], "slots": slots, "labels": labels, "fees": fees}
    opts = '<option value="" selected disabled>Select one</option>'
    def try_key(x):   # ?try=gym|pt|nutrition preselects these (see dotfit.js)
        x = x.lower()
        return "pt" if "personal" in x else "nutrition" if "nutrition" in x else "gym"
    opts += '<optgroup label="At the gym">' + "".join('<option data-try="%s">%s</option>' % (try_key(x), esc(x)) for x in t.get("types", [])) + '</optgroup>'
    if classes:
        opts += '<optgroup label="Group classes">' + "".join(
            '<option data-class="%s">%s class</option>' % (esc(c["id"]), esc(c["name"])) for c in classes) + '</optgroup>'
    put("membership.html", "TRIAL-TYPES", opts)
    cfg = {"daysAhead": int(t.get("days_ahead", 7)), "slots": t.get("slots", {}), "classes": cls_cfg}
    put("membership.html", "TRIAL-CONFIG",
        '<script type="application/json" id="trialConfig">%s</script>' % json.dumps(cfg, separators=(",", ":")))

    missing = [p["name"] for p in plans if not str(p.get("price", "")).strip()]
    missing += [a["name"] for a in d.get("addons", []) if not str(a.get("price", "")).strip()]
    if missing:
        print("\n  note: no price set for %s — showing 'Ask for price'." % ", ".join(missing))

if __name__ == "__main__":
    main()
