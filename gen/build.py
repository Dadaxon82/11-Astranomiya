"""«Astronomiya 11» — sahifalar generatori:  python3 gen/build.py site
Mazmun: gen/b1.py … b7.py; 3D sahnalar: site/js/sahna.js. Qolip: 7-Fizika elektron darsligi (github.com/Dadaxon82/7-Fizika)."""
import sys, os, re, json, random, zlib, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from alifbo import html_to_new, to_new
import extra, mashq
from test10 import QOSHIMCHA

OUT = sys.argv[1] if len(sys.argv) > 1 else "site"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOB_REJA = [(1, "Amaliy astronomiya asoslari", "1–6-mavzular, 3–31-betlar"), (2, "Quyosh sistemasining tuzilishi va osmon jismlarining harakati", "7–10-mavzular, 31–46-betlar"),
            (3, "Astrofizika va uning tadqiqot metodlari", "11–12-mavzular, 47–58-betlar"), (4, "Quyosh sistemasi jismlarining fizik tabiati", "13–19-mavzular, 59–101-betlar"),
            (5, "Yulduzlar", "20–24-mavzular, 102–120-betlar"), (6, "Koinotning tuzilishi va evolutsiyasi", "25–29-mavzular, 121–133-betlar"),
            (7, "Kosmonavtika elementlari", "30–40-mavzular, 134–168-betlar")]
BOBLAR = [importlib.import_module(f"b{i}") for i in range(1, 8) if os.path.exists(os.path.join(ROOT, "gen", f"b{i}.py"))]

def fix_math(html):
    f = lambda m: m.group(0).replace("<", "\\lt ")
    html = re.sub(r"\\\(.*?\\\)", f, html, flags=re.S)
    return re.sub(r"\$\$.*?\$\$", f, html, flags=re.S)


SCRIPT_RE = re.compile(r"(<script\b.*?</script>|<style\b.*?</style>)", re.S)


def esc_bare_lt(html):
    parts = SCRIPT_RE.split(html)
    return "".join(p if i % 2 else re.sub(r"<(?=[\s\d=])", "&lt;", p) for i, p in enumerate(parts))



def strip_tags(s):
    return re.sub(r"<[^>]+>|\\\(|\\\)|\\[a-zA-Z]+|[{}$]", "", s)


def shuffled(opts, a, seed):
    rnd = random.Random(seed); idx = list(range(len(opts))); rnd.shuffle(idx)
    return [opts[i] for i in idx], idx.index(a)


def jattr(o):
    return esc(json.dumps(o, ensure_ascii=False), quote=True)



def pager(prev, nxt):
    p = card_link(prev[0], "← Oldingi", prev[1], "") if prev else "<span></span>"
    n = card_link(nxt[0], "Keyingi →", nxt[1], "").replace('class="card"', 'class="card next"') if nxt else "<span></span>"
    return f'<nav class="pager" aria-label="Sahifalar">{p}{n}</nav>'



def num(x):
    s = f"{x:.6g}"
    if "e" in s:
        m, e = s.split("e"); return f"{m.replace('.', ',')} × 10^{int(e)}"
    if "." in s:
        a, b2 = s.split("."); return f"{int(a):,}".replace(",", " ") + "," + b2
    return f"{int(float(s)):,}".replace(",", " ")


def ans_txt(ans):
    return "; ".join(f"{num(v)}{extra.bir(u)}" for v, u in ans)


def steps8(s):
    y = s["sol"]
    if not y:
        return ""
    f = y["f"]; parts = f.split("⇒")
    st = [("Berilganlarni yozing", y["b"]), ("Nimani topish kerak", y["t"]),
          ("Birliklarni tekshiring (SI)", y["si"] or "Birliklar mos — o‘tkazish shart emas."),
          ("Qonun yoki formulani tanlang", parts[0].strip()),
          ("Noma’lumni ifodalang", y["ifo"] or (parts[1].strip() if len(parts) > 1 else "Formula noma’lumga nisbatan yozilgan.")),
          ("Sonlarni birliklari bilan qo‘ying", y["q"]),
          ("Hisoblang va yaxlitlang", f"Javob: <b>{ans_txt(s['ans'])}</b>" if s["ans"] else y["q"]),
          ("Javobni tekshiring", y["tek"] or "Birlik to‘g‘rimi? Son kattaligi hayotiy tajribaga mosmi? Yaxlitlash shartdagi aniqlikka mosmi?")]
    return '<ol class="steps8">' + "".join(f"<li><b>{a}.</b> {b}</li>" for a, b in st) + "</ol>"


def hints(s):
    y = s["sol"]
    if not y:
        return []
    return [y.get("g") or f"Avval nima berilganini va nima topilishini aniqlang: topish kerak — {y['t']}.",
            f"Kerakli bog‘lanish: {y['f'].split('⇒')[0].strip()}.", f"Sonlarni qo‘ying: {y['q'].split('=')[0].strip()} = …"]


def tol_note(s):
    """Javob turi: aniq — faqat aniq son; taqribiy — ruxsat etilgan farq ko‘rsatiladi."""
    bir = " Faqat sonni yozing." if s.get("ans") and not any(u for _, u in s["ans"]) else " Birlikni ham yozing."
    if s.get("aniq"):
        return f'<span class="u"><span class="atag aniq">aniq javob</span>{bir}</span>'
    tag = '<span class="atag">taqribiy</span> ' if s.get("aniq") is False else ""
    return f'<span class="u">{tag}Ruxsat etilgan farq ±{round(s["tol"]*100)} %.{bir}</span>'



