#!/usr/bin/env python3
"""Detailed program sections on services.html, one per content file:

    content/personal-training.json  -> DOTFIT:PERSONAL-TRAINING  (#personal-training)
    content/yoga.json               -> DOTFIT:YOGA               (#yoga)

    python3 tools/build_programs.py
Each file: heading, price card, optional photo and 'When' box, what's included,
who it's for, optional steps, rates and FAQs. Safe to re-run."""
import json, os
from _blocks import CONTENT, esc, put, wa_msg, wa_attr

FILES = ["personal-training.json", "yoga.json"]
WA = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15L2 22l5.2-1.4A10 10 0 1 0 12 2zm0 18.2'
      'a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-3-.2-.3A8.2 8.2 0 1 1 12 20.2z"/></svg>')
TICK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m5 12.5 4.2 4.2L19 7"/></svg>'
CAL = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="5" width="17" height="15" rx="2.5"/><path d="M3.5 10h17M8 3v4M16 3v4"/></svg>'
CLOCK = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/></svg>'
PHONE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.6 3.5h2.6l1.6 4-2 1.3a11 11 0 0 0 5.4 5.4l1.3-2 4 1.6v2.6a2 2 0 0 1-2.2 2A16.5 16.5 0 0 1 4.6 5.7a2 2 0 0 1 2-2.2z"/></svg>'

def inr(x):
    s = str(x).strip()
    if not s.isdigit(): return esc(s)
    head, tail = s[:-3], s[-3:]
    while len(head) > 2: tail = head[-2:] + "," + tail; head = head[:-2]
    return "₹" + (head + "," if head else "") + tail

def rs(t):  # 'Rs 300' in content -> ₹300 on the page
    return esc(t).replace("Rs ", "₹")

def section(d):
    msg = wa_attr(wa_msg(d["wa_intro"], asks=d["wa_asks"], details=["My goal: "] if d["block"] == "PERSONAL-TRAINING" else ()))
    rate = lambda r: ('<div class="ptx__rate rv"><p class="ptx__rname">%s</p><p class="ptx__rprice">%s%s</p><p class="ptx__rtext">%s</p></div>' % (
        esc(r["name"]), inr(r["price"]) if str(r.get("price", "")).strip() else '<span class="ptx__ask">Ask for price</span>',
        ' <small>%s</small>' % esc(r["period"]) if r.get("period") and str(r.get("price", "")).strip() else "", rs(r.get("text", ""))))
    pts = list(d.get("card_points", []))
    if d.get("session_length"): pts.append("%s session" % d["session_length"])
    img = d.get("image")
    fig = ('<figure class="ptx__fig ptx__fig--%s rv"><img src="%s" alt="%s" loading="lazy" decoding="async">%s</figure>' % (
        esc(img.get("shape", "wide")), esc(img["src"]), esc(img["alt"]), '<figcaption>%s</figcaption>' % esc(img["caption"]) if img.get("caption") else "")) if img else ""
    when = "".join('<div class="ptx__when rv"><p class="ptx__wlabel">%s</p><p>%s<span>%s</span></p><p>%s<span>%s</span></p>%s</div>' % (
        esc(s["label"]), CAL, esc(s["days"]), CLOCK, esc(s["time"]),
        '<p class="ptx__winstr">with <b>%s</b></p>' % esc(d["instructor"]) if d.get("instructor") else "") for s in d.get("schedule", []))
    call = ('<a class="ptx__trial" href="tel:+91%s">%s Call %s %s</a>' % (esc(d["call"]), PHONE, esc(d["call"][:5]), esc(d["call"][5:]))) if d.get("call") else ""
    steps = ('<div class="ptx__steps rv"><span class="ptx__line" aria-hidden="true"><i></i></span>%s</div>' % "".join(
        '<div class="ptx__step"><span class="ptx__n">%02d</span><h4>%s</h4><p>%s</p></div>' % (i + 1, esc(h), esc(t)) for i, (h, t) in enumerate(d["steps"]))) if d.get("steps") else ""
    return '''<div class="ptx__top">
  <div class="ptx__intro">
    <div class="head rv"><p class="eyebrow">%(eyebrow)s</p><h2 class="display">%(title)s</h2><p class="lede">%(lede)s</p></div>
    %(when)s
    <h3 class="ptx__h rv">What's included</h3>
    <ul class="ptx__inc">%(inc)s</ul>
    <h3 class="ptx__h rv">Who it's for</h3>
    <ul class="ptx__for rv">%(for)s</ul>
    %(fig)s
  </div>
  <div class="ptx__side">
  <aside class="ptx__card rv" aria-label="%(tag)s price">
    <span class="ptx__glow" aria-hidden="true"></span>
    <p class="ptx__tag">%(tag)s</p>
    <p class="ptx__price"><span class="ptx__cur">₹</span><b>%(dayfmt)s</b></p>
    <p class="ptx__per">%(period)s</p>
    <p class="ptx__txt">%(daytext)s</p>
    <ul class="ptx__mini">%(pts)s</ul>
    <a class="btn btn--primary ptx__cta" href="#" data-wa data-wa-msg="%(msg)s">%(wa)s %(cta)s</a>
    %(call)s<a class="ptx__trial" href="membership.html#trial">Or book a trial session first →</a>
  </aside>
  </div>
</div>
%(steps)s
<h3 class="ptx__h ptx__h--rates rv">Rates</h3>
<div class="ptx__rates ptx__rates--%(nrates)d">%(rates)s</div>
<div class="ptx__faq faq__list">%(faq)s</div>''' % {
        "eyebrow": esc(d["eyebrow"]), "title": d["title"], "lede": esc(d["lede"]), "when": when,
        "inc": "".join('<li class="rv">%s<span>%s</span></li>' % (TICK, rs(x)) for x in d["included"]),
        "for": "".join("<li>%s</li>" % esc(x) for x in d["for"]),
        "tag": esc(d.get("card_tag") or d["eyebrow"]), "dayfmt": inr(d["day_price"]).lstrip("₹"), "period": esc(d["day_period"]),
        "daytext": rs(d["day_text"]), "pts": "".join("<li>%s</li>" % rs(x) for x in pts),
        "msg": msg, "wa": WA, "cta": esc(d.get("cta_label", "Book on WhatsApp")), "call": call, "fig": fig, "steps": steps,
        "nrates": len(d["rates"]), "rates": "".join(rate(r) for r in d["rates"]),
        "faq": "".join('<details class="faq__item rv"><summary>%s</summary><p>%s</p></details>' % (rs(q), rs(a)) for q, a in d["faq"])}

def main():
    for f in FILES:
        with open(os.path.join(CONTENT, f), encoding="utf-8") as fh:
            d = json.load(fh)
        put("services.html", d["block"], section(d))
        print("  %-24s %s %s, %d rates (%d without a price)" % (f, inr(d["day_price"]), d["day_period"], len(d["rates"]),
              sum(1 for r in d["rates"] if not str(r.get("price", "")).strip())))

if __name__ == "__main__":
    main()
