/* ═══════════════════════════════════════════════════════════════
   DOTFIT FITNESS — site behaviour
   Editable settings live in SITE SETTINGS below.
   ═══════════════════════════════════════════════════════════════ */

const DOTFIT = {
  phone: '+919822843366',
  whatsapp: '919822843366',
  waMessage: 'Hi Dotfit Fitness, I would like to know more about your fitness programs.',

  /* Paste a Formspree endpoint to receive enquiries by email, e.g.
     'https://formspree.io/f/xxxxxxxx'. Leave empty and the form hands
     the enquiry to WhatsApp instead. */
  formEndpoint: '',

  /* Opening hours, 24-hour decimal. Sunday = 0. null = closed. */
  hours: { 0:[7,11], 1:[6,22], 2:[6,22], 3:[6,22], 4:[6,22], 5:[6,22], 6:[6,22] }
};

(function () {
  'use strict';
  const $  = (s, c) => (c || document).querySelector(s);
  const $$ = (s, c) => Array.from((c || document).querySelectorAll(s));
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* Filter switch without flicker: the grid fades out, the shown/hidden
     cards are swapped while it is invisible, then it fades back in with the
     cards rising one after another. Rapid clicks: only the last one runs. */
  const swapGrid = (grid, change) => {
    if (reduced) { change(); return; }
    const tok = grid._tok = (grid._tok || 0) + 1;
    grid.classList.add('is-swapping');
    setTimeout(() => {
      if (grid._tok !== tok) return;
      change();
      let k = 0;
      [...grid.children].forEach(c => { if (c.hidden) return;
        c.classList.remove('sw-in'); void c.offsetWidth;
        c.style.animationDelay = Math.min(k++, 8) * 45 + 'ms'; c.classList.add('sw-in'); });
      grid.classList.remove('is-swapping');
      setTimeout(() => { if (grid._tok === tok) [...grid.children].forEach(c => { c.classList.remove('sw-in'); c.style.animationDelay = ''; }); }, 1000);
    }, 180);
  };
  const DAYS = ['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'];

  /* ── Sticky nav shadow ── */
  const nav = $('#nav');
  if (nav) {
    const shade = () => nav.classList.toggle('is-stuck', window.scrollY > 8);
    shade(); addEventListener('scroll', shade, { passive: true });
    // Overlay nav (home): let the hero slide underneath by exactly the nav's height
    if (nav.classList.contains('nav--overlay')) {
      const setH = () => document.documentElement.style.setProperty('--navh', nav.offsetHeight + 'px');
      setH(); addEventListener('resize', setH, { passive: true });
    }

    const burger = $('#burger');
    burger.addEventListener('click', () => {
      const open = nav.classList.toggle('is-open');
      burger.setAttribute('aria-expanded', String(open));
      burger.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
      document.body.style.overflow = open ? 'hidden' : '';
    });
    $$('#menu a').forEach(a => a.addEventListener('click', () => {
      nav.classList.remove('is-open');
      burger.setAttribute('aria-expanded', 'false');
      document.body.style.overflow = '';
    }));
    addEventListener('keydown', e => {
      if (e.key === 'Escape' && nav.classList.contains('is-open')) burger.click();
    });
  }

  /* ── WhatsApp + phone links ──
     Every message uses one format: greeting, what you want (*bold*),
     the questions as bullets, sign-off. Buttons with data-wa-msg send
     their own message; the rest (footer, floating button, page CTAs)
     send the message for the page they are on. */
  const waMsg = (intro, asks, details, askTitle) => ['Hi Dotfit Fitness 👋', intro]
    .concat(details && details.length ? [details.map(d => '• ' + d).join('\n')] : [])
    .concat(asks && asks.length ? [(askTitle || 'Could you please share:') + '\n' + asks.map(a => '• ' + a).join('\n')] : [])
    .concat(['Thank you!']).join('\n\n');
  const WA_PAGE = {
    index: waMsg("I found Dotfit on your website and I'd like to *join the gym*.",
      ['Membership plans and current offers', 'Trial session availability', 'A good time to visit']),
    services: waMsg("I'd like help *choosing the right training program*.",
      ['Which program suits my goal', 'Batch timings', 'Fees'], ['My goal: ']),
    classes: waMsg("I'd like to *join a group class* at Dotfit.",
      ["This week's batch timings", 'Which batches have space', 'Fees for group classes'], ['Class I\'m interested in: ']),
    membership: waMsg('I have a question about *Dotfit membership plans*.',
      ['Current prices and offers', "What's included in each plan", 'How to join']),
    nutrition: waMsg("I'd like to *book a consultation with your nutritionist*.",
      ['Consultation fee', 'Available slots', 'What to bring'], ['My goal: ']),
    activities: waMsg("I'd like to join *Dotfit activities* (DPL, treks, challenges).",
      ['Upcoming dates', 'Who can join', 'How to register']),
    dpl: waMsg("I'd like to play in the *Dotfit Premier League (DPL)* cricket.",
      ['Season 10 dates and fixtures', 'How teams are picked', 'How to register']),
    trekking: waMsg("I'd like to join the next *Dotfit winter trek*.",
      ['Date and destination', 'Difficulty level', "Cost and what's included"]),
    'fitness-challenges': waMsg("I'd like to join the next *Dotfit fitness challenge*.",
      ['Which challenge is starting next', 'Start date and duration', 'Entry fee and how to join']),
    'community-events': waMsg("I'd like to know about upcoming *Dotfit community events*.",
      ['Upcoming events and dates', 'Who can join', 'How to register']),
    transformations: waMsg("I saw the member transformations on your website and I'd like to *start my own*.",
      ['Which program would suit me', 'Membership options', 'How to get started'], ['My goal: ']),
    team: waMsg("I'd like to *train with a Dotfit trainer*.",
      ['Personal training options', 'Trainer availability', 'Fees']),
    contact: waMsg("I'm planning to *visit Dotfit Fitness*.",
      ["Today's timings", 'Directions to Srushti Elegance, 5th floor', 'Parking near the building'])
  };
  const page = (location.pathname.split('/').pop() || 'index').replace(/\.html$/, '') || 'index';
  const pageMsg = WA_PAGE[page] || WA_PAGE.index;
  const waLink = text => 'https://wa.me/' + DOTFIT.whatsapp + '?text=' + encodeURIComponent(text);
  $$('[data-wa]').forEach(el => {
    el.href = waLink(el.dataset.waMsg || pageMsg);
    el.target = '_blank'; el.rel = 'noopener';
  });
  $$('[data-tel]').forEach(el => { el.href = 'tel:' + DOTFIT.phone; });

  /* ── Snappier navigation on slow networks ──
     The main pages are fetched quietly while the browser is idle, and a tapped
     button shows it was pressed straight away instead of looking frozen. */
  {
    const idle = window.requestIdleCallback || (fn => setTimeout(fn, 1800));
    idle(() => (page === 'index' ? ['services', 'classes', 'membership'] : ['./', 'membership']).forEach(p => {
      const l = document.createElement('link'); l.rel = 'prefetch'; l.href = p; document.head.appendChild(l); }));
  }
  // Start fetching a page the moment a finger or mouse goes down on its link (before the click lands)
  const warmed = new Set();
  const warm = e => {
    const a = e.target.closest && e.target.closest('a[href]'); if (!a) return;
    const h = a.getAttribute('href');
    if (!h || /^(#|tel:|mailto:|https?:|javascript:)/.test(h) || a.hasAttribute('data-wa') || warmed.has(h)) return;
    warmed.add(h); const l = document.createElement('link'); l.rel = 'prefetch'; l.href = h.split('#')[0] || './'; document.head.appendChild(l);
  };
  document.addEventListener('touchstart', warm, { passive: true });
  document.addEventListener('mousedown', warm, { passive: true });
  document.addEventListener('click', e => {
    const b = e.target.closest('a.btn[href], .nav__logo, .nav__links a, .foot a[href]'); if (!b || e.defaultPrevented || e.ctrlKey || e.metaKey) return;
    const h = b.getAttribute('href'); if (/^(#|tel:|mailto:|https?:|javascript:)/.test(h) || b.hasAttribute('data-wa')) return;
    const u = new URL(b.href, location.href); if (u.pathname.replace(/(\.html|\/)$/, '') === location.pathname.replace(/(\.html|\/)$/, '') && !u.search) return;   // same page: nothing loads
    b.classList.add('is-go');
  });
  addEventListener('pageshow', () => $$('.is-go').forEach(b => b.classList.remove('is-go')));   // back button

  /* ── "Book a trial" from anywhere: tell the booking form what was clicked ──
     Links to membership#trial without ?class / ?try get ?try=<nearest section
     ids> (e.g. zumba,group or nutrition), plus nutrition on the Nutrition page.
     The form picks the matching option, or a gym trial. */
  if (!/membership$/.test(page)) document.addEventListener('click', e => {
    const a = e.target.closest('a[href]'); if (!a) return;
    const href = a.getAttribute('href');
    if (!/^membership(\.html)?#trial$/.test(href)) return;
    const ids = a.dataset.try ? [a.dataset.try] : [];
    for (let n = a; n && ids.length < 4; n = n.parentElement) if (n.id && n.id !== 'main') ids.push(n.id);
    // the menu, footer and closing call-to-action are general: a gym trial
    if (a.closest('header, footer, .cta, .wafab')) ids.length = 0, ids.push('gym');
    else if (page === 'nutrition') ids.push('nutrition');
    if (ids.length) a.setAttribute('href', href.replace('#trial', '?try=' + encodeURIComponent(ids.join(',')) + '#trial'));
  }, true);

  /* ── Scroll reveal ── */
  if ('IntersectionObserver' in window && !reduced) {
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) { const t = e.target; t.classList.add('is-in'); io.unobserve(t);
        setTimeout(() => { t.style.transitionDelay = ''; }, 1400); }   // stagger only the entrance, not later hovers
    }), { rootMargin: '0px 0px -6% 0px', threshold: .06 });
    $$('.rv').forEach((el, i) => {
      el.style.transitionDelay = (Math.min(i % 4, 3) * 65) + 'ms';
      io.observe(el);
    });
  } else $$('.rv').forEach(el => el.classList.add('is-in'));

  /* ── Counters ── */
  const cs = $$('[data-count]');
  if (cs.length && 'IntersectionObserver' in window) {
    const cio = new IntersectionObserver(es => es.forEach(e => {
      if (!e.isIntersecting) return;
      const el = e.target, end = +el.dataset.count, sfx = el.dataset.suffix || '';
      cio.unobserve(el);
      if (reduced) { el.textContent = end + sfx; return; }
      const t0 = performance.now();
      const step = t => {
        const p = Math.min((t - t0) / 1100, 1);
        el.textContent = Math.round(end * (1 - Math.pow(1 - p, 3))) + sfx;
        if (p < 1) requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
    }), { threshold: .5 });
    cs.forEach(el => cio.observe(el));
  }

  /* ── Generic filter pills (services, gallery, activities) ── */
  $$('[data-filterset]').forEach(set => {
    const targets = $$('[data-cat]', $('#' + set.dataset.filterset));
    $$('.filter', set).forEach(btn => btn.addEventListener('click', () => {
      const cat = btn.dataset.filter;
      $$('.filter', set).forEach(b => b.setAttribute('aria-pressed', String(b === btn)));
      targets.forEach(t => {
        t.hidden = !(cat === 'all' || (t.dataset.cat || '').split(' ').includes(cat));
      });
      if (window.DOTFIT_LB) window.DOTFIT_LB.refresh();
    }));
  });

  /* ── Pune (IST) clock, independent of the visitor's timezone ── */
  function puneNow() {
    const p = new Intl.DateTimeFormat('en-GB', {
      timeZone: 'Asia/Kolkata', weekday: 'short', hour: '2-digit', minute: '2-digit', hour12: false
    }).formatToParts(new Date());
    const g = t => p.find(x => x.type === t).value;
    const map = { Sun:0, Mon:1, Tue:2, Wed:3, Thu:4, Fri:5, Sat:6 };
    return { day: map[g('weekday')], dec: +g('hour') + (+g('minute')) / 60 };
  }
  const fmt = h => {
    const hh = Math.floor(h), mm = Math.round((h - hh) * 60);
    const ap = hh >= 12 ? 'PM' : 'AM', h12 = hh % 12 === 0 ? 12 : hh % 12;
    return h12 + ':' + String(mm).padStart(2, '0') + ' ' + ap;
  };
  const now = puneNow(), today = DOTFIT.hours[now.day];

  /* ── Open / closed status (hero badge + every [data-open-status] pill) ── */
  const statusHTML = () => {
    if (today && now.dec >= today[0] && now.dec < today[1]) {
      const left = today[1] - now.dec, h = Math.floor(left), m = Math.round((left - h) * 60);
      return { open: true, html: '<b>Open now</b> <span>· closes ' + fmt(today[1]) +
        ' · ' + (h ? h + ' hr ' : '') + m + ' min left</span>' };
    }
    let next = null, add = 0;
    if (today && now.dec < today[0]) { next = today; }
    else for (let i = 1; i <= 7; i++) {
      const h = DOTFIT.hours[(now.day + i) % 7];
      if (h) { next = h; add = i; break; }
    }
    return { open: false, html: next
      ? '<b>Closed now</b> <span>· opens ' +
        (add === 0 ? 'today' : add === 1 ? 'tomorrow' : DAYS[(now.day + add) % 7]) +
        ' at ' + fmt(next[0]) + '</span>'
      : '<b>Closed now</b>' };
  };
  const st = statusHTML();
  const badge = $('#openBadge'), badgeTxt = $('#openText');
  if (badge && badgeTxt) { badge.classList.toggle('is-open', st.open); badgeTxt.innerHTML = st.html; }
  $$('[data-open-status]').forEach(el => { el.classList.toggle('is-open', st.open); el.innerHTML = st.html; });

  /* ── Gym timing list: highlight today (Pune time) ── */
  $$('.pw__row').forEach(r => {
    const isToday = +r.dataset.day === now.day;
    r.classList.toggle('is-today', isToday);
    if (isToday) r.setAttribute('aria-current', 'date');
  });

  /* ── Opening-hours track ── */
  const table = $('#hoursTable');
  if (table) {
    const T0 = 5, SPAN = 24 - T0;
    [1,2,3,4,5,6,0].forEach(idx => {
      const hrs = DOTFIT.hours[idx], isToday = idx === now.day;
      const pct = ((now.dec - T0) / SPAN) * 100;
      const row = document.createElement('div');
      row.className = 'hrow' + (isToday ? ' is-today' : '');
      row.innerHTML =
        '<span class="hrow__day">' + DAYS[idx] + (isToday ? ' <em>Today</em>' : '') + '</span>' +
        '<span class="track">' +
          (hrs ? '<span class="track__band" style="left:' + ((hrs[0]-T0)/SPAN*100) +
                 '%;width:' + ((hrs[1]-hrs[0])/SPAN*100) + '%"></span>' : '') +
          (isToday && pct >= 0 && pct <= 100
            ? '<span class="track__now" style="left:' + pct + '%"></span>' : '') +
        '</span>' +
        '<span class="hrow__time">' + (hrs ? fmt(hrs[0]) + ' – ' + fmt(hrs[1]) : 'Closed') + '</span>';
      table.appendChild(row);
    });
  }

  /* ── Gallery lightbox ── */
  const lb = $('#lightbox');
  if (lb) {
    const img = $('#lbImg'), cap = $('#lbCap');
    let items = [], i = 0, lastFocus = null;

    const collect = () => { items = $$('.gitem').filter(el => !el.hidden); };
    const show = n => {
      if (!items.length) return;
      i = (n + items.length) % items.length;
      const el = items[i], src = el.dataset.full || $('img', el).src;
      const d = el.dataset;
      img.src = src; img.alt = d.caption || d.title || 'Dotfit Fitness photo';
      const meta = [d.date, items.length > 1 ? (i + 1) + ' of ' + items.length : '']
        .filter(Boolean).join(' · ');
      cap.innerHTML =
        (d.category ? '<b>' + d.category + '</b>' : '') +
        (d.title ? '<strong>' + d.title + '</strong> ' : '') +
        (d.caption || '') +
        (meta ? '<i>' + meta + '</i>' : '');
    };
    const open = el => {
      collect(); lastFocus = document.activeElement;
      show(items.indexOf(el));
      lb.classList.add('is-on'); document.body.style.overflow = 'hidden';
      $('#lbClose').focus();
    };
    const close = () => {
      lb.classList.remove('is-on'); document.body.style.overflow = '';
      if (lastFocus) lastFocus.focus();
    };

    document.addEventListener('click', e => {
      const t = e.target.closest('.gitem');
      if (t) open(t);
    });
    $('#lbClose').addEventListener('click', close);
    $('#lbPrev').addEventListener('click', () => show(i - 1));
    $('#lbNext').addEventListener('click', () => show(i + 1));
    lb.addEventListener('click', e => { if (e.target === lb) close(); });
    addEventListener('keydown', e => {
      if (!lb.classList.contains('is-on')) return;
      if (e.key === 'Escape') close();
      if (e.key === 'ArrowLeft') show(i - 1);
      if (e.key === 'ArrowRight') show(i + 1);
    });

    /* swipe */
    let x0 = null;
    lb.addEventListener('touchstart', e => x0 = e.touches[0].clientX, { passive: true });
    lb.addEventListener('touchend', e => {
      if (x0 === null) return;
      const dx = e.changedTouches[0].clientX - x0;
      if (Math.abs(dx) > 55) show(dx > 0 ? i - 1 : i + 1);
      x0 = null;
    }, { passive: true });

    window.DOTFIT_LB = { refresh: collect };
    collect();
  }

  /* ── Enquiry form ── */
  const form = $('#leadForm');
  if (form) {
    const wrap = form.closest('.form');
    form.addEventListener('submit', async e => {
      e.preventDefault();
      if (!form.reportValidity()) return;
      const d = Object.fromEntries(new FormData(form).entries());
      const btn = $('#leadSubmit');
      btn.textContent = 'Sending…'; btn.disabled = true;

      const summary = 'Hi Dotfit Fitness 👋\n\n' +
        'Name: ' + d.name + '\nPhone: ' + d.phone + '\nEmail: ' + d.email +
        '\nGoal: ' + d.goal + '\nPreferred training: ' + d.preference +
        (d.message ? '\nMessage: ' + d.message : '');

      try {
        if (DOTFIT.formEndpoint) {
          const r = await fetch(DOTFIT.formEndpoint, {
            method: 'POST', headers: { Accept: 'application/json' }, body: new FormData(form)
          });
          if (!r.ok) throw new Error('rejected');
        } else {
          window.open('https://wa.me/' + DOTFIT.whatsapp + '?text=' + encodeURIComponent(summary),
                      '_blank', 'noopener');
        }
        wrap.classList.add('is-sent');
        wrap.scrollIntoView({ behavior: reduced ? 'auto' : 'smooth', block: 'center' });
      } catch (err) {
        btn.textContent = 'Join Dotfit'; btn.disabled = false;
        alert('That did not send. Please message us on WhatsApp and we will take your details there.');
      }
    });
  }


  /* ── Membership plans: staggered entrance, price count-up, cursor glow ── */
  // Indian digit grouping (1,00,000) without relying on the browser's locale data
  const inr = n => {
    const d = String(Math.round(n));
    if (d.length <= 3) return d;
    return d.slice(0, -3).replace(/\B(?=(\d{2})+(?!\d))/g, ',') + ',' + d.slice(-3);
  };
  $$('[data-plans]').forEach(grid => {
    const amts = $$('.plan__amt[data-price]', grid);
    const countUp = () => amts.forEach((el, k) => {
      // counts down from the old price (data-from) to the new one, or up from 0
      const end = +el.dataset.price, from = +(el.dataset.from || 0);
      const card = el.closest('.plan');
      if (reduced) { el.textContent = inr(end); if (card) card.classList.add('is-dropped'); return; }
      const delay = k * 140 + 350, dur = from ? 1600 : 1300, t0 = performance.now() + delay;
      el.textContent = inr(from);
      const step = t => {
        const p = Math.min(Math.max((t - t0) / dur, 0), 1);
        el.textContent = inr(from + (end - from) * (1 - Math.pow(1 - p, 4)));
        if (p < 1) requestAnimationFrame(step);
        else if (card) card.classList.add('is-dropped');
      };
      requestAnimationFrame(step);
    });
    const reveal = () => { grid.classList.add('is-in'); countUp(); };
    if ('IntersectionObserver' in window && !reduced) {
      const pio = new IntersectionObserver(es => es.forEach(e => {
        if (e.isIntersecting) { reveal(); pio.disconnect(); }
      }), { threshold: .2 });
      pio.observe(grid);
    } else reveal();

    if (matchMedia('(hover: hover)').matches) $$('.plan', grid).forEach(card => {
      card.addEventListener('pointermove', e => {
        const r = card.getBoundingClientRect();
        card.style.setProperty('--mx', (e.clientX - r.left) + 'px');
        card.style.setProperty('--my', (e.clientY - r.top) + 'px');
      });
    });
  });


  /* ── Activity pages: upcoming vs past by Pune date, countdowns ──
     Cards are built into "Upcoming" or "Past" by tools/build_activities.py;
     on every visit an upcoming event whose end date has passed moves to
     "Past events" (newest first), so the pages never go stale. */
  const evUp = $('[data-ev-up]'), evPast = $('[data-ev-past]');
  if (evUp && evPast) {
    const ymdP = new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Kolkata' }).format(new Date());
    const dn = s => Date.UTC(+s.slice(0, 4), +s.slice(5, 7) - 1, +s.slice(8, 10)) / 864e5;
    const t0 = dn(ymdP);
    $$('.ev', evUp).forEach(ev => {
      if ('tbc' in ev.dataset) return;   // date not decided yet: stays upcoming, shows "Coming soon"
      const a = dn(ev.dataset.start) - t0, z = dn(ev.dataset.end) - t0;
      if (z < 0) { evPast.prepend(ev); return; }
      const label = a > 1 ? a + ' days to go' : a === 1 ? 'Tomorrow' : (a === 0 && z === 0) ? 'Today' : 'On now';
      $$('[data-event-count]', ev).forEach(el => { el.textContent = label; });
    });
    $$('.ev', evPast).forEach(ev => ev.classList.add('is-past'));
    // nothing upcoming: hide the Upcoming section and its menu link, point the header button at Past
    const anyUp = !!$('.ev', evUp);
    $$('[data-ev-up-sec],[data-ev-up-link]').forEach(el => { el.hidden = !anyUp; });
    // "Upcoming" and "How it works" are the same section: the sub-menu shows one of them
    $$('[data-ev-how-link]').forEach(el => { el.hidden = anyUp; });
    const nb = $('[data-ev-next-btn]');
    if (nb) { nb.href = anyUp ? '#upcoming' : '#past'; nb.textContent = anyUp ? "See what's next" : 'See past events'; }
    const pastE = $('[data-ev-past-empty]');
    if (pastE) pastE.hidden = !!$('.ev', evPast);
    // sub-nav: highlight the section in view, and slide the strip so the
    // highlighted link is always visible (phones: it scrolls sideways)
    // (only the visible links; #upcoming sits inside #how, so it follows #how)
    const sub = $$('.asub a').filter(a => !a.hidden);
    const strip = $('.asub__in'), bar = $('.asub');
    if (sub.length && strip) {
      const secOf = a => document.querySelector(a.getAttribute('href') === '#upcoming' ? '#how' : a.getAttribute('href'));
      const secs = sub.map(secOf);
      let current = null, lockUntil = 0;
      const centre = a => {
        const sr = strip.getBoundingClientRect(), ar = a.getBoundingClientRect();
        const left = strip.scrollLeft + (ar.left - sr.left) - (strip.clientWidth - ar.width) / 2;
        strip.scrollTo({ left: Math.max(0, left), behavior: reduced ? 'auto' : 'smooth' });
      };
      const setOn = a => {
        if (a === current) return;
        current = a;
        sub.forEach(x => x.classList.toggle('is-on', x === a));
        if (a) centre(a);
      };
      const pick = () => {
        if (performance.now() < lockUntil) return;
        const line = (bar ? bar.getBoundingClientRect().bottom : 0) + innerHeight * 0.25;
        let k = -1;
        secs.forEach((sec, n) => { if (sec && sec.getBoundingClientRect().top <= line) k = n; });
        // at the very bottom of the page, the last section counts as in view
        if (innerHeight + scrollY >= document.documentElement.scrollHeight - 4) k = secs.length - 1;
        setOn(k >= 0 ? sub[k] : null);
      };
      let ticking = false;
      addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(() => { ticking = false; pick(); }); } }, { passive: true });
      addEventListener('resize', pick);
      // tap/click: highlight and centre straight away; ignore the sections the
      // page passes on its way there
      sub.forEach(a => a.addEventListener('click', () => { setOn(a); lockUntil = performance.now() + 1100; setTimeout(pick, 1150); }));
      pick();
    }
  }

  /* ── Photo viewer: any [data-lb] link; same data-lb value = one gallery ──
     Swipe / arrows / keys to move; pinch, double-tap, double-click or ctrl+wheel
     to zoom (one finger then pans - it never changes the photo while zoomed);
     swipe down to close; thumbnails along the bottom. */
  if ($('[data-lb]')) {
    const pv = document.createElement('div');
    pv.className = 'pv'; pv.hidden = true;
    pv.setAttribute('role', 'dialog'); pv.setAttribute('aria-modal', 'true'); pv.setAttribute('aria-label', 'Photo viewer');
    const ico = d => '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="' + d + '"/></svg>';
    pv.innerHTML =
      '<div class="pv__bg" aria-hidden="true"></div>' +
      '<div class="pv__top"><span class="pv__n"></span><span class="pv__title"></span>' +
      '<button type="button" class="pv__zoom" aria-label="Zoom">' + ico('M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14zM20 20l-4.2-4.2M11 8v6M8 11h6') + '</button>' +
      '<button type="button" class="pv__x" aria-label="Close">' + ico('M6 6l12 12M18 6 6 18') + '</button></div>' +
      '<div class="pv__stage"><div class="pv__track">' +
      '<div class="pv__slide"><img alt="" draggable="false"><div class="pv__over" lang="mr" aria-hidden="true" hidden><span></span></div></div>'.repeat(3) +
      '</div></div>' +
      '<button type="button" class="pv__prev" aria-label="Previous photo">' + ico('M15 5l-7 7 7 7') + '</button>' +
      '<button type="button" class="pv__next" aria-label="Next photo">' + ico('M9 5l7 7-7 7') + '</button>' +
      '<div class="pv__foot"><p class="pv__cap"></p><div class="pv__thumbs" role="tablist" aria-label="All photos"></div>' +
      '<p class="pv__hint">Pinch or double-tap to zoom</p></div>';
    document.body.appendChild(pv);
    const stage = $('.pv__stage', pv), track = $('.pv__track', pv), slides = $$('.pv__slide', pv), imgs = slides.map(s => $('img', s));
    const num = $('.pv__n', pv), cap = $('.pv__cap', pv), title = $('.pv__title', pv), thumbs = $('.pv__thumbs', pv), bg = $('.pv__bg', pv);
    const ease = 'transform .42s cubic-bezier(.2,.8,.2,1)';
    let set = [], i = 0, back = null, W = 0;
    let s = 1, tx = 0, ty = 0;                       // zoom of the current photo
    const overs = slides.map(s => $('.pv__over', s));
    const cur = () => imgs[1];
    // overlay text sits on the photo's own box, so it lines up with the photo and zooms with it
    const layoutOver = n => { const ov = overs[n], im = imgs[n];
      if (ov.hidden || !im.offsetWidth) return;
      ov.style.left = im.offsetLeft + 'px'; ov.style.top = im.offsetTop + 'px';
      ov.style.width = im.offsetWidth + 'px'; ov.style.height = im.offsetHeight + 'px';
      $('span', ov).style.fontSize = Math.max(16, Math.min(56, im.offsetWidth * 0.075)) + 'px'; };
    imgs.forEach((im, n) => im.addEventListener('load', () => layoutOver(n)));
    const hint = $('.pv__hint', pv), mouse = matchMedia('(hover:hover)').matches;
    const setHint = () => { hint.textContent = s > 1.01
      ? (mouse ? 'Drag to look around · double-click to zoom out' : 'Drag to look around · double-tap to zoom out')
      : (mouse ? 'Double-click or Ctrl + scroll to zoom · ← → to move' : 'Pinch or double-tap to zoom'); };
    const wrap = k => (k + set.length) % set.length;
    const place = (dx = 0, anim = false) => { track.style.transition = anim ? ease : 'none'; track.style.transform = 'translate3d(' + (-W + dx) + 'px,0,0)'; };
    const base = () => {                              // displayed size of the photo at zoom 1
      const im = cur(), sw = stage.clientWidth, sh = stage.clientHeight;
      const nw = im.naturalWidth || sw, nh = im.naturalHeight || sh, r = Math.min(sw / nw, sh / nh);
      return { w: nw * r, h: nh * r, sw, sh };
    };
    const clampT = () => { const b = base();
      const mx = Math.max(0, (b.w * s - b.sw) / 2), my = Math.max(0, (b.h * s - b.sh) / 2);
      tx = Math.min(mx, Math.max(-mx, tx)); ty = Math.min(my, Math.max(-my, ty)); };
    const applyZoom = (anim = false) => { const im = cur();
      im.style.transition = anim ? 'transform .3s cubic-bezier(.2,.8,.2,1)' : 'none';
      im.style.transform = overs[1].style.transform = 'translate3d(' + tx + 'px,' + ty + 'px,0) scale(' + s + ')';
      overs[1].style.transition = im.style.transition;
      pv.classList.toggle('is-zoomed', s > 1.01); setHint(); };
    const zoomTo = (ns, px, py, anim) => {             // px,py: point relative to the stage centre
      ns = Math.min(4, Math.max(1, ns));
      tx = px - (px - tx) * (ns / s); ty = py - (py - ty) * (ns / s); s = ns;
      if (s <= 1.01) { s = 1; tx = ty = 0; }
      clampT(); applyZoom(anim); };
    const resetZoom = () => { s = 1; tx = ty = 0; imgs.concat(overs).forEach(im => { im.style.transition = 'none'; im.style.transform = ''; }); pv.classList.remove('is-zoomed'); setHint(); };
    const fill = () => {
      const k = [wrap(i - 1), i, wrap(i + 1)];
      imgs.forEach((im, n) => { const a = set[k[n]]; if (im.getAttribute('src') !== a.getAttribute('href')) im.src = a.getAttribute('href'); im.alt = n === 1 ? (a.dataset.cap || '') : '';
        const t = a.dataset.over || ''; overs[n].hidden = !t; $('span', overs[n]).textContent = t; layoutOver(n); });
      const a = set[i];
      num.textContent = (i + 1) + ' / ' + set.length;
      cap.textContent = a.dataset.cap || '';
      bg.style.backgroundImage = 'url("' + a.getAttribute('href') + '")';
      $$('button', thumbs).forEach((t, n) => { const on = n === i; t.classList.toggle('is-on', on); t.setAttribute('aria-selected', String(on));
        if (on) thumbs.scrollTo({ left: t.offsetLeft - (thumbs.clientWidth - t.offsetWidth) / 2, behavior: reduced ? 'auto' : 'smooth' }); });
      const many = set.length > 1;
      $('.pv__prev', pv).hidden = $('.pv__next', pv).hidden = !many; thumbs.hidden = !many;
    };
    let busy = false;
    const go = (dir) => {                             // dir: +1 next, -1 previous (animated slide)
      if (busy || set.length < 2) return;
      resetZoom();
      if (reduced) { i = wrap(i + dir); fill(); place(); return; }
      busy = true; place(-dir * W, true);
      setTimeout(() => { i = wrap(i + dir); fill(); place(); busy = false; }, 430);
    };
    const jump = k => { if (k === i) return; resetZoom(); i = wrap(k); fill(); place(); };
    const open = (a, list) => {
      back = a; set = list; i = Math.max(0, set.indexOf(a));
      const ev = a.closest('.ev'); title.textContent = ev ? ($('.ev__title', ev)?.firstChild?.textContent || '').trim() : '';
      thumbs.innerHTML = set.map((x, n) => '<button type="button" role="tab" aria-label="Photo ' + (n + 1) + '"><img src="' + x.getAttribute('href') + '" alt="" loading="lazy"></button>').join('');
      pv.hidden = false; document.documentElement.style.overflow = 'hidden';
      W = stage.clientWidth; resetZoom(); fill(); place(); requestAnimationFrame(() => [0, 1, 2].forEach(layoutOver));
      requestAnimationFrame(() => pv.classList.add('is-open'));
      $('.pv__x', pv).focus({ preventScroll: true });
    };
    const close = () => {
      pv.classList.remove('is-open');
      setTimeout(() => { pv.hidden = true; resetZoom(); }, reduced ? 0 : 260);
      document.documentElement.style.overflow = ''; if (back) back.focus({ preventScroll: true });
    };
    document.addEventListener('click', e => {
      const all = e.target.closest('[data-lb-all]');
      const a = all ? $('[data-lb="' + all.dataset.lbAll + '"]') : e.target.closest('[data-lb]');
      if (!a) return; e.preventDefault(); open(a, $$('[data-lb="' + a.dataset.lb + '"]'));
    });
    $('.pv__x', pv).addEventListener('click', close);
    $('.pv__prev', pv).addEventListener('click', () => go(-1));
    $('.pv__next', pv).addEventListener('click', () => go(1));
    $('.pv__zoom', pv).addEventListener('click', () => zoomTo(s > 1.01 ? 1 : 2.5, 0, 0, true));
    thumbs.addEventListener('click', e => { const b = e.target.closest('button'); if (b) jump($$('button', thumbs).indexOf(b)); });
    document.addEventListener('keydown', e => { if (pv.hidden) return;
      if (e.key === 'Escape') close(); else if (e.key === 'ArrowLeft') go(-1); else if (e.key === 'ArrowRight') go(1);
      else if (e.key === '+' || e.key === '=') zoomTo(s * 1.5, 0, 0, true); else if (e.key === '-') zoomTo(s / 1.5, 0, 0, true); });
    addEventListener('resize', () => { if (pv.hidden) return; W = stage.clientWidth; place(); clampT(); applyZoom(); [0, 1, 2].forEach(layoutOver); });

    // ── gestures (pointer events: touch, pen and mouse) ──
    const pts = new Map();
    let mode = null, downOnImg = false, sx = 0, sy = 0, st = 0, t0x = 0, t0y = 0, d0 = 0, s0 = 1, lastTap = 0, lastX = 0, lastY = 0, moved = false, tapTimer = null;
    const rel = (x, y) => { const r = stage.getBoundingClientRect(); return [x - r.left - r.width / 2, y - r.top - r.height / 2]; };
    const two = () => { const [a, b] = [...pts.values()]; return { d: Math.hypot(a.x - b.x, a.y - b.y), x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 }; };
    stage.addEventListener('pointerdown', e => {
      if (busy) return;
      downOnImg = e.target.tagName === 'IMG';
      stage.setPointerCapture(e.pointerId);
      pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (pts.size === 2) {                         // pinch starts: never a swipe
        const g = two(); mode = 'pinch'; d0 = g.d; s0 = s; t0x = tx; t0y = ty;
        const [px, py] = rel(g.x, g.y); sx = px; sy = py; place(0); moved = true;
      } else if (pts.size === 1) {
        mode = s > 1.01 ? 'pan' : 'idle'; sx = e.clientX; sy = e.clientY; st = performance.now(); t0x = tx; t0y = ty; moved = false;
      }
    });
    stage.addEventListener('pointermove', e => {
      if (!pts.has(e.pointerId)) return;
      pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (mode === 'pinch' && pts.size === 2) {
        const g = two(), [px, py] = rel(g.x, g.y), ns = Math.min(4, Math.max(1, s0 * g.d / d0));
        // keep the point between the fingers under the fingers
        tx = px - (sx - t0x) * (ns / s0); ty = py - (sy - t0y) * (ns / s0); s = ns; clampT(); applyZoom();
        return;
      }
      const dx = e.clientX - sx, dy = e.clientY - sy;
      if (!moved && Math.hypot(dx, dy) > 8) moved = true;
      if (mode === 'pan') { tx = t0x + dx; ty = t0y + dy; clampT(); applyZoom(); return; }
      if (mode === 'idle' && moved && set.length) mode = Math.abs(dx) > Math.abs(dy) ? (set.length > 1 ? 'swipe' : 'none') : (dy > 0 ? 'down' : 'none');
      if (mode === 'swipe') place(dx);
      if (mode === 'down') { stage.style.transform = 'translate3d(0,' + dy + 'px,0) scale(' + (1 - Math.min(dy, 400) / 2000) + ')'; pv.style.setProperty('--fade', String(1 - Math.min(dy, 300) / 400)); }
    });
    const end = e => {
      if (!pts.has(e.pointerId)) return;
      pts.delete(e.pointerId);
      const dx = e.clientX - sx, dy = e.clientY - sy, dt = performance.now() - st;
      if (mode === 'pinch') {                       // one finger left: carry on panning with it
        if (s <= 1.01) { s = 1; tx = ty = 0; applyZoom(true); }
        if (pts.size === 1) { const p = [...pts.values()][0]; mode = s > 1.01 ? 'pan' : 'none'; sx = p.x; sy = p.y; t0x = tx; t0y = ty; }
        else mode = null;
        return;
      }
      if (mode === 'swipe') {
        const fast = Math.abs(dx) / Math.max(dt, 1) > 0.45;
        if (Math.abs(dx) > W * 0.18 || (fast && Math.abs(dx) > 30)) go(dx < 0 ? 1 : -1); else place(0, true);
      } else if (mode === 'down') {
        stage.style.transition = 'transform .3s cubic-bezier(.2,.8,.2,1)';
        if (dy > 110) close(); stage.style.transform = ''; pv.style.removeProperty('--fade');
        setTimeout(() => { stage.style.transition = ''; }, 320);
      } else if (!moved && dt < 300) {              // a tap
        const now = performance.now(), [px, py] = rel(e.clientX, e.clientY);
        if (now - lastTap < 300 && Math.hypot(e.clientX - lastX, e.clientY - lastY) < 30) {   // double tap / double click: zoom
          clearTimeout(tapTimer); lastTap = 0;
          if (s > 1.01) zoomTo(1, 0, 0, true); else zoomTo(2.5, px, py, true);
        } else {
          lastTap = now; lastX = e.clientX; lastY = e.clientY;
          const onImg = downOnImg;
          tapTimer = setTimeout(() => {               // single tap: show/hide the bars (touch) or close when clicking beside the photo (mouse)
            if (e.pointerType === 'mouse') { if (!onImg && s <= 1.01) close(); }
            else pv.classList.toggle('is-bare');
          }, 300);
        }
      }
      mode = null;
    };
    stage.addEventListener('pointerup', end);
    stage.addEventListener('pointercancel', end);
    stage.addEventListener('wheel', e => {            // trackpad pinch / ctrl+wheel zoom
      if (!e.ctrlKey) return; e.preventDefault();
      const [px, py] = rel(e.clientX, e.clientY); zoomTo(s * Math.exp(-e.deltaY / 200), px, py);
    }, { passive: false });
  }

  /* ── Gallery tiles: rise in one after another when the gallery comes into view ── */
  const gals = $$('.gal__grid');
  if (gals.length) {
    gals.forEach(g => $$('.gal__tile', g).forEach((t, n) => t.style.setProperty('--i', n)));
    if ('IntersectionObserver' in window && !reduced) {
      const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -10% 0px' });
      gals.forEach(g => { g.classList.add('is-wait'); io.observe(g); });
    }
  }

  /* ── Hero "Upcoming" event pill (index.html, content/events.json) ──
     Shows the next event that hasn't finished (Pune date) with a live
     countdown; past events hide themselves. Tapping it opens the event's page. */
  const evps = $$('[data-event]');
  if (evps.length) {
    const ymdPune = new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Kolkata' }).format(new Date());
    const dayN = s => Date.UTC(+s.slice(0, 4), +s.slice(5, 7) - 1, +s.slice(8, 10)) / 864e5;
    const t = dayN(ymdPune);
    const next = evps.find(e => 'tbc' in e.dataset || dayN(e.dataset.end || e.dataset.start) >= t);
    if (next && 'tbc' in next.dataset) next.hidden = false;
    else if (next) {
      const a = dayN(next.dataset.start) - t, z = dayN(next.dataset.end || next.dataset.start) - t;
      const label = a > 1 ? a + ' days to go' : a === 1 ? 'Tomorrow' : (a === 0 && z === 0) ? 'Today' : 'On now';
      $$('[data-event-count]', next).forEach(el => { el.textContent = label; });
      next.hidden = false;
    }
  }

  /* ── FAQ topics (contact.html): show one topic or all ── */
  const faqList = $('#faqList');
  if (faqList) {
    const box = $('.faqx__chips');
    box.addEventListener('click', e => {
      const b = e.target.closest('[data-faq]'); if (!b) return;
      $$('[data-faq]', box).forEach(x => x.setAttribute('aria-pressed', String(x === b)));
      const t = b.dataset.faq;
      swapGrid(faqList, () => $$('.faqx__group', faqList).forEach(g => { g.hidden = !(t === 'all' || g.dataset.topic === t); }));
    });
  }

  /* ── Personal training price card: spotlight follows the cursor ── */
  if (matchMedia('(hover:hover)').matches) $$('.ptx__card').forEach(c => c.addEventListener('pointermove', e => {
    const r = c.getBoundingClientRect();
    c.style.setProperty('--mx', (e.clientX - r.left) + 'px'); c.style.setProperty('--my', (e.clientY - r.top) + 'px');
  }));

  /* ── Team (team.html, home preview): role filters + cursor spotlight ── */
  const tmGrid = $('#teamGrid');
  if (tmGrid) {
    const cards = $$('.tm', tmGrid);
    const box = $('.tm-filters');
    if (box) box.addEventListener('click', e => {
      const b = e.target.closest('[data-team]'); if (!b) return;
      $$('[data-team]', box).forEach(x => x.setAttribute('aria-pressed', String(x === b)));
      const g = b.dataset.team;
      swapGrid(tmGrid, () => cards.forEach(c => { c.hidden = !(g === 'all' || c.dataset.group === g); }));
    });
  }
  if (matchMedia('(hover:hover)').matches) $$('.tm').forEach(c => c.addEventListener('pointermove', e => {
    const r = c.getBoundingClientRect();
    c.style.setProperty('--mx', (e.clientX - r.left) + 'px'); c.style.setProperty('--my', (e.clientY - r.top) + 'px');
  }));

  /* ── Packed timetable grid: each card spans as many 6px rows as it is
     tall, so cards of different heights sit snugly in left-to-right order
     instead of leaving holes under the short ones. ── */
  $$('.ttgrid').forEach(grid => {
    if (!('ResizeObserver' in window)) return;
    grid.classList.add('is-packed');
    const fit = card => { const h = card.offsetHeight;   // layout height, ignores hover/fade transforms
      card.style.gridRowEnd = h ? 'span ' + Math.ceil((h + parseFloat(getComputedStyle(card).marginBottom)) / 6) : ''; };
    const ro = new ResizeObserver(es => es.forEach(e => fit(e.target)));
    $$('.ttc', grid).forEach(c => { fit(c); ro.observe(c); });
  });

  /* ── Weekly timetable (classes.html, and the preview on index.html) ──
     Day / batch / class filters combine (AND). Today (Pune time) is marked
     on the day strip and in every card; today's batches get a live chip.
     The home preview has no filters — only the live chips and today bar. */
  const ttGrid = $('#classGrid') || $('.ttgrid');
  if (ttGrid) {
    const KEYS = ['sun','mon','tue','wed','thu','fri','sat'];
    const todayKey = KEYS[now.day];
    const cards = $$('.ttc', ttGrid), empty = $('#classEmpty');
    const st = { cat: 'all', day: 'all', time: 'all' };
    const toDec = t => { const m = String(t).match(/(\d{1,2}):(\d{2})\s*(AM|PM)/i);
      if (!m) return null; let h = +m[1] % 12; if (/pm/i.test(m[3])) h += 12; return h + (+m[2]) / 60; };
    const dur = h => { const H = Math.floor(h), M = Math.round((h - H) * 60); return (H ? H + 'h ' : '') + M + 'm'; };

    // Day strip: date under each day; today is marked by its outline only
    const ymd = new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Kolkata' }).format(new Date());
    const base = new Date(ymd + 'T00:00:00');
    $$('.tt-day[data-classday]').forEach(b => {
      const k = b.dataset.classday; if (k === 'all') return;
      const ahead = (KEYS.indexOf(k) - now.day + 7) % 7;
      const d = new Date(base); d.setDate(base.getDate() + ahead);
      b.querySelector('small').textContent = d.getDate() + ' ' + d.toLocaleDateString('en-IN', { month: 'short' });
      if (ahead === 0) b.classList.add('is-today');
    });
    $$('.ttb__week i[data-d="' + todayKey + '"]').forEach(i => i.classList.add('is-today'));

    // Home preview bar: "Today · Sun 6 Dec"
    const todayEl = $('[data-tt-today]');
    if (todayEl) todayEl.textContent = 'Today · ' + base.toLocaleDateString('en-IN', { weekday: 'short', day: 'numeric', month: 'short' });

    // Live status for today's batches
    const live = () => {
      cards.forEach(c => c.classList.remove('is-today'));
      $$('.ttb', ttGrid).forEach(b => {
        const chip = $('.ttb__live', b); chip.className = 'ttb__live'; chip.textContent = '';
        if (!(b.dataset.days || '').split(' ').includes(todayKey)) return;
        b.closest('.ttc').classList.add('is-today');
        const a = toDec(b.dataset.start), z = toDec(b.dataset.end), t = puneNow().dec;
        if (a == null || z == null) return;
        if (t < a) { chip.textContent = a - t <= 12 ? 'Today · starts in ' + dur(a - t) : 'Today'; chip.classList.add('is-soon'); }
        else if (t < z) { chip.textContent = 'On now'; chip.classList.add('is-on'); }
        else { chip.textContent = 'Done for today'; chip.classList.add('is-done'); }
      });
    };
    live(); setInterval(live, 60000);

    // "Book" on a batch: carry the class, the day the visitor picked (or the batch's next day)
    // and the start time to the booking form, which selects them for the visitor.
    ttGrid.addEventListener('click', e => {
      const a = e.target.closest('.ttb__book'); if (!a) return;
      const b = a.closest('.ttb'), bd = (b.dataset.days || '').split(' ').filter(Boolean), start = toDec(b.dataset.start);
      let day = st.day;
      if (!bd.includes(day)) {
        const ahead = k => { const x = (KEYS.indexOf(k) - now.day + 7) % 7; return x === 0 && start <= now.dec + 1 ? 7 : x; };
        day = bd.slice().sort((p, q) => ahead(p) - ahead(q))[0];
      }
      const hh = String(Math.floor(start)).padStart(2, '0'), mm = String(Math.round((start % 1) * 60)).padStart(2, '0');
      const [pq, hash] = a.getAttribute('href').split('#'), [path, q] = pq.split('?');
      const p = new URLSearchParams(q || ''); p.set('day', day); p.set('time', hh + ':' + mm);
      a.setAttribute('href', path + '?' + p.toString().replace(/%3A/g, ':') + (hash ? '#' + hash : ''));
    });

    // Sliding indicator on the Morning / Evening switch
    const seg = $('#classTimeFilters'), ind = seg && $('.tt-seg__ind', seg);
    const moveInd = () => { const b = $('[aria-pressed="true"]', seg); if (!b || !ind) return;
      ind.style.width = b.offsetWidth + 'px'; ind.style.transform = 'translateX(' + b.offsetLeft + 'px)'; };

    const render = () => {
      let any = false;
      cards.forEach(card => {
        const catOk = st.cat === 'all' || card.dataset.cat === st.cat;
        let has = false;
        $$('.ttb', card).forEach(b => {
          const ok = catOk && (st.day === 'all' || (b.dataset.days || '').split(' ').includes(st.day))
                           && (st.time === 'all' || b.dataset.batch === st.time);
          b.hidden = !ok; if (ok) has = true;
        });
        card.hidden = !has;
        any = any || has;
      });
      if (empty) empty.hidden = any;
    };
    const apply = instant => { moveInd(); if (instant) render(); else swapGrid(ttGrid, render); };
    const wire = (id, key, attr) => { const box = document.getElementById(id); if (!box) return;
      box.addEventListener('click', e => { const b = e.target.closest('[data-' + attr + ']'); if (!b) return;
        $$('[data-' + attr + ']', box).forEach(x => x.setAttribute('aria-pressed', String(x === b)));
        st[key] = b.dataset[attr.replace(/-./g, m => m[1].toUpperCase())]; apply(); }); };
    wire('classCatFilters', 'cat', 'classcat');
    wire('classDayFilters', 'day', 'classday');
    wire('classTimeFilters', 'time', 'classtime');
    const reset = $('#classReset');
    if (reset) reset.addEventListener('click', () => {
      ['classcat', 'classday', 'classtime'].forEach(a => $$('[data-' + a + ']').forEach(x => x.setAttribute('aria-pressed', String(x.dataset[a] === 'all'))));
      st.cat = st.day = st.time = 'all'; apply(); });
    addEventListener('resize', moveInd, { passive: true });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(moveInd);
    apply(true);
  }

  /* ── Trial slot booking (membership.html) ──
     Slots come from content/membership.json via tools/build_membership.py.
     With DOTFIT.formEndpoint set, the booking is POSTed there; otherwise it
     is handed to WhatsApp as a pre-filled message. Either way the gym
     confirms the slot — a static site cannot hold a slot by itself. */
  const tForm = $('#trialForm'), tCfgEl = $('#trialConfig');
  if (tForm && tCfgEl) {
    const cfg = JSON.parse(tCfgEl.textContent);
    const KEYS = ['sun','mon','tue','wed','thu','fri','sat'];
    const dayBox = $('#trialDays'), slotBox = $('#trialSlots');
    const inDate = $('#t-date'), inSlot = $('#t-slot');
    const wrap = tForm.closest('.form');
    const label12 = hm => { const [h, m] = hm.split(':').map(Number); return fmt(h + m / 60); };

    // Today's date in Pune, independent of the visitor's timezone
    const ymd = new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Kolkata' }).format(new Date());
    const base = new Date(ymd + 'T00:00:00');
    // Days and times come from the gym slots, or from the chosen class's batches
    let days = [], labels = {}, fees = {};
    const typeSel = $('#t-type');
    const currentClass = () => { const o = typeSel.selectedOptions[0]; return o && o.dataset.class ? cfg.classes[o.dataset.class] : null; };
    const buildDays = () => {
      const cls = currentClass();
      const map = cls ? cls.slots : cfg.slots; labels = cls ? cls.labels : {}; fees = cls ? (cls.fees || {}) : {};
      days = [];
      for (let i = 0; i < 21 && days.length < cfg.daysAhead; i++) {
        const d = new Date(base); d.setDate(base.getDate() + i);
        const slots = (map[KEYS[d.getDay()]] || []).map(s => ({ s, past: i === 0 && (+s.split(':')[0] + +s.split(':')[1] / 60) <= now.dec + 1 }));
        if (!slots.length || slots.every(x => x.past)) continue;
        days.push({ d, slots, i });
      }
    };
    const dayLabel = x => x.i === 0 ? 'Today' : x.i === 1 ? 'Tomorrow'
      : x.d.toLocaleDateString('en-IN', { weekday: 'short' });
    const dateLabel = x => x.d.toLocaleDateString('en-IN', { day: 'numeric', month: 'short' });
    const fullLabel = x => x.d.toLocaleDateString('en-IN', { weekday: 'long', day: 'numeric', month: 'long' });
    const renderDays = () => {
      buildDays(); inDate.value = ''; inSlot.value = '';
      const cls = currentClass();
      $('#l-day').textContent = cls ? 'Pick a day — ' + cls.name + ' runs on these' : 'Pick a day';
      dayBox.innerHTML = days.length ? days.map((x, n) =>
        '<button type="button" class="filter" aria-pressed="false" data-day="' + n + '" style="--k:' + n + '">' +
        dayLabel(x) + '<small>' + dateLabel(x) + '</small></button>').join('')
        : '<p class="slotpick__empty">No batches in the next week — message us and we will find a time.</p>';
      slotBox.innerHTML = '<p class="slotpick__empty">Choose a day first.</p>';
    };
    renderDays();
    typeSel.addEventListener('change', renderDays);

    const pick = (box, btn) => $$('.filter', box).forEach(b => b.setAttribute('aria-pressed', String(b === btn)));
    const showSlots = n => {
      const x = days[n];
      inDate.value = fullLabel(x); inSlot.value = '';
      slotBox.innerHTML = x.slots.map((o, k) =>
        '<button type="button" class="filter" aria-pressed="false" data-slot="' + o.s + '" style="--k:' + k + '"' +
        (o.past ? ' disabled aria-disabled="true"' : '') + '>' + label12(o.s) +
        (labels[o.s] ? '<small>' + labels[o.s] + (fees[o.s] ? ' · ' + fees[o.s] : '') + '</small>' : '') + '</button>').join('');
    };

    // Preselect what the visitor came for. ?class=zumba / ?try=pt|nutrition|gym
    // or a list of section ids from the page they clicked on (?try=zumba,group).
    // Anything unknown falls back to a gym trial, so the dropdown is never empty.
    const ALIAS = { 'personal-training': 'pt', personal: 'pt', 'one-on-one': 'pt', online: 'pt',
                    nutrition: 'nutrition', 'nutrition-shop': 'nutrition', shop: 'nutrition' };
    const choose = list => {
      const sel = $('#t-type');
      for (const raw of list) {
        const k = ALIAS[raw] || raw; if (!k) continue;
        const opt = $('option[data-class="' + CSS.escape(k) + '"], option[data-try="' + CSS.escape(k) + '"]', sel);
        if (opt) { opt.selected = true; renderDays(); return true; }
      }
      return false;
    };
    const qs = new URLSearchParams(location.search);
    const wanted = [qs.get('class'), ...(qs.get('try') || '').split(',')].filter(Boolean);
    if (!choose(wanted)) choose(['gym']);
    // in-page "Book a trial" links on this page (#trial) use their section too
    document.addEventListener('click', e => {
      const a = e.target.closest('a[href="#trial"]'); if (!a) return;
      const ids = []; for (let n = a; n && ids.length < 4; n = n.parentElement) if (n.id && n.id !== 'trial' && n.id !== 'main') ids.push(n.id);
      if (!choose(a.dataset.try ? [a.dataset.try] : ids) && !$('#t-type').value) choose(['gym']);
    });

    dayBox.addEventListener('click', e => {
      const b = e.target.closest('[data-day]'); if (!b) return;
      pick(dayBox, b); showSlots(+b.dataset.day); $('#f-day').classList.remove('is-bad');
    });
    slotBox.addEventListener('click', e => {
      const b = e.target.closest('[data-slot]'); if (!b || b.disabled) return;
      pick(slotBox, b); inSlot.value = label12(b.dataset.slot) + (labels[b.dataset.slot] ? ' (' + labels[b.dataset.slot].split(' · ')[0] + (fees[b.dataset.slot] ? ', ' + fees[b.dataset.slot] : '') + ')' : ''); $('#f-slot').classList.remove('is-bad');
    });

    // From a timetable Book button: also pick the day and the start time that were clicked
    // (?day=wed&time=10:00). The nearest matching date is chosen; anything missing is skipped.
    const pDay = qs.get('day'), pTime = qs.get('time');
    if (pDay && KEYS.includes(pDay)) {
      const n = days.findIndex(x => KEYS[x.d.getDay()] === pDay);
      const db = n >= 0 && $('[data-day="' + n + '"]', dayBox);
      if (db) { db.click(); const sb = pTime && $('[data-slot="' + pTime + '"]', slotBox); if (sb && !sb.disabled) sb.click(); }
    }

    const meter = $('#trialMeter'), stepN = $('#trialStep'), stepT = $('#trialStepText');
    const progress = () => {
      if (!meter) return;
      const details = $('#t-name').value.trim().length > 1 && /^[0-9+ ]{10,14}$/.test($('#t-phone').value.trim());
      const session = !!$('#t-type').value && !!inDate.value;
      const time = !!inSlot.value;
      const done = details + (details && session) + (details && session && time);
      meter.style.width = (done / 3 * 100) + '%';
      meter.parentElement.classList.toggle('is-done', done === 3);
      stepN.textContent = done === 3 ? 'All set' : 'Step ' + (done + 1) + ' of 3';
      stepT.textContent = ['Your details', 'Session & day', 'Pick a time', 'Ready to send'][done];
    };
    ['input', 'change', 'click'].forEach(ev => tForm.addEventListener(ev, () => requestAnimationFrame(progress)));
    progress();

    tForm.addEventListener('submit', async e => {
      e.preventDefault();
      const okDay = !!inDate.value, okSlot = !!inSlot.value;
      $('#f-day').classList.toggle('is-bad', !okDay);
      $('#f-slot').classList.toggle('is-bad', okDay && !okSlot);
      if (!tForm.reportValidity() || !okDay || !okSlot) return;
      const d = Object.fromEntries(new FormData(tForm).entries());
      const msg = waMsg("I'd like to book a *trial session*.", null,
        ['Name: ' + d.name, 'Phone: ' + d.phone, 'Trial for: ' + d.type,
         'Day: ' + d.date, 'Time: ' + d.slot].concat(d.note ? ['Note: ' + d.note] : []))
        .replace('Thank you!', 'Please confirm my slot. Thank you!');
      const waLink2 = waLink(msg);
      const btn = $('#trialSubmit');
      $('#trialWhen').textContent = d.date + ', ' + d.slot;
      $('#trialWa').href = waLink2;
      if (DOTFIT.formEndpoint) {
        btn.textContent = 'Sending…'; btn.disabled = true;
        try {
          const r = await fetch(DOTFIT.formEndpoint, { method: 'POST', headers: { Accept: 'application/json' }, body: new FormData(tForm) });
          if (!r.ok) throw new Error('rejected');
          wrap.classList.add('is-sent', 'via-form');
        } catch (err) {
          btn.textContent = 'Request this slot'; btn.disabled = false;
          alert('That did not send. Please use the WhatsApp button and we will book you there.');
          return;
        }
      } else {
        window.open(waLink2, '_blank', 'noopener');
        wrap.classList.add('is-sent');
      }
      wrap.scrollIntoView({ behavior: reduced ? 'auto' : 'smooth', block: 'center' });
    });
  }
  // Activity page header photo: fade it in (and start the slow zoom) only once
  // the image has loaded, so it never pops in halfway through the animation.
  $$('.ahero__bg[data-wait]').forEach(bg => {
    const m = /url\(["']?([^"')]+)["']?\)/.exec(getComputedStyle(bg).backgroundImage);
    const show = () => requestAnimationFrame(() => bg.removeAttribute('data-wait'));
    if (!m) return show();
    const img = new Image();
    let done = false;
    const go = () => { if (!done) { done = true; show(); } };
    img.onload = img.onerror = () => (img.decode ? img.decode().catch(() => {}) : Promise.resolve()).then(go);
    img.src = m[1];
    setTimeout(go, 4000);
  });

})();
