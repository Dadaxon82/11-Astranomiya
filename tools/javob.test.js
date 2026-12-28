// Bitta javobli savollar sinovi: node tools/javob.test.js — har bir sahifadagi data-ans uch tilda: to‘g‘ri son va birlik qabul qilinadi, birliksiz va 10 % xato javob rad etiladi.
const fs = require('fs'), path = require('path'), vm = require('vm'), R = path.join(__dirname, '..');
const w = {}; w.window = w; w.F7I = { lang: 'uz' }; const ctx = vm.createContext(Object.assign(w, { console }));
const d = fs.readFileSync(path.join(R, 'js', 'dars.js'), 'utf8'); vm.runInContext(d.slice(0, d.indexOf('  // ================= Topshiriq bandlari')) + '})();', ctx);
let n = 0, bad = 0; const no = (...a) => { bad++; console.log('✗', ...a); };
for (const f of fs.readdirSync(R).filter(f => f.endsWith('.html'))) {
  for (const m of fs.readFileSync(path.join(R, f), 'utf8').matchAll(/data-ans='([^']*)'( data-tol="([^"]*)")?/g)) {
    const tol = m[3] === '0' ? 0 : (+m[3] || .02);
    for (const e of JSON.parse(m[1])) ['uz', 'ru', 'en'].forEach((l, j) => {
      w.F7I.lang = l; n++;
      const u = Array.isArray(e[1]) ? e[1][j] : e[1], son = String(+(+e[0]).toPrecision(9)).replace('.', l === 'en' ? '.' : ','), q = (s, k) => { try { const r = w.F7.check(s, e, tol); if (r.ok !== k) no(f, l, JSON.stringify(s), JSON.stringify(e), r.msg); } catch (x) { no(f, l, s, JSON.stringify(e), x.message); } };
      q(`${son} ${u}`.trim(), true);
      if (u && u !== '%') q(son, false);
      if (+e[0]) q(`${String(+(+e[0] * (1.1 + 2 * tol)).toPrecision(9))} ${u}`.trim(), false);
      if (u) q(`${son} qwe`, false);
    });
  }
}
console.log(`${n - bad}/${n} javob sinovi o‘tdi`); process.exit(bad ? 1 : 0);
