/* Eazy F&I Solutions: 2026 redesign. No framework; Lenis (MIT) for smooth wheel scrolling on desktop. */
(function () {
  'use strict';
  window.__eazy = true;
  var doc = document.documentElement;
  doc.classList.add('js');
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var desktop = window.matchMedia('(min-width: 1000px)');
  var LIVE = location.hostname === 'eazyfi.co.za';

  /* Smooth scrolling (desktop wheel only; touch stays native) */
  var lenis = null;
  if (!reduce && window.Lenis) {
    lenis = new window.Lenis({ lerp: 0.11, wheelMultiplier: 1, smoothWheel: true, syncTouch: false });
    var raf = function (t) { lenis.raf(t); requestAnimationFrame(raf); };
    requestAnimationFrame(raf);
  }
  function scrollToEl(el) {
    if (!el) return;
    if (lenis) lenis.scrollTo(el, { offset: -90, duration: 1.2 });
    else el.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' });
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest('a[href^="#"]');
    if (!a) return;
    var id = a.getAttribute('href');
    if (id.length < 2) return;
    var el = document.querySelector(id);
    if (!el) return;
    e.preventDefault();
    closeMenu();
    scrollToEl(el);
    history.replaceState(null, '', id);
  });

  /* Nav: glass after the hero top, hides on scroll down, shows on scroll up */
  var nav = document.querySelector('.nav');
  var bar = document.querySelector('.progress');
  var dock = document.querySelector('.dock');
  var lastY = window.scrollY;
  function onScroll() {
    var y = window.scrollY;
    var max = doc.scrollHeight - window.innerHeight;
    if (bar) bar.style.transform = 'scaleX(' + (max > 0 ? Math.min(1, y / max) : 0) + ')';
    if (nav) {
      nav.classList.toggle('is-solid', y > 24);
      if (!doc.classList.contains('menu-open')) nav.classList.toggle('is-hidden', y > 320 && y > lastY + 2);
      if (y < lastY - 2) nav.classList.remove('is-hidden');
    }
    if (dock) dock.classList.toggle('is-shown', y > window.innerHeight * 0.6 && y < max - 160);
    lastY = y;
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  /* Mobile menu */
  var burger = document.querySelector('.nav__burger');
  function closeMenu() {
    if (!doc.classList.contains('menu-open')) return;
    doc.classList.remove('menu-open');
    if (burger) burger.setAttribute('aria-expanded', 'false');
    if (lenis) lenis.start();
  }
  if (burger) {
    burger.addEventListener('click', function () {
      var open = !doc.classList.contains('menu-open');
      doc.classList.toggle('menu-open', open);
      burger.setAttribute('aria-expanded', String(open));
      if (lenis) { open ? lenis.stop() : lenis.start(); }
      if (open && nav) nav.classList.remove('is-hidden');
    });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeMenu(); });
    desktop.addEventListener('change', closeMenu);
  }

  /* Headline lines rise in */
  requestAnimationFrame(function () { requestAnimationFrame(function () { document.body.classList.add('is-ready'); }); });

  /* Reveal on scroll */
  var revealEls = [].slice.call(document.querySelectorAll('[data-reveal], [data-count-group], .stat'));
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        en.target.classList.add('is-in');
        if (en.target.hasAttribute('data-count-group') || en.target.classList.contains('stat')) runCounters(en.target);
        io.unobserve(en.target);
      });
    }, { rootMargin: '0px 0px -10% 0px', threshold: 0.12 });
    revealEls.forEach(function (el) { io.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add('is-in'); });
  }

  /* Count-up numbers. The markup holds the real figure; we only animate towards it. */
  function runCounters(scope) {
    [].slice.call(scope.querySelectorAll('[data-count]')).forEach(function (el) {
      if (el.dataset.done) return;
      el.dataset.done = '1';
      var target = parseFloat(el.dataset.count);
      var dec = (el.dataset.count.split('.')[1] || '').length;
      var sep = el.dataset.sep === ',';
      var start = performance.now(), dur = 1600;
      var fmt = function (v) {
        var s = v.toFixed(dec);
        return sep ? s.replace(/\B(?=(\d{3})+(?!\d))/g, ',') : s;
      };
      var final = el.textContent;
      (function tick(now) {
        var p = Math.min(1, (now - start) / dur);
        var e = 1 - Math.pow(1 - p, 4);
        el.textContent = fmt(target * e);
        if (p < 1) requestAnimationFrame(tick); else el.textContent = final;
      })(start);
    });
  }

  /* Spotlight cards follow the pointer */
  if (window.matchMedia('(hover: hover)').matches) {
    document.addEventListener('pointermove', function (e) {
      var card = e.target.closest && e.target.closest('.spot');
      if (!card) return;
      var r = card.getBoundingClientRect();
      card.style.setProperty('--mx', (e.clientX - r.left) + 'px');
      card.style.setProperty('--my', (e.clientY - r.top) + 'px');
    }, { passive: true });
  }

  /* The road: the blue line fills as you scroll and each step lights up when the line reaches it */
  var roads = [].slice.call(document.querySelectorAll('[data-road]'));
  function updateRoads() {
    var vh = window.innerHeight;
    roads.forEach(function (road) {
      var r = road.getBoundingClientRect();
      var horizontal = desktop.matches && road.classList.contains('road--h');
      var p;
      if (horizontal) p = (vh * 0.78 - r.top) / (vh * 0.45);
      else p = (vh * 0.62 - r.top) / r.height;
      p = Math.max(0, Math.min(1, p));
      if (reduce) p = 1;
      road.style.setProperty('--p', p.toFixed(4));
      var steps = road.querySelectorAll('.road__step');
      var n = steps.length;
      [].forEach.call(steps, function (s, i) {
        var at = horizontal ? (n > 1 ? i / (n - 1) : 0) : (s.offsetTop / Math.max(1, r.height));
        s.classList.toggle('is-on', p >= at - 0.001 && p > 0);
      });
    });
  }
  if (roads.length) {
    window.addEventListener('scroll', updateRoads, { passive: true });
    window.addEventListener('resize', updateRoads);
    updateRoads();
  }

  /* Testimonials: pinned sideways scroll on desktop, swipe row with a progress bar on phones */
  var qs = document.querySelector('[data-quotes]');
  if (qs) {
    var track = qs.querySelector('.quotes__track');
    var qbar = qs.querySelector('.quotes__bar i');
    var pin = !reduce;
    var sizeQuotes = function () {
      if (desktop.matches && pin) {
        qs.classList.add('quotes--pin');
        var shift = track.scrollWidth - track.parentElement.clientWidth;
        qs.style.height = (window.innerHeight + Math.max(0, shift) + 200) + 'px';
      } else {
        qs.classList.remove('quotes--pin');
        qs.style.height = '';
        track.style.transform = '';
      }
      moveQuotes();
    };
    var moveQuotes = function () {
      if (qs.classList.contains('quotes--pin')) {
        var r = qs.getBoundingClientRect();
        var total = qs.offsetHeight - window.innerHeight;
        var p = Math.max(0, Math.min(1, -r.top / Math.max(1, total)));
        var shift = track.scrollWidth - track.parentElement.clientWidth;
        track.style.transform = 'translate3d(' + (-p * shift) + 'px,0,0)';
        if (qbar) qbar.style.width = (p * 100) + '%';
      } else if (qbar) {
        var max = track.scrollWidth - track.clientWidth;
        qbar.style.width = (max > 0 ? Math.max(8, (track.scrollLeft / max) * 100) : 100) + '%';
      }
    };
    window.addEventListener('scroll', moveQuotes, { passive: true });
    track.addEventListener('scroll', moveQuotes, { passive: true });
    window.addEventListener('resize', sizeQuotes);
    desktop.addEventListener('change', sizeQuotes);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(sizeQuotes);
    sizeQuotes();
  }

  /* Gentle parallax on marked layers */
  var par = [].slice.call(document.querySelectorAll('[data-parallax]'));
  if (par.length && !reduce) {
    var movePar = function () {
      par.forEach(function (el) {
        var speed = parseFloat(el.dataset.parallax) || 0.15;
        var r = el.parentElement.getBoundingClientRect();
        el.style.transform = 'translate3d(0,' + (r.top * -speed).toFixed(1) + 'px,0)';
      });
    };
    window.addEventListener('scroll', movePar, { passive: true });
    movePar();
  }

  /* Business hours: mark today (SAST) */
  var hours = document.querySelectorAll('[data-days]');
  if (hours.length) {
    var day = new Date(new Date().toLocaleString('en-US', { timeZone: 'Africa/Johannesburg' })).getDay();
    [].forEach.call(hours, function (row) {
      if (row.dataset.days.split(',').indexOf(String(day)) > -1) row.classList.add('is-today');
    });
  }

  /* Footer year */
  [].forEach.call(document.querySelectorAll('[data-year]'), function (el) { el.textContent = new Date().getFullYear(); });

  /* Forms: check required fields, send to Formspree on the live site only */
  [].forEach.call(document.querySelectorAll('form[data-validate]'), function (form) {
    var note = form.querySelector('.form-note');
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var ok = true, first = null;
      [].forEach.call(form.querySelectorAll('[required]'), function (f) {
        var wrap = f.closest('.field, .consent');
        var bad = f.type === 'checkbox' ? !f.checked : !f.value.trim() || (f.type === 'email' && !/^\S+@\S+\.\S+$/.test(f.value));
        if (wrap) wrap.classList.toggle('has-error', bad);
        if (bad) { ok = false; if (!first) first = f; }
      });
      if (!ok) {
        if (note) { note.className = 'form-note is-err'; note.textContent = 'Please complete the required fields.'; }
        if (first) first.focus();
        return;
      }
      if (!LIVE) {
        if (note) { note.className = 'form-note is-warn'; note.textContent = 'This is a preview of the new website, so this form is not sent. On eazyfi.co.za it goes straight to the team.'; }
        return;
      }
      var btn = form.querySelector('button[type="submit"]');
      var label = btn ? btn.innerHTML : '';
      if (btn) { btn.disabled = true; btn.textContent = 'Sending…'; }
      fetch(form.action, { method: 'POST', body: new FormData(form), headers: { Accept: 'application/json' } })
        .then(function (r) {
          if (!r.ok) throw new Error(r.status);
          form.reset();
          if (note) { note.className = 'form-note is-ok'; note.textContent = 'Sent. We\'ll be in touch.'; }
        })
        .catch(function () {
          if (note) { note.className = 'form-note is-err'; note.textContent = 'Something went wrong. Please try again.'; }
        })
        .finally(function () { if (btn) { btn.disabled = false; btn.innerHTML = label; } });
    });
    form.addEventListener('input', function (e) {
      var wrap = e.target.closest('.field, .consent');
      if (wrap) wrap.classList.remove('has-error');
    });
  });

  /* Team photos: fall back to initials if a photo fails */
  [].forEach.call(document.querySelectorAll('.person__photo img'), function (img) {
    img.addEventListener('error', function () { img.style.display = 'none'; var s = img.nextElementSibling; if (s) s.style.display = 'grid'; });
  });
})();
