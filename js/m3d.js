/* Astronomiya 11: ko'p sahnali interaktiv model. Bir vaqtda faqat bitta 3D ko'rinish (WebGL konteksti) ishlaydi. */
(() => {
  'use strict';
  const A = s => (window.YAF_ALIF ? window.YAF_ALIF.A(s) : String(s));
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const calm = () => window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  const uzVoice = () => ('speechSynthesis' in window ? speechSynthesis.getVoices().find(v => /^uz/i.test(v.lang)) : null);
  const plain = el => el.cloneNode(true).textContent.replace(/\s+/g, ' ').trim();

  class Model {
    constructor(box) {
      this.box = box; this.tabs = $$('.m3-tabs [role=tab]', box); this.panes = $$('.m3-pane', box);
      this.view = $('.m3-view', box); this.cap = $('.m3-cap', box); this.cur = 0; this.v = null; this.tour = null;
      const bar = box.nextElementSibling;
      this.bTour = $('[data-m3=tour]', bar); this.bFull = $('[data-m3=full]', bar);
      if (this.tabs.length < 2) this.box.classList.add('one');
      this.tabs.forEach((t, i) => {
        t.addEventListener('click', () => { this.stop(); this.go(i); });
        t.addEventListener('keydown', e => {
          const n = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: this.tabs.length - 1 }[e.key];
          if (n == null) return; e.preventDefault(); this.stop(); this.go((n + this.tabs.length) % this.tabs.length); this.tabs[this.cur].focus();
        });
      });
      this.bTour.addEventListener('click', () => (this.tour ? this.stop() : this.start()));
      this.bFull.addEventListener('click', () => this.full());
      document.addEventListener('fullscreenchange', () => { if (!document.fullscreenElement) this.setFull(false); });
      box.addEventListener('keydown', e => { if (e.key === 'Escape' && box.classList.contains('full') && !document.fullscreenElement) { this.setFull(false); this.bFull.focus(); } });
      this.close = document.createElement('button'); this.close.type = 'button'; this.close.className = 'v3-btn wide m3-x'; this.close.textContent = A('✕ Yopish'); this.close.onclick = () => this.exit(); box.prepend(this.close);
      // Model ekranga yaqinlashganda yaratiladi: sahifa tez ochiladi
      if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es => { if (es[0].isIntersecting) { io.disconnect(); this.mount(); } }, { rootMargin: '300px' }); io.observe(box); } else this.mount();
    }
    mount() {
      const p = this.panes[this.cur], host = document.createElement('div');
      if (this.v) { this.v.destroy(); this.v = null; }
      $$('.m3-ctl', this.box).forEach(c => { c.innerHTML = ''; });
      host.className = 'v3'; Object.assign(host.dataset, { scene: p.dataset.scene, p: p.dataset.p, ctl: p.dataset.ctl, title: plain($('h3', p)), dark: '1' });
      this.view.innerHTML = ''; this.view.appendChild(host);
      try { this.v = new L3.View(host); } catch (e) { host.textContent = A('3D model ochilmadi: ') + e.message; return; }
      $('.m3-ctl', p).append(this.v.side);
      [this.v.gEl, this.v.iEl].forEach(c => { if (c) this.view.appendChild(c); }); // grafik va shkala model ostida
      const hud = document.createElement('div'); hud.className = 'm3-hud'; hud.innerHTML = `<small>${this.cur + 1} / ${this.panes.length}</small>${$('h3', p).innerHTML}`; this.v.stage.appendChild(hud);
      if (this.v.sc.dyn && this.v.sc.autoplay !== false && !calm()) this.v.play();
    }
    go(i) {
      this.cur = i;
      this.tabs.forEach((t, j) => { t.setAttribute('aria-selected', j === i ? 'true' : 'false'); t.tabIndex = j === i ? 0 : -1; });
      this.panes.forEach((p, j) => { p.hidden = j !== i; });
      this.mount();
    }
    // Namoyish: sahnalar ketma-ket ochiladi, izoh pastda ko'rinadi; o'zbekcha ovoz bo'lsa, o'qib beriladi
    start() {
      this.tour = {}; this.bTour.textContent = A('■ To‘xtatish'); this.cap.hidden = false;
      const step = i => {
        if (!this.tour) return;
        if (i >= this.panes.length) { this.stop(); return; }
        this.go(i);
        const tx = plain($('.m3-t', this.panes[i])); this.cap.textContent = tx; this.sweep();
        const next = () => { if (this.tour) this.tour.t = setTimeout(() => step(i + 1), 900); };
        const vo = uzVoice();
        if (vo) { const u = new SpeechSynthesisUtterance(window.YAF_ALIF ? YAF_ALIF.toOld(tx) : tx); u.voice = vo; u.lang = vo.lang; u.onend = next; speechSynthesis.cancel(); speechSynthesis.speak(u); }
        else this.tour.t = setTimeout(next, Math.max(7000, tx.length * 65));
      };
      step(0);
    }
    sweep() {
      const v = this.v; if (!v || calm() || (v.sc.dyn && v.sc.autoplay !== false)) return;
      const k = v.ctlKeys.find(x => v.sc.ctl[x] && !v.sc.ctl[x].opts); if (!k) return;
      const c = v.sc.ctl[k], p0 = v.p[k], w = (c.max - c.min) * .18, t0 = performance.now();
      const f = t => { if (!this.tour || this.v !== v) return; const q = Math.min(1, (t - t0) / 6000); v.set({ [k]: Math.max(c.min, Math.min(c.max, p0 + w * Math.sin(q * 2 * Math.PI))) }); if (q < 1) requestAnimationFrame(f); };
      requestAnimationFrame(f);
    }
    stop() { if (!this.tour) return; clearTimeout(this.tour.t); this.tour = null; if ('speechSynthesis' in window) speechSynthesis.cancel(); this.bTour.textContent = A('▶ Namoyish'); this.cap.hidden = true; }
    full() {
      this.setFull(true);
      if (this.box.requestFullscreen) this.box.requestFullscreen().catch(() => { /* ruxsat yo'q: sahifa ichida to'liq oyna qoladi */ });
      this.close.focus();
    }
    exit() { if (document.fullscreenElement) document.exitFullscreen(); this.setFull(false); this.bFull.focus(); }
    setFull(on) { this.box.classList.toggle('full', on); document.documentElement.classList.toggle('m3-lock', on); setTimeout(() => dispatchEvent(new Event('resize')), 60); }
  }

  // ---------- «Tinglash»: faqat qurilmada o'zbekcha ovoz bo'lsa ko'rinadi ----------
  function listen() {
    const b = $('[data-listen]'); if (!b || !('speechSynthesis' in window)) return;
    const show = () => { b.hidden = !uzVoice(); }; show(); speechSynthesis.addEventListener('voiceschanged', show);
    b.addEventListener('click', () => {
      if (speechSynthesis.speaking) { speechSynthesis.cancel(); b.classList.remove('on'); return; }
      const vo = uzVoice(), els = $$('#kirish p, #kirish li, #nazariya h3, #nazariya p, #maqsad li, #tushuncha li'); b.classList.add('on');
      els.forEach((e, i) => { const u = new SpeechSynthesisUtterance(YAF_ALIF.toOld(plain(e))); u.voice = vo; u.lang = vo.lang; if (i === els.length - 1) u.onend = () => b.classList.remove('on'); speechSynthesis.speak(u); });
    });
  }

  document.addEventListener('DOMContentLoaded', () => { listen(); if (window.L3) $$('.m3').forEach(b => { b._m = new Model(b); }); });
})();
