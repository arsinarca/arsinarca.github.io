// Art in a Box — μενού κινητού και γκαλερί (slider)
document.addEventListener('DOMContentLoaded', () => {
  // Όταν ανοίγει τοπικά (διπλό κλικ, file://), οι σύνδεσμοι σε φάκελο δείχνουν στο index.html του.
  if (location.protocol === 'file:') {
    document.querySelectorAll('a[href]').forEach((a) => {
      const h = a.getAttribute('href');
      if (/^[a-z]+:/i.test(h) || h.startsWith('#')) return;
      const [path, hash] = h.split('#');
      if (path === '' || path.endsWith('/')) a.setAttribute('href', path + 'index.html' + (hash ? '#' + hash : ''));
      else if (path === '.' || path === './') a.setAttribute('href', 'index.html' + (hash ? '#' + hash : ''));
    });
  }
  const toggle = document.querySelector('.nav-toggle');
  const nav = document.getElementById('nav');
  if (toggle && nav) {
    toggle.addEventListener('click', () => {
      const open = nav.classList.toggle('open');
      toggle.setAttribute('aria-expanded', open);
    });
  }
  document.querySelectorAll('.sub-toggle').forEach((b) => {
    b.addEventListener('click', () => {
      const li = b.closest('.has-sub');
      const open = li.classList.toggle('open');
      b.setAttribute('aria-expanded', open);
    });
  });

  document.querySelectorAll('.slider').forEach((s) => {
    const slides = [...s.querySelectorAll('.slide')];
    const dots = [...s.querySelectorAll('.dot')];
    let i = 0;
    const show = (n) => {
      i = (n + slides.length) % slides.length;
      slides.forEach((el, k) => { el.hidden = k !== i; });
      dots.forEach((d, k) => d.classList.toggle('on', k === i));
    };
    s.querySelector('.prev').addEventListener('click', () => show(i - 1));
    s.querySelector('.next').addEventListener('click', () => show(i + 1));
    dots.forEach((d) => d.addEventListener('click', () => show(+d.dataset.i)));
    s.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowLeft') show(i - 1);
      if (e.key === 'ArrowRight') show(i + 1);
    });
    let x0 = null;
    s.addEventListener('touchstart', (e) => { x0 = e.touches[0].clientX; }, { passive: true });
    s.addEventListener('touchend', (e) => {
      if (x0 === null) return;
      const dx = e.changedTouches[0].clientX - x0;
      if (Math.abs(dx) > 40) show(i + (dx < 0 ? 1 : -1));
      x0 = null;
    });
  });
});

// φίλτρο δράσεων (Art in a Box / Ομάδα Χαρακτικής)
document.addEventListener('DOMContentLoaded', () => {
  const bar = document.querySelector('.filters');
  if (!bar) return;
  bar.addEventListener('click', (ev) => {
    const b = ev.target.closest('button');
    if (!b) return;
    bar.querySelectorAll('button').forEach((x) => x.classList.toggle('on', x === b));
    const f = b.dataset.f;
    document.querySelectorAll('.ev-grid').forEach((g) => {
      let any = false;
      g.querySelectorAll('.ev-card').forEach((c) => {
        const show = !f || c.dataset.groups.split(' ').includes(f);
        c.hidden = !show; any = any || show;
      });
      g.hidden = !any;
      g.previousElementSibling.hidden = !any;
    });
  });
});
