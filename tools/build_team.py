#!/usr/bin/env python3
"""Build the team cards from content/team.json:
  docs/team.html   every member, with role filters   (DOTFIT:TEAM)
  docs/index.html  the featured 3-4                  (DOTFIT:TEAM-PREVIEW)

    python3 tools/build_team.py

Placeholder names ("[Trainer Name]") are never shown: the card uses the role
as its title until a real name is filled in. Until a photo exists the card
shows a portrait placeholder (silhouette), never a broken image. Safe to re-run."""
import json, os
from _blocks import CONTENT, SITE, esc, put, wa_msg, wa_attr

ICONS = {
    "star": '<path d="M12 3.5l2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 16.8l-5.2 2.8 1-5.8L3.5 9.7l5.9-.9z"/>',
    "dumbbell": '<path d="M2 12h2M20 12h2M5 8v8M19 8v8M8 6v12M16 6v12M8 12h8"/>',
    "bolt": '<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>',
    "kettlebell": '<path d="M8.5 9a3.5 3.5 0 1 1 7 0"/><path d="M7.2 9h9.6a6 6 0 1 1-9.6 0z"/>',
    "yoga": '<circle cx="12" cy="5" r="2"/><path d="M12 7v6M8 21l4-8 4 8M5 11h14"/>',
    "music": '<path d="M9 18V5l10-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="16" cy="16" r="3"/>',
    "leaf": '<path d="M5 19c0-8 5-13 14-14-1 9-6 14-14 14z"/><path d="M5 19 13 11"/>',
    "clipboard": '<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 4V3h6v1M9 10h6M9 14h6M9 18h3"/>',
    "headset": '<path d="M4 14v-2a8 8 0 0 1 16 0v2"/><rect x="3" y="13" width="4" height="6" rx="1.5"/><rect x="17" y="13" width="4" height="6" rx="1.5"/><path d="M19 19a3 3 0 0 1-3 3h-3"/>',
}
# Portrait placeholder shown until the trainer's photo is added
def silhouette(uid):
    """Each card gets its own gradient id: a shared one would vanish
    everywhere once the card that defines it is filtered out."""
    return ('<svg class="tm__sil" viewBox="0 0 200 250" preserveAspectRatio="xMidYMax meet">'
            '<defs><linearGradient id="tmSil-%s" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="#5A5F40"/><stop offset="1" stop-color="#2E3121"/></linearGradient></defs>'
            '<circle cx="100" cy="92" r="40" fill="url(#tmSil-%s)"/>'
            '<path d="M18 250c0-62 37-100 82-100s82 38 82 100z" fill="url(#tmSil-%s)"/></svg>' % (uid, uid, uid))

GROUPS = [("coaching", "Coaches"), ("classes", "Class instructors"), ("nutrition", "Nutrition"), ("support", "Floor & support")]
GROUP_LABEL = dict(GROUPS)
ARROW = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'

def placeholder(v):
    return not str(v or "").strip() or "[" in str(v)

def cta(m, who):
    g = m.get("group")
    if g == "coaching":
        return "Train with %s" % (who.split()[0] if who != m["role"] else "this coach"), wa_msg(
            "I'd like to train with %s." % ("*%s* (%s)" % (who, m["role"]) if who != m["role"] else "your *%s*" % m["role"]),
            asks=["Availability for 1-on-1 sessions", "Fees", "A good time for a first session"])
    if g == "classes":
        return "Join the class", wa_msg("I'd like to join the class run by your *%s*." % m["role"],
                                        asks=["Batch timings", "How to join", "Fees for group classes"])
    if g == "nutrition":
        return "Book a consultation", wa_msg("I'd like a consultation with your *%s*." % m["role"],
                                             asks=["Consultation fee", "Available slots", "What to bring"])
    return "Ask on WhatsApp", wa_msg("I have a question for your *%s*." % m["role"], asks=[], details=["My question: "])

def card(m, i, compact=False):
    name = None if placeholder(m.get("name")) else m["name"]
    title = name or m["role"]
    photo = m.get("photo") or ""
    has_photo = bool(photo) and os.path.exists(os.path.join(SITE, photo))
    img = ('<img src="%s" alt="%s, %s at Dotfit Fitness" loading="lazy" decoding="async">'
           % (esc(photo), esc(title), esc(m["role"]))) if has_photo else ""
    tags = "" if compact else "".join('<li>%s</li>' % esc(t) for t in m.get("specialization") or [])
    label, msg = cta(m, title)
    return (
        '<article class="tm rv%s" data-group="%s" style="--i:%d">'
        '<div class="tm__media">'
        '<div class="tm__art" aria-hidden="true">%s</div>%s'
        '<span class="tm__ico" aria-hidden="true"><svg viewBox="0 0 24 24">%s</svg></span>'
        '<span class="tm__group">%s</span></div>'
        '<div class="tm__body">'
        '%s<h3 class="tm__name">%s</h3>'
        '<p class="tm__bio">%s</p>%s'
        '<a class="tm__cta" href="#" data-wa data-wa-msg="%s">%s %s</a>'
        '</div></article>' % (
            " has-photo" if has_photo else "", esc(m.get("group", "")), i % 3, silhouette(("p-" if compact else "") + esc(m["id"])), img,
            ICONS.get(m.get("icon"), ICONS["dumbbell"]),
            esc(GROUP_LABEL.get(m.get("group"), "")),
            '<p class="tm__role">%s</p>' % esc(m["role"]) if name else "", esc(title),
            esc(m.get("bio", "")), '<ul class="tm__tags">%s</ul>' % tags if tags else "",
            wa_attr(msg), esc(label), ARROW))

def main():
    with open(os.path.join(CONTENT, "team.json"), encoding="utf-8") as fh:
        members = json.load(fh)["members"]
    present = [g for g in GROUPS if any(m.get("group") == g[0] for m in members)]
    filters = ('<div class="tm-filters filters rv" role="group" aria-label="Show">'
               '<button type="button" class="filter" data-team="all" aria-pressed="true">Everyone</button>%s</div>'
               % "".join('<button type="button" class="filter" data-team="%s" aria-pressed="false">%s</button>' % (k, esc(v)) for k, v in present))
    put("team.html", "TEAM", filters + '\n<div class="tmgrid" id="teamGrid">\n%s\n</div>' % "\n".join(card(m, i) for i, m in enumerate(members)))
    featured = [m for m in members if m.get("featured")][:4]
    if featured:
        put("index.html", "TEAM-PREVIEW", '<div class="tmgrid tmgrid--preview">\n%s\n</div>' % "\n".join(card(m, i, compact=True) for i, m in enumerate(featured)))
    print("  team    %d members, %d featured, %d with photos, %d with real names" % (
        len(members), len(featured), sum(1 for m in members if m.get("photo") and os.path.exists(os.path.join(SITE, m["photo"]))),
        sum(1 for m in members if not placeholder(m.get("name")))))

if __name__ == "__main__":
    main()
