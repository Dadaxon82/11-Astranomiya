"""Mashq sahifalari: gen/daftar/ dagi mashq daftari savollaridan (tuzilishi 7-Fizika mashq sahifalari bo‘yicha)."""
import sys, os, re, json, importlib
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "daftar")
sys.path.insert(0, D)
from common import *
from alifbo import html_to_new
from tekshir import C as CHK
from extra import QOSH, attr, savol as sonli, rasm, m3
MS = {m["km"]: m for i in range(1, 8) for m in importlib.import_module(f"m{i}").MASHQ}
BET = json.load(open(os.path.join(D, "betlar.json")))
HARF = "abdefg"
BOLIM = (("D", "diqqat", "Diqqatingizni jamlang!", "Asosiy tushunchalar, rasm va jadval bilan ishlash."),
         ("A", "amaliy", "Amaliy topshiriq", "Hisoblash, grafik chizish va ma’lumotni tahlil qilish."),
         ("K", "murakkab", "Murakkab topshiriq", "Mulohaza va isbot talab qiladigan savollar. «Qo‘shimcha» belgili savollar ixtiyoriy."))
SAV = {}          # km -> [(id, bandlar soni)]
AVTO = [0, 0, 0]  # sonli, rost/yolg‘on, bo‘sh joy


def sub(s):
    """v_erk → v<sub>erk</sub>, 10^(…) → daraja; formulalarga (\\(…\\)) tegilmaydi."""
    def f(x):
        x = re.sub(r"(?<![\\A-Za-z_])([A-Za-zρ])_([A-Za-z]{1,5})(?![A-Za-z])", r"<i>\1</i><sub>\2</sub>", x)
        x = re.sub(r"\^\(((?:[^()]|\([^()]*\))*)\)", r"<sup>\1</sup>", x)
        return re.sub(r"\^(−?\d+(?:,\d+)?)", r"<sup>\1</sup>", x)
    return "".join(p if p.startswith("\\(") else f(p) for p in re.split(r"(\\\(.*?\\\))", s, flags=re.S))


def x(s):
    """Daftar matnini sahifa matniga: indekslar, alifbo, tutuq belgisi."""
    s = html_to_new(sub(s))
    ps = re.split(r"(<svg.*?</svg>|<[^>]+>|\\\(.*?\\\))", s, flags=re.S)
    return "".join(p if p.startswith(("<", "\\(")) else p.replace("'", "’") for p in ps)


tx = lambda s: re.sub(r"\s+", " ", re.sub(r"<svg.*?</svg>|<[^>]+>", " ", s, flags=re.S)).strip()


def jadval(h, nom=""):
    """Bo‘sh kataklar yozish maydoniga aylanadi; nomi ustun va qator sarlavhasidan olinadi."""
    hs = [tx(c) for c in re.findall(r"<th>(.*?)</th>", h, flags=re.S)]
    def qator(m):
        cs = re.findall(r"<td>(.*?)</td>", m[2], flags=re.S); r0 = next((tx(c) for c in cs if tx(c)), "")
        out = "".join(f"<td>{c}</td>" if c.strip() else f'<td><input class="cell" autocomplete="off" aria-label="{esc((hs[i] if i < len(hs) else "") + ", " + (r0 or "bo‘sh qator"), quote=True)}"></td>' for i, c in enumerate(cs))
        return f"<tr{m[1]}>{out}</tr>"
    h = re.sub(r"<tr([^>]*)>((?:<td>.*?</td>)+)</tr>", qator, h, flags=re.S)
    h = re.sub(r"<th>\s*</th>", '<th><input class="cell" autocomplete="off" aria-label="Ustun sarlavhasi"></th>', h) if "<th></th>" in h else h
    h = h.replace("<table class=t>", f'<table class="t mt">{f"<caption>{nom}</caption>" if nom else ""}')
    return f'<div class="tw" tabindex="0" role="region" aria-label="{esc(tx(nom) or "Jadval", quote=True)}">{h}</div>'


def matn(s, nom=""):
    """Matn ichidagi jadvallar va bo‘sh joylar."""
    s = re.sub(r"<table class=t>.*?</table>", lambda m: jadval(m[0], nom), s, flags=re.S)
    n = [0]
    def g(m):
        n[0] += 1; return f'<input class="gap{" gapu" if "gapu" in m[0] else ""}" autocomplete="off" aria-label="{n[0]}-bo‘sh joy">'
    return re.sub(r"<span class=gapu?></span>", g, s)


NID = [0]


