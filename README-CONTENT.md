# Dotfit — editing content

The site lives in `docs/` (10 pages). Four parts of it are generated from JSON so
you never hand-edit repeated markup. Edit the JSON, run the script, commit.

| What | Edit | Then run | Updates |
|---|---|---|---|
| Personal training, Iyengar Yoga and Bollywood dance sections | `content/personal-training.json`, `content/yoga.json`, `content/bollywood.json` | `python3 tools/build_programs.py` | `services.html` #personal-training, #yoga, #bollywood: one row of information beside a price card with every rate and the buttons. `class_id` pulls days and times from the timetable; `teacher` adds a photo; `flip` swaps the sides; an empty price shows "Ask for price" |
| Membership plans, add-ons, trial slots | `content/membership.json` | `python3 tools/build_membership.py` | `membership.html`, plan preview on `index.html` |
| Transformations (before/after) | `content/transformations.json` + photos in `docs/images/transformations/` | `python3 tools/build_transformations.py` | Transformations section on `services.html#transformations`, preview on `index.html` |
| Class timetable | `content/classes.json` | `python3 tools/build_classes.py` | `classes.html`, preview on `index.html` |
| Team | `content/team.json` | `python3 tools/build_team.py` | `team.html` (role filters), featured 4 on `index.html`. Placeholder names are hidden and the role is shown instead; missing photos show the role icon |
| Google reviews | `content/reviews.json` | `python3 tools/build_reviews.py` | "What our members say" on `index.html` |
| Protein shop products | `content/products.json` + images in `docs/images/products/` | `python3 tools/build_products.py` | shelf on `nutrition.html#shop`, mini shelf on `index.html` |
| Activity pages: DPL, treks, challenges, community events | `content/activities.json` | `python3 tools/build_activities.py` | `dpl.html`, `trekking.html`, `fitness-challenges.html`, `community-events.html` (generated whole from `activities.html`'s head, menu and footer) |
| Events, upcoming and past, with photo galleries | `content/events.json` + photos in `docs/images/activities/<activity>/<event>/` | `python3 tools/build_activities.py` | the activity pages, and the "Upcoming" pill in the hero on `index.html`. Events move from Upcoming to Past by themselves once their date passes |
| Site-wide FAQs (Contact page) | `content/faq.json` | `python3 tools/build_faq.py` (also runs after every other build) | `contact.html#faq`. Prices, timings, class names and facilities are filled in from the other content files |
| DPL teams (names, logos, captains) | `content/dpl-teams.json` + logos in `docs/images/dpl-teams/` | `python3 tools/build_activities.py` | "The 10 teams" on `dpl.html`; empty name/logo shows Team N and a numbered shield |
| Facilities (water, washrooms, changing rooms, showers) | `content/facilities.json` | `python3 tools/build_facilities.py` | under "Come and see the floor" on `contact.html` |
| Licences & certifications | `content/licences.json` | `python3 tools/build_licences.py` | "Licensed & certified" on `nutrition.html` |

Every build script finishes with `tools/finish_pages.py`, which does two things to all pages:

- **Clean URLs.** Links point to `dpl`, `membership#trial` and `./` instead of `dpl.html`,
  `membership.html#trial` and `index.html`. GitHub Pages serves `dpl.html` for `/dpl` by
  itself; on GoDaddy/Apache, `docs/.htaccess` does the same and 301-redirects old `.html`
  addresses to the clean ones. Keep writing `page.html` in HTML and build scripts; the
  finish step converts the links. (Opening the files straight from disk, with
  `file://`, won't follow these links. Use a local server that maps `/page` to `page.html`.)
- **Versioned CSS/JS links** (`dotfit.css?v=…`), so phones load a changed file instead of an
  old saved copy.

After editing `dotfit.css`, `dotfit.js` or any page by hand, run `python3 tools/finish_pages.py`.

Generated parts sit between `<!-- DOTFIT:NAME BEGIN -->` and `<!-- DOTFIT:NAME END -->`
markers. Anything outside the markers is safe to edit by hand.

## Before launch

- **Prices** — every plan in `membership.json` has `"price": ""`, which shows
  "Ask for price". Put the real numbers in (`"2499"` becomes ₹2,499).
- **Plan inclusions** — the `features` lists are a draft. Confirm each line with the gym.
- **Transformations** — the three entries marked `"sample": true` are layout
  placeholders. Replace them with real members, and only with written consent
  (`"consent": true`). Before/after photos: portrait, same framing, ~3:4.
- **Offers** — `offers` in `membership.json`. Each offer names a plan (`"plan": "quarterly"`),
  the extra months and the payment window; the totals, per-month rate, saving and the
  comparison with the Annual plan are calculated from the plan prices. Delete the entry
  to take the offer off the site.
- **FSSAI number & nutritionist** — `content/licences.json` still has [placeholders]. The FSSAI
  registration/licence number and the nutritionist's name and qualification must be real before launch.
- **Product MRPs** — `content/products.json` holds MRPs from brand/retailer listings (Dec 2026). Check them
  against the packs on the shelf; MRPs change between batches.
- **Trial slots** — `trial.slots` lists the start times offered per weekday (24-hour).
  Slots less than an hour away are hidden automatically.

## How trial booking works

The site is static, so it can't reserve a slot by itself. When someone books:

- if `formEndpoint` in `docs/assets/js/dotfit.js` is set (Formspree, Web3Forms, etc.),
  the booking is POSTed there and the gym calls back to confirm;
- otherwise WhatsApp opens with a pre-filled booking message to +91 98228 43366,
  and the gym confirms by replying.

Two people can request the same slot — the front desk resolves that on confirmation.
If the gym wants real availability, swap the form for a Google Calendar appointment
schedule or Calendly embed.

## Removed in this restructure

About (now the bottom of the home page), Training, Group fitness, Sports performance and
Corporate wellness (all merged into Services), Sports wear (removed entirely), Gallery
(replaced by Transformations), Activity template, DPL, Trekking and Fitness challenges
(now one Activities page, `activities.html`), Join (replaced by Membership), and the
gallery/selector build tools. `docs/.htaccess` and `docs/_redirects` send old URLs to
their new homes.

## Photos

Program and hero photos live in `docs/images/` and are wired through the
image slots at the bottom of `docs/assets/css/dotfit.css` (`--img-crossfit`,
`--img-hero`, …). To replace one, overwrite the file with the same name —
ship both a `.jpg` and a `.webp` (the WebP is served where supported, the JPG
is the fallback). `hero-720.*` is the phone-sized hero.

Slots with no photo yet (sports, rehab, nutrition, shop, corporate, about,
DPL, trekking, challenges, community) show the brand dot pattern until a file
with the right name is added — add a matching `image-set` line in the
`@supports` block when you add a `.webp`.

## Theme

Light content sections with dark premium accents: page headers, the plans/offer
section, gym timing, the home hero and the footer. The accent rules live in the
"HYBRID THEME" block near the end of `docs/assets/css/dotfit.css`.
