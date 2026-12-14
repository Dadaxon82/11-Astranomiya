"""11-sinf Astronomiya elektron darsligi sahifalarini generatsiya qilish:  python gen/build.py .
Dizayn va tuzilma: «Umumiy fizika» interaktiv darsligi (github.com/Dadaxon82/Umumiy-fizika) asosida."""
import os, sys, re
sys.path.insert(0, os.path.dirname(__file__))
from common import *
from mavzular import L as LECT, MODULES
from labs import B as LABS
from alifbo import html_to_new

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
NL = len(LECT)
BASE = "/11-Astranomiya/"  # GitHub Pages loyiha manzili (404.html uchun)

KIND = {"kuzatish": "Osmonni kuzatish", "tajriba": "Tajriba", "virtual": "Virtual (kompyuter) laboratoriya"}

# Xalqaro o'quv dasturlari: modullarning qaysi dasturlar mavzulariga mos kelishi (standartlar.html)
STD = {
    "IB": ("IB Diploma Programme Physics (2025 dan)", "E.5 «Fusion and stars» va gravitatsiya maydonlari, Doppler effekti bo‘limlari"),
    "CAIE": ("Cambridge International AS & A Level Physics (9702)", "«Astronomy and cosmology» bo‘limi: yorqinlik, Vin qonuni, qizilga siljish, Xabbl qonuni"),
    "EDX": ("Pearson Edexcel GCSE Astronomy (1AS0)", "Osmon sferasi, Yer–Oy–Quyosh tizimi, kuzatish usullari, yulduzlar evolyutsiyasi, kosmologiya"),
    "NGSS1": ("NGSS HS-ESS1-1", "Quyoshning yadro sintezi va hayot davomiyligi"),
    "NGSS2": ("NGSS HS-ESS1-2", "Katta portlash nazariyasi dalillari (spektrlar, relikt nurlanish, elementlar tarkibi)"),
    "NGSS3": ("NGSS HS-ESS1-3", "Yulduzlarda elementlarning hosil bo‘lishi"),
    "NGSS4": ("NGSS HS-ESS1-4", "Orbital harakatni matematik ifodalash (Kepler va Nyuton qonunlari)"),
    "OAE": ("IAU Office of Astronomy for Education", "Kuzatishga asoslangan ta’lim, osmonni o‘quvchining o‘zi kuzatishi, astronomiya madaniy merosi"),
}


def write(name, html):
    html = html_to_new(html)
    path = os.path.join(OUT, name)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)


def strip_tags(s):
    return re.sub(r"<[^>]+>", "", s)


def todo(what):
    """Hali yozilmagan bo'lim uchun belgi (skelet)."""
    return f'<div class="callout info"><b>Tayyorlanmoqda</b>{what}</div>'


def pager(prev, nxt):
    p = card_link(prev[0], "← Oldingi", prev[1], "") if prev else "<span></span>"
    n = card_link(nxt[0], "Keyingi →", nxt[1], "").replace('class="card"', 'class="card next"') if nxt else "<span></span>"
    return f'<nav class="pager" aria-label="Sahifalar">{p}{n}</nav>'


def mod_of(n):
    for m in MODULES:
        if m[2] <= n <= m[3]:
            return m


def lit_html(keys=("openstax", "bennett", "chaisson", "vorontsov", "iau")):
    return ul([LIT[k] for k in keys]) + '<p class="muted" style="font-size:.85rem">OpenStax «Astronomy 2e» darsligi internetda bepul. Raqamli qiymatlar NASA, ESA va IAU ma’lumotlari bilan solishtirib tekshiriladi.</p>'


