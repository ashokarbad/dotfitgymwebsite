#!/usr/bin/env python3
"""Personal training section on services.html (DOTFIT:PERSONAL-TRAINING)
from content/personal-training.json.

    python3 tools/build_personal_training.py
Safe to re-run."""
import json, os
from _blocks import CONTENT, esc, put, wa_msg, wa_attr

WA = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15L2 22l5.2-1.4A10 10 0 1 0 12 2zm0 18.2'
      'a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-3-.2-.3A8.2 8.2 0 1 1 12 20.2z"/></svg>')
TICK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m5 12.5 4.2 4.2L19 7"/></svg>'

def inr(x):
    s = str(x).strip()
    if not s.isdigit(): return esc(s)
    head, tail = s[:-3], s[-3:]
    while len(head) > 2: tail = head[-2:] + "," + tail; head = head[:-2]
    return "₹" + (head + "," if head else "") + tail

def main():
    with open(os.path.join(CONTENT, "personal-training.json"), encoding="utf-8") as fh:
        d = json.load(fh)
    msg = wa_attr(wa_msg(d["wa_intro"], asks=d["wa_asks"], details=["My goal: "]))
    rate = lambda r: ('<div class="ptx__rate rv"><p class="ptx__rname">%s</p><p class="ptx__rprice">%s%s</p><p class="ptx__rtext">%s</p></div>' % (
        esc(r["name"]), inr(r["price"]) if str(r.get("price", "")).strip() else '<span class="ptx__ask">Ask for price</span>',
        ' <small>%s</small>' % esc(r["period"]) if r.get("period") and str(r.get("price", "")).strip() else "", esc(r.get("text", ""))))
    length = '<li>%s session</li>' % esc(d["session_length"]) if d.get("session_length") else ""
    body = '''<div class="ptx__top">
  <div class="ptx__intro">
    <div class="head rv"><p class="eyebrow">%(eyebrow)s</p><h2 class="display">%(title)s</h2><p class="lede">%(lede)s</p></div>
    <h3 class="ptx__h rv">What's included</h3>
    <ul class="ptx__inc">%(inc)s</ul>
    <h3 class="ptx__h rv">Who it's for</h3>
    <ul class="ptx__for rv">%(for)s</ul>
  </div>
  <aside class="ptx__card rv" aria-label="Personal training price">
    <span class="ptx__glow" aria-hidden="true"></span>
    <p class="ptx__tag">Personal training</p>
    <p class="ptx__price"><span class="ptx__cur">₹</span><b data-price="%(day)s">%(dayfmt)s</b></p>
    <p class="ptx__per">%(period)s</p>
    <p class="ptx__txt">%(daytext)s</p>
    <ul class="ptx__mini"><li>1-on-1 with your trainer</li>%(length)s<li>Plan and progress tracked</li></ul>
    <a class="btn btn--primary ptx__cta" href="#" data-wa data-wa-msg="%(msg)s">%(wa)s Book personal training</a>
    <a class="ptx__trial" href="membership.html#trial">Or book a trial session first →</a>
  </aside>
</div>
<div class="ptx__steps rv"><span class="ptx__line" aria-hidden="true"><i></i></span>%(steps)s</div>
<h3 class="ptx__h ptx__h--rates rv">Rates</h3>
<div class="ptx__rates">%(rates)s</div>
<div class="ptx__faq faq__list">%(faq)s</div>''' % dict(
        eyebrow=esc(d["eyebrow"]), title=d["title"], lede=esc(d["lede"]),
        inc="".join('<li class="rv">%s<span>%s</span></li>' % (TICK, esc(x)) for x in d["included"]),
        **{"for": "".join("<li>%s</li>" % esc(x) for x in d["for"])},
        day=esc(d["day_price"]), dayfmt=inr(d["day_price"]).lstrip("₹"), period=esc(d["day_period"]), daytext=esc(d["day_text"]),
        length=length, msg=msg, wa=WA,
        steps="".join('<div class="ptx__step"><span class="ptx__n">%02d</span><h4>%s</h4><p>%s</p></div>' % (i + 1, esc(h), esc(t))
                      for i, (h, t) in enumerate(d["steps"])),
        rates="".join(rate(r) for r in d["rates"]),
        faq="".join('<details class="faq__item rv"><summary>%s</summary><p>%s</p></details>' % (esc(q).replace("Rs ", "₹"), esc(a).replace("Rs ", "₹")) for q, a in d["faq"]))
    put("services.html", "PERSONAL-TRAINING", body)
    print("  personal training  day rate %s, %d rates (%d without a price)" % (
        inr(d["day_price"]), len(d["rates"]), sum(1 for r in d["rates"] if not str(r.get("price", "")).strip())))

if __name__ == "__main__":
    main()
