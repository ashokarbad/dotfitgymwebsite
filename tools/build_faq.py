#!/usr/bin/env python3
"""Site-wide FAQ on contact.html (DOTFIT:FAQ) from content/faq.json, with
prices, timings and names filled in from the other content files so the
answers never drift. Also writes Google's FAQPage markup.

    python3 tools/build_faq.py
Safe to re-run."""
import json, os, re
from _blocks import CONTENT, esc, put

def load(f):
    with open(os.path.join(CONTENT, f), encoding="utf-8") as fh:
        return json.load(fh)

def inr(x):
    s = str(x).strip()
    if not s.isdigit(): return s
    head, tail = s[:-3], s[-3:]
    while len(head) > 2: tail = head[-2:] + "," + tail; head = head[:-2]
    return "₹" + (head + "," if head else "") + tail

def listing(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]

def tokens():
    mem, pt, yoga, cls = load("membership.json"), load("personal-training.json"), load("yoga.json"), load("classes.json")
    addon = {a["name"].lower(): a for a in mem["addons"]}
    rate = lambda a: "%s %s" % (inr(a["price"]), a["period"]) if a else ""
    online = next((r for r in pt["rates"] if "online" in r["name"].lower()), None)
    DAYS = {"mon": "Monday", "tue": "Tuesday", "wed": "Wednesday", "thu": "Thursday", "fri": "Friday", "sat": "Saturday", "sun": "Sunday"}
    yc = next(c for c in cls["classes"] if c["id"] == yoga.get("class_id", "yoga"))
    AB = {"mon": "Mon", "tue": "Tue", "wed": "Wed", "thu": "Thu", "fri": "Fri", "sat": "Sat", "sun": "Sun"}
    def when(b):
        t = "%s to %s" % (b["start"].replace(":00", ""), b["end"].replace(":00", ""))
        return "%s %s%s" % (", ".join(AB[x] for x in b["days"]), t, {"paid": " (paid)", "free": " (free)"}.get(b.get("fee"), ""))
    yoga_when = listing(when(b) for b in yc["batches"])
    yr = yoga["rates"]
    dpl = next((e for e in load("events.json")["events"] if e.get("activity") == "dpl" and e["name"].lower().startswith("dpl season")), None)
    prods = load("products.json")["products"]
    brands = []
    for p in prods:
        b = p.get("brand") or p["name"].split()[0]
        if b not in brands: brands.append(b)
    return {
        "plans": listing("%s %s %s" % (p["name"], inr(p["price"]), p["period"]) for p in mem["plans"]),
        "day_pass": rate(addon.get("day pass")),
        "pt_day": "%s %s" % (inr(pt["day_price"]), pt["day_period"]),
        "pt_online": rate(online),
        "yoga": "%s runs %s. Paid yoga is %s" % (yc["name"], yoga_when,
                 " or ".join("%s %s" % (inr(r["price"]), r["period"]) for r in yr)),
        "classes": listing(c["name"] for c in cls["classes"]),
        "facilities": listing((f["name"] if i == 0 else f["name"].lower()) + (" (%s)" % f["note"].lower() if f.get("note") else "")
                              for i, f in enumerate(load("facilities.json")["items"])),
        "products": listing(brands) + " whey protein",
        "nutrition_fee": rate(addon.get("nutrition consultation")),
        "nutrition_plan_fee": rate(addon.get("nutrition plan")),
        "dpl_season": "Season 10" if not dpl else re.sub(r"^DPL\s+", "", dpl["name"]),
    }

LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")

def html_answer(t):
    out, last = [], 0
    for m in LINK.finditer(t):
        out.append(esc(t[last:m.start()]))
        href = m.group(2); ext = href.startswith("http")
        out.append('<a href="%s"%s>%s</a>' % (esc(href), ' target="_blank" rel="noopener"' if ext else "", esc(m.group(1))))
        last = m.end()
    out.append(esc(t[last:]))
    return "".join(out)

def plain(t):
    return LINK.sub(lambda m: m.group(1), t)

def main():
    d = load("faq.json"); tok = tokens()
    fill = lambda s: re.sub(r"\{(\w+)\}", lambda m: tok.get(m.group(1), m.group(0)), s)
    chips = ['<button type="button" class="filter" data-faq="all" aria-pressed="true">All questions</button>'] + [
        '<button type="button" class="filter" data-faq="%s" aria-pressed="false">%s</button>' % (esc(t["id"]), esc(t["name"])) for t in d["topics"]]
    groups, ld, n = [], [], 0
    for t in d["topics"]:
        items = []
        for q, a in t["items"]:
            a = fill(a); n += 1
            items.append('<details class="faq__item"><summary>%s</summary><p>%s</p></details>' % (esc(q), html_answer(a)))
            ld.append({"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(a)}})
        groups.append('<div class="faqx__group" data-topic="%s"><h3 class="faqx__topic">%s</h3>%s</div>' % (esc(t["id"]), esc(t["name"]), "".join(items)))
    leftover = sorted(set(re.findall(r"\{(\w+)\}", json.dumps(d))) - set(tok))
    body = ('<div class="faqx__chips filters rv" role="group" aria-label="Topic">%s</div>\n<div class="faqx__list rv" id="faqList">%s</div>\n'
            '<script type="application/ld+json">%s</script>' % ("".join(chips), "".join(groups),
            json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": ld}, ensure_ascii=False)))
    put("contact.html", "FAQ", body)
    print("  faq     %d questions in %d topics%s" % (n, len(d["topics"]), ("  ! unknown tokens: %s" % leftover) if leftover else ""))

if __name__ == "__main__":
    main()