# ---------------- Mavzu sahifalari ----------------
def lecture_page(L):
    n = L["n"]
    labs = [b for b in LABS if b["lec"] == n]
    toc = [("maqsad", "Maqsad va natijalar"), ("reja", "Reja va tayanch tushunchalar"), ("nazariya", "Nazariy qism"), ("misol", "Ishlangan misollar"), ("model", "Interaktiv model"),
           ("kuzatish", "Osmonni kuzatish"), ("xatolar", "Tipik xato tushunchalar"), ("test", "Nazorat testi"), ("adabiyot", "Adabiyotlar"), ("oqituvchi", "O‘qituvchi uchun")]
    terms = "".join(f'<span class="chip c">{t}</span>' for t in L["terms"])
    rel = ("<h3>Bog‘liq laboratoriya ishlari</h3>" + ul([f'<a href="lab{b["n"]}.html">{b["n"]}-laboratoriya ishi. {b["title"]}</a>' for b in labs])) if labs else ""
    S = [
        sec("maqsad", 1, "Maqsad va kutilayotgan natijalar", f'<p>{L["goal"]}</p>{todo("O‘quvchi erishadigan natijalar (bilish, tushunish, qo‘llash) ro‘yxati.")}'),
        sec("reja", 2, "Reja va tayanch tushunchalar", f'{ul(L["plan"], True)}<h3>Tayanch tushunchalar</h3><div class="chips">{terms}</div>'),
        sec("nazariya", 3, "Nazariy qism", "".join(f"<h3>{n}.{k+1}. {h}</h3>" for k, h in enumerate(L["plan"])) + todo("Har bir reja bandi bo‘yicha matn, rasmlar va formulalar (KaTeX).")),
        sec("misol", 4, "Ishlangan misollar", todo("Yechimi bilan 2 ta masala va mustaqil yechish uchun masalalar.")),
        sec("model", 5, "Interaktiv model", todo("Brauzerda ishlaydigan interaktiv yoki 3D model, ovozli namoyish va model bilan topshiriqlar.")),
        sec("kuzatish", 6, "Osmonni kuzatish topshirig‘i", todo("Yalang‘och ko‘z, durbin yoki Stellarium bilan bajariladigan kuzatish topshirig‘i.") + rel),
        sec("xatolar", 7, "Tipik xato tushunchalar", todo("«Noto‘g‘ri tasavvur — to‘g‘ri tushuncha» jadvali.")),
        sec("test", 8, "Nazorat testi (o‘z-o‘zini tekshirish)", todo("10 savolli test: javobni tekshirish va izoh bilan.")),
        sec("adabiyot", 9, "Adabiyotlar", lit_html()),
        f'<section class="doc-sec teacher-note" id="oqituvchi"><h2>O‘qituvchi uchun: 45 daqiqalik dars rejasi</h2>{table(["Vaqt", "Bosqich", "Faoliyat"], [["0–5", "Kirish", "Muammoli savol, oldingi mavzu bilan bog‘lash"], ["5–20", "Nazariya", "3-bo‘lim: asosiy tushunchalar va qonunlar"], ["20–30", "Model", "5-bo‘lim: modelni proyektorda namoyish qilish; o‘quvchilar avval natijani bashorat qiladi"], ["30–40", "Masala", "4-bo‘lim: juftlikda yechish"], ["40–45", "Yakun", "Testdan 3–4 savol, uyga kuzatish topshirig‘i"]])}</section>',
    ]
    prev = (f"mavzu{n-1}.html", f"{n-1}-mavzu") if n > 1 else ("annotatsiya.html", "Darslik haqida")
    nxt = (f"mavzu{n+1}.html", f"{n+1}-mavzu") if n < NL else ("laboratoriya.html", "Laboratoriya ishlariga kirish")
    r, mname = mod_of(n)[:2]
    chips = [("c", f"{n}-mavzu"), ("", "1 dars soati"), ("v", f"{r}. {mname}")]
    body = (head(f"{n}-mavzu: {strip_tags(L['short'])}", L["goal"][:160]) + header("index.html#mavzular") + '<main id="main">'
            + hero([("index.html", "Bosh sahifa"), ("index.html#mavzular", "Mavzular"), ("", f"{n}-mavzu")], f"{n}-mavzu · {r} modul", L["title"], "", chips, read="maqsad,reja,nazariya")
            + doc(toc, S, pager(prev, nxt)) + "</main>" + footer())
    write(f"mavzu{n}.html", body)


