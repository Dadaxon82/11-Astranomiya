"""Sahifa qolipi: uch tilli matn (uz, ru, en) → 7-Fizika etaloni komponentlaridagi HTML, i18n lug‘atlari va ovoz ro‘yxati.
Qoida: har bir ko‘rinadigan matn uch tilli kortej bilan beriladi. Tarjimasi yo‘q matn bilan yig‘ish to‘xtaydi."""
import html, json, os, re
from alifbo import html_to_new, to_new

V = "5"  # css/js/audio o‘zgarganda oshiriladi
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ("uz", "ru", "en")


def fnv(s):
    h = 0x811C9DC5
    for b in s.encode("utf-8"):
        h = ((h ^ b) * 0x01000193) & 0xFFFFFFFF
    return f"{h:08x}"


def en_son(t):
    """Umumiy hisob satrini inglizcha yozuvga o‘tkazadi: 1 234,5 : 2 · 3 → 1,234.5 ÷ 2 × 3"""
    if "\\" in t or "<" in t or "http" in t or not re.search("[=≈→]", t):
        return t
    t = re.sub(r"(?<=\d),(?=\d)", ".", t)
    t = re.sub(r"(?<=\d) (?=\d{3}(?!\d))", ",", t)
    return t.replace(" : ", " ÷ ").replace(" · ", " × ")


def ru_son(t):
    """Umumiy hisob satridagi birliklar rus yozuvida: 8,8 mm/s → 8,8 мм/с"""
    if "\\" in t or "<" in t or "http" in t or not re.search("[=≈→]", t):
        return t
    B = {"km/s": "км/с", "m/s²": "м/с²", "m/s": "м/с", "mm/s": "мм/с", "km": "км", "kg": "кг", "cm": "см", "nm": "нм", "mm": "мм", "K": "К"}
    return re.sub(r"(?<=\d )(" + "|".join(map(re.escape, B)) + r")(?![\w²³/])", lambda m: B[m.group(1)], t)


def T(*a):
    """Uch tilli matn. EN formulalarida o‘nli vergul nuqtaga aylanadi."""
    t = a[0] if len(a) == 1 else a
    if isinstance(t, str):
        t = (t, ru_son(t), en_son(t))
    assert len(t) == 3 and all(isinstance(x, str) and x.strip() for x in t), f"uch til to‘liq emas: {t}"
    return (t[0], t[1], t[2].replace("{,}", "."))


NIZO = []


