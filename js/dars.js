/* Astronomiya 11 (7-Fizika darsligidagi js/darslik7.js asosida, MIT) — reja bandlari (7 qadam), javob tekshiruvi (birliklar bilan), masalalar filtri, laboratoriya rejimlari, natijalar.
   Hamma natija faqat shu brauzerdagi localStorage da (kalitlar "a11:" bilan boshlanadi); shaxsiy ma'lumot yig'ilmaydi. */
(() => {
  'use strict';
  const A = s => (window.YAF_ALIF ? window.YAF_ALIF.A(s) : String(s));
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const LS = {
    get(k) { try { return localStorage.getItem('a11:' + k); } catch (e) { return null; } },
    set(k, v) { try { localStorage.setItem('a11:' + k, v); } catch (e) { } },
    keys() { try { return Object.keys(localStorage).filter(k => k.startsWith('a11:')); } catch (e) { return []; } },
  };
  const fmt = (v, dp = 3) => { if (!isFinite(v)) return '—'; const a = Math.abs(v); let s = a !== 0 && (a >= 1e6 || a < 1e-3) ? v.toExponential(3).replace(/e\+?(-?\d+)/, ' × 10^$1') : String(+v.toPrecision(4)); return s.replace('.', ','); };
  const say = (el, cls, html) => { el.hidden = false; el.classList.add('fbk'); el.classList.remove('ok', 'no', 'info'); el.classList.add(cls); el.innerHTML = A(html); };

  // ================= Birliklar =================
  // o'lchamlik: [m, kg, s, ° (burchak)]; maxsus: 'pct'. Yil — Yulian yili, 365,25 sutka
  const BASE = {
    m: [1, [1, 0, 0, 0]], cm: [.01, [1, 0, 0, 0]], mm: [1e-3, [1, 0, 0, 0]], km: [1e3, [1, 0, 0, 0]], dm: [.1, [1, 0, 0, 0]], 'µm': [1e-6, [1, 0, 0, 0]], um: [1e-6, [1, 0, 0, 0]], mkm: [1e-6, [1, 0, 0, 0]],
    s: [1, [0, 0, 1, 0]], ms: [1e-3, [0, 0, 1, 0]], min: [60, [0, 0, 1, 0]], h: [3600, [0, 0, 1, 0]], sutka: [86400, [0, 0, 1, 0]], yil: [31557600, [0, 0, 1, 0]],
    kg: [1, [0, 1, 0, 0]], g: [1e-3, [0, 1, 0, 0]], mg: [1e-6, [0, 1, 0, 0]], t: [1e3, [0, 1, 0, 0]],
    l: [1e-3, [3, 0, 0, 0]], ml: [1e-6, [3, 0, 0, 0]],
    N: [1, [1, 1, -2, 0]], kN: [1e3, [1, 1, -2, 0]], MN: [1e6, [1, 1, -2, 0]],
    J: [1, [2, 1, -2, 0]], kJ: [1e3, [2, 1, -2, 0]], MJ: [1e6, [2, 1, -2, 0]], GJ: [1e9, [2, 1, -2, 0]], TJ: [1e12, [2, 1, -2, 0]],
    W: [1, [2, 1, -3, 0]], kW: [1e3, [2, 1, -3, 0]], MW: [1e6, [2, 1, -3, 0]], GW: [1e9, [2, 1, -3, 0]],
    Pa: [1, [-1, 1, -2, 0]], kPa: [1e3, [-1, 1, -2, 0]], MPa: [1e6, [-1, 1, -2, 0]],
    '°': [1, [0, 0, 0, 1]], '′': [1 / 60, [0, 0, 0, 1]], '″': [1 / 3600, [0, 0, 0, 1]], rad: [180 / Math.PI, [0, 0, 0, 1]],
  };
  const ALIAS = { 'soat': 'h', 'sm': 'cm', 'sek': 's', 'sekund': 's', 'minut': 'min', 'daqiqa': 'min', 'litr': 'l', 'L': 'l', 'tonna': 't', 'gramm': 'g', 'metr': 'm', 'kilogramm': 'kg', 'nyuton': 'N', 'joul': 'J', 'vatt': 'W', 'paskal': 'Pa', 'kun': 'sutka', 'd': 'sutka', 'day': 'sutka', 'days': 'sutka', 'yr': 'yil', 'year': 'yil', 'years': 'yil', 'gradus': '°', 'deg': '°', 'minuta': '′', '\'': '′', '’': '′', '‘': '′', '"': '″', '”': '″', '\'\'': '″', 'mkm': 'µm', 'kmh': 'km/h', 'kph': 'km/h' };
  const DIMNAME = [
    ['', 'o‘lchamsiz son'], ['1,0,0,0', 'uzunlik (m, cm, km…)'], ['2,0,0,0', 'yuza (m², cm²…)'], ['3,0,0,0', 'hajm (m³, cm³, l…)'], ['0,0,1,0', 'vaqt (s, min, h)'], ['0,1,0,0', 'massa (kg, g)'],
    ['1,0,-1,0', 'tezlik (m/s, km/h)'], ['1,0,-2,0', 'tezlanish (m/s²) yoki N/kg'], ['1,1,-2,0', 'kuch (N)'], ['-3,1,0,0', 'zichlik (kg/m³, g/cm³)'], ['1,1,-1,0', 'impuls (kg·m/s yoki N·s)'],
    ['2,1,-2,0', 'energiya/ish (J) yoki kuch momenti (N·m)'], ['0,1,-2,0', 'bikrlik (N/m)'], ['-1,1,-2,0', 'bosim (Pa, kPa)'], ['2,1,-3,0', 'quvvat (W, kW)'], ['0,0,0,1', 'burchak (°, ′, ″)'], ['0,0,-1,1', 'burchak tezligi (″/yil, °/sutka)'], ['pct', 'foiz (%)']];
  const dimName = d => (DIMNAME.find(x => x[0] === (Array.isArray(d) ? (d.every(v => !v) ? '' : d.join(',')) : d)) || [0, 'boshqa kattalik'])[1];
  function tok(t) {
    t = t.trim(); if (!t) return null;
    let p = 1; const m = t.match(/^(.*?)(\^?\s*-?\d|[²³])$/);
    if (m && m[1]) { p = m[2] === '²' ? 2 : m[2] === '³' ? 3 : +m[2].replace(/[\^\s]/g, ''); t = m[1]; }
    t = ALIAS[t] || ALIAS[t.toLowerCase()] || t;
    const b = BASE[t] || BASE[t.toLowerCase()] || (t === 'pa' ? BASE.Pa : null);
    if (!b) return null;
    return [Math.pow(b[0], p), b[1].map(x => x * p)];
  }
  // Ruscha yozilgan birliklar (см, мл, м³, кг …) lotinchaga o'tkaziladi
  const CYR = { 'мм': 'mm', 'см': 'cm', 'дм': 'dm', 'м': 'm', 'км': 'km', 'мкм': 'µm', 'л': 'l', 'мл': 'ml', 'г': 'g', 'кг': 'kg', 'мг': 'mg', 'т': 't', 'с': 's', 'мс': 'ms', 'мин': 'min', 'ч': 'h',
    'Н': 'N', 'кН': 'kN', 'Дж': 'J', 'кДж': 'kJ', 'МДж': 'MJ', 'Вт': 'W', 'кВт': 'kW', 'МВт': 'MW', 'Па': 'Pa', 'кПа': 'kPa', 'МПа': 'MPa', 'А': 'A', 'мА': 'mA', 'сут': 'sutka', 'сутки': 'sutka', 'год': 'yil', 'года': 'yil', 'лет': 'yil', 'рад': 'rad', 'раз': 'marta', 'шт': 'ta' };
  const latin = u => u.replace(/[\u0400-\u04FF]+/g, w => CYR[w] || CYR[w.toLowerCase()] || w);
  function parseUnit(u) {
    u = latin((u || '').trim()).replace(/\s+/g, ' ').replace(/[·*•⋅]/g, '·').replace(/\s*\/\s*/g, '/').replace(/km\s*\/\s*soat/i, 'km/h');
    if (u === '' || u === 'marta' || u === 'ta' || u === 'dona') return { f: 1, d: [0, 0, 0, 0] };
    if (u === '%' || u === 'foiz') return { f: 1, d: 'pct' };
    if (ALIAS[u]) u = ALIAS[u];
    const [num, ...dens] = u.split('/');
    let f = 1, d = [0, 0, 0, 0];
    const mul = (part, sgn) => { for (const t of part.split(/[· ]/).filter(Boolean)) { const r = tok(t); if (!r) return false; f *= Math.pow(r[0], sgn); d = d.map((x, i) => x + sgn * r[1][i]); } return true; };
    if (!mul(num, 1)) return null;
    for (const dn of dens) if (!mul(dn, -1)) return null;
    return { f, d };
  }
  const sameDim = (a, b) => (typeof a === 'string' || typeof b === 'string') ? a === b : a.every((x, i) => Math.abs(x - b[i]) < 1e-9);
  function parseAnswer(s) {
    s = String(s).trim().replace(/−/g, '-').replace(/ /g, ' ');
    if (!s) return { empty: true };
    const dms = s.match(/^([-+]?\d+)\s*°\s*(\d+(?:[.,]\d+)?)\s*[′'’‘](?:\s*(\d+(?:[.,]\d+)?)\s*(?:″|"|”|''))?$/); // 23°30′17″
    if (dms) { const n = x => +(x || '0').replace(',', '.'), g = Math.abs(n(dms[1])) + n(dms[2]) / 60 + n(dms[3]) / 3600; return { v: dms[1][0] === '-' ? -g : g, u: '°' }; }
    const m = s.match(/^([-+]?\s*\d[\d ]*(?:[.,]\d+)?|[-+]?\s*[.,]\d+)(?:\s*[eE]\s*([-+]?\d+)|\s*[×x·*]\s*10\s*\^?\s*([-+]?\d+))?\s*(.*)$/);
    if (!m) return { bad: true };
    let v = parseFloat(m[1].replace(/\s/g, '').replace(',', '.'));
    const e = m[2] || m[3]; if (e) v *= Math.pow(10, +e);
    return { v, u: m[4].trim() };
  }
  // Javobni tekshirish: exp = [son, birlik], tol — nisbiy
  // strict — savol javobni aniq birlikda so‘raydi («g/cm³ da ifodalang»): boshqa birlikdagi teng qiymat qabul qilinmaydi
  function check(input, exp, tol, strict) {
    const r = parseAnswer(input);
    if (r.empty) return { ok: false, msg: 'Javob kiritilmadi. Bo‘sh javob nol deb hisoblanmaydi.' };
    if (r.bad) return { ok: false, msg: 'Sonni tanib bo‘lmadi. Masalan: <code>12,5 m/s</code> yoki <code>4,2 × 10^3 J</code>.' };
    // birlik uch tilda berilishi mumkin: ['yil', 'лет', 'years']; istalgan tildagi yozuvi qabul qilinadi
    const [ev, e0] = exp, N = Array.isArray(e0) ? e0 : [e0], eu = N[Math.max(0, ['uz', 'ru', 'en'].indexOf((window.F7I || {}).lang))] ?? N[0];
    const nom = u => u.toLowerCase().replace(/[\s.]/g, ''), shu = r.u && N.some(n => n && nom(n) === nom(r.u));
    const U0 = N.map(parseUnit).find(Boolean), U = U0 || { f: 1, d: 'nom' };
    let gu = shu ? U : r.u ? parseUnit(r.u) : null;
    // tol = 0 — aniq javobli savol: faqat aniq son (suzuvchi nuqta xatosi hisobga olinadi)
    const close = (a, b) => Math.abs(a - b) <= Math.max(Math.abs(b) * (tol || 1e-9), 1e-12);
    if (!r.u && eu && eu !== '%') {
      if (close(r.v, ev)) return { ok: false, msg: `Son to‘g‘ri, lekin birlik yozilmadi. Javobni birligi bilan yozing: <b>${fmt(ev)} ${eu}</b>.`, near: true };
      if (!U0) return { ok: false, msg: `Javobni shu birlikda yozing: <b>${eu}</b>.` };
      return { ok: false, msg: `Birlikni ham yozing (bu yerda ${dimName(U.d)} kerak).` };
    }
    if (r.u && !shu && !U0) return { ok: false, msg: `Javobni shu birlikda yozing: <b>${eu}</b>.` };
    if (r.u && !gu) return { ok: false, msg: `«${r.u}» birligini tanimadim. Masalan: °, ′, ″, m, km, mm, s, min, h, sutka, yil, %.` };
    if (!gu) gu = U;
    if (!sameDim(gu.d, U.d)) return { ok: false, msg: `«${r.u}» — ${dimName(gu.d)} birligi. Bu yerda ${dimName(U.d)} kerak. Qaysi kattalikni topayotganingizni tekshiring.` };
    const inExp = r.v * gu.f / U.f;
    if (close(inExp, ev)) {
      if (strict && r.u && Math.abs(gu.f / U.f - 1) > 1e-9) return { ok: false, msg: `Bu qiymat to‘g‘ri, lekin javob so‘ralgan birlikda emas: uni <b>${eu}</b> da yozing.`, near: true };
      const conv = r.u && !shu && r.u.replace(/\s/g, '') !== eu.replace(/\s/g, '') ? ` (${fmt(r.v)} ${r.u} = ${fmt(inExp)} ${eu})` : '';
      return { ok: true, msg: `To‘g‘ri!${conv}` };
    }
    if (close(-inExp, ev) && ev !== 0) return { ok: false, msg: 'Son qiymati to‘g‘ri, lekin ishorasi (yo‘nalishi) noto‘g‘ri. Manfiy ishora nimani bildirishini o‘ylang.' };
    const k = Math.log10(Math.abs(inExp / ev));
    if (isFinite(k) && Math.abs(k - Math.round(k)) < .01 && Math.round(k) !== 0) return { ok: false, msg: `Javob ${fmt(Math.pow(10, Math.abs(Math.round(k))))} marta ${k > 0 ? 'katta' : 'kichik'} chiqdi — birliklarni o‘tkazishni (masalan, ° → ′, m → mm, min → s) tekshiring.` };
    if (!tol && Math.abs(inExp - ev) <= Math.abs(ev) * .03) return { ok: false, msg: 'Bu savolda aniq javob kerak (birlik o‘tkazish yoki sanoq): taxminiy son qabul qilinmaydi.' };
    return { ok: false, msg: 'Hozircha noto‘g‘ri. Formula, birlik va hisobni qayta tekshiring.' };
  }
  window.F7 = { check, parseUnit, parseAnswer, LS };

  // ================= Topshiriq bandlari (masala va «Yangi vaziyat») =================
  function initSub(sub, key) {
    const exp = JSON.parse(sub.dataset.ans), tol = sub.dataset.tol === '0' ? 0 : (+sub.dataset.tol || .02);
    const ins = $$('input[type=text]', sub), fb = $('.fbk', sub);
    const st = key && LS.get(key);
    if (st === 'ok') { sub.classList.add('done'); }
    $('[data-check-ans]', sub)?.addEventListener('click', () => {
      const res = exp.map((e, i) => check(ins[i]?.value ?? '', e, tol, sub.dataset.strict === '1'));
      const ok = res.every(r => r.ok);
      say(fb, ok ? 'ok' : 'no', res.map((r, i) => (exp.length > 1 ? `${i + 1}) ` : '') + r.msg).join('<br>'));
      if (key) { if (ok) LS.set(key, 'ok'); else if (LS.get(key) !== 'ok') LS.set(key, 'no'); }
      if (ok) { sub.classList.add('done'); const c = sub.closest('.mcard'); if (c && $$('.sub[data-ans]', c).every(s => s.classList.contains('done'))) c.classList.add('solved'); }
      if (!ok) { sub._wrong = (sub._wrong || 0) + 1; if (sub._wrong === 2) { const hb = $('[data-hint]', sub); if (hb) hb.classList.add('primary'); } }
    });
    ins.forEach(i => i.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); $('[data-check-ans]', sub)?.click(); } }));
    $('[data-hint]', sub)?.addEventListener('click', e => {
      const ol = $('.hints', sub); ol.hidden = false; const hid = $$('li[hidden]', ol);
      if (hid.length) hid[0].hidden = false;
      const n = $$('li', ol).length - $$('li[hidden]', ol).length; e.currentTarget.textContent = A(`Yordam (${n}/${$$('li', ol).length})`);
      if (!$$('li[hidden]', ol).length) { const d = $('details.sol', sub); if (d) d.classList.add('ready'); }
    });
  }
  function initCards(root = document) {
    $$('.mcard', root).forEach(c => {
      const id = c.dataset.id;
      $$('.sub', c).forEach((s, i) => {
        if (s.dataset.ans) initSub(s, `m:${id}:${i}`);
        else {
          $$('[data-self]', s).forEach(b => b.addEventListener('click', () => { LS.set(`m:${id}:${i}`, b.dataset.self === 'ok' ? 'ok' : 'no'); b.parentNode.nextElementSibling?.remove(); b.parentNode.insertAdjacentHTML('afterend', `<div class="fbk ${b.dataset.self === 'ok' ? 'ok' : 'info'}">${A(b.dataset.self === 'ok' ? 'Belgilandi: javob mos.' : 'Belgilandi: qayta ko‘rib chiqasiz.')}</div>`); }));
          const ta = $('textarea', s), k = `mt:${id}:${i}`; if (ta) { ta.value = LS.get(k) || ''; ta.addEventListener('change', () => LS.set(k, ta.value)); }
        }
      });
      if ($$('.sub[data-ans]', c).length && $$('.sub[data-ans]', c).every((s, i) => LS.get(`m:${id}:${$$('.sub', c).indexOf(s)}`) === 'ok')) c.classList.add('solved');
      $$('[data-mode]', c).forEach(b => b.addEventListener('click', () => {
        $$('[data-mode]', c).forEach(x => x.setAttribute('aria-pressed', x === b ? 'true' : 'false'));
        const learn = b.dataset.mode === 'learn';
        $$('ol.steps8', c).forEach(ol => {
          const d = ol.closest('details'); const lis = $$('li', ol);
          ol.querySelector('.nextstep')?.remove();
          if (!learn) { lis.forEach(li => li.hidden = false); if (d) d.open = false; return; }
          if (d) d.open = true; lis.forEach((li, i) => li.hidden = i > 0);
          const nb = document.createElement('button'); nb.type = 'button'; nb.className = 'secondary nextstep'; nb.textContent = A('Keyingi bosqich →');
          nb.onclick = () => { const h = lis.find(li => li.hidden); if (h) h.hidden = false; if (!lis.some(li => li.hidden)) nb.remove(); };
          ol.appendChild(nb);
        });
      }));
    });
  }

  // ================= Reja bandi: 7 qadam =================
  function initReja(r) {
    const rid = r.dataset.rid, tabs = $$('[role=tab]', r), panes = $$('.step-pane', r);
    let cur = 0;
    const go = i => {
      cur = Math.max(0, Math.min(tabs.length - 1, i));
      tabs.forEach((t, j) => { t.setAttribute('aria-selected', j === cur ? 'true' : 'false'); t.tabIndex = j === cur ? 0 : -1; });
      panes.forEach((p, j) => p.hidden = j !== cur);
      const mx = Math.max(+(LS.get('st:' + rid) || -1), cur); LS.set('st:' + rid, mx); tabs.forEach((t, j) => t.classList.toggle('done', j < mx || (j === mx && mx === tabs.length - 1)));
      if (cur === 4) showTx();
    };
    const showTx = () => {
      const el = $('.tx-back', r), v = LS.get('tx:' + rid), right = +r.dataset.tx, opts = $$('.opt-list label > span', panes[1]).map(s => s.innerHTML);
      el.hidden = false;
      if (v == null) { el.innerHTML = A(`Taxmin saqlanmagan. To‘g‘ri javob: <b>${opts[right]}</b>. ${r.dataset.txe}`); return; }
      el.className = 'fbk tx-back ' + (+v === right ? 'ok' : 'no');
      el.innerHTML = A(`Sizning taxminingiz: <b>${opts[+v]}</b>. ${+v === right ? 'Taxmin tasdiqlandi!' : 'To‘g‘ri javob: <b>' + opts[right] + '</b>.'} ${r.dataset.txe}`);
    };
    tabs.forEach((t, i) => { t.addEventListener('click', () => go(i)); t.addEventListener('keydown', e => { if (e.key === 'ArrowRight') { go(cur + 1); tabs[cur].focus(); } if (e.key === 'ArrowLeft') { go(cur - 1); tabs[cur].focus(); } }); });
    $$('[data-step]', r).forEach(b => b.addEventListener('click', () => go(cur + +b.dataset.step)));
    const saved = LS.get('tx:' + rid);
    if (saved != null) { const inp = $(`input[value="${saved}"]`, panes[1]); if (inp) inp.checked = true; }
    $('[data-save-tx]', r)?.addEventListener('click', () => {
      const sel = $('input:checked', panes[1]), fb = $('.fbk', panes[1]);
      if (!sel) { say(fb, 'no', 'Avval variantlardan birini tanlang.'); return; }
      LS.set('tx:' + rid, sel.value); say(fb, 'info', 'Taxmin saqlandi. Endi 3D modelda tekshiring — natija «Tushuntir» qadamida solishtiriladi.');
    });
    $$('[data-xato]', r).forEach(b => b.addEventListener('click', () => {
      const fb = b.parentNode.nextElementSibling, ok = (b.dataset.xato === '1') === (fb.dataset.right === '1');
      LS.set('xa:' + rid, ok ? 1 : 0);
      say(fb, ok ? 'ok' : 'no', (ok ? 'To‘g‘ri topdingiz. ' : 'Unday emas. ') + (fb.dataset.right === '1' ? 'Bu fikr to‘g‘ri. ' : 'Bu fikr noto‘g‘ri. ') + fb.dataset.why);
    }));
    const kz = $('textarea', panes[3]); if (kz) { kz.value = LS.get('kz:' + rid) || ''; kz.addEventListener('change', () => LS.set('kz:' + rid, kz.value)); }
    const ys = $('.sub', panes[6]); if (ys) initSub(ys, 'ya:' + rid);
    const mx = +(LS.get('st:' + rid) || -1); tabs.forEach((t, j) => t.classList.toggle('done', j < mx));
  }

  // ================= Test natijasini saqlash =================
  function initQuiz(qz) {
    const tid = qz.dataset.tid; if (!tid) return;
    $('[data-check]', qz)?.addEventListener('click', () => setTimeout(() => {
      const qs = $$('.q', qz), ok = $$('.q.right', qz).length; if ($$('input:checked', qz).length === qs.length) LS.set('quiz:' + tid, `${ok}/${qs.length}`);
    }, 0));
  }

  document.addEventListener('DOMContentLoaded', () => (window.F7I ? F7I.ready : Promise.resolve()).then(() => {
    $$('.reja').forEach(initReja);
    initCards();
    // mustaqil amaliy topshiriqlar (masalan, «O‘lchash noaniqligi» bo‘limida)
    $$('.doc-sec > .sub[data-ans]').forEach((s, i) => initSub(s, 'x:' + location.pathname.split('/').pop() + ':' + (s.closest('section')?.id || '') + ':' + i));
    $$('.quiz').forEach(initQuiz);
    $$('[data-print]').forEach(b => b.addEventListener('click', () => window.print()));
  }));
})();