# ---------------- Laboratoriya sahifalari ----------------
SAFETY = {
    "kuzatish": ["Quyoshga hech qachon yalang‘och ko‘z, durbin yoki teleskop orqali qaramang — faqat proyeksiya usuli yoki maxsus sertifikatlangan filtr bilan.", "Kechki kuzatishga kattalar hamrohligida, yoritilgan va xavfsiz joyda chiqing.", "Issiq kiying; kuzatish joyini kunduzi oldindan tanlang."],
    "tajriba": ["Linzalarni chetidan ushlang, sirtiga barmoq tekkizmang.", "Linza yoki teleskop orqali Quyoshga qaramang — ko‘zni bir zumda shikastlaydi.", "Shisha detallar singanda o‘qituvchiga xabar bering, siniqlarni qo‘l bilan yig‘mang."],
    "virtual": ["Kompyuterda ishlaganda har 20–30 daqiqada ko‘zga dam bering.", "Ma’lumotlarni rasmiy manbalardan (NASA, ESA, IAU) oling va manbani hisobotda ko‘rsating.", "Natijalarni faylga saqlang va hisobotga ilova qiling."],
}


def lab_page(b):
    n, lec = b["n"], b["lec"]
    toc = [("maqsad", "Ishning maqsadi"), ("jihoz", "Asbob va jihozlar"), ("nazariy", "Nazariy asos"), ("tartib", "Bajarish tartibi"), ("jadval", "O‘lchash jadvali"),
           ("hisob", "Hisoblash va xatolik"), ("model", "Interaktiv model"), ("savollar", "Nazorat savollari"), ("xavfsizlik", "Xavfsizlik"), ("baho", "Hisobot")]
    S = [
        sec("maqsad", 1, "Ishning maqsadi", f'<p>{b["goal"]}</p><p class="muted">Nazariy asos: <a href="mavzu{lec}.html">{lec}-mavzu. {LECT[lec-1]["title"]}</a>. Ish turi: {KIND[b["kind"]]}.</p>'),
        sec("jihoz", 2, "Asbob va jihozlar", ul(b["equip"])),
        sec("nazariy", 3, "Nazariy asos", todo("Ish uchun zarur formulalar va qisqa nazariya.")),
        sec("tartib", 4, "Ishni bajarish tartibi", todo("Qadam-baqadam bajarish tartibi.")),
        sec("jadval", 5, "O‘lchash natijalari jadvali", todo("Namunaviy o‘lchash jadvali.")),
        sec("hisob", 6, "Natijalarni hisoblash va xatolikni baholash", todo("Hisoblash formulalari, xatolikni baholash va Python (Google Colab) kodi.")),
        sec("model", 7, "Interaktiv model", todo("Tayyorgarlik va natijani tekshirish uchun virtual model.")),
        sec("savollar", 8, "Nazorat savollari", todo("5–6 ta nazorat savoli.")),
        sec("xavfsizlik", 9, "Xavfsizlik texnikasi", ul(SAFETY[b["kind"]])),
        sec("baho", 10, "Hisobot tarkibi", ul(["Ish nomi, maqsadi, asbob va jihozlar", "Kuzatish yoki o‘lchash sharoiti (sana, vaqt, joy, ob-havo)", "O‘lchash natijalari jadvali (birliklari bilan)", "Hisoblash va xatolik; natija \\(x=\\bar x\\pm\\Delta x\\) ko‘rinishida", "Xulosa: natijani ma’lumotnomadagi qiymat bilan taqqoslash"], True)),
    ]
    i = LABS.index(b)
    prev = (f"lab{LABS[i-1]['n']}.html", f"{LABS[i-1]['n']}-laboratoriya") if i > 0 else ("laboratoriya.html", "Laboratoriyaga kirish")
    nxt = (f"lab{LABS[i+1]['n']}.html", f"{LABS[i+1]['n']}-laboratoriya") if i < len(LABS) - 1 else ("standartlar.html", "Xalqaro standartlar")
    chips = [("c", f"L{n}"), ("v", KIND[b["kind"]]), ("a", f"{lec}-mavzu")]
    body = (head(f"{n}-laboratoriya ishi: {b['title']}", b["goal"][:160]) + header("index.html#laboratoriya") + '<main id="main">'
            + hero([("index.html", "Bosh sahifa"), ("index.html#laboratoriya", "Laboratoriya"), ("", f"L{n}")], f"{n}-laboratoriya ishi", b["title"], "", chips, read="maqsad,jihoz")
            + doc(toc, S, pager(prev, nxt)) + "</main>" + footer())
    write(f"lab{n}.html", body)


