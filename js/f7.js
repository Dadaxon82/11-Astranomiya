/* Astronomiya 11 — umumiy til va ovoz moduli (7-Fizika darsligidagi js/f7.js asosida, MIT).
   1) Til: UZ / RU / EN. Sahifa matni i18n/<sahifa>.<til>.json dan, skript matnlari i18n/ui.<til>.json dan olinadi.
      Til almashganda sahifa qayta yuklanmaydi: javoblar va o‘qilayotgan joy saqlanadi.
   2) Ovoz: FAQAT oldindan yaratilgan MP3. Har bo‘lim uchun til bo‘yicha bitta fayl, manifest har gapning boshlanishi va
      davomiyligini beradi: audio/<sahifa>/<til>/manifest.json = { files:[…], items:{ id:[fayl, boshi, davomi] } }.
      Brauzerdagi TTS (speechSynthesis) ishlatilmaydi. 3D oyna (iframe) ichidagi gapni ota sahifa o‘qiydi: iPhone va
      Android’da ovozga ruxsat bosilgan oynaga beriladi.
   3) Pleyer: tinglash, pauza, to‘xtatish, oldingi/keyingi xatboshi, tezlik, vaqt. Bir vaqtda faqat bitta ovoz. */
(() => {
  'use strict';
  const D = document, H = D.documentElement, W = window;
  const $ = (s, r = D) => r.querySelector(s), $$ = (s, r = D) => [...r.querySelectorAll(s)];
  const LANGS = ['uz', 'ru', 'en'], HTML_LANG = { uz: 'uz-Latn', ru: 'ru', en: 'en' }, BCP = { uz: 'uz', ru: 'ru', en: 'en' };
  const PAGE = (location.pathname.split('/').pop() || 'index.html').replace(/\.html?$/i, '') || 'index';
  const VER = (($('script[src*="js/f7.js"]') || {}).src || '').match(/v=(\w+)/)?.[1] || '';
  const q = u => u + (VER ? '?v=' + VER : '');
  const store = { get: k => { try { return localStorage.getItem(k); } catch (e) { return null; } }, set: (k, v) => { try { localStorage.setItem(k, v); } catch (e) { } } };
  const reduced = () => W.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  let LANG = LANGS.includes(H.dataset.lang) ? H.dataset.lang : 'uz';
  const AL = W.YAF_ALIF || { toNew: s => s, toOld: s => s };

  const fnv = s => { let h = 0x811c9dc5; for (const b of new TextEncoder().encode(s)) { h ^= b; h = Math.imul(h, 0x01000193) >>> 0; } return h.toString(16).padStart(8, '0'); };
  const jcache = {};
  const getJSON = u => jcache[u] || (jcache[u] = fetch(q(u), { cache: 'no-cache' }).then(r => (r.ok ? r.json() : null)).catch(() => null).then(j => { if (!j) delete jcache[u]; return j; })); // xato javob saqlanmaydi: keyingi safar qayta so‘raladi

  /* ================= Skript matnlari (ui) ================= */
  // Sonlar: «7,3», «10 000», «−2» → {#}; matnli o'rinlar: {*}. Tarjimada {1}, {2}… — tartib raqami bilan.
  const NUM = /[-−]?\d{1,3}(?:[  ]\d{3})+(?:[.,]\d+)?|[-−]?\d+(?:[.,]\d+)?/g;
  let UI = { exact: new Map(), pats: [] };
  const esc = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  function compile(uz, tr) {
    const parts = uz.split(/(\{#\}|\{\*\})/);
    const re = new RegExp('^' + parts.map(p => (p === '{#}' ? '(' + NUM.source + ')' : p === '{*}' ? '([\\s\\S]+?)' : esc(p))).join('') + '$');
    return { re, tr, kinds: parts.filter(p => p === '{#}' || p === '{*}') };
  }
  function numFmt(s, lang = LANG) {
    s = String(s);
    return lang === 'en' ? s.replace(/(\d),(\d)/g, '$1.$2') : s.replace(/(\d)\.(\d)/g, '$1,$2');
  }
  function fill(tr, caps, kinds) {
    let i = 0;
    const val = (n) => { const c = caps[n], k = kinds[n]; return c == null ? '' : k === '{#}' ? numFmt(c) : t(c); };
    return tr.replace(/\{(\d+)\}|\{#\}|\{\*\}/g, (m, n) => val(n ? +n - 1 : i++));
  }
  const MISSING = new Set();
  let DONE = new Set(); // shu tildagi tayyor matnlar: qayta tarjima qilinmaydi, «yetishmaydi» deb sanalmaydi
  function t(s) {
    s = String(s ?? '');
    if (LANG === 'uz' || !s.trim()) return AL.toNew(s);
    const ex = UI.exact.get(s); if (ex != null) return ex;
    const nums = []; const s2 = s.replace(NUM, m => { nums.push(m); return '{#}'; });
    if (nums.length) { const e2 = UI.exact.get(s2); if (e2 != null) { let i = 0; return e2.replace(/\{(\d+)\}|\{#\}/g, (m, n) => numFmt(nums[n ? +n - 1 : i++])); } }
    for (const p of UI.pats) { const m = s.match(p.re); if (m) return fill(p.tr, m.slice(1), p.kinds); }
    if (!DONE.has(s.trim()) && /[^\W\d_]{3,}/.test(s.replace(/<[^>]+>/g, ''))) MISSING.add(s);
    return AL.toNew(s);
  }
  async function loadUI(lang) {
    if (lang === 'uz') { UI = { exact: new Map(), pats: [] }; return; }
    const [uz, tr] = await Promise.all([getJSON('i18n/ui.uz.json'), getJSON(`i18n/ui.${lang}.json`)]);
    const ex = new Map(), pats = [];
    if (uz && tr) for (const k in uz) {
      const v = tr[k]; if (v == null) continue;
      if (/\{[#*]\}/.test(uz[k])) { if (/\{\*\}/.test(uz[k])) pats.push(compile(uz[k], v)); else ex.set(uz[k], v); }
      else ex.set(uz[k], v);
    }
    UI = { exact: ex, pats };
    ex.forEach(v => DONE.add(v.trim()));
    MISSING.clear(); // lug‘at yuklanguncha chaqirilganlar hisobga olinmaydi
  }

  /* ================= Sahifa matni ================= */
  const ORIG = new Map(), ORIGA = new Map();
  function capture(root = D) {
    $$('[data-i]', root).forEach(el => { if (!ORIG.has(el)) ORIG.set(el, el.tagName === 'TITLE' ? el.textContent : el.innerHTML); });
    $$('[data-ia]', root).forEach(el => {
      if (ORIGA.has(el)) return;
      const o = {}; el.dataset.ia.split(' ').forEach(p => { const [a] = p.split(':'); o[a] = el.getAttribute(a); }); ORIGA.set(el, o);
    });
  }
  const MATH = { delimiters: [{ left: '$$', right: '$$', display: true }, { left: '\\(', right: '\\)', display: false }], throwOnError: false };
  function renderMath(el) { if (W.renderMathInElement && /\\\(|\$\$/.test(el.innerHTML)) try { renderMathInElement(el, MATH); } catch (e) { } }
  let PDICT = {}, coverage = 1;
  function applyPage(dict) {
    let n = 0, hit = 0;
    ORIG.forEach((uz, el) => {
      const k = el.dataset.i; n++;
      let v = LANG === 'uz' ? uz : dict[k];
      if (v == null) v = uz; else hit++;
      if (el.tagName === 'TITLE') { if (el.textContent !== v) el.textContent = v; return; }
      if (el._f7 === v || (el._f7 === undefined && v === uz)) return;
      el.innerHTML = v; el._f7 = v; renderMath(el);
    });
    ORIGA.forEach((o, el) => el.dataset.ia.split(' ').forEach(p => {
      const [a, k] = p.split(':'); const v = LANG === 'uz' ? o[a] : (dict[k] ?? o[a]);
      if (el.getAttribute(a) !== v) el.setAttribute(a, v);
    }));
    coverage = n ? hit / n : 1;
  }
  /* ================= Tilni almashtirish ================= */
  function setButtons() {
    $$('.lang-switch button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.lang === LANG)));
  }
  async function setLang(lang, opts = {}) {
    if (!LANGS.includes(lang)) lang = 'uz';
    const changed = lang !== LANG; LANG = lang;
    H.dataset.lang = lang; H.lang = HTML_LANG[lang]; store.set('f7-lang', lang);
    const u = new URL(location.href);
    if (u.searchParams.has('lang') || opts.url) { if (lang === 'uz') u.searchParams.delete('lang'); else u.searchParams.set('lang', lang); history.replaceState(history.state, '', u); }
    setButtons();
    if (changed || opts.first) V.onLang();
    const [, dict] = await Promise.all([loadUI(lang), lang === 'uz' ? null : getJSON(`i18n/${PAGE}.${lang}.json`)]);
    if (lang !== LANG) return;
    PDICT = dict || {};
    DONE = new Set(Object.values(PDICT).map(v => String(v).trim())); UI.exact.forEach(v => DONE.add(v.trim()));
    applyPage(PDICT);
    H.classList.remove('i18n-wait');
    $$('iframe').forEach(f => { try { f.contentWindow && f.contentWindow.postMessage({ f7lang: lang }, ORIGIN); } catch (e) { } });
    if (changed || opts.first) W.dispatchEvent(new CustomEvent('f7:lang', { detail: lang }));
    V.label();
  }
  const ORIGIN = location.origin === 'null' ? '*' : location.origin;

  /* ================= Ovoz ================= */
  const ICON = {
    prev: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6 5h2v14H6zM20 5v14L9 12z"/></svg>',
    next: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M16 5h2v14h-2zM4 5v14l11-7z"/></svg>',
    play: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 4v16l13-8z"/></svg>',
    pause: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6 4h4v16H6zM14 4h4v16h-4z"/></svg>',
    stop: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><rect x="5" y="5" width="14" height="14" rx="2"/></svg>',
  };
  const RATES = [0.75, 1, 1.25, 1.5];
  const SILENT = 'data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQAAAAA=';
  const EMB = W.parent !== W; // 3D oyna sahifa ichida: ovozni ota sahifa o‘qiydi
  const V = {
    blocks: [], i: 0, state: 'idle', audio: null, bar: null, chip: null, sid: 0, rate: +(store.get('f7-rate') || 1) || 1,
    man: {}, blobs: {}, cur: null, far: null, farN: 0,
    audioEl() { if (!this.audio) { this.audio = new Audio(); this.audio.addEventListener('timeupdate', () => this.time()); } return this.audio; },
    // birinchi bosishda ovoz elementiga ruxsat olinadi (iOS Safari), keyin manba almashsa ham o‘qiydi
    unlock() { if (this.free || EMB) return; this.free = 1; const a = this.audioEl(); if (a.src) return; a.src = SILENT; const p = a.play(); if (p) p.catch(() => { }); },
    manifest(page = PAGE, lang = LANG) { const k = page + '/' + lang; return this.man[k] || (this.man[k] = getJSON(`audio/${page}/${lang}/manifest.json`).then(j => j || { files: [], items: {} })); },
    blob(u) { return this.blobs[u] || (this.blobs[u] = fetch(q(u)).then(r => { if (!r.ok) throw 0; return r.blob(); }).then(b => URL.createObjectURL(b)).catch(() => { this.blobs[u] = null; return null; })); },
    collect() { this.blocks = $$('[data-v]'); return this.blocks; },
    readable(el) {
      if (el.closest('details:not([open])') && !el.closest('summary')) return false;
      const h = el.closest('[hidden]'); if (h && !(h.matches('.step-pane') && !h.parentElement.closest('[hidden]'))) return false;
      if (!el.closest('.step-pane[hidden]') && el.getClientRects().length === 0) return false;
      return true;
    },
    // Boshqa barcha ovozlarni (shu oynada va boshqa oynalarda) to'xtatadi
    exclusive() { this.halt(); try { if (W.parent !== W) W.parent.postMessage({ f7v: 'start' }, ORIGIN); $$('iframe').forEach(f => f.contentWindow && f.contentWindow.postMessage({ f7v: 'stop' }, ORIGIN)); } catch (e) { } },
    halt() { this.sid++; if (this.audio) this.audio.pause(); if (this.far) this.remote('stop'); },
    // Bitta gapni o‘qiydi. Natija: 'end' | 'stop' | 'none' (audio topilmadi yoki yuklanmadi)
    async speak(id, page = PAGE, lang = LANG) {
      const sid = this.sid;
      if (EMB) {
        const n = ++this.farN; this.remote('play', { id, page, lang, n });
        return new Promise(res => { this.far = { n, res: v => { this.far = null; res(v); } }; const h = setInterval(() => { if (sid !== this.sid) { clearInterval(h); res('stop'); } else if (!this.far || this.far.n !== n) clearInterval(h); }, 100); });
      }
      const man = await this.manifest(page, lang); if (sid !== this.sid) return 'stop';
      const it = man.items[id]; if (!it) { console.warn('audio yo‘q:', page, lang, id); return 'none'; }
      const u = await this.blob(`audio/${page}/${lang}/${man.files[it[0]]}`); if (sid !== this.sid) return 'stop';
      if (!u) { this.msg(t('Ovoz fayli yuklanmadi. Internet aloqasini tekshirib, qayta bosing.')); return 'none'; }
      const a = this.audioEl(), end = it[1] + it[2];
      if (a._u !== u) { a.src = u; a._u = u; if (a.readyState < 1) await new Promise(r => { const f = () => { a.removeEventListener('loadedmetadata', f); a.removeEventListener('error', f); r(); }; a.addEventListener('loadedmetadata', f); a.addEventListener('error', f); }); if (sid !== this.sid) return 'stop'; }
      a.currentTime = it[1]; a.playbackRate = this.rate; this.cur = it;
      return new Promise(res => {
        const done = v => { clearInterval(h); a.onerror = null; res(v); };
        const h = setInterval(() => { if (sid !== this.sid) return done('stop'); if (a.currentTime >= end || a.ended) { a.pause(); done('end'); } }, 30);
        a.onerror = () => done('none');
        const p = a.play(); if (p && p.catch) p.catch(e => { if (e && e.name === 'NotAllowedError') { this.msg(t('Brauzer ovozni to‘xtatdi. Tugmani yana bir marta bosing.')); done('none'); } });
      });
    },
    remote(cmd, d) { try { W.parent.postMessage(Object.assign({ f7say: cmd }, d), ORIGIN); } catch (e) { } },
    msg(s) {
      let tEl = $('.yaf-toast'); if (!tEl) { tEl = D.createElement('div'); tEl.className = 'yaf-toast'; tEl.setAttribute('role', 'status'); D.body.appendChild(tEl); }
      tEl.textContent = s; tEl.hidden = false; clearTimeout(tEl._h); tEl._h = setTimeout(() => { tEl.hidden = true; }, 8000);
    },
    // ---------- Sahifa pleyeri ----------
    ensureBar() {
      if (this.bar) return this.bar;
      const b = D.createElement('div'); b.className = 'yaf-player f7-player'; b.setAttribute('role', 'region'); b.hidden = true;
      b.innerHTML = `<button type="button" data-p="prev">${ICON.prev}</button><button type="button" data-p="toggle" class="main">${ICON.play}</button>`
        + `<button type="button" data-p="next">${ICON.next}</button><button type="button" data-p="stop">${ICON.stop}</button>`
        + `<label class="rate"><span class="sr"></span><select data-p="rate">${RATES.map(r => `<option value="${r}">${numFmt(String(r).replace('.', ','))}×</option>`).join('')}</select></label>`
        + `<span class="info"><b class="pos" aria-live="off"></b><span class="tm"></span><span class="hint"></span></span>`;
      b.addEventListener('click', e => {
        const k = e.target.closest('button[data-p]')?.dataset.p; if (!k) return;
        if (k === 'toggle') this.state === 'playing' ? this.pause() : this.play();
        else if (k === 'prev') this.jump(this.i - 1, -1);
        else if (k === 'next') this.jump(this.i + 1, 1);
        else if (k === 'stop') this.stop();
      });
      const sel = $('select', b); sel.value = String(this.rate);
      sel.addEventListener('change', () => { this.rate = +sel.value; store.set('f7-rate', this.rate); if (this.audio) this.audio.playbackRate = this.rate; });
      D.body.appendChild(b); this.bar = b; this.label(); return b;
    },
    label() {
      const b = this.bar;
      const L = [['prev', 'Oldingi xatboshi'], ['next', 'Keyingi xatboshi'], ['stop', 'To‘xtatish'], ['toggle', this.state === 'playing' ? 'Pauza' : 'Tinglash']];
      if (b) {
        b.setAttribute('aria-label', t('Ovozli o‘qish boshqaruvi'));
        L.forEach(([k, s]) => { const e = $(`[data-p="${k}"]`, b); e.title = t(s); e.setAttribute('aria-label', t(s)); });
        $('.rate .sr', b).textContent = t('Tezlik'); $('select', b).setAttribute('aria-label', t('O‘qish tezligi'));
        $('.hint', b).textContent = t('Sintetik (sun’iy intellekt) ovoz. Istalgan xatboshini bosing — o‘sha joydan o‘qiladi.');
        $$('option', b).forEach(o => { o.textContent = numFmt(String(o.value).replace('.', ',')) + '×'; });
      }
      $$('[data-f7-listen]').forEach(btn => {
        const sp = $('span', btn); if (sp) sp.textContent = t(this.state === 'playing' ? 'Pauza' : this.state === 'paused' ? 'Davom etish' : 'Tinglash');
        btn.setAttribute('aria-label', t(this.state === 'playing' ? 'Pauza' : 'Mavzuni ovozli tinglash'));
        btn.classList.toggle('on', this.state === 'playing');
      });
      if (this.chip) $('span', this.chip).textContent = t('Shu yerdan o‘qish');
    },
    fmtT(s) { s = Math.max(0, Math.round(s || 0)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; },
    time() { if (!this.bar) return; const a = this.audio; const c = this.cur; $('.tm', this.bar).textContent = a && c ? `${this.fmtT(Math.min(c[2], a.currentTime - c[1]))} / ${this.fmtT(c[2])}` : ''; },
    update() {
      const b = this.ensureBar(); b.hidden = this.state === 'idle';
      $('[data-p="toggle"]', b).innerHTML = this.state === 'playing' ? ICON.pause : ICON.play;
      $('.pos', b).textContent = this.blocks.length ? `${Math.min(this.i + 1, this.blocks.length)} / ${this.blocks.length}` : '';
      D.body.classList.toggle('has-player', this.state !== 'idle'); this.label(); this.time();
    },
    mark(el) {
      $$('.reading').forEach(e => e.classList.remove('reading'));
      if (!el) return;
      const pane = el.closest('.step-pane[hidden]');
      if (pane) { const tab = D.getElementById(pane.getAttribute('aria-labelledby')); if (tab) tab.click(); }
      el.classList.add('reading'); el.scrollIntoView({ behavior: reduced() ? 'auto' : 'smooth', block: 'center' });
    },
    next(from, dir = 1) { let i = from; while (i >= 0 && i < this.blocks.length && !this.readable(this.blocks[i])) i += dir; return i; },
    async play() {
      if (!this.blocks.length) this.collect();
      if (!this.blocks.length) return;
      this.exclusive(); const sid = this.sid;
      this.i = this.next(Math.max(0, Math.min(this.i, this.blocks.length - 1)));
      this.state = 'playing'; this.update();
      while (this.i >= 0 && this.i < this.blocks.length) {
        if (sid !== this.sid) return;
        const el = this.blocks[this.i]; this.mark(el); this.update();
        const r = await this.speak(el.dataset.v);
        if (sid !== this.sid) return;
        if (r === 'none') { this.pause(); return; }
        await new Promise(res => setTimeout(res, 250));
        if (sid !== this.sid) return;
        this.i = this.next(this.i + 1);
      }
      this.stop();
    },
    pause() { this.halt(); this.state = 'paused'; this.update(); },
    stop() { this.halt(); this.state = 'idle'; this.i = 0; this.mark(null); this.update(); },
    jump(i, dir = 1) {
      if (!this.blocks.length) this.collect();
      const j = this.next(Math.max(0, Math.min(i, this.blocks.length - 1)), dir); if (j < 0 || j >= this.blocks.length) return;
      this.i = j;
      if (this.state === 'playing') this.play(); else { this.state = 'paused'; this.mark(this.blocks[j]); this.update(); }
    },
    // til almashsa: joriy ovoz to'xtaydi, o'sha xatboshi yangi tilda boshlashga tayyor turadi
    onLang() { if (this.state === 'playing') { this.halt(); this.state = 'paused'; } this.update(); },
    init() {
      $$('[data-f7-listen]').forEach(btn => btn.addEventListener('click', () => {
        if (this.state === 'playing') this.pause(); else { if (this.state === 'idle') { this.collect(); this.i = 0; } this.play(); }
      }));
      if (!$('[data-v]')) return;
      const chip = D.createElement('button'); chip.type = 'button'; chip.className = 'yaf-here'; chip.hidden = true;
      chip.innerHTML = `${ICON.play}<span></span>`; D.body.appendChild(chip); this.chip = chip; this.label();
      let target = null;
      D.addEventListener('click', e => {
        if (e.target.closest('.yaf-here,.yaf-player')) return;
        chip.hidden = true;
        if (e.target.closest('a,button,input,select,label,summary,textarea,canvas,iframe,[role=tab],.v3')) return;
        if (String(W.getSelection?.() || '').length > 2) return;
        const el = e.target.closest('[data-v]'); if (!el) return;
        target = el;
        if (this.state !== 'idle') { this.collect(); this.jump(this.blocks.indexOf(el)); return; }
        const r = el.getBoundingClientRect();
        chip.style.top = `${W.scrollY + r.top - 40}px`;
        chip.style.left = `${Math.max(8, Math.min(W.scrollX + r.left, W.scrollX + H.clientWidth - 200))}px`;
        chip.hidden = false;
      });
      chip.addEventListener('click', () => { chip.hidden = true; if (!target) return; this.collect(); this.i = this.blocks.indexOf(target); this.play(); });
      W.addEventListener('keydown', e => { if (e.key === 'Escape' && this.state !== 'idle') this.stop(); });
    },
  };
  W.addEventListener('message', e => {
    const d = e.data || {}; if (location.origin !== 'null' && e.origin !== location.origin) return;
    // 3D oynadan kelgan o‘qish buyruqlari (faqat shu sahifadagi oynalardan)
    if (d.f7say && $$('iframe').some(f => f.contentWindow === e.source)) {
      if (d.f7say === 'play') { V.halt(); if (V.state === 'playing') { V.state = 'paused'; V.update(); } V.src = e.source; V.speak(d.id, d.page, d.lang).then(r => { try { e.source.postMessage({ f7said: d.n, r }, ORIGIN); } catch (x) { } }); }
      else if (V.src === e.source && V.state !== 'playing') { if (d.f7say === 'stop') V.halt(); else if (V.audio) { d.f7say === 'pause' ? V.audio.pause() : V.audio.play().catch(() => { }); } }
    }
    if (d.f7said && V.far && V.far.n === d.f7said) V.far.res(d.r);
    if (d.f7v === 'stop') { V.halt(); if (V.state === 'playing') { V.state = 'paused'; V.update(); } W.dispatchEvent(new Event('f7:voice')); }
    if (d.f7v === 'start' && e.source !== W) { V.halt(); if (V.state === 'playing') { V.state = 'paused'; V.update(); } $$('iframe').forEach(f => { if (f.contentWindow !== e.source) try { f.contentWindow.postMessage({ f7v: 'stop' }, ORIGIN); } catch (x) { } }); }
    if (d.f7lang && LANGS.includes(d.f7lang) && d.f7lang !== LANG) setLang(d.f7lang);
  });
  W.addEventListener('pagehide', () => V.halt());

  /* ================= Ochiq API ================= */
  let readyRes; const ready = new Promise(r => { readyRes = r; });
  W.F7I = {
    t, fnv, numFmt, ready, get lang() { return LANG; }, setLang, missing: MISSING, page: PAGE, capture: el => { capture(el); applyPage(PDICT); },
    // birliklar: RU da см, мл, м …; UZ va EN da cm, ml, m
    unit: u => t(u),
  };
  // birliklar: «5 km/h» → RU «5 км/ч»; EN — o‘nli nuqta (masala matnlari: js/yechim.js, js/m3d.js)
  const RUU = Object.fromEntries('m м|s с|km км|cm см|mm мм|min мин|h ч|ms мс|m/s м/с|km/h км/ч|km/s км/с|cm/s см/с|m/s² м/с²|kg кг|g г|t т|N Н|kN кН|MN МН|J Дж|kJ кДж|MJ МДж|GJ ГДж|TJ ТДж|W Вт|kW кВт|MW МВт|GW ГВт|Pa Па|kPa кПа|MPa МПа|N/m Н/м|N/cm Н/см|kN/m кН/м|N/kg Н/кг|N·m Н·м|kN·m кН·м|N·cm Н·см|kW·h кВт·ч|N/m² Н/м²|N/cm² Н/см²|N·s Н·с|kg·m/s кг·м/с|kg/m³ кг/м³|g/cm³ г/см³|m² м²|m³ м³|cm² см²|mm² мм²|cm³ см³|l л|ml мл|m³/s м³/с|MJ/kg МДж/кг|kJ/kg кДж/кг|km² км²|yil лет|sutka сут|″/yil ″/год|°/yil °/год|°/sutka °/сут'.split('|').map(x => x.split(' ')));
  const RUX = new RegExp('(\\d ?)(' + Object.keys(RUU).sort((a, b) => b.length - a.length).map(x => x.replace(/[/]/g, '\\$&')).join('|') + ')(?![\\w²³/·])', 'g');
  const ENU = { yil: 'years', sutka: 'days', '″/yil': '″/yr', '°/yil': '°/yr', '°/sutka': '°/day' }, ENX = new RegExp('(\\d ?)(' + Object.keys(ENU).sort((a, b) => b.length - a.length).join('|') + ')', 'g');
  W.F7U = { un: u => LANG === 'ru' ? RUU[u] || u : LANG === 'en' ? ENU[u] || u : u, loc: x => LANG === 'ru' ? String(x).replace(RUX, (z, a, u) => a + RUU[u]) : LANG === 'en' ? String(x).replace(ENX, (z, a, u) => a + ENU[u]).replace(/(\d),(\d)/g, '$1.$2').replace(/(\S) : (?=\S)/g, '$1 ÷ ') : String(x) };
  W.F7V = {
    // 3D namoyish uchun: uz — o'zbekcha manba matni (kalit shundan), page — audio qaysi sahifada
    say: (uz, page = PAGE) => { V.exclusive(); return V.speak('v' + fnv(uz), page); },
    stop: () => V.halt(), player: V,
    pause: () => { if (EMB) V.remote('pause'); else if (V.audio) V.audio.pause(); },
    resume: () => { if (EMB) V.remote('resume'); else if (V.audio) V.audio.play().catch(() => { }); },
  };
  // alifbo.js dagi A() endi tarjimani ham qiladi (eski chaqiruvlar o'zgarmaydi)
  if (W.YAF_ALIF) W.YAF_ALIF.A = s => t(s);

  D.addEventListener('click', () => V.unlock(), { capture: true });
  $$('.lang-switch button').forEach(b => b.addEventListener('click', () => { if (b.dataset.lang !== LANG) setLang(b.dataset.lang); }));
  const start = () => { capture(); V.init(); setLang(LANG, { first: true }).then(() => readyRes(LANG)); };
  setTimeout(() => H.classList.remove('i18n-wait'), 2500);
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', start); else start();
})();