def chizma(svg, cap="", chiz=False):
    NID[0] += 1; svg = svg.replace('id="ar"', f'id="ar{NID[0]}"').replace("url(#ar)", f"url(#ar{NID[0]})")  # belgi nomlari takrorlanmasin
    svg = re.sub(r"<svg class=fig ", f'<svg class="fig" role="img" aria-label="{esc(tx(cap) or "Chizma", quote=True)}" ', svg, count=1)
    body = f'<div class="figd-w">{svg}</div>'
    return f'<figure class="{"figd" if chiz else "figs"}">{body}{f"<figcaption>{cap}</figcaption>" if cap else ""}</figure>'


def ajrat(s, cap="", chiz=True):
    """Matn ichidagi SVG chizmani alohida figure ga chiqaradi."""
    sv = re.findall(r"<svg.*?</svg>", s, flags=re.S)
    return re.sub(r"<svg.*?</svg>", "", s, flags=re.S), "".join(chizma(v, cap or "Javob uchun chizma", chiz) for v in sv)


CHIZ = re.compile(r"belgilang|chizing|tutashtir|bo'yang|bo‘yang|qo'ying|ko'rsating|davom ettir", re.I)


def gaplar(a, n):
    """«Yer; Quyosh; …» ko‘rinishidagi javobni bo‘sh joylar soniga moslaydi."""
    a = re.sub(r"\([^)]*\)", "", tx(a)).strip().rstrip("."); q = [re.sub(r"^\d+ — ", "", v.strip()) for v in a.split(";")]
    return q if len(q) == n and all(q) else None


def band(key, lab, t, k, a, figa, tol=.03):
    """Bitta javobli band: sonli, rost/yolg‘on, bo‘sh joyli yoki matnli."""
    L = f"<b>{lab})</b> " if lab else ""
    ry = re.search(r"\s*<span class=ry>.*?</span>", t)
    if ry:
        ok = a.startswith("Rost"); izoh = x(re.sub(r"^(Rost|Yolg'on)\.\s*", "", a)) or ("Bu gap rost." if ok else "Bu gap yolg‘on.")
        AVTO[1] += 1; q = x(t.replace(ry[0], ""))
        return (f'<div class="sub" data-ry="{1 if ok else 0}" data-izoh="{esc(izoh, quote=True)}"><fieldset><legend>{L}{q}</legend><div class="ry"><label><input type="radio" name="{key}" value="1"> <span>Rost</span></label>'
                f'<label><input type="radio" name="{key}" value="0"> <span>Yolg‘on</span></label></div></fieldset><div class="fbk" hidden aria-live="polite"></div></div>')
    t, svg = ajrat(t); ng = len(re.findall(r"<span class=gapu?></span>", t)); q = matn(x(t))
    ja = (f'<p>{x(a)}</p>' if a else "") + (chizma(x(figa), "Javob chizmasi") if figa else "")
    blok = lambda tag, s: s if s.lstrip().startswith("<div") else f"<{tag}>{s}</{tag}>"
    if "<div class=\"tw\"" in q:   # jadval <p> ichida turolmaydi
        i = q.index('<div class="tw"'); q1, q2 = q[:i], q[i:]
    else:
        q1, q2 = q, ""
    h = (f"<p>{L}{q1}</p>" if (L or q1.strip()) else "") + q2 + svg
    sol = f'<details class="sol"><summary>Javobni solishtirish</summary>{ja}' if ja else ""
    oz = '<div class="ans-row"><button class="secondary" type="button" data-self="ok">Javobim mos</button><button class="secondary" type="button" data-self="re">Qayta ishlayman</button></div></details>' if ja else ""
    if key in CHK:
        AVTO[0] += 1; ans = CHK[key]
        ins = "".join(f'<div class="ans-row">{f"<span class=anl>{n[0]}</span>" if n else ""}<input type="text" autocomplete="off" aria-label="Javob{(": " + tx(n[0])) if n else ""}" placeholder="{esc(("son va birlik: … " + u) if u else "faqat son")}"></div>' for v, u, *n in ans)
        ish = '<textarea class="mtext" rows="2" aria-label="Yechish yo‘li" placeholder="Yechish yo‘lini qisqa yozing"></textarea>' if k > 1 else ""
        return (f'<div class="sub" data-ans=\'{attr([(v, u) for v, u, *n in ans])}\' data-tol="{tol}">{h}{ish}{ins}<div class="ans-row"><button class="primary" type="button" data-check-ans>Tekshirish</button></div>'
                f'<div class="fbk" hidden aria-live="polite"></div>{sol}</details></div>')
    gs = gaplar(a, ng) if ng else None
    if gs:
        AVTO[2] += 1
        return f'<div class="sub" data-gaps=\'{attr([x(g) for g in gs])}\'>{h}<div class="ans-row"><button class="primary" type="button" data-gap>Tekshirish</button></div><div class="fbk" hidden aria-live="polite"></div>{sol}</details></div>'
    ta = f'<textarea class="mtext" rows="{max(2, min(5, k))}" aria-label="Javobingiz" placeholder="Javobingizni yozing"></textarea>' if k > 0 else ""
    return f'<div class="sub" data-model="1">{h}{ta}{sol}{oz}</div>'


