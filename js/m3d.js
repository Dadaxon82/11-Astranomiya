/* Interaktiv 3D modellar uchun umumiy dvigatel: 7-Fizika darsligidagi js/m3d.js (MIT, © Meliqo‘ziyev D.J.) astronomiyaga moslangan.
   Model fayli M3D({ page, scenes: [...], tour: [...] }) ni chaqiradi. 1 birlik = 1 m (sahna «k» masshtabi bilan boshqacha bo‘lishi mumkin).
   Matnlar uch tilda bitta joyda: ['o‘zbekcha', 'русский', 'English'] — tr() joriy tilni tanlaydi; o‘zbekcha matn yangi alifboga o‘tkaziladi.
   Sahna: { key, name, title, text, fml, env, cam:[x,y,z,r,th,ph], P:{…}, ctl:[…], build(s), reset(s), step(dt,s), view(s), hud(s), labels(s,L), plot(s), q(s) }
   Sahna { hid: 1 } — faqat masalalarda ochiladi (ro‘yxatda ko‘rinmaydi).
   tour: [{ s, P, say:[uz,ru,en] }] — sahnani ochib ishga tushiradi; qadamli ko‘rinishi: { s?, P?, cam?, go:0|1, until:s=>bool, show:[…], say }:
   until bajarilganda jarayon kutib turadi, ovoz (yoki subtitr vaqti) tugagach keyingi qadamga o‘tiladi. s bo‘lmasa, sahna davom etadi.
   Ota sahifadan postMessage: {m3d:'tour'|'stop'|'scene', s} va {m3d:'masala', id, giv, say} (data/masala-N-N.json). Tekshirish: har sahnada fizika step() da SI birliklarida hisoblanadi. */
