/* Reja bandidagi 3D sahna: tugma bosilganda ochiladi, bir vaqtda faqat bittasi ishlaydi (telefon xotirasini tejash uchun). */
(() => {
  'use strict';
  let ochiq = null;
  const yop = () => { if (!ochiq) return; ochiq.querySelector('iframe').remove(); ochiq.querySelector('button').hidden = false; ochiq = null; };
  document.addEventListener('click', e => {
    const b = e.target.closest && e.target.closest('.band3d button'); if (!b) return;
    yop();
    const q = b.closest('.band3d'), f = document.createElement('iframe');
    f.src = q.dataset.src; f.title = q.dataset.t || ''; f.setAttribute('allow', 'autoplay; fullscreen');
    b.hidden = true; q.append(f); ochiq = q; f.focus();
  });
  // boshqa 3D oyna ochilganda band sahnasi yopiladi
  document.addEventListener('click', e => { if (e.target.closest && e.target.closest('[data-y3d],[data-m3d-tour]')) yop(); }, true);
  addEventListener('f7:lang', () => { if (ochiq) ochiq.querySelector('iframe').title = ochiq.dataset.t || ''; });
})();