def problem_card(p, h="h3"):
    chips = (f'<span class="chip c">{src_txt(p)}</span><span class="chip">{DARAJA[p["daraja"]]}</span><span class="chip v">{TUR[p["tur"]]}</span>'
             + ('<span class="chip a">Qo‘shimcha mashq</span>' if p["extra"] else ""))
    fig = f'<p class="muted" style="font-size:.82rem">Shart kitobdagi rasmga tayanadi ({p["fig"]}); kerakli ma’lumotlar shartga yozib qo‘yildi.</p>' if p["fig"] else ""
    subs = []
    for i, s in enumerate(p["subs"]):
        lab = f"<b>{s['l']})</b> " if s["l"] else ""
        if s["ans"]:
            units = sorted({u for _, u in s["ans"]})
            ph = ("son va birlik, masalan: 12,5 " + units[0]) if units[0] else "faqat son, masalan: 100"
            inputs = "".join(f'<div class="ans-row"><input type="text" inputmode="decimal" autocomplete="off" aria-label="{esc(strip_tags(s["q"]))} — javob{(" " + str(k + 1)) if len(s["ans"]) > 1 else ""}" placeholder="{esc(ph)}"></div>' for k in range(len(s["ans"])))
            hs = hints(s)
            body = (f'{inputs}<div class="ans-row"><button class="primary" type="button" data-check-ans>Tekshirish</button>'
                    f'<button class="secondary" type="button" data-hint>Yordam ({len(hs)})</button>'
                    f'{tol_note(s)}</div>'
                    f'<div class="fbk" aria-live="polite" hidden></div>'
                    f'<ol class="hints" hidden>{"".join(f"<li hidden>{x}</li>" for x in hs)}</ol>'
                    f'<details class="sol"><summary>Yechish usuli (8 bosqich)</summary>{steps8(s)}</details>')
            strict = ' data-strict="1"' if s["tol"] == 0 and units[0] and f" {units[0]} da" in s["q"] else ""  # «g/cm³ da ifodalang»: faqat shu birlikda
            subs.append(f'<div class="sub" data-ans=\'{jattr(s["ans"])}\' data-tol="{s["tol"]}"{strict}><p>{lab}{s["q"]}</p>{body}</div>')
        else:
            subs.append(f'<div class="sub" data-model="1"><p>{lab}{s["q"]}</p><textarea class="mtext" rows="2" aria-label="Javobingiz"></textarea>'
                        f'<details class="sol"><summary>Namuna javob bilan solishtirish</summary><p>{s["model"]}</p>'
                        f'<div class="ans-row"><button class="secondary" type="button" data-self="ok">Javobim mos</button><button class="secondary" type="button" data-self="re">Qayta o‘ylab ko‘raman</button></div></details></div>')
    blob = esc(strip_tags(" ".join([p["cond"]] + [s["q"] for s in p["subs"]])).lower(), quote=True)
    return (f'<article class="mcard" id="{p["id"]}" data-id="{p["id"]}" data-bob="{p["bob"]}" data-topic="{p["topic"]}" data-bet="{p["bet"]}" data-src="{p["src"]}" '
            f'data-tur="{p["tur"]}" data-daraja="{p["daraja"]}" data-ref="{esc(p["ref"].lower(), quote=True)}" data-q="{blob}">'
            f'<div class="mh"><b>{p["id"]}</b>{chips}</div><p class="cond">{p["cond"]}</p>{fig}'
            f'<div class="ans-row mmode"><button class="secondary" type="button" data-mode="self" aria-pressed="true">O‘zim yechaman</button><button class="secondary" type="button" data-mode="learn" aria-pressed="false">Yechish usulini o‘rganaman</button></div>'
            f'{"".join(subs)}</article>')


def v3(sc, p, ctl, title=None):
    return f'<div class="v3" data-scene="{sc}" data-p=\'{jattr(p)}\' data-ctl="{ctl}"{f" data-title=\"{esc(title)}\"" if title else ""}><p class="muted">3D model yuklanmoqda… (JavaScript va WebGL kerak)</p></div>'


def reja_block(r, k):
    tx = r["tx"]; xs = r["xato"]; yg = r["yangi"]
    opts = "".join(f'<label><input type="radio" name="{r["id"]}-tx" value="{i}"> <span>{o}</span></label>' for i, o in enumerate(tx[1]))
    panes = [
        f'<p>{r["q"]}</p>',
        f'<p><b>{tx[0]}</b></p><div class="opt-list">{opts}</div><div class="ans-row"><button class="primary" type="button" data-save-tx>Taxminimni saqlash</button></div><div class="fbk info" hidden aria-live="polite"></div>',
        f'<p>{r["baj"]}</p><p class="muted" style="font-size:.85rem">3D modelni sichqoncha/barmoq bilan aylantiring; klaviaturada: strelkalar, +/−, 0. Slayderlar ham klaviaturadan boshqariladi.</p>',
        f'<p>{r["kuz"]}</p><textarea class="mtext" rows="2" aria-label="Kuzatuvim" placeholder="Kuzatganingizni qisqa yozing"></textarea>',
        f'{r["tush"]}<div class="fbk info tx-back" hidden></div>',
        f'<p><b>Fikr:</b> «{xs[0]}»</p><div class="ans-row"><button class="secondary" type="button" data-xato="1">To‘g‘ri</button><button class="secondary" type="button" data-xato="0">Noto‘g‘ri</button></div><div class="fbk" hidden aria-live="polite" data-right="{1 if xs[1] else 0}" data-why="{esc(xs[2], quote=True)}"></div>',
    ]
    if yg[1] is not None:
        aniq = len(yg) > 4 and yg[4]
        sub = dict(ans=[(yg[1], yg[2])], tol=0 if aniq else (0.03 if abs(yg[1]) < 1 else 0.02))
        panes.append(f'<div class="sub" data-ans=\'{jattr(sub["ans"])}\' data-tol="{sub["tol"]}"><p>{yg[0]}</p><div class="ans-row"><input type="text" inputmode="decimal" autocomplete="off" aria-label="Javob" placeholder="son va birlik: … {yg[2]}"><button class="primary" type="button" data-check-ans>Tekshirish</button>{tol_note(dict(aniq=True)) if aniq else ""}</div>'
                     f'<div class="fbk" hidden aria-live="polite"></div><details class="sol"><summary>Yechim</summary><p>{yg[3]}</p></details></div>')
    else:
        panes.append(f'<p>{yg[0]}</p><details class="sol"><summary>Namuna javob</summary><p>{yg[3]}</p></details>')
    tabs = "".join(f'<button type="button" role="tab" id="{r["id"]}-t{i}" aria-controls="{r["id"]}-p{i}" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}">{i + 1}. {n}</button>' for i, n in enumerate(STEP7))
    ps = "".join(f'<div class="step-pane" role="tabpanel" id="{r["id"]}-p{i}" aria-labelledby="{r["id"]}-t{i}"{"" if i == 0 else " hidden"}>{x}</div>' for i, x in enumerate(panes))
    return (f'<div class="reja" id="{r["id"]}" data-rid="{r["id"]}" data-tx="{tx[2]}" data-txe="{esc(tx[3], quote=True)}">'
            f'<h3><span class="rid">{r["id"]}</span>{k}-band. {r["t"]}</h3>{v3(r["sc"], r["p"], r["ctl"])}'
            f'<div class="steps7" role="tablist" aria-label="O‘rganish qadamlari">{tabs}</div>{ps}'
            f'<div class="step-nav"><button class="secondary" type="button" data-step="-1">← Oldingi qadam</button><button class="primary" type="button" data-step="1">Keyingi qadam →</button></div></div>')



