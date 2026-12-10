#!/usr/bin/env python3
"""Detailed program sections on services.html, one per content file:

    content/personal-training.json  -> DOTFIT:PERSONAL-TRAINING  (#personal-training)
    content/yoga.json               -> DOTFIT:YOGA               (#yoga)
    content/bollywood.json          -> DOTFIT:BOLLYWOOD          (#bollywood)

    python3 tools/build_programs.py
Each section is one row: information (heading, optional 'When' box, what's
included, who it's for, optional steps and photo) beside a price card holding
the main price, every rate and the buttons. "flip": true swaps the sides. Safe to re-run."""
import json, os
from _blocks import CONTENT, esc, put, wa_msg, wa_attr

DAYS = {"mon": "Monday", "tue": "Tuesday", "wed": "Wednesday", "thu": "Thursday", "fri": "Friday", "sat": "Saturday", "sun": "Sunday"}

def load(f):
    with open(os.path.join(CONTENT, f), encoding="utf-8") as fh:
        return json.load(fh)

FILES = ["personal-training.json", "yoga.json", "bollywood.json"]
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
    pts = list(d.get("card_points", []))
    if d.get("session_length"): pts.append("%s session" % d["session_length"])
    img = d.get("image")
    fig = ('<figure class="ptx__fig ptx__fig--%s rv"><img src="%s" alt="%s" loading="lazy" decoding="async">%s</figure>' % (
        esc(img.get("shape", "wide")), esc(img["src"]), esc(img["alt"]), '<figcaption>%s</figcaption>' % esc(img["caption"]) if img.get("caption") else "")) if img else ""
    sched = list(d.get("schedule", []))
    if d.get("class_id"):
        cls = next((c for c in load("classes.json")["classes"] if c["id"] == d["class_id"]), None)
        if cls:
            sched = [{"label": cls["name"] if len(cls["batches"]) == 1 else b.get("time_of_day", "").title() or b["label"].replace(" Batch", ""),
                      "days": " · ".join(DAYS[x] for x in b["days"]) + ({"paid": " · Paid", "free": " · Free"}.get(b.get("fee"), "")), "time": "%s – %s" % (b["start"], b["end"])} for b in cls["batches"]]
    t = d.get("teacher") or {}
    rows, prev = "", None
    for x in sched:   # a label shared with the row above (e.g. two Evening batches) is shown once
        lab = '<p class="ptx__wlabel">%s</p>' % esc(x["label"]) if x["label"] != prev else ""
        rows += '<div class="ptx__wrow%s">%s<p class="ptx__wdays">%s<span>%s</span></p><p>%s<span>%s</span></p></div>' % (
            "" if lab else " ptx__wrow--same", lab, CAL, esc(x["days"]), CLOCK, esc(x["time"]))
        prev = x["label"]
    when = '<div class="ptx__when rv">%s</div>' % rows if sched else ""
    teacher = ('<figure class="ptx__teacher rv"><img src="%s" alt="%s" loading="lazy" decoding="async"><figcaption>%s%s</figcaption></figure>' % (
        esc(t["photo"]), esc(t.get("name") or t.get("role", "Teacher")), '<b>%s</b>' % esc(t["name"]) if t.get("name") else "",
        esc(t.get("role", "")))) if t.get("photo") else ""
    call = ('<a class="ptx__trial" href="tel:+91%s">%s Call %s %s</a>' % (esc(d["call"]), PHONE, esc(d["call"][:5]), esc(d["call"][5:]))) if d.get("call") else ""
    steps = ('<h3 class="ptx__h rv">How it works</h3><ol class="ptx__steps2 rv">%s</ol>' % "".join(
        '<li><b>%02d</b><div><h3>%s</h3><p>%s</p></div></li>' % (i + 1, esc(h), esc(t)) for i, (h, t) in enumerate(d["steps"]))) if d.get("steps") else ""
    rates = "".join('<li><span class="ptx__rn">%s</span><span class="ptx__rp">%s</span></li>' % (
        esc(r["name"]),
        ('%s <small>%s</small>' % (inr(r["price"]), esc(r.get("period", "")))) if str(r.get("price", "")).strip() else '<em>Ask for price</em>')
        for r in d["rates"])
    details = """<h3 class="ptx__h rv">What's included</h3>
    <ul class="ptx__inc">%(inc)s</ul>
    <h3 class="ptx__h rv">Who it's for</h3>
    <ul class="ptx__for rv">%(for)s</ul>"""
    head = '<div class="head rv"><p class="eyebrow">%(eyebrow)s</p><h2 class="display">%(title)s</h2><p class="lede">%(lede)s</p></div>'
    if teacher:   # heading across the top; then price card | photo beside timings, included, who it's for
        before, info = '<div class="ptx__wide">' + head + '</div>', ""
        info = '<div class="ptx__duo">%s<div class="ptx__duo-body">%s%s</div></div>' % (teacher, when, details)
        side_extra = ""
    else:         # heading in the information column; timings under the price card
        before, info, side_extra = "", head + details, when
    return (before + """<div class="ptx__top%(flip)s">
  <div class="ptx__intro">
    """ + info + """
    %(steps)s
    %(fig)s
  </div>
  <div class="ptx__side">
  <aside class="ptx__card rv" aria-label="%(tag)s prices">
    <span class="ptx__glow" aria-hidden="true"></span>
    <p class="ptx__tag">%(tag)s</p>
    %(price)s
    <p class="ptx__txt">%(daytext)s</p>
    %(pts)s
    <div class="ptx__rlist"><p class="ptx__rlh">Rates</p><ul>%(rates)s</ul></div>
    <a class="btn btn--primary ptx__cta" href="#" data-wa data-wa-msg="%(msg)s">%(wa)s %(cta)s</a>
    %(call)s<a class="ptx__trial" href="membership.html?try=%(try)s#trial">Or book a trial session first →</a>
  </aside>
  """ + side_extra + """
  </div>
</div>""") % {
        "flip": " ptx__top--flip" if d.get("flip") else "",
        "eyebrow": esc(d["eyebrow"]), "title": d["title"], "lede": esc(d["lede"]),
        "inc": "".join('<li class="rv">%s<span>%s</span></li>' % (TICK, rs(x)) for x in d["included"]),
        "for": "".join("<li>%s</li>" % esc(x) for x in d["for"]), "steps": steps, "fig": fig,
        "tag": esc(d.get("card_tag") or d["eyebrow"]),
        "daytext": rs(d["day_text"]), "rates": rates,
        "pts": '<ul class="ptx__mini">%s</ul>' % "".join("<li>%s</li>" % rs(x) for x in pts) if pts else "",
        "price": (('<p class="ptx__price"><span class="ptx__cur">₹</span><b>%s</b><span class="ptx__per">%s</span></p>' % (inr(d["day_price"]).lstrip("₹"), esc(d["day_period"])))
                  if str(d["day_price"]).strip().isdigit() else '<p class="ptx__price ptx__price--ask"><b>%s</b></p>' % esc(d["day_price"]))
                 if str(d.get("day_price", "")).strip() else '<p class="ptx__price ptx__price--ask"><b>Ask for price</b></p>',
        "msg": msg, "wa": WA, "cta": esc(d.get("cta_label", "Book on WhatsApp")), "call": call,
        "try": esc(d.get("trial") or d.get("class_id") or ("pt" if d["block"] == "PERSONAL-TRAINING" else "gym"))}

def main():
    for f in FILES:
        with open(os.path.join(CONTENT, f), encoding="utf-8") as fh:
            d = json.load(fh)
        put("services.html", d["block"], section(d))
        print("  %-24s %s %s, %d rates (%d without a price)" % (f, inr(d["day_price"]) or "no price", d["day_period"], len(d["rates"]),
              sum(1 for r in d["rates"] if not str(r.get("price", "")).strip())))

if __name__ == "__main__":
    main()