def savol(t, B, q, i, num, c):
    km = t["km"]; rn = jn = ""
    if q["cap"]: c[0] += 1; rn = f"{t['bob']}.{c[0]}"
    if q["tcap"]: c[1] += 1; jn = f"{t['bob']}.{c[1]}"
    f = lambda s: s.replace("@r", rn).replace("@j", jn)
    key = f"{km}{B}{i}"; cid = f"{t['id']}-MQ{num:02d}"
    allt = q["t"] + " ".join(p[0] for p in q["parts"])
    h = f'<p class="cond">{x(f(q["t"]))}</p>'
    if q["fig"]: h += chizma(x(q["fig"]), f"<b>{rn}-rasm.</b> {x(q['cap'])}", bool(CHIZ.search(allt)))
    tab = jadval(x(q["tab"]), f"{jn}-jadval. {x(q['tcap'])}") if q["tab"] else ""
    subs = []
    if q["parts"]:
        h += tab
        if q["after"]: h += matn(x(f(q["after"]))) if q["after"].lstrip().startswith("<") else f"<p>{x(f(q['after']))}</p>"
        if q["a"]:
            subs.append(f'<div class="sub" data-model="1"><details class="sol"><summary>{"Jadval javobini" if q["tab"] else "Javobni"} solishtirish</summary><p>{x(q["a"])}</p>{chizma(x(q["figa"]), "Javob chizmasi") if q["figa"] else ""}</details></div>')
        for l, p in zip("abdefgh", q["parts"]):
            kk = key + "abcdefgh"["abdefgh".index(l)]
            subs.append(band(kk, l, f(p[0]), p[1], f(p[2]), p[3] if len(p) > 3 else ""))
    else:
        h += tab; af = f(q["after"])
        if af and "class=soz" in af:
            m = re.match(r"(<div class=soz>.*?</div>)(.*)", af, flags=re.S); h += f'<p class="soz"><b>Tayanch so‘zlar:</b> {x(m[1][len("<div class=soz>"):-6])}</p>'; af = m[2]
        af = re.sub(r"^<p class=gp>(.*)</p>$", r"\1", af, flags=re.S)
        subs.append(band(key, "", af, q["k"], f(q["a"]), q["figa"]))
    SAV.setdefault(km, []).append((cid, len(subs)))
    return (f'<article class="mcard mq" id="{cid}" data-id="{cid}" data-mq="1"><div class="mh"><b>{num}-topshiriq</b>{"<span class=\"chip a\">Qo‘shimcha</span>" if q["ext"] else ""}</div>{h}{"".join(subs)}</article>')


BAHO = """<p>Sinfdoshingiz bilan ishlaringizni almashtiring. Har bir mezon uchun 0, 1 yoki 2 ball qo‘ying va bitta maslahat yozing.</p>"""