def teacher_plan(t):
    n = len(t["reja"]); per = 30 // n
    rows = [("0–5", "Kirish", f"«{t['savol']}» savoli bilan muammoli vaziyat; o‘quvchilar taxminini doskaga yozish."),]
    m = 5
    for k, r in enumerate(t["reja"], 1):
        rows.append((f"{m}–{m + per}", f"{k}-band: {r['t']}", "3D model bilan 7 qadam: qiziqtirish → taxmin → bajarish → kuzatish → tushuntirish → xatoni tekshirish → yangi vaziyat. Juftlikda ishlash, natijani daftarga yozish."))
        m += per
    rows += [(f"{m}–{m + 7}", "Mustahkamlash", "«Bilimingizni tekshiring» testi va 1–2 hisoblash topshirig‘i (Masalalar bo‘limidan)."),
             (f"{m + 7}–45", "Yakun va uy vazifasi", "O‘quvchilar «Bugun nimani bilib oldim?» savoliga 1–2 gap yozadi. " + (t["uy"] or ""))]
    return f'<details class="teacher"><summary>O‘qituvchi uchun: 45 daqiqalik dars rejasi</summary>{table(["Daqiqa", "Bosqich", "Faoliyat"], rows)}<p class="muted">Ehtiyojga qarab reja bandlaridan biri uy vazifasiga qoldirilishi mumkin. Har bir band uchun 7 qadam qisqa (5–8 daqiqa) bajariladi.</p></details>'



def lab_page(L):
    t = [x for x in TOPICS if x["id"] == L["tid"]][0]
    data = dict(id=L["id"], sc=L["sc"], p=L["p"], cols=L["cols"], rows=L["rows"], demo=L["demo"],
                equip=[[strip_tags(a), b, strip_tags(c)] for a, b, c in L["equip"]])
    hero_ = hero([("index.html", "Bosh sahifa"), ("laboratoriya.html", "3D laboratoriya"), (None, L["id"])], f"3D LABORATORIYA · {L['bob']}-BOB",
                 L["title"], L["maqsad"], [("c", L["id"]), ("g", f"Darslik, {L['bet']}-bet"), ("a", f"Mavzu {t['n']}")])
    eq = "".join(f'<label><input type="checkbox" value="{i}"> <span>{a}</span></label>' for i, (a, b, c) in enumerate(L["equip"]))
    cols = "".join(f'<th>{c[1]}{(", " + c[2]) if c[2] else ""}</th>' for c in L["cols"])
    rub = table(["Mezon", "Ball (0–2)"], [("1. Jihozlarni to‘g‘ri tanlash", '<span data-r="0">—</span>'), ("2. Asbob ko‘rsatishlarini to‘g‘ri o‘qish", '<span data-r="1">—</span>'),
                                           ("3. Hisoblashlar", '<span data-r="2">—</span>'), ("4. Jadvalni to‘liq va birliklari bilan to‘ldirish", '<span data-r="3">—</span>'),
                                           ("5. Xulosa (o‘lchashlarga tayangan)", '<span data-r="4">—</span>'), ("<b>Jami</b>", '<b data-r="sum">—</b> / 10')]).replace('class="t"', 'class="t rubric"')
    S_ = [
        sec("maqsad", "1", "Maqsad va xavfsizlik", f"<p>{L['maqsad']}</p>" + (f'<div class="callout warn"><b>Xavfsizlik</b>{L["xavf"]}</div>' if L["xavf"] else "")
            + f'<p class="muted">Tajriba virtual: asbob ko‘rsatishlari 3D modeldagi fizik hisobdan olinadi va ularni siz o‘zingiz o‘qiysiz. Real laboratoriyada natijalar biroz farq qilishi tabiiy.</p>'),
        sec("ish", "2", "Tajriba",
            f'<div class="lab-modes" role="group" aria-label="Rejim"><button class="primary" type="button" data-labmode="demo" aria-pressed="true">Avval kuzataman</button><button class="secondary" type="button" data-labmode="self" aria-pressed="false">O‘zim bajaraman</button></div>'
            f'{v3(L["sc"], L["p"], L["ctl"] if L["ctl"] is not None else "", L["title"])}'
            f'<div class="lab-demo"><div class="demo-cap" aria-live="polite"></div><div class="ans-row"><button class="secondary" type="button" data-demo="pause">Pauza</button><button class="secondary" type="button" data-demo="play">Davom etish</button><button class="secondary" type="button" data-demo="prev">Oldingi qadam</button><button class="secondary" type="button" data-demo="again">Qayta ko‘rish</button><button class="primary" type="button" data-labmode="self">O‘zim bajaraman</button><span class="mcount demo-n"></span></div></div>'
            f'<div class="lab-self" hidden><h3>1-qadam. Jihozlarni tanlang</h3><div class="equip">{eq}</div><div class="ans-row"><button class="primary" type="button" data-equip>Tanlovni tekshirish</button></div><div class="fbk eqfb" hidden aria-live="polite"></div>'
            f'<h3>2-qadam. O‘lchang va jadvalni to‘ldiring</h3><p class="muted">«O‘rnatish» tugmasi modelni shu qator shartiga keltiradi. Ko‘rsatishni 3D modeldagi asbobdan (va «Shkala yaqindan» oynasidan) o‘qing; hisoblash ustunlarini o‘zingiz to‘ldiring. Kasr qismini vergul yoki nuqta bilan yozish mumkin.</p>'
            f'<div class="tw"><table class="t lt"><thead><tr><th>№</th>{cols}<th>Amal</th></tr></thead><tbody></tbody></table></div>'
            f'<div class="ans-row"><button class="secondary" type="button" data-help>Yordam</button></div><div class="fbk lhelp info" hidden></div>'
            f'<h3>3-qadam. Xulosa</h3><p><b>{L["xulosa"][0]}</b></p><textarea class="mtext lxul" rows="3" aria-label="Xulosa"></textarea>'
            f'<details class="sol"><summary>Namuna xulosa bilan solishtirish</summary><p>{L["xulosa"][1]}</p></details>'
            f'<h3>Baholash (10 ball)</h3>{rub}<div class="ans-row"><button class="primary" type="button" data-labsave>Natijani saqlash</button><button class="secondary" type="button" data-again>Yana sinayman</button></div><div class="fbk lsave" hidden aria-live="polite"></div></div>'
            f'<script type="application/json" class="labdata">{json.dumps(data, ensure_ascii=False)}</script>'),
        sec("savol", "3", "Muhokama uchun savol", f"<p>{L['savol']}</p><p>Mavzu: <a href=\"{t['file']}\">{t['n']}. {t['title']}</a></p>"),
    ]
    return page(L["title"], L["maqsad"], "laboratoriya.html", hero_ + doc([("maqsad", "Maqsad"), ("ish", "Tajriba"), ("savol", "Muhokama")], S_), three=True).replace("<main", f'<main data-lab="{L["id"]}"', 1)




