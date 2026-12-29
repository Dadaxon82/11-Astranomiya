"""Sahifalarni yig‘ish: python3 gen/build.py [--eskisiz]
HTML, i18n lug‘atlari, 3D masala ma’lumotlari va ovoz ro‘yxati (gen/ovoz.json) yaratiladi. Tarjimasi yo‘q matn bo‘lsa yig‘ish to‘xtaydi."""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glob, importlib
import m0101a, m0101b, mundarija
import andoza
from qolip import *

JOB = json.JSONEncoder(ensure_ascii=False).encode


def yoz(nom, matn):
    os.makedirs(os.path.dirname(os.path.join(ROOT, nom)), exist_ok=True)
    with open(os.path.join(ROOT, nom), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(matn)


def model(s, nom, js):
    tl = tuple(f"{x} | {y}" for x, y in zip(T(nom), BREND_T))
    L = ("3D model tayyorlanmoqda…", "3D-модель загружается…", "The 3D model is loading…")
    TE = ("To‘liq ekran", "Полный экран", "Full screen")
    return html_to_new(f'''<!DOCTYPE html>
<html lang="uz-Latn"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title{s.i(tl)}>{tl[0]}</title><meta name="description" {s.a(content=nom)}><meta name="robots" content="noindex">
<link rel="icon" type="image/svg+xml" href="img/favicon.svg"><script>{BOSH_JS}</script><style>html.i18n-wait body{{visibility:hidden}}</style><script src="js/alifbo.js?v={V}"></script>
<link rel="stylesheet" href="vendor/fonts/fonts.css?v={V}"><link rel="stylesheet" href="css/model3d.css?v={V}"></head>
<body><div id="stage"><div id="labels"></div><div id="lupa" hidden><span></span><canvas width="540" height="360"></canvas></div><div id="hud" aria-live="polite"></div></div>
<div class="top"><button class="ibtn" id="full" type="button" {s.a(aria_label=TE, title=TE)}>⛶</button><nav id="scenes" {s.a(aria_label=("Sahnalar", "Сцены", "Scenes"))}></nav></div>
<aside id="side" {s.a(aria_label=("Boshqaruv paneli", "Панель управления", "Control panel"))}></aside><div id="cap" role="status"></div><div id="loader"{s.i(L)}>{L[0]}</div>
<script src="vendor/three/three.min.js"></script><script src="js/f7.js?v={V}"></script><script src="js/m3d.js?v={V}"></script><script src="js/tajriba.js?v={V}"></script>{'' if js == 'model-1-1' else f'<script src="js/astro3d.js?v={V}"></script>'}<script src="js/{js}.js?v={V}"></script></body></html>
''')


def js_ovoz(modellar):
    """JS ichidagi ovozli matnlar: model-*.js namoyishi (say: […]) va yechim.js izohlari (MSG). Matn node orqali o‘qiladi."""
    kod = r"""
const fs = require('fs'), vm = require('vm'), J = process.argv[1] + '/js/', say = {};
for (const m of process.argv.slice(2)) say[m] = [...fs.readFileSync(J + m + '.js', 'utf8').matchAll(/say: (\[(?:'(?:[^'\\]|\\.)*'(?:, )?){3}\])/g)].map(m => vm.runInNewContext(m[1]));
const y = fs.readFileSync(J + 'yechim.js', 'utf8'), i = y.indexOf('const MSG = {'), j = y.indexOf('\n  };', i);
console.log(JSON.stringify({ say, msg: Object.values(vm.runInNewContext('(' + y.slice(i + 12, j + 4) + ')')) }));
"""
    r = subprocess.run(["node", "-e", kod, ROOT, *modellar], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


if __name__ == "__main__":
    eski = "--eskisiz" not in sys.argv
    TOP = [andoza.Mavzu(importlib.import_module(os.path.basename(f)[:-3])) for f in sorted(glob.glob(os.path.join(ROOT, "gen", "m[0-9][0-9][0-9][0-9].py")))]
    M11 = type("M", (), dict(k="1-1", nom=m0101a.NOM))
    mundarija.TAYYOR = {"1.1"} | {d.n for d in TOP}
    ovoz, soni = {}, {}
    ish = [("mavzu-1-1", lambda s: m0101a.mavzu(s)), ("mashq-1-1", lambda s: m0101b.mashq(s)[0]), ("masala-1-1", lambda s: m0101b.masala(s)[0]), ("index", lambda s: mundarija.index(s, eski)), ("model-1-1", lambda s: model(s, m0101a.MODEL_CH, "model-1-1"))]
    L = [M11, *TOP, None]
    for i, d in enumerate(TOP):
        for t in ("mavzu", "mashq", "masala"):
            ish.append((f"{t}-{d.k}", lambda s, d=d, t=t, i=i: getattr(d, t)(s, L[i], L[i + 2])))
        ish.append((f"model-{d.k}", lambda s, d=d: model(s, d.m.MODEL_CH, f"model-{d.k}")))
    modullar = {"1.1": m0101a, **{d.n: d.m for d in TOP}}
    ish += [("formulalar", lambda s: mundarija.formulalar(s, modullar)), ("glossariy", lambda s: mundarija.lugat(s, modullar))]
    for nom, f in ish:
        s = Sahifa(nom)
        s.yoz(f(s))
        soni[nom] = len(s.dic)
        if s.ovoz or nom.startswith("model"):
            ovoz[nom] = s.ovoz
    js = js_ovoz(["model-1-1", *(f"model-{d.k}" for d in TOP)])
    MA = {"1-1": m0101b.malumot(m0101b.masala_royxat(Sahifa("x")) + m0101b.mashq_topshiriq(Sahifa("y"))), **{d.k: andoza.malumot(d.mass(Sahifa("x")) + d.tops(Sahifa("y"))) for d in TOP}}
    for k, M in MA.items():
        yoz(f"data/masala-{k}.json", JOB(M) + "\n")
        say = js["say"][f"model-{k}"]
        kod = open(os.path.join(ROOT, "js", f"model-{k}.js"), encoding="utf-8").read()
        assert len(say) == kod.count("say: [") >= 7, (k, len(say), kod.count("say: ["))
        sahna = set(re.findall(r"key: '(\w+)'", kod))
        assert all(d["s"] in sahna for d in M.values()), k
        for q in [x for d in M.values() for x in d["say"]] + say:
            ovoz[f"model-{k}"]["v" + fnv(q[0])] = T(*q)
    ovoz["yechim"], soni["yechim"] = {"v" + fnv(q[0]): T(*q) for q in js["msg"]}, 0
    yoz("gen/ovoz.json", json.dumps(ovoz, ensure_ascii=False, indent=0) + "\n")
    print({k: (soni[k], len(ovoz.get(k, ()))) for k in soni})
    for a, b in NIZO:
        print("NIZO", a[0][:60], "|", a[1][:60], "≠", b[1][:60], "|", a[2][:60], "≠", b[2][:60])