def lab_intro_page():
    S = [
        sec("tartib", 1, "Laboratoriya ishlarining turlari", ul([f"<b>{v}</b> — " + {"kuzatish": "osmonni yalang‘och ko‘z, durbin yoki teleskop bilan kuzatish (maktab hovlisida yoki uyda).", "tajriba": "sinfda asbob yig‘ib, o‘lchash bajariladi.", "virtual": "Stellarium, kosmik teleskoplarning ochiq ma’lumotlari va Python yordamida haqiqiy astronomik ma’lumotlarni tahlil qilish."}[k] for k, v in KIND.items()])),
        sec("xatolik", 2, "O‘lchash xatoliklari va natijani yozish", todo("Absolyut va nisbiy xatolik, o‘rtacha qiymat, natijani \\(x=\\bar x\\pm\\Delta x\\) ko‘rinishida yozish, grafik qurish.")),
        sec("xavfsizlik", 3, "Xavfsizlik qoidalari", ul(SAFETY["kuzatish"] + SAFETY["tajriba"][:1])),
        sec("vositalar", 4, "Dasturiy vositalar", ul(['<a href="https://stellarium.org" target="_blank" rel="noopener">Stellarium</a> — bepul planetariy dasturi (kompyuter, telefon, brauzer)', '<a href="https://colab.research.google.com" target="_blank" rel="noopener">Google Colab</a> — brauzerda Python', '<a href="https://sdo.gsfc.nasa.gov/data/" target="_blank" rel="noopener">NASA SDO</a> — Quyoshning kundalik tasvirlari'])),
    ]
    toc = [("tartib", "Ish turlari"), ("xatolik", "Xatoliklar"), ("xavfsizlik", "Xavfsizlik"), ("vositalar", "Vositalar")]
    body = (head("Laboratoriya ishlariga kirish", "Astronomik kuzatish va o‘lchashlar, xatoliklar, xavfsizlik va dasturiy vositalar") + header("index.html#laboratoriya") + '<main id="main">'
            + hero([("index.html", "Bosh sahifa"), ("index.html#laboratoriya", "Laboratoriya"), ("", "Kirish")], "Laboratoriya praktikumi", "Laboratoriya ishlariga kirish", "Kuzatish, tajriba va virtual laboratoriya ishlarini bajarish qoidalari.", [])
            + doc(toc, S, pager(("mavzu30.html", "30-mavzu"), ("lab1.html", "1-laboratoriya"))) + "</main>" + footer())
    write("laboratoriya.html", body)


# ---------------- Darslik haqida va standartlar ----------------
def annot_page():
    rows = [[f"{r}. {name}", f"{a}–{z}", str(z - a + 1)] for r, name, a, z, _ in MODULES]
    S = [
        sec("annotatsiya", 1, "Annotatsiya", '<p>«Astronomiya» elektron darsligi umumta’lim maktablarining 11-sinf o‘quvchilari uchun mo‘ljallangan. Darslik O‘zbekiston Respublikasi umumiy o‘rta ta’lim davlat standarti hamda xalqaro o‘quv dasturlari (IB, Cambridge, Pearson Edexcel, NGSS) va Xalqaro astronomiya ittifoqining (IAU) ta’lim bo‘yicha tavsiyalari asosida tuzilmoqda.</p><p>Har bir mavzu: maqsad va natijalar, nazariya, ishlangan misollar, interaktiv model, osmonni kuzatish topshirig‘i, tipik xato tushunchalar va o‘z-o‘zini tekshirish testidan iborat. Matnni ovozli tinglash mumkin.</p>'),
        sec("tuzilma", 2, "Darslik tuzilmasi", table(["Modul", "Mavzular", "Soni"], rows) + f'<p>Jami: {NL} ta mavzu va {len(LABS)} ta laboratoriya ishi.</p>'),
        sec("natijalar", 3, "Ta’lim natijalari", ul(["Osmon sferasida yo‘nalish topish, yulduz xaritasi va Stellarium bilan ishlash", "Kepler va Nyuton qonunlari asosida osmon jismlari harakatini tushuntirish va hisoblash", "Nurlanish va spektrlar orqali osmon jismlarining fizik tavsiflarini aniqlash", "Quyosh tizimi, yulduzlar va galaktikalar tuzilishi va evolyutsiyasini tushuntirish", "Koinotning kengayishi va kelib chiqishi haqidagi ilmiy dalillarni baholash", "Kuzatish va ochiq ma’lumotlar bilan ishlash, natijani xatolik bilan taqdim etish"], True)),
    ]
    toc = [("annotatsiya", "Annotatsiya"), ("tuzilma", "Tuzilma"), ("natijalar", "Ta’lim natijalari")]
    body = (head("Darslik haqida", "11-sinf Astronomiya elektron darsligi: annotatsiya, tuzilma va ta’lim natijalari") + header("annotatsiya.html") + '<main id="main">'
            + hero([("index.html", "Bosh sahifa"), ("", "Darslik haqida")], "Kirish", "Darslik haqida", "", [])
            + doc(toc, S, pager(None, ("mavzu1.html", "1-mavzu"))) + "</main>" + footer())
    write("annotatsiya.html", body)