def write(name, html):
    html = html_to_new(esc_bare_lt(fix_math(html))).replace("♈", "♈\ufe0e")
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(html)


# ---------------- Ro'yxatlar ----------------
TOPICS, PROBLEMS, LABS = [], [], []
SCENES = set(re.findall(r"\n  S\.(\w+) = \{", open(os.path.join(OUT, "js/sahna.js"), encoding="utf-8").read()))
HARF = "abdefg"
for B in BOBLAR:
    b = B.BOB["n"]
    for j, t in enumerate(B.TOPICS, 1):
        t.update(bob=b, n=f"{b}.{j}", id=f"A11-B{b:02d}-M{j:02d}", file=f"mavzu-{b}-{j}.html")
        for k, r in enumerate(t["reja"], 1):
            r["id"] = f"{t['id']}-R{k}"
            assert r["sc"] in SCENES, (r["id"], r["sc"])
            o, a = shuffled(r["tx"][1], 0, zlib.crc32(r["id"].encode()))
            r["tx"] = (r["tx"][0], o, a, r["tx"][2])
            assert isinstance(r["xato"][1], bool) and len(r["yangi"]) == 4, r["id"]
        t["quiz"] += QOSHIMCHA[t["km"]]
        assert len(t["quiz"]) == 10, t["n"]
        t["quiz"] = [(q, *shuffled(o, 0, zlib.crc32((t["id"] + q).encode())), ex) for q, o, ex in t["quiz"]]
        bet, sv = t["savollar"]
        oz = not bet; bet = bet or t["bet"]
        ps = [dict(ref=f"{t['par']}, savollar", bet=bet, daraja="Savol", tur="sifat", extra=False, cond="Takrorlash savollari (kitobda bu mavzuga alohida savol berilmagan)." if oz else "Kitobdagi savol va topshiriqlar bo‘yicha.",
                   subs=[dict(l=HARF[i], q=q, ans=None, model=m) for i, (q, m) in enumerate(sv)])]
        for h in t["hisob"]:
            ps.append(dict(ref=t["par"], bet=t["bet"], daraja="Hisob", tur="hisob", extra=True, cond=h["cond"], subs=[h]))
        for i, p in enumerate(ps, 1):
            p.update(id=f"{t['id']}-T{i:02d}", bob=b, topic=t["n"], tid=t["id"], src="D", fig=None); PROBLEMS.append(p)
        TOPICS.append(t)
    for L in B.LABS:
        t = [x for x in B.TOPICS if x["km"] == L["km"]][0]
        L.update(bob=b, tid=t["id"], topic=t["n"], file=f"lab-{L['id'][-2:]}.html"); LABS.append(L)
        assert L["sc"] in SCENES
BOB_OF = {B.BOB["n"]: B.BOB for B in BOBLAR}
DARAJA = {"Savol": "Savol", "Hisob": "Hisoblash"}
TUR = {"hisob": "hisoblash", "sifat": "tushuntirish"}
STEP7 = ["Qiziqtir", "Taxmin qil", "Bajar", "Kuzat", "Tushuntir", "Xatoni tekshir", "Yangi vaziyatda qo‘lla"]
src_txt = lambda p: f"Darslik, {p['bet']}-bet, {p['ref']}" if not p["extra"] else f"{p['ref']} bo‘yicha"
rim = lambda b: "II QISM" if b == 7 else f"{b}-BOB"


def page(title, desc, active, body, three=False, search="", meta=""):
    return head(title, desc, search, meta) + header(active) + f'<main id="main">{body}</main>' + footer(three, 'data-mq="1"' in body)


def metama(t, tur, nom, vaqt):
    """schema.org LearningResource (IEEE LOM maydonlariga mos): sinf, til, tur, davomiylik, litsenziya."""
    d = {"@context": "https://schema.org", "@type": "LearningResource", "name": nom, "identifier": t["id"] + ("" if tur == "lesson" else "-MASHQ"), "inLanguage": "uz-Latn", "learningResourceType": "Darslik mavzusi" if tur == "lesson" else "Mashq",
         "educationalLevel": "11-sinf", "typicalAgeRange": "16-18", "timeRequired": vaqt, "interactivityType": "mixed", "isAccessibleForFree": True, "license": "https://creativecommons.org/licenses/by-nc-sa/4.0/",
         "teaches": [strip_tags(o).rstrip(".;") for o in (t["out"] if tur == "lesson" else mashq.MS[t["km"]]["goals"])], "about": [a for a, _ in t["terms"]], "author": {"@type": "Person", "name": MUALLIF}, "isPartOf": {"@type": "Book", "name": "Astronomiya 11"},
         "accessMode": ["textual", "visual"], "accessibilityFeature": ["alternativeText", "structuralNavigation", "MathML"], "accessibilityHazard": "none"}
    for k in ("name", "learningResourceType", "educationalLevel", "teaches", "about"):
        d[k] = [to_new(v) for v in d[k]] if isinstance(d[k], list) else to_new(d[k])
    return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"