/* Interaktiv 3D model (iframe): «Ovozli namoyish» tugmasi modelga buyruq yuboradi */
(() => {
  document.querySelectorAll('[data-m3d-tour]').forEach(b => {
    const fr = b.closest('section').querySelector('iframe.m3d'); let on = false;
    const lbl = b.querySelector('span'), A = s => window.YAF_ALIF ? YAF_ALIF.A(s) : s;
    addEventListener('message', e => { if (e.source === fr.contentWindow && e.data && e.data.m3d === 'tourend') { on = false; lbl.textContent = A('Ovozli namoyish'); b.classList.remove('on'); } });
    addEventListener('f7:lang', () => { lbl.textContent = A(on ? 'Namoyishni to‘xtatish' : 'Ovozli namoyish'); });
    b.addEventListener('click', () => {
      on = !on; lbl.textContent = A(on ? 'Namoyishni to‘xtatish' : 'Ovozli namoyish'); b.classList.toggle('on', on);
      fr.scrollIntoView({ behavior: 'smooth', block: 'center' });
      fr.contentWindow && fr.contentWindow.postMessage({ m3d: on ? 'tour' : 'stop' }, location.origin === 'null' ? '*' : location.origin);
    });
  });
})();

/* Nazariyadagi «3D modelda sinab ko‘ring» havolalari: modelni kerakli sahnada ochadi */
(() => {
  const fr = document.querySelector('iframe.m3d'); if (!fr) return;
  let ready = false; const O = location.origin === 'null' ? '*' : location.origin;
  addEventListener('message', e => { if (e.source === fr.contentWindow && e.data && e.data.m3d === 'ready') ready = true; });
  // hodisa hujjatda tutiladi: til almashganda havola qayta yaratiladi (tarjima innerHTML)
  document.addEventListener('click', e => {
    const a = e.target.closest && e.target.closest('[data-m3d-scene]'); if (!a) return;
    e.preventDefault(); const s = a.dataset.m3dScene;
    if (ready) fr.contentWindow.postMessage({ m3d: 'scene', s }, O);
    else fr.src = fr.getAttribute('src').split('#')[0] + '#' + s;
    fr.scrollIntoView({ behavior: 'smooth', block: 'center' });
  });
})();