def std_page():
    rows = [[f"<b>{r}. {name}</b><br><span class=\"muted\">{a}–{z}-mavzular</span>", "<br>".join(f'<span lang="en">{STD[k][0]}</span>' for k in keys)] for r, name, a, z, keys in MODULES]
    defs = [[f'<span lang="en">{v[0]}</span>', v[1]] for v in STD.values()]
    S = [
        sec("moslik", 1, "Modullarning xalqaro dasturlarga mosligi", table(["Modul", "Mos keladigan xalqaro dasturlar"], rows)),
        sec("dasturlar", 2, "Xalqaro dasturlar va bo‘limlar", table(["Dastur", "Darslik bilan umumiy mazmun"], defs) + '<p class="muted" style="font-size:.85rem">Moslik mavzu darajasida ko‘rsatilgan; aniq o‘quv natijalari har bir mavzu sahifasida beriladi.</p>'),
    ]
    toc = [("moslik", "Modullar"), ("dasturlar", "Dasturlar")]
    body = (head("Xalqaro standartlar", "Darslik modullarining IB, Cambridge, Pearson Edexcel, NGSS va IAU OAE dasturlariga mosligi") + header("standartlar.html") + '<main id="main">'
            + hero([("index.html", "Bosh sahifa"), ("", "Xalqaro standartlar")], "Sifat", "Xalqaro talablarga muvofiqlik", "", [])
            + doc(toc, S) + "</main>" + footer())
    write("standartlar.html", body)


# ---------------- Bosh sahifa ----------------
_IC = '<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
FEAT_IC = {
    "lec": _IC + '<path d="M24 7 41 14.5 24 22 7 14.5Z"/><path d="M7 14.5V19L24 26.5 41 19v-4.5"/><path d="M7 23.5V28L24 35.5 41 28v-4.5"/><path d="M7 32.5V37L24 44.5 41 37v-4.5"/></svg>',
    "lab": _IC + '<path d="M8 34 30 20M27 14l8-4 3 6-8 4z"/><path d="M19 28l-5 14M19 28l5 14"/><circle cx="40" cy="38" r="1.4" fill="currentColor" stroke="none"/><circle cx="34" cy="43" r="1" fill="currentColor" stroke="none"/></svg>',
    "std": _IC + '<circle cx="24" cy="24" r="17"/><path d="M7 24h34M24 7c5 5 7 11 7 17s-2 12-7 17c-5-5-7-11-7-17s2-12 7-17z"/></svg>',
    "sky": _IC + '<path d="M24 6l3.4 10.6H38l-8.6 6.3 3.3 10.4L24 27l-8.7 6.3 3.3-10.4L10 16.6h10.6z"/><path d="M8 42h32"/></svg>',
}