def topic_page(t, prev, nxt):
    B = BOB_OF[t["bob"]]; km = t["km"]; probs = [p for p in PROBLEMS if p["tid"] == t["id"]]; labs = [L for L in LABS if L["tid"] == t["id"]]; X = extra.QOSH[km]
    bet = mashq.BET[t["n"]]; mf = mashq.fayl(t); rs = t["reja"]
    h = hero([("index.html", "Bosh sahifa"), (f"index.html#bob{t['bob']}", f"{t['bob']}-bob"), (None, t["n"])], f"{rim(t['bob'])} · {B['title']}", f"{t['n']}. {t['title']}", t["savol"],
             [("c", t["id"]), ("g", f"Darslik, {t['bet']}-bet"), ("a", f"Mashq daftari, {bet}-betdan"), ("", f"{km}-mavzu · {t['par']}")] + ([("v", t["yul"])] if t["yul"] else []), listen=True)
    xato = [r["xato"] for r in rs if not r["xato"][1]]
    qz = quiz(t["quiz"], t["id"].lower() + "-q").replace('class="quiz"', f'class="quiz" data-tid="{t["id"]}"')
    mt = "Interaktiv model: " + X["model"][0] + " (3D)"
    th = [f"<h3>{a}</h3>{x if x.startswith('<') else '<p>' + x + '</p>'}" for a, x in t["th"]]
    L_ = [("kirish", "Bugun nimani bilib olaman?", "Bugun nimani bilib olaman?", f'<p><b>{t["savol"]}</b></p><h3>Dars oxirida men:</h3>{ul(t["out"])}<h3>Tayanch tushunchalar</h3>{ul([f"<b>{a}</b> — {b}" for a, b in t["terms"]])}'
           + ('<h3>Asosiy formulalar</h3>' + "".join(f'<div class="formula">{f}</div>' for f in t["formula"]) if t["formula"] else "")
           + f'<p class="muted" style="font-size:.85rem">Manba: darslik {t["bet"]}-bet ({t["par"]}). Tushuntirishlar o‘z so‘zlarimiz bilan yozilgan.</p>'
           + f'<p><a class="primary btn" href="{mf}">{t["n"]}-mashq: {mashq.nsav(km)} ta topshiriq →</a></p>' + extra.rasm(rs[0]["id"], rs[0]["t"], 1)),
          ("nazariya", "Nazariya", "Qisqacha nazariya", th[0] + extra.rasm(rs[1]["id"], rs[1]["t"], 2) + "".join(th[1:-1]) + extra.foto(km, 3) + th[-1] + '<h3>Kattaliklar va birliklar</h3>' + extra.birliklar(km)),
          ("model3d", "Interaktiv model (3D)", mt, extra.m3(t["id"], mt, X["model"][1])),
          ("reja", "Reja bandlari (3D)", f"Reja bandlari ({len(rs)} ta) — 3D model bilan", '<p class="muted">Har bir band o‘z 3D holatini yuklaydi. Qadamlarni ketma-ket bajaring: taxminingiz saqlanadi va «Tushuntir» qadamida tekshiriladi.</p>' + "".join(reja_block(r, k) for k, r in enumerate(rs, 1))),
          ("noaniqlik", "O‘lchash noaniqligi", "O‘lchash noaniqligi", extra.noaniqlik(km)),
          ("si", "Sun’iy intellekt bilan ishlash", "Sun’iy intellekt bilan ishlash", extra.si(t)),
          ("xatolar", "Tipik xatolar", "Tipik xatolar", table(["Noto‘g‘ri tasavvur", "To‘g‘ri tushuncha"], [(f"«{a}»", c) for a, _, c in xato])),
          ("test", "Nazorat testi", "Bilimingizni tekshiring", qz),
          ("blits", "Blits-so‘rov", "Blits-so‘rov", extra.blits(km)),
          ("masalalar", "Topshiriqlar", f"Topshiriqlar ({len(probs)} ta)", '<p class="muted">Kitobdagi savollar o‘z so‘zlarimiz bilan, hisoblash topshiriqlari esa shu paragraf bo‘yicha qo‘shimcha tuzilgan. «O‘zim yechaman» — avval o‘zingiz; «Yechish usulini o‘rganaman» — 8 bosqichli yechim ketma-ket ochiladi.</p>'
           + "".join(problem_card(p) for p in probs) + f'<p><a class="secondary btn" href="masalalar.html#m-{t["n"].replace(".", "-")}">Barcha topshiriqlar bo‘limida ochish →</a> <a class="secondary btn" href="{mf}">{t["n"]}-mashqni ochish →</a></p>')]
    if labs:
        L_.append(("lab", "Laboratoriya", "3D laboratoriya", "".join(card_link(L["file"], L["id"], L["title"], L["maqsad"]) for L in labs)))
    L_.append(("adabiyot", "Adabiyotlar", "Adabiyotlar", extra.adabiyot(t, bet)))
    L_.append(("oqituvchi", "O‘qituvchi uchun", "O‘qituvchi uchun", teacher_plan(t) + (f'<h3>Uy vazifasi</h3><p>{t["uy"]} Qo‘shimcha: <a href="{mf}">{t["n"]}-mashq</a>dan «Diqqatingizni jamlang!» bo‘limi.</p>' if t["uy"] else "")))
    lk = lambda x: (x["file"], f"{x['n']}. {x['title']}") if x else None
    nx = lk(nxt) if nxt and nxt["bob"] == t["bob"] else (f"bob-{t['bob']}.html", f"{t['bob']}-bob yakuni")
    pv = lk(prev) if prev and prev["bob"] == t["bob"] else ((f"bob-{t['bob'] - 1}.html", f"{t['bob'] - 1}-bob yakuni") if prev else None)
    d = doc([(a, b) for a, b, _, _ in L_], [sec(a, str(i), c, x) for i, (a, _, c, x) in enumerate(L_, 1)], pager(pv, nx))
    return page(f"{t['n']}. {t['title']}", strip_tags(t["savol"]), "index.html#mavzular", h + d, three=True, meta=metama(t, "lesson", f"{t['n']}. {t['title']}", "PT45M"))


