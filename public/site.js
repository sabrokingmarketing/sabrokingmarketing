// SA Broking Marketing: menu, header, films, package switcher, enquiry form
{
  const root = document.documentElement;
  const top = document.querySelector('.top');
  const burger = document.querySelector('.burger');
  const menu = document.querySelector('.menu');
  const setMenu = open => {
    root.classList.toggle('open', open);
    burger.setAttribute('aria-expanded', open);
    burger.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    menu.inert = !open;
  };
  setMenu(false);
  burger.addEventListener('click', () => setMenu(!root.classList.contains('open')));
  addEventListener('keydown', e => { if (e.key === 'Escape') setMenu(false); });
  menu.addEventListener('click', e => { if (e.target.closest('a')) setMenu(false); });

  // The header turns white once the hero has left the top of the screen
  const hero = document.querySelector('.hero');
  if (hero) {
    const watch = new IntersectionObserver(([e]) => top.classList.toggle('solid', !e.isIntersecting), { rootMargin: '-76px 0px 0px 0px' });
    watch.observe(hero);
    // Dark bar behind the logo as soon as the page moves, so it never sits on top of the hero text
    const bar = () => top.classList.toggle('over', scrollY > 20);
    addEventListener('scroll', bar, { passive: true }); bar();
    const v = hero.querySelector('video');
    if (v) {
      if (matchMedia('(prefers-reduced-motion: reduce)').matches) { v.removeAttribute('autoplay'); v.pause(); }
      else v.play?.().catch(() => {});
    }
  } else top.classList.add('solid');

  // Stacked project cards: cards underneath shrink back a little as new ones land on top
  for (const deck of document.querySelectorAll('.deck')) {
    const cards = [...deck.querySelectorAll('.case')];
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
    let queued = false, width = 0, high = 0;
    // Same height for every card in a deck, so nothing pokes out below the one on top
    const level = () => {
      width = deck.clientWidth;
      cards.forEach(c => c.style.minHeight = '');
      high = Math.max(...cards.map(c => c.offsetHeight));
      cards.forEach(c => c.style.minHeight = high + 'px');
    };
    const draw = () => {
      queued = false;
      if (!deck.offsetParent) return;
      if (deck.clientWidth !== width) level();
      const box = deck.getBoundingClientRect();
      if (still || box.bottom < 0 || box.top > innerHeight) return;
      const tops = cards.map(c => c.getBoundingClientRect().top), pin = parseFloat(getComputedStyle(cards[0]).top);
      let depth = 0;
      for (let i = cards.length - 1; i >= 0; i--) {
        const d = Math.min(depth, 3);
        cards[i].style.transform = d ? `translateY(${(-7 * d).toFixed(2)}px) scale(${(1 - .025 * d).toFixed(4)})` : '';
        cards[i].style.visibility = depth >= 4 ? 'hidden' : '';
        depth += Math.min(1, Math.max(0, 1 - (tops[i] - pin) / high));
      }
    };
    const ask = () => { if (!queued) { queued = true; requestAnimationFrame(draw); } };
    addEventListener('scroll', ask, { passive: true }); addEventListener('resize', ask); draw();
    document.fonts?.ready.then(() => { width = 0; ask(); });
  }

  // Reviews rail: endless in both directions, moved by swipe, arrows or a slow auto-slide
  for (const rail of document.querySelectorAll('.rail')) {
    const real = [...rail.children], n = real.length;
    const copy = () => real.map(c => { const d = c.cloneNode(true); d.setAttribute('aria-hidden', 'true'); return d; });
    for (let i = 0; i < 2; i++) { rail.prepend(...copy()); rail.append(...copy()); }
    const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const step = () => rail.children[1].offsetLeft - rail.children[0].offsetLeft;
    let hold = 0, over = false, ready = false, shown = false;
    // Jump back to the middle set (an identical view) once the movement has settled
    const centre = () => {
      const one = step(); if (!one) return;
      const set = one * n;
      if (!ready) { rail.scrollLeft = set * 2; ready = true; return; }
      const at = rail.scrollLeft;
      if (at < set * 1.5 || at >= set * 3) rail.scrollLeft = at - Math.floor(at / set) * set + set * 2;
    };
    const go = d => rail.scrollTo({ left: (Math.round(rail.scrollLeft / step()) + d) * step(), behavior: calm ? 'auto' : 'smooth' });
    let settle = 0;
    rail.addEventListener('scroll', () => { clearTimeout(settle); settle = setTimeout(centre, 140); }, { passive: true });
    rail.parentElement.querySelector('.rnav').addEventListener('click', e => {
      const b = e.target.closest('button'); if (b) { hold = Date.now() + 9000; go(+b.dataset.go); }
    });
    for (const t of ['pointerdown', 'touchmove', 'keydown']) rail.addEventListener(t, () => hold = Date.now() + 9000, { passive: true });
    rail.addEventListener('mouseenter', () => over = true); rail.addEventListener('mouseleave', () => over = false);
    addEventListener('resize', () => { ready = false; centre(); });
    new IntersectionObserver(([e]) => { shown = e.isIntersecting; if (!ready) centre(); }, { rootMargin: '200px' }).observe(rail);
    if (!calm) setInterval(() => { if (shown && !over && !document.hidden && Date.now() > hold) go(1); }, 4500);
  }

  // Numbers count up from zero the first time they scroll into view
  if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const count = (el, wait) => {
      const to = +el.dataset.to, start = performance.now() + wait;
      const step = t => {
        const p = Math.min(1, Math.max(0, (t - start) / 2000));
        el.textContent = Math.round(to * (1 - (1 - p) ** 3)) + '+';
        if (p < 1) requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
    };
    const seen = new IntersectionObserver(list => list.forEach(e => {
      if (!e.isIntersecting) return;
      seen.unobserve(e.target);
      count(e.target, e.target.parentElement.offsetLeft > 100 ? [...e.target.closest('ul').children].indexOf(e.target.parentElement) * 120 : 0);
    }), { threshold: .6 });
    document.querySelectorAll('[data-to]').forEach(el => { el.textContent = '0+'; seen.observe(el); });
  }

  // Films: one plays at a time, with sound, from the visitor's click
  const films = [...document.querySelectorAll('.film')];
  for (const f of films) {
    const v = f.querySelector('video'), b = f.querySelector('.play');
    b.addEventListener('click', () => {
      films.forEach(o => { if (o !== f) o.querySelector('video').pause(); });
      f.classList.add('playing'); v.controls = true; v.focus();
      v.play().catch(() => {});
    });
    v.addEventListener('ended', () => { f.classList.remove('playing'); v.controls = false; v.load(); });
  }

  // Website / marketing switcher
  for (const seg of document.querySelectorAll('.seg')) {
    const tabs = [...seg.querySelectorAll('button')];
    const pick = t => tabs.forEach(b => {
      const on = b === t;
      b.setAttribute('aria-selected', on); b.tabIndex = on ? 0 : -1;
      document.getElementById(b.getAttribute('aria-controls')).hidden = !on;
    });
    tabs.forEach((b, i) => {
      b.addEventListener('click', () => pick(b));
      b.addEventListener('keydown', e => {
        if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { const n = tabs[(i + 1) % tabs.length]; pick(n); n.focus(); }
      });
    });
  }

  // Enquiry form: opens the visitor's email app with everything filled in
  const form = document.querySelector('form.form');
  if (form) {
    const want = document.getElementById('pack');
    const fromHash = { launch: 1, business: 2, premium: 3, starter: 4, growth: 5, scale: 6, posting: 7, system: 8, drone: 9 }[location.hash.slice(1)];
    if (fromHash) want.selectedIndex = fromHash;
    form.addEventListener('submit', e => {
      e.preventDefault();
      const g = id => document.getElementById(id).value.trim();
      const body = `Name: ${g('name')}\nEmail: ${g('email')}\nPhone: ${g('phone')}\nInterested in: ${g('pack')}\n\n${g('msg')}`;
      location.href = `mailto:kelvin@sabroking.co.za?subject=${encodeURIComponent('Website enquiry: ' + g('pack'))}&body=${encodeURIComponent(body)}`;
      form.querySelector('output').textContent = 'Your email app should now be open with this message ready to send. If it did not open, email kelvin@sabroking.co.za or call 066 220 2498.';
    });
  }
}