class Sahifa:
    def __init__(s, nom):
        s.nom, s.dic, s.ovoz, s.novoice = nom, {}, {}, []

    def key(s, t):
        t = T(t)
        k = fnv(t[0])
        old = s.dic.get(k)
        if old is not None and old != t:
            # bir sahifada bir xil o‘zbekcha matnga birinchi tarjima ishlatiladi; ro‘yxatni muallif ko‘rib chiqadi
            assert old[0] == t[0], (old, t)
            if (old, t) not in NIZO:
                NIZO.append((old, t))
            return k
        s.dic[k] = t
        return k

    def v(s, *ts, h=False):
        """ovoz bo‘lagi: bir yoki bir necha matn bitta gapdek o‘qiladi"""
        ts = [T(t) for t in ts]
        j = tuple(" ".join(x if re.search(r"[.!?:;…]\s*$", re.sub(r"<[^>]+>", "", x)) or i == len(ts) - 1 else x + "." for i, x in enumerate(p)) for p in zip(*ts))
        i = "v" + fnv(j[0])
        old = s.ovoz.get(i)
        assert old is None or old == j, f"ovoz kaliti takrorlandi: {j[0][:80]}"
        s.ovoz[i] = j
        return f' data-v="{i}"'

    def i(s, t):
        return f' data-i="{s.key(t)}"'

    def e(s, tag, t, attr="", v=True):
        """matnli element: tarjima + (v) ovoz"""
        t = T(t)
        if not v:
            s.novoice.append(t[0])
        return f"<{tag}{(' ' + attr) if attr else ''}{s.i(t)}{s.v(t) if v else ''}>{t[0]}</{tag}>"

    def a(s, **kw):
        """tarjima qilinadigan atributlar"""
        kw = {k.rstrip("_").replace("_", "-"): T(t) for k, t in kw.items()}
        return " ".join(f'{k}="{html.escape(t[0], quote=True)}"' for k, t in kw.items()) + ' data-ia="' + " ".join(f"{k}:{s.key(t)}" for k, t in kw.items()) + '"'

    def p(s, *ts, attr=""):
        return "".join(s.e("p", t, attr) for t in ts)

    def h3(s, t):
        return s.e("h3", t)

    def ul(s, items, tag="ul", attr=""):
        return f"<{tag}{(' ' + attr) if attr else ''}>" + "".join(s.e("li", t) for t in items) + f"</{tag}>"

    def formula(s, tex, soz):
        """formula va uning so‘z bilan o‘qilishi (har til uchun)"""
        i = s.v(soz)
        f = T(rf"\({tex}\)" if isinstance(tex, str) else tuple(rf"\({x}\)" for x in tex))
        return f'<div class="formula"{s.i(f)}{i}>{f[0]}</div>'

    def callout(s, kind, bosh, matn):
        return f'<div class="callout {kind}"{s.v(bosh, matn)}><b{s.i(bosh)}>{T(bosh)[0]}</b><span{s.i(matn)}>{T(matn)[0]}</span></div>'

    def jadval(s, bosh, qator, nom=None, attr="", th=False):
        """jadval: har qator bitta ovoz bo‘lagi. th — birinchi ustun qator sarlavhasi"""
        o = '<div class="tw" tabindex="0"><table class="t">'
        if bosh:
            o += f"<thead><tr{s.v(*bosh)}>" + "".join(f'<th scope="col"{s.i(b)}>{T(b)[0]}</th>' for b in bosh) + "</tr></thead>"
        o += "<tbody>"
        for r in qator:
            o += f"<tr{s.v(*r)}>" + "".join((f'<th scope="row"{s.i(c)}>{T(c)[0]}</th>' if th and j == 0 else f"<td{s.i(c)}>{T(c)[0]}</td>") for j, c in enumerate(r)) + "</tr>"
        return o + "</tbody></table></div>" + (s.e("p", nom, 'class="jad-nom"') if nom else "")

    def foto(s, f, svg=""):
        """haqiqiy surat: nomi va mazmuni, muallif, yil, manba, litsenziya, o‘zgartirish belgisi. svg — ustiga chizilgan o‘lchov chiziqlari"""
        w, h = f["w"], f["h"]
        cap, ozg = f["izoh"], f.get("ozgarish")
        if svg:
            pic = f'<svg viewBox="0 0 {w} {h}" role="img" {s.a(aria_label=f["alt"])}><image href="{f["src"]}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice"/>{svg}</svg>'
        else:
            pic = f'<img src="{f["src"]}" width="{w}" height="{h}" loading="lazy" decoding="async" {s.a(alt=f["alt"])}>'
        tur = f.get("tur", ("Haqiqiy surat. Manba:", "Реальная фотография. Источник:", "Real photograph. Source:"))
        m = f'<div class="manba novoice"><span{s.i(tur)}>{T(tur)[0]}</span> <a href="{f["url"]}" target="_blank" rel="noopener" translate="no">{f["sayt"]}</a> · <span translate="no">{f["muallif"]}, {f["yil"]}</span> · ' + (f'<a href="{f["licurl"]}" target="_blank" rel="noopener">{f["lic"]}</a>' if f.get("licurl") else f'<span>{f["lic"]}</span>')
        if ozg:
            m += f' · <span{s.i(ozg)}>{T(ozg)[0]}</span>'
        return f'<figure class="foto">{pic}<figcaption>{s.e("p", cap)}{m}</div></figcaption></figure>'

    def chizma(s, svg, w, h, alt, cap):
        return f'<figure class="foto"><svg viewBox="0 0 {w} {h}" role="img" {s.a(aria_label=alt)}>{svg}</svg><figcaption>{s.e("p", cap)}</figcaption></figure>'

    def bolim(s, i, n, bosh, ich):
        return f'<section class="doc-sec" id="{i}"><h2{s.v(bosh)}><span class="num">{n}</span><span{s.i(bosh)}>{T(bosh)[0]}</span></h2>{ich}</section>\n'

    def m3d(s, model, nom, tavsif, bosh=None):
        return (s.p(bosh) if bosh else "") + s.e("p", tavsif, 'class="muted"') + f'<div class="m3d-wrap"><iframe class="m3d" src="{model}" loading="lazy" allow="autoplay; fullscreen" {s.a(title=nom)}></iframe></div><div class="m3d-bar"><button class="voice-btn" type="button" data-m3d-tour="">{SPK}<span>Ovozli namoyish</span></button>{s.e("a", OYNA, f"class=\"secondary btn\" href=\"{model}\" target=\"_blank\" rel=\"noopener\"", v=False)}</div>'

    def sahna(s, key, t):
        return f'<p class="m3d-go">{s.e("a", t, f"class=\"btn secondary\" href=\"#model3d\" data-m3d-scene=\"{key}\"", v=False)}</p>'

    # ---------------- reja bandi: 7 qadam ----------------
    def reja(s, rid, r, model):
        tabs = "".join(f'<button type="button" role="tab" id="{rid}-t{i}" aria-controls="{rid}-p{i}" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}"{s.i(t)}>{T(t)[0]}</button>' for i, t in enumerate(QADAM))
        opt = "".join(f'<label><input type="radio" name="{rid}-tx" value="{i}"> <span{s.i(o)}>{T(o)[0]}</span></label>' for i, o in enumerate(r["tx"][1]))
        pan = [s.p(r["qiziq"]),
               f'<div{s.v(r["tx"][0], *r["tx"][1])}><p><b{s.i(r["tx"][0])}>{T(r["tx"][0])[0]}</b></p><div class="opt-list">{opt}</div></div><div class="ans-row"><button class="primary" type="button" data-save-tx=""{s.i(TX_SAQLA)}>{TX_SAQLA[0]}</button></div><div class="fbk info" aria-live="polite" hidden></div>',
               s.p(r["bajar"]) + s.e("p", KLAV, 'class="muted" style="font-size:.85rem"'),
               s.p(r["kuzat"]) + f'<textarea class="mtext" rows="2" {s.a(aria_label=KUZ[0], placeholder=KUZ[1])}></textarea>',
               s.p(r["tushun"]) + '<div class="fbk info tx-back" hidden></div>',
               f'<p{s.v(FIKR, r["xato"][0])}><b{s.i(FIKR)}>{FIKR[0]}</b> <span{s.i(r["xato"][0])}>{T(r["xato"][0])[0]}</span></p><div class="ans-row"><button class="secondary" type="button" data-xato="1"{s.i(TOGRI)}>{TOGRI[0]}</button><button class="secondary" type="button" data-xato="0"{s.i(NOTOGRI)}>{NOTOGRI[0]}</button></div><div class="fbk" aria-live="polite" data-right="{r["xato"][1]}" {s.a(data_why=r["xato"][2])} hidden></div>',
               s.sub(r["yangi"])]
        body = "".join(f'<div class="step-pane" role="tabpanel" id="{rid}-p{i}" aria-labelledby="{rid}-t{i}"{" hidden" if i else ""}>{x}</div>' for i, x in enumerate(pan))
        return (f'<div class="reja" id="{rid}" data-rid="{rid}" data-tx="{r["tx"][2]}" {s.a(data_txe=r["tx"][3])}><h3{s.v(r["nom"])}><span class="rid">{rid}</span><span{s.i(r["nom"])}>{T(r["nom"])[0]}</span></h3>'
                f'<div class="band3d" data-src="{model}#{r["sahna"]}" {s.a(data_t=r["nom"])}><button class="secondary" type="button"{s.i(BAND3D)}>{BAND3D[0]}</button></div>'
                f'<div class="steps7" role="tablist" {s.a(aria_label=QADAMLAR)}>{tabs}</div>{body}<div class="step-nav"><button class="secondary" type="button" data-step="-1"{s.i(OLD)}>{OLD[0]}</button><button class="primary" type="button" data-step="1"{s.i(KEY)}>{KEY[0]}</button></div></div>')

    def sub(s, q):
        """bitta javobli topshiriq: q = {savol, ans:[[son, birlik]], tol, yechim}"""
        ub = lambda u: tuple(u) if isinstance(u, (tuple, list)) else (u, RU_U.get(u, u), EN_U.get(u, u)) if u else ""  # birlik uch tilda
        ans = [[v, ub(u)] for v, u in q["ans"]]
        inp = "".join(f'<input type="text" inputmode="decimal" autocomplete="off" {s.a(aria_label=JAVOB, placeholder=(f"son va birlik: … {u[0]}" if u else "son", f"число и единица: … {u[1]}" if u else "число", f"number and unit: … {u[2]}" if u else "number"))}>' for _, u in ans)
        return f"<div class=\"sub\" data-ans='{json.dumps(ans, ensure_ascii=False)}' data-tol=\"{q.get('tol', .02)}\">{s.p(q['savol'])}<div class=\"ans-row\">{inp}<button class=\"primary\" type=\"button\" data-check-ans=\"\"{s.i(TEKSHIR)}>{TEKSHIR[0]}</button></div><div class=\"fbk\" aria-live=\"polite\" hidden></div><details class=\"sol\"><summary{s.i(YECHIM)}>{YECHIM[0]}</summary>{s.p(q['yechim'])}</details></div>"

    # ---------------- test ----------------
    def test(s, tid, qs):
        o = f'<div class="quiz" data-tid="{tid}">'
        for n, (dar, sav, opts, a, why) in enumerate(qs):
            L = "ABCD"
            os_ = [tuple(f"{L[j]}) {x}" for x in T(op)) for j, op in enumerate(opts)]
            q = tuple(f"{n + 1}. {x}" for x in T(sav))
            fb = tuple(f"{w} <b>{L[a]}</b>. {x}" for w, x in zip(("To‘g‘ri javob:", "Верный ответ:", "Correct answer:"), T(why)))
            o += f'<div class="q" data-a="{a}"><div{s.v(q, *os_)}><p><span{s.i(q)}>{q[0]}</span> <span class="lvl"{s.i(dar)}>{dar[0]}</span></p>' + "".join(f'<label><input type="radio" name="{tid.lower()}-q-{n}" value="{j}"> <span{s.i(x)}>{x[0]}</span></label>' for j, x in enumerate(os_)) + f'</div><div class="fb">{s.p(fb)}</div></div>'
        return o + f'<div class="actions"><button class="primary" type="button" data-check=""{s.i(TEKSHIR)}>{TEKSHIR[0]}</button><button class="secondary" type="button" data-reset-quiz=""{s.i(QAYTA)}>{QAYTA[0]}</button></div><div class="quiz-result" aria-live="polite"></div></div>'

    # ---------------- masala kartasi ----------------
    def karta(s, m, model):
        """m: {id, chips:[T], shart:T, foto?, band:[{q, y|ochiq, yech:[T]}], s, P, h, pm?}"""
        L = "abcd"
        o = f'<article class="mcard" id="{m["id"]}" data-id="{m["id"]}"><div class="mh"><b translate="no">{m["id"]}</b>' + "".join(f'<span class="chip{" " + c if c else ""}"{s.i(t)}>{T(t)[0]}</span>' for t, c in m["chips"]) + f'</div>{s.e("p", m["shart"], "class=\"cond\"")}{m.get("rasm", "")}<div class="ans-row"><button class="secondary" type="button" data-y3d="" translate="no">🔊 <span>Ovozli shartni tinglash (3D)</span></button></div><div class="y3d" data-src="{model}" hidden></div>'
        for n, b in enumerate(m["band"]):
            q = tuple((f"<b>{L[n]})</b> " if len(m["band"]) > 1 else "") + x for x in T(b["q"]))
            yech = s.p(*b["yech"])
            if "y" in b:
                y = html.escape(json.dumps(b["y"], ensure_ascii=False, separators=(",", ":")), quote=False).replace("'", "&#39;")
                o += f"<div class=\"ysub\">{s.p(q)}<div data-key=\"m:{m['id']}:{n}\" data-y='{y}'></div><details class=\"sol\"><summary{s.i(USUL)}>{USUL[0]}</summary>{yech}</details></div>"
            elif "ans" in b:
                o += s.sub(dict(savol=q, ans=b["ans"], tol=b.get("tol", .02), yechim=T(*b["yech"][0])))
            else:
                o += f'<div class="sub" data-model="1">{s.p(q)}<textarea class="mtext" rows="3" {s.a(aria_label=JAVOBINGIZ)}></textarea><details class="sol"><summary{s.i(NAMUNA)}>{NAMUNA[0]}</summary>{yech}<div class="ans-row"><button class="secondary" type="button" data-self="ok"{s.i(MOS)}>{MOS[0]}</button><button class="secondary" type="button" data-self="re"{s.i(QAYTAO)}>{QAYTAO[0]}</button></div></details></div>'
        return o + "</article>"

    # ---------------- butun sahifa ----------------
    def html(s, title, desc, body, skript, extra_head=""):
        k = T(title)
        full = tuple(f"{x} | {y}" for x, y in zip(k, BREND_T))
        o = f'''<!DOCTYPE html>
<html lang="uz-Latn">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title{s.i(full)}>{full[0]}</title>
<meta name="description" {s.a(content=desc)}>
<meta name="author" content="Meliqo‘ziyev D.J."><meta name="robots" content="noindex">
<link rel="icon" type="image/svg+xml" href="img/favicon.svg">
<script>{BOSH_JS}</script><style>html.i18n-wait body{{visibility:hidden}}</style>
<script src="js/alifbo.js?v={V}"></script>
<link rel="stylesheet" href="vendor/fonts/fonts.css?v={V}">
<link rel="stylesheet" href="css/styles.css?v={V}">
<link rel="stylesheet" href="css/darslik.css?v={V}"><link rel="stylesheet" href="css/v3.css?v={V}"><link rel="stylesheet" href="css/astro.css?v={V}">
<link rel="stylesheet" href="vendor/katex/katex.min.css">
<script defer src="vendor/katex/katex.min.js"></script><script defer src="vendor/katex/contrib/auto-render.min.js"></script>{extra_head}
</head>
<body>
{s.e("a", OTISH, 'class="skip-link" href="#main"', v=False)}
<header class="site-header"><div class="container navbar"><a class="brand" href="index.html"><span class="brand-mark">{LOGO}</span><span class="brand-txt"><b{s.i(BREND)}>{BREND[0]}</b><small{s.i(SHIOR)}>{SHIOR[0]}</small></span></a><div class="hdr-tools notranslate" translate="no"><div class="lang-switch" role="group" aria-label="Til / Язык / Language"><button type="button" data-lang="uz">UZ</button><button type="button" data-lang="ru">RU</button><button type="button" data-lang="en">EN</button></div><span class="hdr-sep" aria-hidden="true"></span><button class="icon-btn theme-btn" type="button" {s.a(aria_label=KUNTUN, title=KUNTUN)}>{OYQ}</button></div><button class="menu-toggle" type="button" aria-expanded="false" {s.a(aria_label=MENYU)}>☰</button></div><div class="nav-row"><div class="container"><nav class="nav-links" {s.a(aria_label=NAV)}>{s.e("a", MAVZULAR, 'href="index.html#mavzular"', v=False)}{s.e("a", FORMULALAR, 'href="formulalar.html"', v=False)}{s.e("a", LUGAT, 'href="glossariy.html"', v=False)}{s.e("a", HAQIDA, 'href="index.html#haqida"', v=False)}</nav></div></div></header>
<main id="main">{body}</main><footer class="footer"><div class="container"><span{s.i(FUT)}>{FUT[0]}</span> <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/" rel="license noopener" target="_blank">CC BY-NC-SA 4.0</a></div></footer>
{skript}</body></html>
'''
        return html_to_new(o)

    def yoz(s, h):
        """HTML + i18n lug‘atlari"""
        with open(os.path.join(ROOT, s.nom + ".html"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(h)
        for j, l in enumerate(LANGS):
            if l == "uz":
                continue
            with open(os.path.join(ROOT, "i18n", f"{s.nom}.{l}.json"), "w", encoding="utf-8", newline="\n") as fh:
                json.dump({k: t[j] for k, t in sorted(s.dic.items())}, fh, ensure_ascii=False, indent=0)
                fh.write("\n")


def hero(s, crumbs, eyebrow, h1, lead, chips):
    c = f'<a href="index.html"{s.i(BOSH)}>{BOSH[0]}</a>' + "".join(" / " + (f'<a href="{u}"{s.i(t)}>{T(t)[0]}</a>' if u else f"<span{s.i(t)}>{T(t)[0]}</span>") for t, u in crumbs)
    return (f'<section class="page-hero"><div class="container"><div class="hero-tools"><button class="voice-btn" type="button" data-f7-listen="">{SPK}<span>Tinglash</span></button></div><nav class="crumbs" {s.a(aria_label=YOL)}>{c}</nav>'
            f'<div class="eyebrow" style="margin-top:1rem"{s.i(eyebrow)}>{T(eyebrow)[0]}</div>{s.e("h1", h1)}{s.e("p", lead, "class=\"lead\"")}<div class="chips">' + "".join(f'<span class="chip {c}"{s.i(t)}>{T(t)[0]}</span>' for t, c in chips) + "</div></div></section>")


def uchlik(s, n, joriy):
    o = f'<nav class="uch" {s.a(aria_label=UCH)}><div class="container">'
    for i, (f, t) in enumerate((("mavzu", ("Mavzu bayoni", "Изложение темы", "Lesson")), ("mashq", ("Mashq daftari", "Рабочая тетрадь", "Workbook")), ("masala", ("Masalalar daftari", "Тетрадь задач", "Problem book")))):
        o += f'<a href="{f}-{n}.html"{" aria-current=\"page\"" if f == joriy else ""}><b>{i + 1}</b> <span{s.i(t)}>{t[0]}</span></a>'
    return o + "</div></nav>"


def hujjat(s, bolimlar, oxiri=""):
    """[(id, sarlavha, ichi)] → yon mundarija + bo‘limlar"""
    toc = "".join(f'<li><a href="#{i}"{s.i(b)}>{T(b)[0]}</a></li>' for i, b, _ in bolimlar)
    return f'<div class="container doc-layout"><aside class="toc" {s.a(aria_label=SAHM)}><h2{s.i(MUND)}>{MUND[0]}</h2><ol class="raqam">{toc}</ol></aside><div class="doc">' + "".join(s.bolim(i, n + 1, b, x) for n, (i, b, x) in enumerate(bolimlar)) + oxiri + "</div></div>"


def pager(s, old, key):
    def c(u, bel, t, cls):
        return f'<a class="card{cls}" href="{u}"><span class="badge"{s.i(bel)}>{bel[0]}</span><h3{s.i(t)}>{T(t)[0]}</h3></a>'
    return f'<nav class="pager" {s.a(aria_label=SAHLAR)}>{c(old[0], ("← Oldingi", "← Назад", "← Previous"), old[1], "")}{c(key[0], ("Keyingi →", "Далее →", "Next →"), key[1], " next")}</nav>'


SKRIPT = f'<script defer src="js/f7.js?v={V}"></script><script defer src="js/dars.js?v={V}"></script><script defer src="js/app.js?v={V}"></script><script defer src="js/astro.js?v={V}"></script>'
SKRIPT_Y = SKRIPT + f'<script defer src="js/yechim.js?v={V}"></script>'

# ---------------- umumiy matnlar ----------------
RU_U = {"K": "К", "J": "Дж", "m/s": "м/с", "h": "ч", "min": "мин", "km/s": "км/с", "a.b.": "а.е.", "kg": "кг", "kun": "дней", "m": "м", "cm": "см", "mm": "мм", "km": "км", "sutka": "сут", "yil": "лет", "s": "с"}
EN_U = {"a.b.": "AU", "kun": "days", "sutka": "days", "yil": "years"}
BREND_T = ("Astronomiya 11", "Астрономия 11", "Astronomy 11")
BREND = ("ASTRONOMIYA · 11-SINF", "АСТРОНОМИЯ · 11 КЛАСС", "ASTRONOMY · GRADE 11")
SHIOR = ("Kuzat, o‘lcha, dalil bilan tushuntir · interaktiv 3D darslik", "Наблюдай, измеряй, доказывай · интерактивный 3D-учебник", "Observe, measure, explain with evidence · interactive 3D textbook")
OTISH = ("Asosiy mazmunga o‘tish", "Перейти к основному содержанию", "Skip to main content")
KUNTUN = ("Kun va tun rejimini almashtirish", "Переключить дневной и ночной режим", "Switch between day and night mode")
MENYU = ("Menyuni ochish", "Открыть меню", "Open the menu")
NAV = ("Asosiy navigatsiya", "Основная навигация", "Main navigation")
MAVZULAR = ("Mavzular", "Темы", "Topics")
FORMULALAR = ("Formulalar", "Формулы", "Formulas")
LUGAT = ("Lug‘at", "Словарь", "Glossary")
MUALLIF = ("Muallif", "Автор", "Author")
HAQIDA = ("Darslik haqida", "Об учебнике", "About the textbook")
FUT = ("Astronomiya 11, interaktiv elektron darslik (ishchi nashr) · © 2026 · Muallif: Meliqo‘ziyev D.J. · Litsenziya:", "Астрономия 11, интерактивный электронный учебник (рабочее издание) · © 2026 · Автор: Меликузиев Д. Ж. · Лицензия:", "Astronomy 11, an interactive electronic textbook (working edition) · © 2026 · Author: Meliqo‘ziyev D.J. · Licence:")
BOSH = ("Bosh sahifa", "Главная", "Home")
YOL = ("Yo‘l", "Путь", "Breadcrumbs")
UCH = ("Mavzu sahifalari", "Страницы темы", "Pages of this topic")
SAHM = ("Sahifa mundarijasi", "Содержание страницы", "Contents of the page")
SAHLAR = ("Sahifalar", "Страницы", "Pages")
MUND = ("Mundarija", "Содержание", "Contents")
OYNA = ("To‘liq oynada ochish ↗", "Открыть в отдельном окне ↗", "Open in a full window ↗")
QADAM = [("1. Qiziqtir", "1. Вопрос", "1. Wonder"), ("2. Taxmin qil", "2. Предположи", "2. Predict"), ("3. Bajar", "3. Выполни", "3. Do"), ("4. Kuzat", "4. Наблюдай", "4. Observe"), ("5. Tushuntir", "5. Объясни", "5. Explain"), ("6. Xatoni tekshir", "6. Проверь ошибку", "6. Check a mistake"), ("7. Yangi vaziyatda qo‘lla", "7. Примени в новой ситуации", "7. Apply it elsewhere")]
QADAMLAR = ("O‘rganish qadamlari", "Шаги изучения", "Learning steps")
TX_SAQLA = ("Taxminimni saqlash", "Сохранить предположение", "Save my prediction")
KLAV = ("3D modelni sichqoncha yoki barmoq bilan aylantiring. Slayder va tugmalar klaviaturadan ham boshqariladi.", "Вращайте 3D-модель мышью или пальцем. Ползунками и кнопками можно управлять и с клавиатуры.", "Rotate the 3D model with the mouse or a finger. The sliders and buttons also work from the keyboard.")
KUZ = [("Kuzatuvim", "Моё наблюдение", "My observation"), ("Kuzatganingizni qisqa yozing", "Кратко запишите, что вы наблюдали", "Briefly write what you observed")]
FIKR = ("Fikr:", "Утверждение:", "Statement:")
TOGRI, NOTOGRI = ("To‘g‘ri", "Верно", "True"), ("Noto‘g‘ri", "Неверно", "False")
OLD, KEY = ("← Oldingi qadam", "← Предыдущий шаг", "← Previous step"), ("Keyingi qadam →", "Следующий шаг →", "Next step →")
BAND3D = ("▶ Shu bandning 3D sahnasini ochish", "▶ Открыть 3D-сцену этого пункта", "▶ Open the 3D scene for this part")
JAVOB, JAVOBINGIZ = ("Javob", "Ответ", "Answer"), ("Javobingiz", "Ваш ответ", "Your answer")
TEKSHIR, QAYTA = ("Tekshirish", "Проверить", "Check"), ("Qayta boshlash", "Начать заново", "Start again")
YECHIM, USUL = ("Yechim", "Решение", "Solution"), ("Yechish usuli", "Способ решения", "Method")
NAMUNA = ("Namuna javob bilan solishtirish", "Сравнить с образцом ответа", "Compare with a sample answer")
MOS, QAYTAO = ("Javobim mos", "Мой ответ совпадает", "My answer matches"), ("Qayta o‘ylab ko‘raman", "Подумаю ещё раз", "I will think again")
SPK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 5 6 9H2v6h4l5 4V5z"/><path d="M15.5 8.5a5 5 0 0 1 0 7M19 5a10 10 0 0 1 0 14"/></svg>'
OYQ = '<svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg><svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4.5"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
LOGO = '<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" aria-hidden="true"><circle cx="24" cy="24" r="8"/><ellipse cx="24" cy="24" rx="21" ry="7.5" transform="rotate(-24 24 24)"/><circle cx="41" cy="12" r="2.4" fill="currentColor" stroke="none"/></svg>'
BOSH_JS = "(function(){var d=document.documentElement,l=null,m=null;try{d.dataset.theme=localStorage.getItem('yaf-theme')||'light';}catch(e){d.dataset.theme='light';}try{m=location.search.match(/[?&]lang=(uz|ru|en)\\b/);l=m?m[1]:localStorage.getItem('f7-lang');if(m)localStorage.setItem('f7-lang',l);}catch(e){}if(l==='ru'||l==='en'){d.dataset.lang=l;d.lang=l;d.classList.add('i18n-wait');}else d.dataset.lang='uz';})();"