def bob_page(B):
    b = B.BOB["n"]; ts = [t for t in TOPICS if t["bob"] == b]; items = []
    per = max(2, min(5, round(20 / len(ts))))
    for t in ts:
        items += t["quiz"][-per:]
    h = hero([("index.html", "Bosh sahifa"), (None, f"{b}-bob yakuni")], f"{rim(b)} · {B.BOB['title']}", f"{b}-bob bo‘yicha takrorlash", "Bobning asosiy g‘oyalari bitta jadvalda va o‘zini tekshirish testi.", [("c", f"{len(items)} savol")])
    q = quiz(items, f"bob{b}").replace('class="quiz"', f'class="quiz" data-tid="BOB{b}"')
    last = (ts[-1]["file"], f"{ts[-1]['n']}. {ts[-1]['title']}"); nt = [t for t in TOPICS if t["bob"] == b + 1]
    d = doc([("xulosa", "Xulosalar"), ("test", "Test")], [sec("xulosa", "1", "Muhim xulosalar", table(["Tushuncha", "Mazmuni", "Formula"], [(f"<b>{a}</b>", x, f) for a, x, f in B.XULOSA])),
             sec("test", "2", f"Takrorlash testi ({len(items)} savol)", '<p class="muted">Hamma savolga javob berib, «Tekshirish»ni bosing. Izohlar shundan keyin ochiladi.</p>' + q)],
            pager(last, (nt[0]["file"], f"{nt[0]['n']}. {nt[0]['title']}") if nt else None))
    return page(f"{b}-bob yakuni", f"{b}-bob bo‘yicha takrorlash", "index.html#mavzular", h + d)


def index_page():
    cards = ""
    for n, title, betlar in BOB_REJA:
        ts = [t for t in TOPICS if t["bob"] == n]
        nom = "II QISM" if n == 7 else f"{n}-BOB"
        if not ts:
            cards += f'<div class="card" id="bob{n}"><span class="badge">tayyorlanmoqda</span><h3>{nom}. {title}</h3><p class="muted">Darslik: {betlar}.</p></div>'; continue
        li = "".join(f'<li><a href="{t["file"]}"><b>{t["n"]}</b> {t["title"]}</a> <span class="muted">· {t["km"]}-mavzu, {t["par"]}</span><ul class="mashq-li"><li><a href="{mashq.fayl(t)}">{t["n"]}-mashq</a> <span class="muted">· {mashq.nsav(t["km"])} ta topshiriq · 3D model</span></li></ul></li>' for t in ts)
        cards += f'<div class="card" id="bob{n}"><span class="badge">{betlar}</span><h3>{nom}. {title}</h3><p class="muted">{BOB_OF[n]["intro"]}</p><ul>{li}<li><a href="bob-{n}.html"><b>Yakun:</b> xulosalar va test</a></li></ul></div>'
    cards += ('<div class="card"><span class="badge">qo‘shimcha</span><h3>Qo‘shimcha ma’lumotlar</h3><p class="muted">Butun darslik bo‘yicha yordamchi sahifalar.</p><ul><li><a href="glossariy.html">Glossariy</a></li><li><a href="formulalar.html">Asosiy formulalar</a></li>'
              '<li><a href="mashqlar.html">Hamma mashqlar</a></li><li><a href="masalalar.html">Topshiriqlar bo‘yicha qidirish</a></li><li><a href="standartlar.html">Xalqaro standartlarga moslik</a></li><li><a href="annotatsiya.html">Darslik haqida va talablar</a></li></ul></div>')
    nr = sum(len(extra.QOSH[t["km"]]["model"][1]) for t in TOPICS)
    chips = f'<span class="chip c">{len(TOPICS)} mavzu</span><span class="chip g">{nr} ta 3D sahna</span><span class="chip">{sum(mashq.nsav(t["km"]) for t in TOPICS)} ta mashq topshirig‘i</span><span class="chip a">{len(LABS)} ta laboratoriya</span><span class="chip v">{len(PROBLEMS)} ta topshiriq</span>'
    body = (f'<section class="hero7"><div class="container"><div><span class="eyebrow">11-SINF · ASTRONOMIYA · INTERAKTIV 3D DARSLIK</span><h1>Astronomiya 11. <span class="grad">Kuzat, o‘lcha, tushuntir</span></h1>'
            f'<p class="lead">11-sinf astronomiya darsligining yangi talqini: har bir mavzu hayotiy savoldan boshlanadi, 3D modelda o‘rganiladi va shu raqamdagi mashq bilan mustahkamlanadi.</p>'
            f'<div class="actions"><a class="primary btn" href="#mavzular">Mavzular</a><a class="secondary btn" href="mashqlar.html">Mashqlar</a><a class="secondary btn" href="laboratoriya.html">3D laboratoriya</a><a class="secondary btn" href="masalalar.html">Masalalar</a><a class="secondary btn" href="natijalarim.html">Natijalarim</a></div><div class="chips">{chips}</div></div></div></section>'
            f'<div class="container" style="padding:2rem 0 3rem"><section class="doc-sec" id="sinab"><h2>Sinab ko‘ring: tepangizdagi osmon</h2>{v3("osmon", {"rej": 1, "phi": 41.3, "delta": 20}, "phi,delta")}</section>'
            f'<section class="doc-sec" id="mavzular" style="margin-top:1.2rem"><h2>Mavzular</h2><div class="bobgrid">{cards}</div></section>'
            f'<section class="doc-sec" id="muallif" style="margin-top:1.2rem"><h2>Muallif</h2><div class="author"><img src="img/muallif.webp" alt="Muallif surati" width="96" height="96" loading="lazy"><div><b>{MUALLIF}</b><p class="muted">Elektron darslik muallifi va tuzuvchisi.</p></div></div></section>'
            '<section class="doc-sec" id="manba" style="margin-top:1.2rem"><h2>Manba</h2><p>M. Mamadazimov. «Astronomiya». O‘rta ta’lim muassasalarining 11-sinfi uchun darslik. 1-nashri. Toshkent, «Davr nashriyoti», 2018. 176 b.</p>'
            '<p class="muted">Kitob matni va rasmlari ko‘chirilmagan: tushuntirishlar o‘z so‘zlarimiz bilan yozilgan, mavzular tartibi, paragraf va bet raqamlari saqlangan. Dizayn va dastur asosi: <a href="https://github.com/Dadaxon82/7-Fizika" target="_blank" rel="noopener">7-Fizika</a> (kod — MIT, mazmun — CC BY-NC-SA 4.0).</p></section></div>')
    return page("Kuzat, o‘lcha, tushuntir", "11-sinf astronomiya darsligining yangi talqini", "index.html#mavzular", body, three=True,
                search="11-sinf astronomiya uchun o‘zbekcha interaktiv darslik. O‘quvchi mavzuni o‘qiydi, 3D modelda tajriba qiladi, test va masalalar yechadi, javobi birligi bilan tekshiriladi. Elektron darslik, virtual planetariy va laboratoriya.")