def sahifa(t, prev, nxt, bobnomi, rim, page, pager, lk, steps):
    km = t["km"]; m = MS[km]; Q = QOSH[km]; c = COUNT.setdefault(t["bob"], [0, 0])
    nq = sum(len(m[B]) for B, *_ in BOLIM); nm = f"{t['n']}-mashq"; bet = BET[t["n"]]
    keys = list(BET); j = keys.index(t["n"]); oxir = BET[keys[j + 1]] if j + 1 < len(keys) and BET[keys[j + 1]] > bet else bet + 2
    rs = [r["id"] for r in t["reja"]]; h = hero([("index.html", "Bosh sahifa"), (f"index.html#bob{t['bob']}", f"{t['bob']}-bob"), (t["file"], t["n"]), (None, nm)], f"{rim} · MASHQ DAFTARI", nm,
        f"«{t['title']}» mavzusi bo‘yicha topshiriqlar. Javoblaringiz shu qurilmada saqlanadi.", [("c", f"{t['id']}-MASHQ"), ("g", f"Mashq daftari, {bet}–{oxir - 1 if oxir > bet + 1 else oxir}-betlar"), ("a", f"{nm} · {nq} ta topshiriq")])
    num = 0; secs = []
    for B, sid, nomi, izoh in BOLIM:
        out = f'<p class="muted">{izoh}</p>'
        for i, q in enumerate(m[B], 1):
            num += 1; out += savol(t, B, q, i, num, c)
        if B == "K":
            mez = "".join(f'<tr><td>{a}</td>' + "".join(f'<td><label class="tg"><input type="radio" name="{t["id"]}-b{k}" value="{v}" aria-label="{a}: {v} ball"><span>{v}</span></label></td>' for v in (0, 1, 2)) + "</tr>"
                          for k, a in enumerate(["Hisoblash to‘g‘ri va birliklar yozilgan", "Jadval, grafik va chizmalar to‘liq, tushunarli", "Mulohazalar dalil bilan asoslangan"]))
            out += (f'<div class="callout info peer"><b>Bir-birini baholash</b>{f"<div>{x(m["baho"])}</div>" if m["baho"] else ""}{BAHO}<div class="tw"><table class="t selfcheck"><thead><tr><th>Mezon</th><th>0</th><th>1</th><th>2</th></tr></thead><tbody>{mez}</tbody></table></div>'
                    f'<textarea class="mtext" rows="2" data-key="{t["id"]}-peer" aria-label="Sinfdoshga maslahat" placeholder="Bitta kuchli tomoni va bitta maslahat"></textarea></div>')
        secs.append((sid, nomi, nomi, out))
    mm = Q["mm"]; his = t["hisob"][0] if t["hisob"] else None
    namuna = f'<h3>Namuna yechim</h3><div class="example"><div class="ex-h">Masala</div><div class="ex-b"><p>{his["cond"]} {his["q"]}</p><details class="sol"><summary>8 bosqichli yechim</summary>{steps(his)}</details></div></div>' if his else ""
    model = (f'<h3>{mm["t"]}</h3><p>{mm["tx"]}</p><h3>Taxminim</h3><textarea class="mtext" rows="2" data-key="{t["id"]}-tx" aria-label="Taxminim" placeholder="Avval taxminingizni yozing, keyin modelda tekshiring"></textarea>'
             + m3(t["id"] + "-Q", mm["t"], [mm], intro=False))
    hy = Q["hayot"]; err = [r["xato"] for r in t["reja"] if not r["xato"][1]]
    men = lambda g: re.sub(r"(a|y)siz\b", r"\1man", g).rstrip(";.")  # «hisoblaysiz;» → «hisoblayman»
    oz = "".join(f'<tr><td>{x(men(g))}</td><td><label class="tg"><input type="radio" name="{t["id"]}-g{k}" value="ha" aria-label="Bajara olaman"><span>✓</span></label></td><td><label class="tg"><input type="radio" name="{t["id"]}-g{k}" value="yoq" aria-label="Takrorlashim kerak"><span>↻</span></label></td></tr>' for k, g in enumerate(m["goals"]))
    S_ = [("maqsad", "Ushbu mashqda", "Ushbu mashqda", ul([x(g) for g in m["goals"]]) + f'<p><a class="secondary btn" href="{t["file"]}">Mavzuni takrorlash: {t["n"]}. {t["title"]} →</a></p>' + rasm(rs[-1], t["reja"][-1]["t"], 1)),
          ("tushuncha", "Tayanch tushunchalar", "Tayanch tushunchalar", ul([f"<b>{a}</b> — {b}" for a, b in t["terms"]]) + ("<h3>Asosiy formulalar</h3>" + "".join(f'<div class="formula">{f}</div>' for f in t["formula"]) if t["formula"] else "") + namuna),
          *secs,
          ("model3d", "Interaktiv model (3D)", f"Interaktiv model: {mm['t'][0].lower() + mm['t'][1:]} (3D)", model),
          ("tatbiq", "Hayotda", f"Hayotda: {hy[0][0].lower() + hy[0][1:]}", f"<p>{hy[1]}</p>"),
          ("eslatma", "Eslatma", "Eslatma", (f'<div class="callout info"><b>Eslatma</b><p>{x(m["note"])}</p></div>' if m["note"] else "") + (f'<h3>Ko‘p uchraydigan xatolar</h3>{ul([f"«{a}» Aslida: {b}" for a, _, b in err])}' if err else "")
           + f'<h3>O‘zini o‘zi baholash</h3><div class="tw"><table class="t selfcheck"><thead><tr><th>Men</th><th>Bajara olaman</th><th>Takrorlashim kerak</th></tr></thead><tbody>{oz}</tbody></table></div>'
           + f'<p class="muted">Manba: Astronomiya 11, mashq daftari, {nm}, {bet}-betdan. Darslik: {t["par"]}, {t["bet"]}-bet.</p>')]
    d = doc([(a, b) for a, b, _, _ in S_], [sec(a, str(i), cc, xx) for i, (a, _, cc, xx) in enumerate(S_, 1)], pager((t["file"], f"{t['n']}. {t['title']}"), (nxt["file"], f"{nxt['n']}. {nxt['title']}") if nxt and nxt["bob"] == t["bob"] else (f"bob-{t['bob']}.html", f"{t['bob']}-bob yakuni")))
    return page(f"{nm}. {t['title']}", f"{t['title']}: {nq} ta topshiriq, 3D model va javoblar.", "mashqlar.html", h + d, three=True)


COUNT = {}
nsav = lambda km: sum(len(MS[km][B]) for B, *_ in BOLIM)
fayl = lambda t: t["file"].replace("mavzu-", "mashq-")
