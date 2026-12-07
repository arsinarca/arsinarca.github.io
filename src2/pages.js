// Σε προεπισκόπηση (ή από δίσκο) οι σύνδεσμοι σε φάκελο δείχνουν ρητά στο index.html του.
if (location.protocol === 'file:' || !/arsinarca\.com$|github\.io$|^localhost$|^127\./.test(location.hostname)) {
  document.addEventListener('click', (e) => {
    const a = e.target.closest && e.target.closest('a[href]'); if (!a) return;
    const h = a.getAttribute('href'); if (/^[a-z]+:/i.test(h) || h.startsWith('#')) return;
    const [p, hash] = h.split('#');
    if (p === '' || p.endsWith('/')) { e.preventDefault(); location.href = p + 'index.html' + (hash ? '#' + hash : ''); }
  });
}
// Ars in Arca — σελίδες: προβολή έργων σε μεγάλο μέγεθος (lightbox)
const lb = document.querySelector('dialog.lb');
if (lb) {
  const items = [...document.querySelectorAll('.work button[data-full]')];
  const img = lb.querySelector('img'), cap = lb.querySelector('figcaption');
  let i = 0;
  const show = (k) => {
    i = (k + items.length) % items.length;
    const b = items[i];
    img.src = b.dataset.full; img.alt = b.dataset.title || '';
    cap.innerHTML = b.closest('figure').querySelector('figcaption')?.innerHTML || '';
  };
  items.forEach((b, k) => b.addEventListener('click', () => { show(k); lb.showModal(); }));
  lb.querySelector('.x').addEventListener('click', () => lb.close());
  lb.querySelector('.pv').addEventListener('click', () => show(i - 1));
  lb.querySelector('.nx').addEventListener('click', () => show(i + 1));
  lb.addEventListener('keydown', (e) => { if (e.key === 'ArrowLeft') show(i - 1); if (e.key === 'ArrowRight') show(i + 1); });
  lb.addEventListener('click', (e) => { if (e.target === lb) lb.close(); });
  let x0 = null;
  lb.addEventListener('touchstart', (e) => { x0 = e.touches[0].clientX; }, { passive: true });
  lb.addEventListener('touchend', (e) => { if (x0 === null) return; const dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 40) show(i + (dx < 0 ? 1 : -1)); x0 = null; });
}
