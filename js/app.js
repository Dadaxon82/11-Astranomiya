/* Umumiy sahifa skripti (7-Fizika darsligidagi js/app.js asosida, MIT)
   Kun/tun rejimi, menyu, formulalar, mundarija, nusxa olish, testlar. Til va ovoz: js/f7.js. */
(() => {
  'use strict';
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const AL = window.YAF_ALIF || { A: s => s, toOld: s => s, toNew: s => s };
  const A = AL.A;
  const html = document.documentElement;
  // «Harakatni kamaytirish» (prefers-reduced-motion) yoqilgan bo'lsa, sahifa sakramasdan aylantiriladi
  const SMOOTH = () => (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth');

  /* ---------- Menyu (mobil) ---------- */
  const btn = $('.menu-toggle'), nav = $('.nav-links');
  btn?.addEventListener('click', () => { const o = nav.classList.toggle('open'); btn.setAttribute('aria-expanded', String(o)); btn.textContent = o ? '✕' : '☰'; });
  $$('.nav-links a').forEach(a => a.addEventListener('click', () => { nav?.classList.remove('open'); if (btn) { btn.textContent = '☰'; btn.setAttribute('aria-expanded', 'false'); } }));

  /* ---------- Kun / tun rejimi ---------- */
  $$('.theme-btn').forEach(b => b.addEventListener('click', () => {
    const t = html.dataset.theme === 'light' ? 'dark' : 'light';
    html.dataset.theme = t; try { localStorage.setItem('yaf-theme', t); } catch (e) { /* xotira yopiq */ }
    window.dispatchEvent(new Event('resize'));
  }));

  /* Til (UZ/RU/EN) va ovozli o'qish: js/f7.js */

  /* ---------- Formulalar (KaTeX) ---------- */
  const renderMath = () => {
    if (window.renderMathInElement) renderMathInElement(document.body, { delimiters: [{ left: '$$', right: '$$', display: true }, { left: '\\(', right: '\\)', display: false }], throwOnError: false });
    $$('.katex').forEach(k => { k.classList.add('notranslate'); k.setAttribute('translate', 'no'); });
    $$('pre.code').forEach(p => { p.classList.add('notranslate'); p.setAttribute('translate', 'no'); });
  };
  if (document.readyState === 'complete') renderMath(); else window.addEventListener('load', renderMath);

  /* ---------- Mundarija ---------- */
  const links = $$('.toc a');
  if (links.length && 'IntersectionObserver' in window) {
    const map = new Map(links.map(a => [a.getAttribute('href').slice(1), a]));
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { links.forEach(l => l.classList.remove('on')); map.get(e.target.id)?.classList.add('on'); } }), { rootMargin: '-30% 0px -60% 0px' });
    map.forEach((_, id) => { const el = document.getElementById(id); if (el) io.observe(el); });
  }

  /* ---------- Nusxa olish ---------- */
  $$('[data-copy]').forEach(b => b.addEventListener('click', async () => {
    const src = document.getElementById(b.dataset.copy); const t = src?.innerText || '';
    const label = b.textContent;
    try { await navigator.clipboard.writeText(t); b.textContent = A('Nusxalandi ✓'); } catch { b.textContent = A('Qo‘lda belgilang'); }
    setTimeout(() => { b.textContent = label; }, 1800);
  }));

  /* ---------- Testlar ---------- */
  $$('.quiz').forEach(qz => {
    $('[data-check]', qz)?.addEventListener('click', () => {
      const qs = $$('.q', qz); let ok = 0, ans = 0;
      qs.forEach(q => { q.classList.remove('right', 'wrong'); const sel = $('input:checked', q); $$('.ow', q).forEach(w => { w.hidden = !sel || w.dataset.o !== sel.value; }); if (!sel) return; ans++; const r = sel.value === q.dataset.a; if (r) ok++; q.classList.add(r ? 'right' : 'wrong'); });
      const out = $('.quiz-result', qz);
      out.textContent = ans < qs.length ? A(`Javob berilgan: ${ans}/${qs.length}. To‘g‘ri: ${ok} ta.`) : A(`Natija: ${ok}/${qs.length} (${Math.round(ok / qs.length * 100)}%)`);
    });
    $('[data-reset-quiz]', qz)?.addEventListener('click', () => { $$('.q', qz).forEach(q => q.classList.remove('right', 'wrong')); $$('.ow', qz).forEach(w => { w.hidden = true; }); $$('input', qz).forEach(i => { i.checked = false; }); $('.quiz-result', qz).textContent = ''; });
  });

})();