def index_page():
    mods = ""
    for r, name, a, z, _ in MODULES:
        cards = "".join(card_link(f"mavzu{L['n']}.html", f"{L['n']}-mavzu", L["short"], L["goal"][:115].rstrip(".") + "…") for L in LECT if a <= L["n"] <= z)
        mods += f'<h3 class="mod-h" style="margin:1.6rem 0 .8rem">{r}. {name} <span class="muted" style="font-weight:500;font-size:.9rem">· {a}–{z}-mavzular</span></h3><div class="grid grid-3">{cards}</div>'
    lab_cards = card_link("laboratoriya.html", "Kirish", "Kuzatish, o‘lchash va xavfsizlik", "Laboratoriya ishlaridan oldin o‘qiladi: ish turlari, xatoliklar, Quyoshni kuzatish xavfsizligi.")
    lab_cards += "".join(card_link(f"lab{b['n']}.html", f"L{b['n']}", b["title"], f"{KIND[b['kind']]} · {b['lec']}-mavzu") for b in LABS)
    steps = [("1", "Savol", "Muammoli savol va kundalik kuzatish bilan boshlash."), ("2", "Nazariya", "Asosiy tushunchalar va qonunlar, formulalar va birliklar."), ("3", "Interaktiv model", "Brauzerdagi model va Stellarium: bashorat qiling, tekshiring."),
             ("4", "Masala", "Ishlangan misollar va tipik xatolar tahlili."), ("5", "Kuzatish", "Osmonni o‘zingiz kuzating yoki haqiqiy kosmik ma’lumotlarni tahlil qiling."), ("6", "Tekshiruv", "O‘z-o‘zini tekshirish testi va izohli javoblar.")]
    st = "".join(f'<article class="card"><span class="badge">QADAM {a}</span><h3>{b}</h3><p class="muted">{c}</p></article>' for a, b, c in steps)
    feats = [("lec", "#mavzular", "01", f"{NL} ta mavzu", f"{len(MODULES)} modul: osmon sferasidan kosmologiyagacha, ovozli o‘qish va test bilan."),
             ("lab", "#laboratoriya", "02", f"{len(LABS)} ta laboratoriya ishi", "Kuzatish, tajriba va haqiqiy ma’lumotlar bilan virtual laboratoriya."),
             ("sky", "#model", "03", "Kuzatishga asoslangan", "Har bir mavzuda osmonni kuzatish topshirig‘i va interaktiv model."),
             ("std", "standartlar.html", "04", "Xalqaro talablar", "IB, Cambridge, Pearson Edexcel, NGSS va IAU tavsiyalariga mos.")]
    fc = "".join(f'<a class="card feat" href="{h}"><span class="feat-ic">{FEAT_IC[i]}</span><div class="feat-head"><div class="feat-n">{n}</div><h3>{t}</h3></div><p>{d}</p></a>' for i, h, n, t, d in feats)
    html = head("Bosh sahifa", f"11-sinf Astronomiya — xalqaro talablar asosidagi interaktiv ovozli elektron darslik: {NL} mavzu, {len(LABS)} laboratoriya ishi.", body_cls="home") + header() + f"""<main id="main">
<section class="hero-lab"><div class="hero-photo" aria-hidden="true"><img src="img/hero-kosmos.svg" alt="" width="882" height="392" fetchpriority="high"></div><div class="container"><div class="eyebrow">Umumta’lim maktabi · 11-sinf · Astronomiya</div><h1>Osmonni kuzating, tushuning va Koinotni kashf eting.</h1></div></section>
<section class="intro"><div class="container"><p class="lead">Osmon sferasidan Katta portlashgacha — xalqaro o‘quv dasturlari asosidagi ochiq interaktiv elektron darslik: har bir mavzu ovozli o‘qiladi, formulalar so‘z bilan aytiladi, har bir qonunni brauzerdagi modelda va haqiqiy osmonda sinab ko‘rish mumkin.</p>
<div class="grid grid-4 feat-cards">{fc}</div></div></section>
<section id="darslik" class="section"><div class="container"><div class="section-head"><div class="eyebrow">Darslik haqida</div><h2>Annotatsiya va standartlar</h2></div><div class="grid grid-3">
{card_link("annotatsiya.html", "Kirish", "Annotatsiya va tuzilma", "Darslik maqsadi, modullar va ta’lim natijalari.")}
{card_link("standartlar.html", "Sifat", "Xalqaro talablarga muvofiqlik", "Modullarning IB, Cambridge, Pearson Edexcel, NGSS va IAU OAE dasturlariga mosligi.")}
{card_link("laboratoriya.html", "Laboratoriya", "Kuzatish va o‘lchash qoidalari", "Ish turlari, xatoliklar, xavfsizlik va dasturiy vositalar.")}
</div></div></section>
<section id="model" class="section"><div class="container"><div class="section-head"><div class="eyebrow">O‘quv modeli</div><h2>Har bir mavzu bo‘yicha olti qadam</h2><p class="muted">Nazariya, interaktiv model, masala va kuzatish bitta o‘quv sikliga birlashtirilgan.</p></div><div class="grid grid-3">{st}</div></div></section>
<section id="mavzular" class="section"><div class="container"><div class="section-head"><div class="eyebrow">Mavzular</div><h2>{NL} ta mavzu — {len(MODULES)} modul</h2><p class="muted">Har bir mavzu sahifasida “Tinglash” tugmasi bor: matn o‘zbekcha ovozda o‘qiladi.</p></div>{mods}</div></section>
<section id="laboratoriya" class="section"><div class="container"><div class="section-head"><div class="eyebrow">Laboratoriya va kuzatish ishlari</div><h2>{len(LABS)} ta laboratoriya ishi</h2><p class="muted">Har birida maqsad, jihozlar, bajarish tartibi, o‘lchash jadvali, hisoblash va nazorat savollari.</p></div><div class="grid grid-3">{lab_cards}</div></div></section>
<section id="ai-lab" class="section"><div class="container"><div class="section-head"><div class="eyebrow">Sun’iy intellekt bilan o‘rganish</div><h2>Prompt generatori</h2><p class="muted">Mavzu va rolni tanlang — tekshiruv qoidalari kiritilgan tayyor prompt hosil bo‘ladi.</p></div><div class="grid grid-2"><div class="card"><label class="control">Mavzu<select id="p-topic">{''.join(f'<option>{L["short"]}</option>' for L in LECT)}</select></label><label class="control" style="margin-top:.8rem">Daraja<select id="p-level"><option>Boshlang‘ich</option><option selected>O‘rta</option><option>Ilg‘or</option></select></label><label class="control" style="margin-top:.8rem">Rol<select id="p-role"><option value="student">o‘quvchi</option><option value="teacher">o‘qituvchi</option></select></label><button class="primary" id="gen-prompt" style="margin-top:1rem" type="button">Prompt yaratish</button></div><div class="card"><div class="prompt-box"><button class="secondary copy" type="button" data-copy="p-out">Nusxalash</button><pre id="p-out">Prompt shu yerda ko‘rinadi…</pre></div></div></div></div></section>
<section id="muallif" class="section"><div class="container"><div class="card author-card" style="grid-template-columns:260px minmax(0,1fr)"><img class="author-photo" src="img/muallif.webp" alt="{AUTHOR} — muallif surati" width="293" height="219" loading="lazy" style="aspect-ratio:auto;object-fit:contain"><div class="author-info"><div class="eyebrow">Muallif</div><h2>{AUTHOR}</h2><p class="author-role">Fizika va astronomiya kafedrasi v.v.b. dotsenti, PhD</p><p class="muted">Qo‘qon davlat universiteti, Fizika va astronomiya kafedrasi.</p></div></div></div></section>
</main>""" + footer()
    write("index.html", html)


