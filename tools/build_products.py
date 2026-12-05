#!/usr/bin/env python3
"""
Dotfit protein shop builder
===========================

    python3 tools/build_products.py

Reads content/products.json and writes:
  docs/nutrition.html   product shelf in the protein shop (DOTFIT:PRODUCTS)
  docs/index.html       four-tub mini shelf in the nutrition section (DOTFIT:PRODUCTS-MINI)
"""
import json, os
from _blocks import CONTENT, SITE, esc, put, wa_msg, wa_attr
from build_membership import inr, WA

def pic(p, cls, lazy=True):
    base = "images/products/" + p["image"]
    alt = "%s %s, %s, %s" % (p["brand"], p["name"], p["variant"], p["size"])
    return ('<picture class="%s"><source srcset="%s.webp" type="image/webp">'
            '<img src="%s.jpg" alt="%s" width="640" height="800"%s decoding="async"></picture>'
            % (cls, base, base, esc(alt), ' loading="lazy"' if lazy else ""))

def card(p, i):
    price, mrp = str(p.get("price", "")).strip(), str(p.get("mrp", "")).strip()
    if price and mrp and price != mrp:
        price_html = ('<span class="prod__price"><small>Our price</small>%s <s>%s</s></span>' % (esc(inr(price)), esc(inr(mrp))))
    elif price or mrp:
        price_html = '<span class="prod__price"><small>MRP</small>%s</span>' % esc(inr(price or mrp))
    else:
        price_html = '<span class="prod__price prod__price--ask">Ask for price</span>'
    msg = wa_msg("Is *%s %s* available at the front desk?" % (p["brand"], p["name"]),
                 details=["Flavour: " + p["variant"], "Size: " + p["size"]],
                 asks=["Today's price", "Stock / when I can pick it up", "Other flavours available"])
    return ('<article class="prod rv" style="--i:%d">'
            '<div class="prod__media">%s</div>'
            '<div class="prod__body"><p class="prod__brand">%s</p><h3 class="prod__name">%s</h3>'
            '<p class="prod__meta">%s · %s</p>'
            '<div class="prod__foot">%s<a class="prod__ask" href="#" data-wa data-wa-msg="%s">%s Ask stock</a></div></div>'
            '</article>' % (i, pic(p, "prod__img"), esc(p["brand"]), esc(p["name"]), esc(p["variant"]), esc(p["size"]),
                            price_html, wa_attr(msg), WA))

def main():
    with open(os.path.join(CONTENT, "products.json"), encoding="utf-8") as fh:
        items = json.load(fh)["products"]
    for p in items:
        for ext in ("webp", "jpg"):
            if not os.path.exists(os.path.join(SITE, "images", "products", "%s.%s" % (p["image"], ext))):
                print("  ! missing image: images/products/%s.%s" % (p["image"], ext))
    print("Products: %d" % len(items))
    put("nutrition.html", "PRODUCTS",
        '<div class="prods">\n%s\n</div>' % "\n".join(card(p, i) for i, p in enumerate(items)))
    put("index.html", "PRODUCTS-MINI",
        '<div class="shelf">%s<span class="shelf__tag">At the front desk</span></div>'
        % "".join('<div class="shelf__item" style="--i:%d">%s</div>' % (i, pic(p, "shelf__img")) for i, p in enumerate(items[:4])))

if __name__ == "__main__":
    main()