def simple(file, title, lead, body, active, eyebrow=None, chips=(), wide=False, three=False, toc=None):
    h = hero([("index.html", "Bosh sahifa"), (None, title)], (eyebrow or title).upper(), title, lead, chips)
    write(file, page(title, f"Astronomiya 11: {title}", active, h + (f'<div class="container" style="padding:1.5rem 0 3rem"><div class="doc-sec">{body}</div></div>' if wide else doc(toc, body)), three))


os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    if f.endswith(".html"):
        os.remove(os.path.join(OUT, f))
for i, t in enumerate(TOPICS):
    write(t["file"], topic_page(t, TOPICS[i - 1] if i else None, TOPICS[i + 1] if i + 1 < len(TOPICS) else None))
for i, t in enumerate(TOPICS):
    write(mashq.fayl(t), mashq.sahifa(t, TOPICS[i - 1] if i else None, TOPICS[i + 1] if i + 1 < len(TOPICS) else None, BOB_OF[t["bob"]]["title"], rim(t["bob"]), lambda *a, **k: page(*a, **k, meta=metama(t, "mashq", f"{t['n']}-mashq. {t['title']}", "PT40M")), pager, None, steps8))
for B in BOBLAR:
    write(f"bob-{B.BOB['n']}.html", bob_page(B))
for L in LABS:
    write(L["file"], lab_page(L))
write("index.html", index_page())
simple("laboratoriya.html", "3D laboratoriya", "Har bir ish ikki rejimda: «Avval kuzataman» — model qadamlab ko‘rsatadi; «O‘zim bajaraman» — o‘zingiz o‘lchaysiz, jadvalni to‘ldirasiz, xatolar joyida tushuntiriladi.",
       f'<div class="bobgrid">{"".join(card_link(L["file"], L["id"] + " · " + str(L["bob"]) + "-bob", L["title"], L["maqsad"]) for L in LABS)}</div>', "laboratoriya.html", chips=[("c", f"{len(LABS)} ta ish")], wide=True)
tops = "".join(f'<option value="{t["n"]}">{t["n"]}. {t["title"]}</option>' for t in TOPICS)
bobs = "".join(f'<option value="{B.BOB["n"]}">{B.BOB["n"]}-bob. {B.BOB["title"]}</option>' for B in BOBLAR)
simple("masalalar.html", "Masalalar", "Topshiriqlarni bob, mavzu, bet yoki so‘z bo‘yicha qidiring. Javob tekshiruvi vergul va nuqtani, 10 ning darajasini va teng kuchli birliklarni (masalan, 1 a.b. = 149,6 mln km) tushunadi.",
       '<form class="mfilter" role="search" onsubmit="return false"><label>Qidirish<input type="search" name="q" placeholder="so‘z: parallaks, Kepler"></label>'
       f'<label>Bob<select name="bob"><option value="">Hammasi</option>{bobs}</select></label><label>Mavzu<select name="mavzu"><option value="">Hammasi</option>{tops}</select></label>'
       '<label>Bet<input type="number" name="bet" min="1" max="176" placeholder="masalan, 41"></label><label>Paragraf<input type="search" name="ref" placeholder="masalan, 25-§"></label><input type="hidden" name="src" value="">'
       '<label>Turi<select name="tur"><option value="">Hammasi</option><option value="hisob">hisoblash</option><option value="sifat">tushuntirish</option></select></label></form><p class="mcount" aria-live="polite"></p>'
       f'<div class="mlist">{"".join(problem_card(p) for p in PROBLEMS)}</div>', "masalalar.html", chips=[("c", f"{len(PROBLEMS)} ta topshiriq"), ("g", f"{sum(len(p['subs']) for p in PROBLEMS)} ta band")], wide=True)
ids = dict(topics=[[t["id"], t["n"], t["title"], t["file"], [r["id"] for r in t["reja"]]] for t in TOPICS], probs=[[p["id"], p["tid"], len(p["subs"])] for p in PROBLEMS], mashq={t["id"]: [mashq.fayl(t), mashq.SAV[t["km"]]] for t in TOPICS}, labs=[[L["id"], L["title"], L["file"]] for L in LABS])
simple("natijalarim.html", "Natijalarim", "Taxminlaringiz, bajarilgan qadamlar va yechilgan topshiriqlar faqat shu qurilmadagi brauzerda saqlanadi. Shaxsiy ma’lumot so‘ralmaydi va hech qayerga yuborilmaydi.",
       '<div class="ans-row"><button class="primary" type="button" data-print>Hisobotni chop etish</button><button class="secondary" type="button" data-csvall>CSV yuklab olish</button><button class="secondary" type="button" data-wipe>Natijalarni tozalash</button></div>'
       f'<div class="natija" aria-live="polite"><p class="muted">Yuklanmoqda…</p></div><script type="application/json" id="f7ids">{json.dumps(ids, ensure_ascii=False)}</script>', "natijalarim.html", wide=True)
fs = [sec(f"f{B.BOB['n']}", str(B.BOB["n"]), B.BOB["title"], "".join(f'<h3><a href="{t["file"]}">{t["n"]}. {t["title"]}</a></h3>' + "".join(f'<div class="formula">{f}</div>' for f in t["formula"]) for t in B.TOPICS if t["formula"])) for B in BOBLAR]
simple("formulalar.html", "Asosiy formulalar", "Barcha mavzulardagi formulalar bir joyda.", fs, "formulalar.html", "Formulalar", toc=[(f"f{B.BOB['n']}", rim(B.BOB["n"]).capitalize()) for B in BOBLAR])
terms = {}
for t in TOPICS:
    for a, b in t["terms"]:
        terms.setdefault(a.lower(), (a, b, t))
