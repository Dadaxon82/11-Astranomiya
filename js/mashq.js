/* Astronomiya 11: mashq sahifalari. Rost/yolg'on, bo'sh joylar, jadval kataklari, rasm ustida chizish, o'zini baholash.
   Javoblar faqat shu brauzerda saqlanadi (localStorage, "a11:" kalitlari). */
(() => {
  'use strict';
  const A = s => (window.YAF_ALIF ? window.YAF_ALIF.A(s) : String(s));
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const LS = window.F7.LS;
  const say = (el, cls, h) => { el.hidden = false; el.className = 'fbk ' + cls; el.innerHTML = A(h); };
  const norm = s => { let x = String(s); if (window.YAF_ALIF) x = YAF_ALIF.toOld(x); return x.toLowerCase().replace(/[‘’ʻʼ'`´]/g, '').replace(/[−–]/g, '-').replace(/\s+/g, ' ').replace(/[.;]+$/, '').trim(); };
  const same = (a, b) => { a = norm(a); return norm(b).split('|').some(v => { v = v.trim(); if (a === v) return true; const x = parseFloat(a.replace(',', '.')), y = parseFloat(v.replace(',', '.')); return /^-?\d/.test(v) && isFinite(x) && Math.abs(x - y) <= Math.abs(y) * .03; }); };

  function init(card) {
    const id = card.dataset.id;
    $$('.sub', card).forEach((s, i) => {
      const key = `m:${id}:${i}`, fb = $('.fbk', s);
      // Rost / yolg'on
      if (s.dataset.ry) {
        const sv = LS.get('ry:' + key); if (sv) { const r = $(`input[value="${sv}"]`, s); if (r) r.checked = true; }
        $$('input[type=radio]', s).forEach(r => r.addEventListener('change', () => {
          LS.set('ry:' + key, r.value); const ok = r.value === s.dataset.ry; LS.set(key, ok ? 'ok' : 'no'); s.classList.toggle('done', ok);
          say(fb, ok ? 'ok' : 'no', (ok ? 'To‘g‘ri. ' : 'Unday emas. ') + (s.dataset.izoh || (s.dataset.ry === '1' ? 'Bu gap rost.' : 'Bu gap yolg‘on.')));
        }));
      }
      // Bo'sh joylar
      const gaps = $$('input.gap', s);
      gaps.forEach((g, j) => { const k = `gp:${key}:${j}`; g.value = LS.get(k) || ''; g.addEventListener('change', () => LS.set(k, g.value)); });
      $('[data-gap]', s)?.addEventListener('click', () => {
        const ex = JSON.parse(s.dataset.gaps); let ok = 0;
        gaps.forEach((g, j) => { const t = same(g.value, ex[j]); ok += t; g.classList.toggle('good', t); g.classList.toggle('bad', !t); g.setAttribute('aria-invalid', String(!t)); });
        LS.set(key, ok === ex.length ? 'ok' : 'no'); s.classList.toggle('done', ok === ex.length);
        say(fb, ok === ex.length ? 'ok' : 'no', `To‘g‘ri to‘ldirildi: ${ok} / ${ex.length}.` + (ok < ex.length ? ' Belgilangan joylarni qayta ko‘ring. Ma’nodosh so‘z yozgan bo‘lsangiz, namuna javob bilan solishtiring.' : ''));
      });
    });
    // Jadval kataklari
    $$('.cell', card).forEach((c, j) => { const k = `jd:${id}:${j}`; c.value = LS.get(k) || ''; c.addEventListener('change', () => LS.set(k, c.value)); });
    $$('.figd', card).forEach(draw);
  }

  // Rasm ustida qalam bilan chizish
  function draw(f) {
    const svg = $('svg', f), bar = document.createElement('div'); if (!svg) return;
    bar.className = 'figd-bar'; bar.innerHTML = `<button type="button" class="secondary" data-pen aria-pressed="false">${A('✎ Rasmda chizish')}</button><button type="button" class="secondary" data-clr hidden>${A('Tozalash')}</button>`;
    f.appendChild(bar); let cv = null, on = false, last = null;
    const wrap = $('.figd-w', f), pen = $('[data-pen]', bar), clr = $('[data-clr]', bar);
    pen.onclick = () => {
      on = !on; pen.setAttribute('aria-pressed', String(on)); pen.textContent = A(on ? '✓ Chizishni tugatish' : '✎ Rasmda chizish');
      if (!cv) {
        cv = document.createElement('canvas'); const r = svg.getBoundingClientRect(), w = wrap.getBoundingClientRect(), d = 2; cv.width = r.width * d; cv.height = r.height * d;
        Object.assign(cv.style, { left: `${r.left - w.left}px`, top: `${r.top - w.top}px`, width: `${r.width}px`, height: `${r.height}px` }); wrap.appendChild(cv);
        const c = cv.getContext('2d'); c.lineWidth = 5; c.lineCap = 'round'; c.strokeStyle = c.fillStyle = '#e11d48';
        const xy = e => { const q = cv.getBoundingClientRect(); return [(e.clientX - q.left) * cv.width / q.width, (e.clientY - q.top) * cv.height / q.height]; };
        cv.onpointerdown = e => { cv.setPointerCapture(e.pointerId); last = xy(e); c.beginPath(); c.arc(...last, 4, 0, 7); c.fill(); };
        cv.onpointermove = e => { if (!last) return; const p = xy(e); c.beginPath(); c.moveTo(...last); c.lineTo(...p); c.stroke(); last = p; };
        cv.onpointerup = cv.onpointercancel = () => { last = null; };
      }
      cv.style.pointerEvents = on ? 'auto' : 'none'; clr.hidden = false;
    };
    clr.onclick = () => cv && cv.getContext('2d').clearRect(0, 0, cv.width, cv.height);
  }

  document.addEventListener('DOMContentLoaded', () => {
    $$('.mcard[data-mq]').forEach(init);
    $$('.selfcheck input').forEach(i => { const k = 'oz:' + i.name; if (LS.get(k) === i.value) i.checked = true; i.addEventListener('change', () => LS.set(k, i.value)); });
    $$('textarea[data-key]').forEach(t => { const k = 'mt:' + t.dataset.key; t.value = LS.get(k) || ''; t.addEventListener('change', () => LS.set(k, t.value)); });
  });
})();