def notfound():
    hash_fix = '''<script>document.querySelectorAll('a[href^="#"]').forEach(function(a){a.href=location.href.split('#')[0]+a.getAttribute('href');});</script>'''
    html = head("Sahifa topilmadi", "404").replace('<meta charset="UTF-8">', f'<meta charset="UTF-8"><base href="{BASE}">', 1) + header() + '<main id="main">' + hero([("index.html", "Bosh sahifa")], "404", "Sahifa topilmadi", "So‘ralgan sahifa mavjud emas yoki ko‘chirilgan. Bosh sahifaga qayting.", []) + "</main>" + hash_fix + footer()
    write("404.html", html)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    assert [L["n"] for L in LECT] == list(range(1, NL + 1)), "mavzular 1..N tartibida bo'lishi kerak"
    assert [m[2] for m in MODULES][0] == 1 and MODULES[-1][3] == NL and all(MODULES[i][3] + 1 == MODULES[i + 1][2] for i in range(len(MODULES) - 1)), "modullar mavzularni uzluksiz qoplashi kerak"
    assert all(1 <= b["lec"] <= NL and b["kind"] in KIND for b in LABS)
    assert all(k in STD for m in MODULES for k in m[4])
    for L in LECT:
        lecture_page(L)
    for b in LABS:
        lab_page(b)
    lab_intro_page(); index_page(); annot_page(); std_page(); notfound()
    print("OK:", NL, "mavzu,", len(LABS), "laboratoriya ishi ->", os.path.abspath(OUT))