simple("glossariy.html", "Glossariy", "Darslikdagi tayanch tushunchalar alifbo tartibida.",
       f'<p><input type="search" data-filter=".gl tbody tr" data-count="gcnt" placeholder="Atamani yozing" aria-label="Atama qidirish" style="min-height:44px;width:100%;max-width:26rem;padding:0 .8rem;border-radius:10px;border:1px solid var(--line);font:inherit"> <span id="gcnt" class="muted">{len(terms)} ta atama</span></p><div class="gl">'
       + table(["Atama", "Ta’rif", "Mavzu"], [(f"<b>{a}</b>", b, f'<a href="{t["file"]}">{t["n"]}</a>') for _, (a, b, t) in sorted(terms.items())]) + "</div>", "glossariy.html", chips=[("c", f"{len(terms)} ta atama")], wide=True)
simple("oqituvchi.html", "O‘qituvchi uchun", "Mavzular xaritasi, darsda foydalanish tartibi va baholash.",
       [sec("xarita", "1", "Mavzular xaritasi", table(["Mavzu", "Kitobda", "Bet", "Paragraf", "Mashq", "Daftar beti", "Topshiriq"], [(f'<a href="{t["file"]}">{t["n"]}. {t["title"]}</a>', f"{t['km']}-mavzu", t["bet"], t["par"], f'<a href="{mashq.fayl(t)}">{t["n"]}-mashq</a>', mashq.BET[t["n"]], mashq.nsav(t["km"]) + sum(p["tid"] == t["id"] for p in PROBLEMS)) for t in TOPICS])),
        sec("dars", "2", "Darsda foydalanish", ul(["Har bir mavzu sahifasining oxirida 45 daqiqalik dars rejasi bor.", "«Interaktiv model» bo‘limini proyektorda «To‘liq oynada» ochib, sahnalarni kitobdagi tartibda ko‘rsatish mumkin.", "Mashq sahifasidagi javoblar o‘quvchi qurilmasida qoladi. Ishni ko‘rish uchun o‘quvchi ekranini ko‘rsatadi yoki daftarga yozadi.", "Reja bandini proyektorda birga bajarish mumkin: taxminni ovozga qo‘ying, keyin 3D modelda tekshiring.",
            "Kitobda bir yulduzcha (*) bilan belgilangan mavzularda oddiy maktab uchun tushuncha berish kifoya; ikki yulduzcha (**) ixtisoslashtirilgan maktablar uchun. Bu belgilar mavzu sarlavhasi ostida ko‘rsatilgan."])),
        sec("baho", "3", "Baholash mezonlari (laboratoriya, 10 ball)", table(["Mezon", "0", "1", "2"], [("Jihozlarni tanlash", "noto‘g‘ri", "1–2 xato", "to‘liq to‘g‘ri"), ("Ko‘rsatishni o‘qish", "yarmidan kam", "yarmi va undan ko‘p", "hammasi"), ("Hisoblash", "yarmidan kam", "yarmi va undan ko‘p", "hammasi"), ("Jadval", "to‘ldirilmagan", "qisman", "to‘liq"), ("Xulosa", "yo‘q", "qisqa yoki asossiz", "o‘lchashlarga tayangan")]))],
       "oqituvchi.html", toc=[("xarita", "Xarita"), ("dars", "Darsda"), ("baho", "Baholash")])
mc = "".join(f'<h2>{rim(B.BOB["n"])}. {B.BOB["title"]}</h2><div class="bobgrid">' + "".join(card_link(mashq.fayl(t), f'{t["n"]}-mashq', t["title"], f'{mashq.nsav(t["km"])} ta topshiriq, 3D model. Daftar, {mashq.BET[t["n"]]}-bet.') for t in B.TOPICS) + "</div>" for B in BOBLAR)
NM = sum(mashq.nsav(t["km"]) for t in TOPICS)
simple("mashqlar.html", "Mashqlar", "Har bir mavzuga bitta mashq: tayanch tushunchalar, uch bosqichli topshiriqlar, 3D model va hayotiy misol.", mc, "mashqlar.html", chips=[("c", f"{len(TOPICS)} ta mashq"), ("g", f"{NM} ta topshiriq"), ("a", f"{len(TOPICS)} ta 3D model")], wide=True)
from annotatsiya import bolimlar, standartlar
ST = standartlar(BOBLAR)
simple("standartlar.html", "Xalqaro standartlar", "Darslik boblari xalqaro o‘quv dasturlarining qaysi bo‘limlariga mos keladi.", [sec(a, str(i), b, c) for i, (a, b, c) in enumerate(ST, 1)], "standartlar.html", toc=[(a, b) for a, b, _ in ST])
# GitHub Pages 404 ni istalgan manzilda beradi: nisbiy yo‘llar <base> bilan ildizga bog‘lanadi
write("404.html", page("Sahifa topilmadi", "Sahifa topilmadi", "", hero([("index.html", "Bosh sahifa"), (None, "404")], "404", "Sahifa topilmadi", "So‘ralgan sahifa yo‘q yoki ko‘chirilgan.") + '<div class="container" style="padding:1.5rem 0 3rem"><p><a class="primary btn" href="index.html#mavzular">Mavzular ro‘yxatiga o‘tish</a></p></div>').replace("<head>", '<head><base href="/11-Astranomiya/">', 1).replace('href="#main"', 'href="404.html#main"'))
AN = bolimlar(dict(mavzu=len(TOPICS), sahna=sum(len(extra.QOSH[t["km"]]["model"][1]) for t in TOPICS), mashq=NM, lab=len(LABS), top=len(PROBLEMS), avto=mashq.AVTO, foto=len(extra.FOTO), sahifa=len([f for f in os.listdir(OUT) if f.endswith(".html")]) + 1))
simple("annotatsiya.html", "Darslik haqida", "Tuzilishi, 3D modellar, manbalar, qo‘llangan xalqaro talablar va cheklovlar.", [sec(a, str(i), b, c) for i, (a, b, c) in enumerate(AN, 1)], "annotatsiya.html", toc=[(a, b) for a, b, _ in AN])
print(f"{len(TOPICS)} mavzu, {sum(len(t['reja']) for t in TOPICS)} band, {len(PROBLEMS)} topshiriq, {len(LABS)} lab, {len(terms)} atama, {NM} mashq savoli, avto {mashq.AVTO}")