(() => {
  'use strict';
  const $ = (s, e = document) => e.querySelector(s), $$ = (s, e = document) => [...e.querySelectorAll(s)];
  const lang = () => (window.F7I && F7I.lang) || 'uz';
  const A = s => window.YAF_ALIF ? YAF_ALIF.A(String(s)) : String(s);
  const X = (uz, ru, en) => { const l = lang(); return l === 'ru' ? ru : l === 'en' ? en : A(uz); };
  const tr = a => a == null ? '' : typeof a === 'function' ? tr(a()) : Array.isArray(a) ? (a.length === 1 ? A(a[0]) : X(...a)) : String(a);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), PI = Math.PI;
  // son yozuvi: EN — nuqta, UZ/RU — vergul; minglar ajratiladi
  const f = (v, d = 1) => { let s = (+v).toFixed(d); if (/^-0([.]0*)?$/.test(s)) s = s.slice(1); s = s.replace('-', '−'); if (Math.abs(v) >= 10000) s = s.replace(/\B(?=(\d{3})+(?!\d))(?<![.]\d*)/g, ' '); return lang() === 'en' ? s : s.replace('.', ','); };
  // birliklar uch tilda va hisob satri: eq('v = 6 : 3 = 2 m/s') → RU «м/с», EN «÷»
  const U = Object.fromEntries('m м|s с|km км|cm см|mm мм|min мин|h ч|ms мс|m/s м/с|km/h км/ч|km/s км/с|cm/s см/с|m/s² м/с²|kg кг|g г|t т|N Н|kN кН|J Дж|kJ кДж|MJ МДж|GJ ГДж|TJ ТДж|W Вт|kW кВт|MW МВт|Pa Па|kPa кПа|MPa МПа|N/m Н/м|N/cm Н/см|N/kg Н/кг|N·m Н·м|kN·m кН·м|kW·h кВт·ч|N/m² Н/м²|N·s Н·с|kg·m/s кг·м/с|kg/m³ кг/м³|g/cm³ г/см³|m² м²|m³ м³|cm² см²|mm² мм²|cm³ см³|l л|° °|′ ′|″ ″|″/yil ″/год|yil лет|sutka сут|a.b. а.е.'.split('|').map(x => { const [a, b] = x.split(' '); return [a, [a, b, a]]; }));
  const UR = new RegExp('(^|[\\d\\s(>])(' + Object.keys(U).sort((a, b) => b.length - a.length).map(x => x.replace(/[/·]/g, '\\$&')).join('|') + ')(?![\\w²³/·’‘=]|\\s*[=(])', 'g');
  Object.assign(U, { yil: ['yil', 'лет', 'years'], sutka: ['sutka', 'сут', 'days'], '″/yil': ['″/yil', '″/год', '″/yr'], 'a.b.': ['a.b.', 'а.е.', 'au'] });
  const eq = s => { const l = lang(); return l === 'ru' ? String(s).replace(UR, (m, a, b) => a + U[b][1]) : l === 'en' ? String(s).replace(/(\S) : (?=\S)/g, '$1 ÷ ') : String(s); };
  const num = s => parseFloat(String(s).replace(/\s/g, '').replace(',', '.').replace('−', '-'));
  const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
  const ease = u => u < .5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2;
  let seed = 7; const rnd = (a = 0, b = 1) => { seed = (seed * 16807) % 2147483647; return a + (b - a) * seed / 2147483647; };
  // RK4: y — son massivi, D(y,t) → hosila
  const rk4 = (y, t, h, D) => { const n = y.length, ad = (a, b, k) => a.map((v, i) => v + b[i] * k), k1 = D(y, t), k2 = D(ad(y, k1, h / 2), t + h / 2), k3 = D(ad(y, k2, h / 2), t + h / 2), k4 = D(ad(y, k3, h), t + h); const o = new Array(n); for (let i = 0; i < n; i++) o[i] = y[i] + h / 6 * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i]); return o; };

  let CFG, SC = 0, scene, camera, renderer, SUN, HEMI, SKY, STARS, READY = false, paused = false, slow = 1, TR = null, MAS = null, FLAT = false, VIS = true, QL = 1, ENVMAP = null;
  const stage = $('#stage'), TICK = [];

  /* ================= Materiallar va oddiy shakllar ================= */
  // ranglar sRGB dan chiziqli fazoga o‘tkaziladi (chiqish sRGB) — aks holda sahna oqarib ketadi
  const lin = m => { if (m.color) m.color.convertSRGBToLinear(); if (m.emissive) m.emissive.convertSRGBToLinear(); if (m.map) m.map.encoding = THREE.sRGBEncoding; return m; };
  const std = (c, o = {}) => lin(new THREE.MeshStandardMaterial(Object.assign({ color: c, roughness: .65, envMapIntensity: .45 }, o)));
  const paint = (c, o = {}) => lin(new THREE.MeshPhysicalMaterial(Object.assign({ color: c, roughness: .35, metalness: .3, clearcoat: 1, clearcoatRoughness: .08, envMapIntensity: .8 }, o)));
  const metal = (c = 0xb8c0cc, r = .3) => std(c, { metalness: .85, roughness: r, envMapIntensity: .9 });
  const glass = (o = .35, c = 0x9fc4dd) => lin(new THREE.MeshPhysicalMaterial({ color: c, roughness: .05, metalness: .1, transparent: true, opacity: o, side: THREE.DoubleSide, depthWrite: false }));
  const cast = m => { m.castShadow = m.receiveShadow = true; return m; };
  const at = (m, x = 0, y = 0, z = 0) => { m.position.set(x, y, z); return m; };
  const box = (w, h, d, m) => cast(new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m));
  const cyl = (r1, r2, h, m, n = 28) => cast(new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, h, n), m));
  const sph = (r, m, n = 28) => cast(new THREE.Mesh(new THREE.SphereGeometry(r, n, Math.round(n * .7)), m));
  const grp = (...c) => { const g = new THREE.Group(); c.forEach(x => x && g.add(x)); return g; };
  const rod = (a, b, r, m, n = 12) => { const A1 = V3(...a), B1 = V3(...b), d = B1.clone().sub(A1), c = cyl(r, r, 1, m, n); c.position.copy(A1).add(B1).multiplyScalar(.5); c.quaternion.setFromUnitVectors(V3(0, 1, 0), d.clone().normalize()); c.scale.y = d.length(); c.userData.set = (p, q) => { const e = q.clone().sub(p); c.position.copy(p).add(q).multiplyScalar(.5); c.scale.y = Math.max(1e-4, e.length()); c.quaternion.setFromUnitVectors(V3(0, 1, 0), e.normalize()); }; return c; };
  const lathe = (pts, m, n = 32) => cast(new THREE.Mesh(new THREE.LatheGeometry(pts.map(([r, y]) => new THREE.Vector2(r, y)), n), m));
  const extr = (pts, d, m, bev = .03) => { const s = new THREE.Shape(); pts.forEach((p, i) => p.length === 5 ? s.absarc(p[0], p[1], p[2], 0, PI, false) : i ? s.lineTo(...p) : s.moveTo(...p)); const g = new THREE.ExtrudeGeometry(s, { depth: d - 2 * bev, bevelEnabled: bev > 0, bevelSize: bev, bevelThickness: bev, bevelSegments: 3, curveSegments: 18 }); g.translate(0, 0, -(d / 2 - bev)); return cast(new THREE.Mesh(g, m)); };
  function canvasTex(w, h, draw, rep) {
    const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
    const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; t.anisotropy = renderer.capabilities.getMaxAnisotropy(); if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); } return t;
  }
  const speck = (x, w, h, n, cols, s = 2, a = .3) => { for (let i = 0; i < n; i++) { x.globalAlpha = rnd(0, a); x.fillStyle = cols[Math.floor(rnd(0, cols.length))]; x.fillRect(rnd(0, w), rnd(0, h), rnd(.5, s), rnd(.5, s)); } x.globalAlpha = 1; };
  // ko‘ndalang kesimlar bo‘yicha sirt: st = [[x, pastki y, balandlik, kenglik], …] (poyezd, samolyot, kema tanasi)
  function loft(st, m, n = 36, pw = 2.6) {
    const pos = [], idx = [], uv = []; st.forEach(([x, y0, h, w], i) => { for (let k = 0; k <= n; k++) { const t = k / n * 2 * PI, c = Math.cos(t), s = Math.sin(t); pos.push(x, y0 + h / 2 + h / 2 * Math.sign(s) * Math.pow(Math.abs(s), 2 / pw), w / 2 * Math.sign(c) * Math.pow(Math.abs(c), 2 / pw)); uv.push(i / (st.length - 1), k / n); } });
    for (let i = 0; i < st.length - 1; i++) for (let k = 0; k < n; k++) { const a = i * (n + 1) + k, b = a + n + 1; idx.push(a, b, a + 1, b, b + 1, a + 1); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals(); m.side = THREE.DoubleSide; return cast(new THREE.Mesh(g, m));
  }
  // raqamli ekran
  function display(w, h, col = '#4ade80', bg = '#06140c') {
    const c = document.createElement('canvas'); c.width = 320; c.height = Math.round(320 * h / w); const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; t.anisotropy = 8;
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, toneMapped: false })); let last = null;
    const set = s => { s = String(s); if (s === last) return; last = s; const x = c.getContext('2d'); x.fillStyle = bg; x.fillRect(0, 0, c.width, c.height); x.fillStyle = col; let z = c.height * .62; x.font = `700 ${z}px "JetBrains Mono",monospace`; const tw = x.measureText(s).width; if (tw > 296) { z *= 296 / tw; x.font = `700 ${z}px "JetBrains Mono",monospace`; } x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(s, c.width / 2, c.height * .54); t.needsUpdate = true; }; set(''); return { mesh: m, set };
  }
  // yozuvli tekislik
  const sign = (txt, w, h, bg = '#1d4ed8', fg = '#fff') => { const t = canvasTex(512, Math.round(512 * h / w), (x, W, H) => { x.fillStyle = bg; x.fillRect(0, 0, W, H); x.fillStyle = fg; let z = H * .62; x.font = `700 ${z}px Inter,Arial`; const tw = x.measureText(txt).width; if (tw > W * .9) { z *= W * .9 / tw; x.font = `700 ${z}px Inter,Arial`; } x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(txt, W / 2, H * .54); }); return cast(new THREE.Mesh(new THREE.PlaneGeometry(w, h), std(0xffffff, { map: t, roughness: .6 }))); };

  /* ================= Hayotiy obyektlar ================= */
  const TX = {}; // teksturalar bir marta chiziladi
  const once = (k, fn) => TX[k] || (TX[k] = fn());
  const grassT = () => once('grass', () => canvasTex(512, 512, (x, w, h) => { x.fillStyle = '#54803a'; x.fillRect(0, 0, w, h); for (let i = 0; i < 14000; i++) { const X0 = rnd(0, w), Y0 = rnd(0, h); x.strokeStyle = ['#638f40', '#456c2e', '#729c4a', '#3b5e28', '#7d9a55'][i % 5]; x.globalAlpha = rnd(.2, .7); x.lineWidth = rnd(.6, 1.5); x.beginPath(); x.moveTo(X0, Y0); x.lineTo(X0 + rnd(-2.5, 2.5), Y0 - rnd(3, 9)); x.stroke(); } x.globalAlpha = 1; }));
  const woodT = () => once('wood', () => canvasTex(1024, 256, (x, w, h) => { x.fillStyle = '#b98650'; x.fillRect(0, 0, w, h); for (let i = 0; i < 190; i++) { x.globalAlpha = rnd(.05, .3); x.strokeStyle = ['#8a5a2b', '#d6a56b', '#6f4520'][i % 3]; x.lineWidth = rnd(.5, 2.6); const y = rnd(0, h), a = rnd(1, 6), p = rnd(0, 6); x.beginPath(); for (let u = 0; u <= w; u += 24) x.lineTo(u, y + a * Math.sin(u / 120 + p)); x.stroke(); } x.globalAlpha = 1; }));
  const tex = (t, rx, ry) => { const c = t.clone(); c.needsUpdate = true; c.wrapS = c.wrapT = THREE.RepeatWrapping; c.repeat.set(rx, ry); return c; };
  const lamp = (w, h, d, c, i = .8) => box(w, h, d, std(c, { emissive: c, emissiveIntensity: i, roughness: .3 }));
  function trees(list) {
    const g = grp(), leafT = once('leaf', () => canvasTex(256, 256, (x, w, h) => { x.clearRect(0, 0, w, h); for (let i = 0; i < 230; i++) { const a = rnd(0, 6.28), r = Math.sqrt(rnd(0, 1)) * 112, X0 = w / 2 + r * Math.cos(a), Y0 = h / 2 + r * Math.sin(a); x.save(); x.translate(X0, Y0); x.rotate(rnd(0, 6.28)); x.fillStyle = ['#3f7a2a', '#558f35', '#2f6220', '#6ba544', '#47822d'][i % 5]; x.beginPath(); x.ellipse(0, 0, rnd(7, 13), rnd(3, 5.5), 0, 0, 6.28); x.fill(); x.strokeStyle = 'rgba(20,50,10,.5)'; x.lineWidth = .8; x.beginPath(); x.moveTo(-9, 0); x.lineTo(9, 0); x.stroke(); x.restore(); } }));
    const P = [], N = [], U = [], q = new THREE.Quaternion(), e = new THREE.Euler();
    for (let i = 0; i < 90; i++) { const a = i * 2.39996, y = 1 - 2 * (i + .5) / 90, r = Math.sqrt(1 - y * y), k = rnd(.62, 1), c = V3(r * Math.cos(a) * 2.1 * k, 4.6 + y * 1.9 * k, r * Math.sin(a) * 2.1 * k), n = c.clone().sub(V3(0, 4, 0)).normalize(), s = rnd(.75, 1.15); e.set(rnd(-1, 1), rnd(0, 6.28), rnd(-1, 1)); q.setFromEuler(e);
      const v = [[-s, -s], [s, -s], [s, s], [-s, s]].map(([a1, b]) => V3(a1, b, 0).applyQuaternion(q).add(c)); [0, 1, 2, 0, 2, 3].forEach(j => { P.push(v[j].x, v[j].y, v[j].z); N.push(n.x, n.y, n.z); U.push(j === 1 || j === 2 ? 1 : 0, j > 1 ? 1 : 0); }); }
    const lg = new THREE.BufferGeometry(); lg.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); lg.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); lg.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2));
    const lm = new THREE.InstancedMesh(lg, std(0xffffff, { map: leafT, alphaTest: .45, side: THREE.DoubleSide, roughness: .85 }), list.length), tg = new THREE.CylinderGeometry(.1, .2, 3.4, 9), tm = new THREE.InstancedMesh(tg, std(0x6b5442, { roughness: 1 }), list.length), d = new THREE.Object3D(), C = new THREE.Color();
    list.forEach(([x, z, s = 1], i) => { d.position.set(x, 0, z); d.rotation.set(0, rnd(0, 6.28), 0); d.scale.set(s, s * rnd(.9, 1.15), s); d.updateMatrix(); lm.setMatrixAt(i, d.matrix); lm.setColorAt(i, C.setHSL(.27 + rnd(-.03, .03), .25, rnd(.72, .95))); d.position.y = 1.7 * s; d.updateMatrix(); tm.setMatrixAt(i, d.matrix); });
    lm.castShadow = tm.castShadow = true; g.add(lm, tm); return g;
  }
  const row = (x0, x1, dx, z, s = 1) => { const a = []; for (let x = x0; x <= x1; x += dx) a.push([x + rnd(-dx * .3, dx * .3), z + rnd(-1.6, 1.6), s * rnd(.8, 1.25)]); return a; };
  // bulut: yumshoq oq sharlar to‘plami
  const cloud = (k = 1) => { const m = std(0xffffff, { roughness: 1, transparent: true, opacity: .9, emissive: 0x9fb4c8, emissiveIntensity: .25 }), g = grp(); for (let i = 0; i < 11; i++) { const b = sph(rnd(1.2, 2.6) * k, m, 14); b.castShadow = false; b.scale.y = .6; at(b, (i - 5) * 1.15 * k, rnd(-.3, .7) * k, rnd(-1.4, 1.4) * k); g.add(b); } return g; };
  function mountains(R = 1500, h = 150) { const n = 160, P = [], I = [], C = []; for (let i = 0; i <= n; i++) { const a = i / n * 2 * PI, H = h * (.45 + .3 * Math.abs(Math.sin(a * 7 + 1)) + .25 * Math.abs(Math.sin(a * 17)) + .12 * Math.sin(a * 41)); [[1, -5, .5, .62, .6], [.99, H * .6, .5, .6, .74], [.985, H, .9, .94, .99]].forEach(([k, y, r, g, b]) => { P.push(R * k * Math.cos(a), y, R * k * Math.sin(a)); C.push(r * r, g * g, b * b); }); } for (let i = 0; i < n; i++) for (let j = 0; j < 2; j++) { const a = i * 3 + j, b = a + 3; I.push(a, a + 1, b, b, a + 1, b + 1); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); g.computeVertexNormals(); return new THREE.Mesh(g, new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide, fog: false })); }
  // laboratoriya stoli (usti y = 0)
  function table(L = 3, W = .9, x = 0) { const g = grp(), m = std(0xffffff, { map: tex(woodT(), 2, 1), roughness: .5 }); g.add(at(box(L, .05, W, m), x, -.025, 0)); const s = std(0x3f4753, { metalness: .5, roughness: .45 }); [-1, 1].forEach(a => [-1, 1].forEach(b => g.add(at(box(.06, .85, .06, s), x + a * (L / 2 - .1), -.47, b * (W / 2 - .08))))); g.add(at(box(L - .2, .08, .03, s), x, -.1, W / 2 - .08)); return g; }
  function arrow(c = 0xf5c45e, r = .03) { const g = grp(), m = std(c, { emissive: c, emissiveIntensity: .35, roughness: .4 }), s = cyl(r, r, 1, m, 14), h = cyl(0, r * 2.6, r * 6, m, 18); g.add(s, h); g.traverse(o => { o.castShadow = false; }); g.userData.set = (p, d, len) => { len = Math.max(0, len); g.visible = len > r * 2; if (!g.visible) return; const hl = Math.min(r * 6, len * .5); g.position.copy(p); g.quaternion.setFromUnitVectors(V3(0, 1, 0), d.clone().normalize()); s.scale.y = len - hl; s.position.y = (len - hl) / 2; h.scale.setScalar(hl / (r * 6)); h.position.y = len - hl / 2; }; return g; }

  /* WebGL bo‘lmasa: o‘sha sahna va o‘sha fizika, har jism qutisi 2D kanvasda (rassom algoritmi) chiziladi */
  function flat() {
    const c = document.createElement('canvas'), g = c.getContext('2d'), FC = [[0, 1, 3, 2, -1, 0, 0], [4, 6, 7, 5, 1, 0, 0], [0, 4, 5, 1, 0, -1, 0], [2, 3, 7, 6, 0, 1, 0], [0, 2, 6, 4, 0, 0, -1], [1, 5, 7, 3, 0, 0, 1]], col = new THREE.Color(); let t0 = 0;
    return { domElement: c, flat: 1, capabilities: { getMaxAnisotropy: () => 1 }, shadowMap: {}, setPixelRatio() { }, setSize(w, h) { c.width = w; c.height = h; }, render(sc, cam) {
      if (performance.now() - t0 < 60) return; t0 = performance.now(); const W = c.width, H = c.height, env = S().env, day = env === 'day', V = cam.matrixWorldInverse, Q = []; cam.updateMatrixWorld(); V.copy(cam.matrixWorld).invert(); sc.updateMatrixWorld();
      const hz = V3(cam.position.x, 0, cam.position.z).add(cam.getWorldDirection(V3()).setY(0).normalize().multiplyScalar(3000)).project(cam), hy = clamp((1 - hz.y) / 2 * H, 0, H); g.fillStyle = day ? '#a9cfee' : env === 'lab' ? '#d3dadd' : '#0a1224'; g.fillRect(0, 0, W, H); if (day) { g.fillStyle = '#7da35a'; g.fillRect(0, hy, W, H); }
      S().g.traverseVisible(o => {
        if (!o.isMesh || !o.geometry || !o.material) return; const G = o.geometry; if (!G.boundingBox) G.computeBoundingBox(); const b = G.boundingBox, m = Array.isArray(o.material) ? o.material[0] : o.material, M = o.matrixWorld.clone().premultiply(V), P = []; for (let i = 0; i < 8; i++) P.push(V3(i & 4 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 1 ? b.max.z : b.min.z).applyMatrix4(M));
        col.copy(m.color || col.set(0x888888)); if (m.map && col.getHex() === 0xffffff) col.set(0x9aa3ad); const hsl = {}; col.getHSL(hsl); const op = m.transparent ? Math.max(.12, m.opacity) : 1; if (op < .15) return;
        if (G.type === 'SphereGeometry' && (G.parameters.thetaLength || PI) === PI) { const c = V3().applyMatrix4(M), R = G.parameters.radius * M.getMaxScaleOnAxis(); if (c.z > -cam.near - R) return; const v = c.clone().applyMatrix4(cam.projectionMatrix); Q.push([c.length(), null, m.map && env === 'space' ? '#2f6fb5' : `hsla(${hsl.h * 360},${hsl.s * 100}%,${clamp(Math.sqrt(hsl.l) * 90, 6, 92)}%,${op})`, (v.x + 1) / 2 * W, (1 - v.y) / 2 * H, R * cam.projectionMatrix.elements[5] / -c.z * H / 2]); return; }
        FC.forEach(f => { let q = f.slice(0, 4).map(i => P[i]); const e = q[1].clone().sub(q[0]), k = q[3].clone().sub(q[0]), n = e.cross(k); if (n.lengthSq() < 1e-14 || n.dot(q[0]) > 0) return; const o2 = []; q.forEach((a, i) => { const d = q[(i + 1) % 4], ia = a.z < -cam.near, id = d.z < -cam.near; if (ia) o2.push(a); if (ia !== id) o2.push(a.clone().lerp(d, (-cam.near - a.z) / (d.z - a.z))); }); if (o2.length < 3) return; const z = q.reduce((a, v) => a + v.length(), 0) / 4; Q.push([z, o2.map(v => { v = v.clone().applyMatrix4(cam.projectionMatrix); return [(v.x + 1) / 2 * W, (1 - v.y) / 2 * H]; }), `hsla(${hsl.h * 360},${hsl.s * 100}%,${clamp(Math.sqrt(hsl.l) * 100 * (f[5] ? 1 : f[4] ? .72 : .86), 6, 92)}%,${op})`]); });
      });
      Q.sort((a, b) => b[0] - a[0]).forEach(([, p, k, x, y, R]) => { g.fillStyle = g.strokeStyle = k; g.beginPath(); if (!p) { g.arc(x, y, R, 0, 2 * PI); g.fill(); return; } p.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.closePath(); g.fill(); g.lineWidth = .6; g.stroke(); });
    } };
  }
  function initThree() {
    try { if (/[?&]2d\b/.test(location.search) || window.M3D_2D) throw 0; renderer = new THREE.WebGLRenderer({ antialias: true }); } catch (e) { renderer = flat(); FLAT = true; } renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.outputEncoding = THREE.sRGBEncoding; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
    stage.prepend(renderer.domElement); renderer.domElement.tabIndex = 0;
    scene = new THREE.Scene(); camera = new THREE.PerspectiveCamera(40, 1, .02, 6000);
    HEMI = new THREE.HemisphereLight(0xffffff, 0x445, .7); SUN = new THREE.DirectionalLight(0xfff1d6, 1.6); SUN.castShadow = true; SUN.shadow.mapSize.set(2048, 2048); SUN.shadow.bias = -.0004; SUN.shadow.normalBias = .02; scene.add(HEMI, SUN, SUN.target);
    const pos = [], n = 1800; for (let i = 0; i < n; i++) { const u = rnd(0, 2 * PI), v = rnd(-1, 1); pos.push(3000 * Math.cos(u) * Math.sqrt(1 - v * v), 3000 * v, 3000 * Math.sin(u) * Math.sqrt(1 - v * v)); }
    const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); STARS = new THREE.Points(sg, new THREE.PointsMaterial({ color: 0xb6c8f0, size: 2.2, sizeAttenuation: false, fog: false })); scene.add(STARS);
    // osmon gumbazi: gradient va yumshoq bulutlar
    const st = canvasTex(2048, 1024, (x, w, h) => { const g = x.createLinearGradient(0, 0, 0, h * .52); g.addColorStop(0, '#2f6fbf'); g.addColorStop(.6, '#7fb2e2'); g.addColorStop(1, '#dcebf5'); x.fillStyle = g; x.fillRect(0, 0, w, h); for (let i = 0; i < 26; i++) { const cx = rnd(0, w), cy = rnd(h * .2, h * .43), sc = rnd(.5, 1.5); for (let k = 0; k < 26; k++) { const X0 = cx + rnd(-120, 120) * sc, Y0 = cy + rnd(-16, 16) * sc, r = rnd(14, 46) * sc, q = x.createRadialGradient(X0, Y0, 0, X0, Y0, r); q.addColorStop(0, 'rgba(255,255,255,.2)'); q.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = q; x.beginPath(); x.arc(X0, Y0, r, 0, 6.3); x.fill(); } } });
    SKY = new THREE.Mesh(new THREE.SphereGeometry(2800, 48, 24), new THREE.MeshBasicMaterial({ map: st, side: THREE.BackSide, fog: false, toneMapped: false })); scene.add(SKY);
    // aks yorug‘lik xaritasi (bo‘yoq va metall uchun)
    const es = new THREE.Scene(); es.add(new THREE.Mesh(new THREE.SphereGeometry(50, 32, 16), new THREE.MeshBasicMaterial({ side: THREE.BackSide, map: canvasTex(64, 256, (x, w, h) => { const g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#5f93cc'); g.addColorStop(.46, '#eef5fb'); g.addColorStop(.52, '#8a8f86'); g.addColorStop(1, '#3a3f38'); x.fillStyle = g; x.fillRect(0, 0, w, h); }) })));
    if (FLAT) return;
    const pm = new THREE.PMREMGenerator(renderer); ENVMAP = pm.fromScene(es, .02).texture; scene.environment = ENVMAP;
  }
  function ground(kind) {
    if (kind === 'day') { const m = new THREE.Mesh(new THREE.PlaneGeometry(4000, 4000), std(0xffffff, { map: tex(grassT(), 900, 900), roughness: 1, envMapIntensity: .3 })); m.rotation.x = -PI / 2; m.receiveShadow = true; m.position.y = -.01; return grp(m, mountains()); }
    if (kind === 'lab') { const g = grp(), t = canvasTex(512, 512, (x, w, h) => { x.fillStyle = '#c9c4ba'; x.fillRect(0, 0, w, h); speck(x, w, h, 5000, ['#a9a498', '#e6e2da', '#8d887d'], 3, .35); x.strokeStyle = '#9d988d'; x.lineWidth = 3; x.strokeRect(0, 0, w, h); }, [24, 24]); const fl = new THREE.Mesh(new THREE.PlaneGeometry(24, 24), std(0xffffff, { map: t, roughness: .7 })); fl.rotation.x = -PI / 2; fl.position.y = -.9; fl.receiveShadow = true; g.add(fl); const w = new THREE.Mesh(new THREE.PlaneGeometry(24, 6), std(0xe4e9ec, { roughness: .95 })); at(w, 0, 2.1, -2.6); w.receiveShadow = true; g.add(w, at(box(24, .12, .05, std(0x8a9199)), 0, -.84, -2.57)); const bd = sign((CFG && CFG.board) || 'h = 90° − φ + δ', 3.4, 1.15, '#1f4d3a', '#e9f3ec'); at(bd, 0, 1.35, -2.56); g.add(bd, at(box(3.6, 1.35, .04, std(0x8a5a2b)), 0, 1.35, -2.59)); return g; }
    if (kind === 'night') { const g = grp(), m = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), std(0x0b1426, { roughness: 1 })); m.rotation.x = -PI / 2; m.receiveShadow = true; const h = new THREE.GridHelper(400, 400, 0x22365a, 0x16243f); h.position.y = .003; g.add(m, h); return g; }
    return grp();
  }
  const GR = {};
  function setEnv(s) {
    const e = s.env || 'night', day = e === 'day', lab = e === 'lab'; if (!GR[e]) { GR[e] = ground(e); scene.add(GR[e]); } for (const k in GR) GR[k].visible = k === e && s.ground !== false;
    SKY.visible = day; STARS.visible = !day && !lab; scene.background = new THREE.Color(day ? 0xdcebf5 : lab ? 0xd3dadd : 0x050a18).convertSRGBToLinear(); scene.fog = day ? new THREE.Fog(0xb4cde0, s.fog || 350, (s.fog || 350) * 6) : lab ? null : e === 'space' ? null : new THREE.Fog(0x050a18, 40, 300);
    HEMI.color.setHex(day ? 0xdcebff : lab ? 0xffffff : 0xbfd6ff); HEMI.groundColor.setHex(day ? 0x6f7f55 : lab ? 0x9a948a : 0x0b1020); HEMI.intensity = day ? .42 : lab ? .45 : .5; SUN.intensity = day ? 2.05 : lab ? 1.7 : 2; scene.environment = e === 'space' ? null : ENVMAP;
    const r = s.sh || (lab ? 2.5 : 25), c = SUN.shadow.camera; Object.assign(c, { left: -r, right: r, top: r, bottom: -r, near: .1, far: r * 6 }); c.updateProjectionMatrix(); SUN.userData.off = V3(-.5, 1, .65).multiplyScalar(r * 1.8);
  }

  /* ================= Kamera (inersiya bilan) ================= */
  const CAM = { t: V3(), r: 10, th: .3, ph: 1.2, vth: 0, vph: 0, drag: false, o: V3() }; let fly = null;
  function bindOrbit() {
    const el = renderer.domElement, pts = new Map(); let pd = null;
    el.addEventListener('pointerdown', e => { el.setPointerCapture(e.pointerId); pts.set(e.pointerId, [e.clientX, e.clientY]); CAM.drag = true; fly = null; });
    el.addEventListener('pointermove', e => { if (!pts.has(e.pointerId)) return; const pr = pts.get(e.pointerId); pts.set(e.pointerId, [e.clientX, e.clientY]); if (pts.size === 2) { const [a, b] = [...pts.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pd) zoom(pd / d); pd = d; return; } CAM.vth = -(e.clientX - pr[0]) * .006; CAM.vph = -(e.clientY - pr[1]) * .005; CAM.th += CAM.vth; CAM.ph = clamp(CAM.ph + CAM.vph, .08, phMax()); });
    const up = e => { pts.delete(e.pointerId); pd = null; if (!pts.size) CAM.drag = false; }; el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up);
    el.addEventListener('wheel', e => { e.preventDefault(); zoom(e.deltaY > 0 ? 1.1 : 1 / 1.1); }, { passive: false });
    el.addEventListener('keydown', e => { const k = { ArrowLeft: [-.06, 0], ArrowRight: [.06, 0], ArrowUp: [0, -.05], ArrowDown: [0, .05] }[e.key]; if (k) { e.preventDefault(); fly = null; CAM.th += k[0]; CAM.ph = clamp(CAM.ph + k[1], .08, phMax()); } else if (e.key === '+' || e.key === '=') zoom(1 / 1.1); else if (e.key === '-') zoom(1.1); });
  }
  const S = () => CFG.scenes[SC], phMax = () => S().phMax || 1.55;
  function zoom(k) { fly = null; const r0 = S().cam[3]; CAM.r = clamp(CAM.r * k, r0 * .2, r0 * 5); }
  function camUpdate() {
    if (fly) { const u = clamp((performance.now() / 1000 - fly.t0) / 1.2, 0, 1), e = ease(u); CAM.t.lerpVectors(fly.ft, fly.tt, e); ['r', 'th', 'ph'].forEach(k => { CAM[k] = fly.f[k] + (fly.to[k] - fly.f[k]) * e; }); if (u >= 1) fly = null; }
    else if (!CAM.drag) { CAM.th += CAM.vth; CAM.ph = clamp(CAM.ph + CAM.vph, .08, phMax()); CAM.vth *= .9; CAM.vph *= .9; }
    const s = S(), fo = s.follow ? s.follow(s) : null; CAM.o.set(0, 0, 0); if (fo) CAM.o.copy(fo); const T = CAM.t.clone().add(CAM.o), q = Math.sin(CAM.ph), R = CAM.r * (s.zoom ? s.zoom(s) : 1);
    camera.position.set(T.x + R * q * Math.sin(CAM.th), T.y + R * Math.cos(CAM.ph), T.z + R * q * Math.cos(CAM.th)); if (s.ground !== false && (s.env === 'day' || s.env === 'night') && camera.position.y < .15) camera.position.y = .15; camera.lookAt(T); const nr = Math.max(.02, R * .012); if (Math.abs(nr - camera.near) > nr * .2) { camera.near = nr; camera.updateProjectionMatrix(); }
    SUN.target.position.copy(T); SUN.position.copy(T).add(SUN.userData.off); SKY.position.set(T.x, 0, T.z); if (GR.day) GR.day.children[1].position.set(T.x, 0, T.z); STARS.position.copy(camera.position);
  }
  function frame(now) { const c = S().cam, k = innerWidth < 760 ? 1.35 : 1, to = { r: c[3] * k, th: c[4], ph: c[5] }; if (now) { CAM.t.set(c[0], c[1], c[2]); Object.assign(CAM, to); fly = null; return; } while (to.th - CAM.th > PI) to.th -= 2 * PI; while (CAM.th - to.th > PI) to.th += 2 * PI; fly = { t0: performance.now() / 1000, ft: CAM.t.clone(), tt: V3(c[0], c[1], c[2]), f: { r: CAM.r, th: CAM.th, ph: CAM.ph }, to }; }
  function resize() { const w = stage.clientWidth || innerWidth, h = stage.clientHeight || innerHeight; renderer.setPixelRatio(Math.min(3, Math.max(2, devicePixelRatio || 1)) * QL * (window.M3D_LOW ? .5 : 1)); renderer.setSize(w, h); camera.aspect = w / h; viewOffset(); }
  function viewOffset() { TOP = $('.top').getBoundingClientRect().bottom - stage.getBoundingClientRect().top + 6; const W = stage.clientWidth, H = stage.clientHeight, r = $('#side').getBoundingClientRect(), c = stage.getBoundingClientRect(), right = r.left > c.left + W * .4 && r.top < c.top + H * .5; camera.setViewOffset(W, H, right ? (c.right - r.left + 12) / 2 : 0, 0, W, H); camera.updateProjectionMatrix(); }

  /* ================= Yorliqlar: chizig‘i obyektga tegib turadi, bir-birini yopmaydi ================= */
  const lbs = {}; let LQ = [], TOP = 60;
  const L = (id, txt, pos, col = '#e8ecf4') => LQ.push([id, txt, pos, col]);
  // masala rejimida faqat shartda bor sonlar ko‘rinadi: javob yoki begona son chiqib qolmasin
  const sonlar = t => [...String(t).replace(/(\d)[\s\u00a0\u202f](?=\d{3}(?!\d))/g, '$1').matchAll(/(\d+(?:[.,]\d+)?)\s*([a-zA-Zа-яА-Я°%][a-zA-Zа-яА-Я/·²³]*)?/g)].map(m => [+m[1].replace(',', '.'), m[2] || '']), bor = (a, b) => a[0] === b[0] && (!a[1] || !b[1] || a[1] === b[1]);
  function drawLabels() {
    LQ = []; const s = S(); if (s.labels && !(MAS && MAS.nl)) s.labels(s, L); if (MAS) { const ok = sonlar(loc(MAS.var_ ? Object.values(MAS.now).map(x => x.join(' ')).join('; ') : MAS.h || '')); LQ = LQ.filter(q => sonlar(Array.isArray(q[1]) ? tr(q[1]) : q[1]).every(x => ok.some(y => bor(x, y)))); } const W = stage.clientWidth, H = stage.clientHeight, used = [], seen = new Set();
    const items = LQ.map(([id, txt, pos, col]) => { const v = pos.clone().project(camera); return { id, txt: Array.isArray(txt) ? tr(txt) : txt, col, x: (v.x + 1) / 2 * W, y: (1 - v.y) / 2 * H, z: v.z }; }).filter(i => i.z < 1 && i.x > -40 && i.x < W + 40 && i.y > 0 && i.y < H + 20).sort((a, b) => b.y - a.y);
    for (const i of items) { let e = lbs[i.id]; if (!e) { e = lbs[i.id] = document.createElement('div'); e.className = 'lb pin'; $('#labels').appendChild(e); } if (e._t !== i.txt) { e._t = i.txt; e.textContent = i.txt; e._w = 0; } e.style.display = 'block'; e.style.color = i.col; if (!e._w) { e._w = e.offsetWidth; e._h = e.offsetHeight; }
      const x = clamp(i.x, e._w / 2 + 4, W - e._w / 2 - 4); let y = i.y - 16, n = 0; while (n++ < 12) { const h = used.find(u => Math.abs(u.x - x) < (u.w + e._w) / 2 + 4 && Math.abs(u.y - y) < (u.h + e._h) / 2 + 3); if (!h) break; y = h.y - (h.h + e._h) / 2 - 3; }
      y = Math.max(y, e._h + TOP); used.push({ x, y, w: e._w, h: e._h }); seen.add(i.id); e.style.left = x + 'px'; e.style.top = y + 'px'; e.style.setProperty('--d', Math.max(0, i.y - y) + 'px'); e.style.setProperty('--x', (i.x - x) + 'px'); }
    for (const k in lbs) if (!seen.has(k)) lbs[k].style.display = 'none';
  }
  function hud() { const s = S(), h = MAS ? masHud() : K3.ex && K3.ex.on ? K3.ex.hud(s) : s.hud ? s.hud(s) : ''; const e = $('#hud'); if (e._h !== h) { e._h = h; e.innerHTML = h; e.hidden = !h; } }

  /* ================= Grafik (kanvas): o‘qlar, chiziqlar, yuza, qiyalik uchburchagi ================= */
  // p = { x:[0,max], y:[min,max], xl, yl, lines:[{pts,col,dash,w,fill}], dots:[{x,y,col,t}], tri:{a:[x,y],b:[x,y],t:[…]}, vline }
  const nice = v => { const p = Math.pow(10, Math.floor(Math.log10(v))), m = v / p; return (m < 1.5 ? 1 : m < 3.5 ? 2 : m < 7.5 ? 5 : 10) * p; };
  function drawPlot() {
    const s = S(); $$('#side canvas[data-plot]').forEach(c => { const p = K3.ex && K3.ex.on ? K3.ex.plot(s) : (s.plot || (() => null))(s, +c.dataset.plot); if (!p) return; const W = c.clientWidth || 300, H = c.clientHeight || 190, R = Math.min(3, Math.max(2, devicePixelRatio || 1)); if (c.width !== Math.round(W * R)) { c.width = Math.round(W * R); c.height = Math.round(H * R); } const g = c.getContext('2d'); g.setTransform(R, 0, 0, R, 0, 0); g.clearRect(0, 0, W, H);
      const l = 46, r = 12, t = 20, b = 30, [x0, x1] = p.x, [y0, y1] = p.y, fx = v => l + (v - x0) / (x1 - x0) * (W - l - r), fy = v => H - b - (v - y0) / (y1 - y0) * (H - t - b); const sx = nice((x1 - x0) / 5), sy = nice((y1 - y0) / 5), dx = Math.max(0, -Math.floor(Math.log10(sx) + 1e-9)), dy = Math.max(0, -Math.floor(Math.log10(sy) + 1e-9));
      g.font = '10.5px "JetBrains Mono",monospace'; g.lineWidth = 1; g.strokeStyle = '#1d2b48'; g.fillStyle = '#93a1bd'; g.textAlign = 'center'; for (let v = Math.ceil(x0 / sx) * sx; v <= x1 + 1e-9; v += sx) { g.beginPath(); g.moveTo(fx(v), t); g.lineTo(fx(v), H - b); g.stroke(); g.fillText(p.xf ? p.xf(v) : f(v, dx), fx(v), H - b + 13); } g.textAlign = 'right'; for (let v = Math.ceil(y0 / sy) * sy; v <= y1 + 1e-9; v += sy) { g.beginPath(); g.moveTo(l, fy(v)); g.lineTo(W - r, fy(v)); g.stroke(); g.fillText(f(v, dy), l - 5, fy(v) + 3.5); }
      g.strokeStyle = '#8fa3c8'; g.lineWidth = 1.4; g.beginPath(); g.moveTo(l, t - 6); g.lineTo(l, H - b); g.moveTo(l, fy(clamp(0, y0, y1))); g.lineTo(W - r, fy(clamp(0, y0, y1))); g.stroke(); g.fillStyle = '#f5c45e'; g.textAlign = 'left'; g.font = '600 11px Inter,sans-serif'; g.fillText(tr(p.yl), 4, 11); g.textAlign = 'right'; g.fillText(tr(p.xl), W - r, H - 3);
      g.save(); g.beginPath(); g.rect(l - 1, t - 8, W - l - r + 3, H - t - b + 9); g.clip();
      (p.lines || []).forEach(q => { if (q.pts.length < 2) return; if (q.fill) { g.fillStyle = q.fill; g.beginPath(); g.moveTo(fx(q.pts[0][0]), fy(Math.max(0, y0))); q.pts.forEach(([a, d]) => g.lineTo(fx(a), fy(d))); g.lineTo(fx(q.pts[q.pts.length - 1][0]), fy(Math.max(0, y0))); g.fill(); } g.strokeStyle = q.col || '#5fe8ff'; g.lineWidth = q.w || 2.2; g.setLineDash(q.dash || []); g.lineJoin = 'round'; g.beginPath(); q.pts.forEach(([a, d], i) => i ? g.lineTo(fx(a), fy(d)) : g.moveTo(fx(a), fy(d))); g.stroke(); g.setLineDash([]); }); g.restore();
      if (p.tri) { const { a, b: e, t: tt } = p.tri; g.strokeStyle = '#f472b6'; g.lineWidth = 1.6; g.setLineDash([4, 3]); g.beginPath(); g.moveTo(fx(a[0]), fy(a[1])); g.lineTo(fx(e[0]), fy(a[1])); g.lineTo(fx(e[0]), fy(e[1])); g.stroke(); g.setLineDash([]); g.fillStyle = '#f9a8d4'; g.font = '600 10.5px Inter,sans-serif'; if (tt) { g.textAlign = 'center'; g.fillText(tt[0], (fx(a[0]) + fx(e[0])) / 2, fy(a[1]) + (e[1] >= a[1] ? 12 : -5)); const lx = fx(e[0]) + 4 + g.measureText(tt[1]).width > W ? -4 : 4; g.textAlign = lx < 0 ? 'right' : 'left'; g.fillText(tt[1], fx(e[0]) + lx, (fy(a[1]) + fy(e[1])) / 2 + 3); } }
      (p.dots || []).forEach(d => { g.fillStyle = d.col || '#f5c45e'; g.beginPath(); g.arc(fx(d.x), fy(d.y), d.r || 4, 0, 6.3); g.fill(); if (d.t) { g.font = '700 11px Inter,sans-serif'; const w = g.measureText(tr(d.t)).width, rgt = fx(d.x) + 7 + w > W - r; g.textAlign = rgt ? 'right' : 'left'; g.fillText(tr(d.t), fx(d.x) + (rgt ? -7 : 7), fy(d.y) - 5); } }); });
  }
  // ustun diagramma: items [[nom, qiymat, rang, birlik, kasr]], umumiy maksimum
  const bars = (title, items, max) => `<div class="card"><h4>${tr(title)}</h4>${items.map(([n, v, c, u, d = 0]) => `<div class="bar"><span>${tr(n)}</span><i><em style="width:${clamp(Math.abs(v) / max * 100, 0, 100)}%;background:${c}"></em></i><b>${f(v, d)}${u ? ' ' + tr(u) : ''}</b></div>`).join('')}</div>`;
  function drawBars() { const e = $('#bars'), s = S(); if (e && s.bars) { const h = s.bars(s); if (e._h !== h) { e._h = h; e.innerHTML = h; } } }

  /* ================= Panel ================= */
  const dec = st => st >= 1 ? 0 : st >= .1 ? 1 : st >= .01 ? 2 : 3;
  function renderPanel() {
    const s = S(), el = $('#side'); if (MAS) { masBar(); return viewOffset(); } if (K3.ex && !TR && K3.ex.side(s, el)) { drawPlot(); return viewOffset(); }
    const P = s.P, ctl = (s.ctl || []).filter(c => !c.if || c.if(P)).map((c, i) => {
      if (c.seg) return `${c.lab ? `<div class="lbl">${tr(c.lab)}</div>` : ''}<div class="seg">${c.seg.map(([v, l], j) => `<button type="button" class="btn${P[c.k] === v ? ' on' : ''}" data-seg="${c.k}|${j}" aria-pressed="${P[c.k] === v}">${tr(l)}</button>`).join('')}</div>`;
      return `<label class="lbl" for="r${i}">${tr(c.lab)}<b id="r${i}V">${f(P[c.k], c.d == null ? dec(c.st) : c.d)}${c.u ? ' ' + tr(c.u) : ''}</b></label><input type="range" id="r${i}" min="${c.min}" max="${c.max}" step="${c.st}" value="${P[c.k]}" data-k="${c.k}">`; }).join('');
    const q = s.q ? s.q(s) : null, qh = q ? `<div class="card"><h4>${X('O‘zingiz hisoblang', 'Вычислите сами', 'Work it out')}</h4><p style="margin-top:0">${tr(q.q)}</p>${q.opts ? `<div class="seg" style="flex-direction:column">${q.opts.map((o, i) => `<button type="button" class="btn" data-opt="${i}" style="white-space:normal;text-align:left;padding:7px 11px">${tr(o)}</button>`).join('')}</div>` : `<div class="ans"><input id="ansIn" inputmode="decimal" autocomplete="off" aria-label="${tr(q.q).replace(/<[^>]+>|"/g, '')}" placeholder="${X('javob', 'ответ', 'answer')}${q.u ? ', ' + tr(q.u) : ''}"><button class="btn" type="button" id="ansGo">${X('Tekshirish', 'Проверить', 'Check')}</button></div>`}<div class="fb" id="ansFb" aria-live="polite"></div></div>` : '';
    const n = s.plot ? (s.plots || 1) : 0, go = s.go === false ? '' : `<button class="go" type="button" data-go>${s.run ? (paused ? X('▶ Davom etish', '▶ Продолжить', '▶ Resume') : X('⏸ Pauza', '⏸ Пауза', '⏸ Pause')) : s.done ? X('↺ Qaytadan', '↺ Заново', '↺ Again') : tr(s.goLab || ['▶ Boshlash', '▶ Начать', '▶ Start'])}</button>`;
    el.innerHTML = `<div class="kicker">${X(SC + 1 + '-sahna', SC + 1 + '-я сцена', 'Scene ' + (SC + 1))}${s.kick ? ' · ' + tr(s.kick) : ''}</div><h2>${tr(s.title)}</h2><p>${tr(s.text)}</p>${s.fml ? `<div class="fml">${tr(s.fml)}</div>` : ''}
      <div class="card"><h4>${X('Boshqaruv', 'Управление', 'Controls')}</h4>${ctl}${go}${s.go === false ? '' : `<div class="lbl" style="margin-top:10px">${X('Animatsiya tezligi', 'Скорость анимации', 'Animation speed')}</div><div class="seg">${[.25, .5, 1].concat(s.fast || []).map(v => `<button type="button" class="btn${slow === v ? ' on' : ''}" data-slow="${v}">${f(v, v < 1 ? (v === .25 ? 2 : 1) : 0)}×</button>`).join('')}</div>`}</div>
      ${n ? `<div class="card"><h4>${tr(s.plotT || ['Grafik', 'График', 'Graph'])}</h4>${Array.from({ length: n }, (_, i) => `<canvas data-plot="${i}" class="plot" role="img" aria-label="${X('Grafik', 'График', 'Graph')}"></canvas>`).join('')}</div>` : ''}<div id="bars"></div>${s.extra ? s.extra(s) : ''}${qh}
      <p class="note">${X('Sichqoncha bilan aylantiring, g‘ildirakcha bilan yaqinlashtiring. Klavishlar: 1–', 'Вращайте мышью, приближайте колёсиком. Клавиши: 1–', 'Drag to rotate, scroll to zoom. Keys: 1–')}${CFG.scenes.filter(z => !z.hid).length}${X(' sahna, Probel — boshlash/pauza, R — qaytadan, F — to‘liq ekran.', ' — сцены, пробел — пуск/пауза, R — заново, F — полный экран.', ' scenes, Space start/pause, R restart, F full screen.')}</p>`;
    $$('input[type=range]', el).forEach(e => { e.oninput = () => { const c = s.ctl.find(z => z.k === e.dataset.k); P[c.k] = +e.value; $('#' + e.id + 'V').textContent = f(P[c.k], c.d == null ? dec(c.st) : c.d) + (c.u ? ' ' + tr(c.u) : ''); if (!c.live) restart(false); if (s.view) s.view(s); }; e.onchange = () => { const id = e.id; renderPanel(); const z = $('#' + id); if (z) z.focus(); }; });
    $$('[data-seg]', el).forEach(b => { b.onclick = () => { const [k, j] = b.dataset.seg.split('|'), c = s.ctl.find(z => z.k === k); P[k] = c.seg[+j][0]; if (c.on) c.on(P, s); if (!c.live) restart(false); if (s.view) s.view(s); renderPanel(); }; });
    $$('[data-slow]', el).forEach(b => { b.onclick = () => { slow = +b.dataset.slow; renderPanel(); }; });
    $$('[data-opt]', el).forEach(b => { b.onclick = () => { const i = +b.dataset.opt, ok = i === q.ok; b.classList.add(ok ? 'yes' : 'no'); fb(ok, (ok ? X('To‘g‘ri! ', 'Верно! ', 'Correct! ') : X('Yana o‘ylab ko‘ring. ', 'Подумайте ещё. ', 'Think again. ')) + (ok ? tr(q.why) : q.hint ? tr(q.hint) : '')); }; });
    const g = $('[data-go]', el); if (g) g.onclick = go_; const ag = $('#ansGo');
    if (ag) { const chk = () => { const v = num($('#ansIn').value); if (isNaN(v)) return fb(null, X('Son kiriting.', 'Введите число.', 'Enter a number.')); const Q = s.q(s), ok = Math.abs(v - Q.a) <= Math.max(Math.abs(Q.a) * (Q.tol == null ? .02 : Q.tol), 1e-9) || +v.toFixed(Q.d == null ? 9 : Q.d) === +Q.a.toFixed(Q.d == null ? 9 : Q.d); fb(ok, ok ? X('To‘g‘ri! ', 'Верно! ', 'Correct! ') + tr(Q.why) : X('Hali emas. Yordam: ', 'Пока нет. Подсказка: ', 'Not yet. Hint: ') + tr(Q.hint || s.fml)); }; ag.onclick = chk; $('#ansIn').onkeydown = e => { if (e.key === 'Enter') chk(); }; }
    if (K3.ex && !TR) K3.ex.btn(s, el); drawBars(); viewOffset();
  }
  const fb = (ok, t) => { const e = $('#ansFb'); e.className = 'fb ' + (ok == null ? 'hint' : ok ? 'ok' : 'no'); e.innerHTML = t; };
  function restart(pan = true) { const s = S(); s.t = 0; s.run = s.done = false; paused = false; if (s.reset) s.reset(s); if (s.view) s.view(s); if (pan) renderPanel(); else { const g = $('[data-go]'); if (g) g.textContent = tr(s.goLab || ['▶ Boshlash', '▶ Начать', '▶ Start']); } }
  function go_() { const s = S(); if (s.go === false) return; if (s.run) paused = !paused; else { if (s.done || s.t > 0) restart(false); s.run = true; s.done = false; paused = false; if (s.start) s.start(s); } renderPanel(); }
  const stop_ = s => { s.run = false; s.done = true; if (s === S()) renderPanel(); };

  /* ================= Har kadr ================= */
  let last = 0, k15 = 0, fn_ = 0, fs_ = 0;
  function loop() {
    requestAnimationFrame(loop); const now = performance.now() / 1000, dt = Math.min(.05, now - last); last = now; const s = S();
    if (s.run && !paused) { const T = dt * slow * (s.ts ? (typeof s.ts === 'function' ? s.ts(s) : s.ts) : 1), n = Math.max(1, Math.ceil(T / (s.h || .01))), h = T / n; for (let i = 0; i < n && s.run; i++) { s.t += h; if (s.step(h, s) === false) stop_(s); else if (s.until && s.until(s)) { s.until = null; paused = true; break; } } if (s.view) s.view(s); }
    if (s.idle) s.idle(dt, s, now); TICK.forEach(fn => fn(dt)); if (!VIS || document.hidden) return; camUpdate(); drawLabels(); hud(); if ((k15 += dt) > .06) { k15 = 0; drawPlot(); drawBars(); } renderer.render(scene, camera);
    // zaif qurilma: 40 kadr o‘rtachasi 24 kadr/s dan past bo‘lsa, avval aniqlik, keyin soya kamayadi (fizika va o‘lchovlar o‘zgarmaydi)
    if (!FLAT && !window.M3D_FIX && dt < .5 && ++fn_ && (fs_ += dt) && fn_ >= 40) { const a = fs_ / fn_; fn_ = fs_ = 0; if (a > 1 / 24) { if (QL > .5) { QL = Math.max(.5, QL * .75); resize(); } else if (SUN.castShadow) { SUN.castShadow = false; } } }
  }
  function setScene(i, now) {
    SC = i; const s = S(); if (!s.g) { s.g = grp(); scene.add(s.g); s.t = 0; s.build(s, s.g); }
    CFG.scenes.forEach((z, k) => { if (z.g) z.g.visible = k === i; }); setEnv(s); $$('#scenes .btn').forEach(b => { const k = +b.dataset.s; b.classList.toggle('on', k === i); b.setAttribute('aria-pressed', k === i); }); restart(); frame(now);
  }
  const toggleFull = () => { const d = document; if (d.fullscreenElement) d.exitFullscreen(); else (d.documentElement.requestFullscreen || d.documentElement.webkitRequestFullscreen || (() => { })).call(d.documentElement); };
  const names = () => { $('#scenes').innerHTML = CFG.scenes.map((s, i) => s.hid ? '' : `<button type="button" class="btn${i === SC ? ' on' : ''}" data-s="${i}" aria-pressed="${i === SC}">${i + 1} · ${tr(s.name)}</button>`).join(''); $$('#scenes .btn').forEach(b => { b.onclick = () => { stopTour(); setScene(+b.dataset.s); }; }); renderer.domElement.setAttribute('aria-label', X('3D sahna: sichqoncha yoki strelkalar bilan aylantiring', '3D-сцена: вращайте мышью или стрелками', '3D scene: rotate with the mouse or arrow keys')); };
  function bindUI() {
    names(); $('#full').onclick = toggleFull; document.addEventListener('fullscreenchange', () => $('#full').classList.toggle('on', !!document.fullscreenElement));
    addEventListener('keydown', e => { if (/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.nodeName) && e.target.type !== 'range') return; const k = e.key; if (k >= '1' && +k <= CFG.scenes.length && !CFG.scenes[+k - 1].hid && !MAS) { stopTour(); setScene(+k - 1); } else if (k === 'f' || k === 'F') toggleFull(); else if (k === 'r' || k === 'R') restart(); else if (k === ' ' && e.target.nodeName !== 'BUTTON') { e.preventDefault(); TR ? pauseTour() : go_(); } else if (k === 'Escape' && TR) { stopTour(); post({ m3d: 'tourend' }); } });
  }

  /* ================= Ovozli namoyish ================= */
  let tid = 0; const wait = ms => new Promise(r => setTimeout(r, ms)), ORG = () => location.origin === 'null' ? '*' : location.origin, post = m => { if (window.parent !== window) try { window.parent.postMessage(m, ORG()); } catch (e) { } };
  // namoyish: ovoz, subtitr, kamera va jarayon bitta qadamlar ro‘yxatidan boshqariladi; TR — joriy holat
  const wait_ = async ms => { while (ms > 0 && TR) { await wait(50); if (!TR || !TR.paused) ms -= 50; } }, flyTo = c => { const s = S(), o = s.cam; s.cam = c; frame(); s.cam = o; };
  function caption(t, show) {
    const c = $('#cap'); c._t = t; c._s = show; c.style.display = t ? 'block' : 'none'; if (document.body.classList.contains('touring') !== !!t) { document.body.classList.toggle('touring', !!t); viewOffset(); } if (!t) return;
    if (!c.firstChild) { c.innerHTML = '<div class="show"></div><p></p><div class="tb"><button type="button" class="btn" data-tb="prev">⏮</button><button type="button" class="btn" data-tb="pause"></button><button type="button" class="btn" data-tb="next">⏭</button><button type="button" class="btn" data-tb="stop">⏹</button><span></span></div>'; $$('[data-tb]', c).forEach(b => { b.onclick = () => ({ prev: () => jump(-1), next: () => jump(1), pause: pauseTour, stop: () => { stopTour(); post({ m3d: 'tourend' }); } })[b.dataset.tb](); }); }
    const sh = $('.show', c); sh.innerHTML = show ? eq(tr(show)) : ''; sh.hidden = !show; $('p', c).textContent = tr(t); const T = TR || {}, lb = { prev: X('Oldingi qadam', 'Предыдущий шаг', 'Previous step'), next: X('Keyingi qadam', 'Следующий шаг', 'Next step'), stop: X('To‘xtatish', 'Остановить', 'Stop'), pause: T.paused ? X('Davom etish', 'Продолжить', 'Resume') : X('Pauza', 'Пауза', 'Pause') };
    $$('[data-tb]', c).forEach(b => { b.title = lb[b.dataset.tb]; b.setAttribute('aria-label', b.title); }); $('[data-tb="pause"]', c).textContent = T.paused ? '▶' : '⏸'; $('.tb span', c).textContent = T.list ? `${T.i + 1} / ${T.list.length}` : '';
  }
  const autoGo = q => q.go == null ? !!q.s : !!q.go;
  function open_(q) { const i = CFG.scenes.findIndex(z => z.key === q.s); if (q.P) Object.assign(CFG.scenes[i].P, q.P); setScene(i); }
  function begin(q) { const s = S(); if (!autoGo(q) || s.go === false) return; if (s.done && !q.s) return; if (!s.run) go_(); paused = false; s.until = q.until || null; }
  async function tour(from = 0, list = CFG.tour) {
    const id = ++tid; if (K3.ex) K3.ex.on = false; TR = { list, i: from, paused: false }; let j = from; while (j > 0 && !list[j].s) j--; // o‘rtadan boshlansa, sahna oldingi qadamlar oxirigacha hisoblab keltiriladi
    for (; j < from; j++) { const q = list[j]; if (q.s) open_(q); begin(q); const s = S(), h = s.h || .01; for (let k = 0; k < 4e5 && s.run && !paused && q.until; k++) { s.t += h; if (s.step(h, s) === false) stop_(s); else if (s.until && s.until(s)) { s.until = null; paused = true; } } if (s.view) s.view(s); }
    try {
      for (let i = from; i < list.length; i++) {
        const q = list[i]; TR.i = i; if (q.s) open_(q); if (q.cam) flyTo(q.cam); await wait_(q.s ? 900 : 350); if (id !== tid) return; begin(q); caption(q.say, q.show);
        for (;;) { TR.re = 0; const r = window.F7V ? await F7V.say(q.say[0], MAS && VP || CFG.page, tr(q.say)) : 'none'; if (id !== tid) return; if (TR.paused || TR.re) { while (id === tid && TR.paused) await wait(60); if (id !== tid) return; continue; } if (r !== 'end') await wait_(Math.max(2500, tr(q.say).length * 62)); break; }
        const s = S(); while (id === tid && s.until && s.run) await wait(60); await wait_(q.rest == null ? 600 : q.rest); if (id !== tid) return;
      }
    } catch (e) { console.warn(e); }
    if (id === tid) endTour();
  }
  function endTour() { const list = TR && TR.list; tid++; TR = null; caption(null); CFG.scenes.forEach(z => { z.until = null; }); if (MAS) restart(); else if (list) { CFG.scenes.forEach((z, i) => Object.assign(z.P, P0[i])); setScene(Math.max(0, CFG.scenes.findIndex(z => z.key === list[0].s))); if (K3.ex) K3.ex.start(); } post({ m3d: 'tourend' }); } // boshlang‘ich holat: o‘quvchi o‘zi bajaradi
  function pauseTour() { if (!TR) return; const c = $('#cap'); if (TR.paused) { TR.paused = false; paused = TR.was; if (window.F7V && F7V.resume) F7V.resume(); } else { TR.paused = true; TR.was = paused; paused = true; if (window.F7V) F7V.pause ? F7V.pause() : F7V.stop(); } caption(c._t, c._s); }
  function jump(d) { if (!TR) return; const l = TR.list, i = clamp(TR.i + d, 0, l.length - 1); if (window.F7V) F7V.stop(); tour(i, l); }
  function stopTour() { const on = !!TR; tid++; TR = null; caption(null); if (window.F7V) F7V.stop(); if (on) { CFG.scenes.forEach((z, i) => { z.until = null; if (!MAS) Object.assign(z.P, P0[i]); }); restart(); frame(); } }
  let P0 = [];

  /* ================= Masala rejimi: sahna masalaning o‘z sonlari bilan; topiladigan kattalik ko‘rsatilmaydi ================= */
  const DATA = {}; let VP = null; const ratio = (e, a, b) => e.split('*').reduce((r, p) => { const [n, ...d] = p.split('/'), q = k => a[k] && b[k] ? a[k][0] / b[k][0] : 1; return r * q(n) / d.reduce((x, k) => x * q(k), 1); }, 1);
  const loc = t => window.F7U ? F7U.loc(t) : t;
  const masHud = () => !MAS.var_ ? `<div class="k">${X('Masala sharti', 'Условие задачи', 'The problem')}</div>${loc(MAS.h || '')}` : `<div class="k">${X('Masala sharti', 'Условие задачи', 'The problem')}</div>${eq(Object.entries(MAS.now).map(([k, [v, u]]) => `${k.replace(/(\D)(\d)$/, '$1<sub>$2</sub>').replace(/^E([kp])/, 'E<sub>$1</sub>')} = <b>${numS(v)}</b>${loc('0 ' + u).slice(1)}`).join(' · '))}${MAS.find ? ` · ${MAS.find} = <b>?</b>` : ''}`, numS = v => { const a = Math.abs(v); if (a >= 1e6) { const p = Math.floor(Math.log10(a)); return `${f(v / 10 ** p, v / 10 ** p % 1 ? 1 : 0)}·10<sup>${p}</sup>`; } return f(v, Math.min(4, (String(+v.toPrecision(5)).split('.')[1] || '').length)); };
  function masBar() {
    const s = S(); let e = $('#mb'); if (!e) { e = document.createElement('div'); e.id = 'mb'; stage.appendChild(e); }
    e.innerHTML = `${s.go === false ? '' : `<button type="button" class="btn" data-go>${s.run ? (paused ? '▶' : '⏸') + ' ' + (paused ? X('Davom', 'Дальше', 'Resume') : X('Pauza', 'Пауза', 'Pause')) : '▶ ' + X('Harakat', 'Движение', 'Motion')}</button>`}<button type="button" class="btn" data-re aria-label="${X('Boshidan', 'Сначала', 'Restart')}">↺</button>${[.25, 1].map(v => `<button type="button" class="btn${slow === v ? ' on' : ''}" data-slow="${v}">${f(v, v < 1 ? 2 : 0)}×</button>`).join('')}`;
    const g = $('[data-go]', e); if (g) g.onclick = go_; $('[data-re]', e).onclick = () => { restart(); frame(); }; $$('[data-slow]', e).forEach(b => { b.onclick = () => { slow = +b.dataset.slow; masBar(); }; });
  }
  async function masala(d) {
    const F = /^\d+-\d+$/.test(d.f) ? d.f : CFG.page.slice(6); if (!DATA[F]) { const r = await fetch(`data/masala-${F}.json`); DATA[F] = await r.json(); } VP = 'model-' + F; const m = DATA[F][d.id]; // masala boshqa mavzu modelidagi sahnadan foydalanishi mumkin: matn va ovoz masala sahifasiniki
    if (!m) return; stopTour(); const g = d.giv || m.giv || {}, i = CFG.scenes.findIndex(z => z.key === m.s), P = JSON.parse(JSON.stringify(m.P || {}));
    Object.entries(m.pm || {}).forEach(([k, e]) => { const p = k.split('.'), l = p.pop(); let o = P; p.forEach(z => { o = o[z]; }); o[l] *= ratio(e, g, m.giv); }); MAS = { ...m, now: g, var_: !!d.giv }; document.body.classList.add('mas'); const sc = CFG.scenes[i]; if (sc.fresh && sc.g) { scene.remove(sc.g); sc.g = null; } Object.keys(sc.P).forEach(k => { delete sc.P[k]; }); Object.assign(sc.P, P0[i], P); setScene(i, true); resize();
    if (d.say) tour(0, m.say.map((t, k) => ({ s: k ? undefined : m.s, P: k ? undefined : P, go: k === 1 ? 1 : 0, say: t, rest: 400 })));
  }
  addEventListener('f7:voice', () => { if (TR) { stopTour(); post({ m3d: 'tourend' }); } });
  addEventListener('f7:lang', () => { if (!READY) return; names(); $('#hud')._h = null; const s = S(); if (s.view) s.view(s); renderPanel(); const c = $('#cap'); if (TR) { caption(c._t, c._s); TR.re = 1; if (window.F7V) F7V.stop(); } });
  addEventListener('message', e => { if (e.source !== window.parent || (location.origin !== 'null' && e.origin !== location.origin)) return; const d = e.data; if (!d || typeof d !== 'object' || !READY) return; if (d.m3d === 'tour') { if (TR) stopTour(); tour(); } else if (d.m3d === 'stop') stopTour(); else if (d.m3d === 'scene') { const i = CFG.scenes.findIndex(z => z.key === d.s); if (i >= 0) { stopTour(); setScene(i); } } else if (d.m3d === 'masala') masala(d).catch(e => console.warn(e)); });

  async function init() {
    try {
      if (!window.THREE) throw new Error('three.js yuklanmadi'); initThree();
      P0 = CFG.scenes.map(z => ({ ...z.P })); if (location.hash === '#m') document.body.classList.add('mas'); if (innerWidth <= 760) stage.appendChild($('#cap')); if (window.IntersectionObserver) new IntersectionObserver(e => { VIS = e[e.length - 1].isIntersecting; }).observe(stage); if (FLAT) { const n = document.createElement('div'); n.id = 'flat'; n.textContent = X('WebGL yo‘q: soddalashtirilgan 2D ko‘rinish, hisob o‘sha', 'Нет WebGL: упрощённый 2D-вид, расчёт тот же', 'No WebGL: simplified 2D view, same physics'); stage.appendChild(n); }
      bindUI(); const find = () => CFG.scenes.findIndex(z => z.key === decodeURIComponent(location.hash.slice(1))); setScene(Math.max(0, find()), true); resize(); new ResizeObserver(resize).observe(stage); bindOrbit(); addEventListener('hashchange', () => { const i = find(); if (i >= 0) setScene(i); });
    } catch (err) { console.error(err); $('#loader').textContent = X('3D modelni ishga tushirib bo‘lmadi. Brauzeringiz WebGL’ni qo‘llab-quvvatlashini tekshiring.', 'Не удалось запустить 3D-модель. Проверьте, поддерживает ли браузер WebGL.', 'The 3D model could not start. Check that your browser supports WebGL.'); return; }
    $('#loader').style.opacity = 0; setTimeout(() => { const l = $('#loader'); if (l) l.remove(); }, 900); last = performance.now() / 1000; READY = true; loop(); post({ m3d: 'ready' });
  }
  const K3 = window.K3 = { U, eq, X, tr, f, clamp, rnd, rk4, V3, PI, std, paint, metal, glass, box, cyl, sph, grp, rod, at, lathe, extr, loft, cast, canvasTex, tex, woodT, grassT, display, sign, trees, row, cloud, table, arrow, lamp, bars, speck, hide: () => !!MAS, api: () => ({ tour, jump, pause: pauseTour, end: endTour, tr: () => TR, masala, restart, fly: flyTo, home: () => frame(), quality: () => QL, adv: T => { const s = S(), h = s.h || .01; for (let t = 0; t < T && s.run; t += h) { s.t += h; if (s.step(h, s) === false) stop_(s); } if (s.view) s.view(s); }, scene, camera, S, go: go_, set: setScene, CFG, stop: stop_, panel: renderPanel }) };
  /* ================= Bir necha mavzuda ishlatiladigan tayyor sahna va jismlar ================= */
  K3.earth = r => { const T = new THREE.TextureLoader().load('img/3d/yer.webp'); T.encoding = THREE.sRGBEncoding; const e = sph(r, new THREE.MeshPhongMaterial({ map: T, shininess: 12, specular: 0x222222 }), 64); e.receiveShadow = false; return grp(e, new THREE.Mesh(new THREE.SphereGeometry(r * 1.022, 48, 32), new THREE.MeshBasicMaterial({ color: 0x6db7ff, transparent: true, opacity: .13, side: THREE.BackSide }))); };
  // sayyora sirtidan «orolcha»: kraterli yoki o‘tloqli disk
  K3.disc = (c, grass, r = 2) => { const t = grass ? tex(grassT(), 2, 2) : canvasTex(512, 512, (x, w, h) => { x.fillStyle = '#' + c.toString(16).padStart(6, '0'); x.fillRect(0, 0, w, h); speck(x, w, h, 9000, ['#ffffff', '#000000', '#5b4a3a'], 4, .22); for (let j = 0; j < 22; j++) { const X0 = rnd(0, w), Y0 = rnd(0, h), q = rnd(6, 38); x.fillStyle = 'rgba(0,0,0,.2)'; x.beginPath(); x.arc(X0, Y0, q, 0, 6.3); x.fill(); x.strokeStyle = 'rgba(255,255,255,.25)'; x.lineWidth = 2; x.stroke(); } }); return at(cyl(r, r * .85, .5, std(0xffffff, { map: t, roughness: 1 }), 48), 0, -.25, 0); };
  // kosmonavt kiyimi: odamga shlem va yuk xaltasi qo‘shadi
  window.M3D = cfg => { CFG = cfg; (window.F7I ? F7I.ready : Promise.resolve()).then(init); };
})();
