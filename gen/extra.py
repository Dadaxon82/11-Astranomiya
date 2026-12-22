"""Mavzu sahifasining qo‘shimcha bo‘limlari: ko‘p sahnali 3D model, o‘lchash noaniqligi, sun’iy intellekt, blits-so‘rov, adabiyotlar."""
import importlib, json, os
from common import esc, ul, table
from q0 import QOSH
for i in range(1, 8):
    importlib.import_module(f"q{i}")
assert sorted(QOSH) == list(range(1, 41))


def attr(o):
    return esc(json.dumps(o, ensure_ascii=False), quote=True)


def son(v):
    """Son: 3–4 ma’noli raqam, vergul bilan; katta/kichiklari 10 ning darajasida."""
    a = abs(v)
    if a and (a >= 1e6 or a < 1e-3):
        m, e = f"{v:.2e}".split("e")
        return f"{m.rstrip('0').rstrip('.').replace('.', ',')} · 10<sup>{int(e)}</sup>".replace("-", "−")
    s = f"{v:.0f}" if a >= 1000 else f"{v:.4g}"
    a, _, k = s.partition(".")
    neg = a.startswith("-"); a = a.lstrip("-")
    a = f"{int(a):,}".replace(",", " ")
    return ("−" if neg else "") + a + ("," + k if k else "")


def bir(u):
    """Birlikni son oxiriga qo‘yadi: burchak belgilari sonning o‘ziga yopishadi (46,3°)."""
    return ("" if u[:1] in "°′″" else " ") + u if u else ""


def savol(q, ans, u, sol, tol=.03):
    """Sonli savol: javob maydoni, tekshirish, yechim."""
    ph = f"son va birlik, masalan: 12,5{bir(u)}" if u else "faqat son"
    return (f'<div class="sub" data-ans=\'{attr([(float(f"{ans:.6g}"), u)])}\' data-tol="{tol}"><p>{q}</p><div class="ans-row"><input type="text" autocomplete="off" aria-label="Javobingiz" placeholder="{esc(ph)}">'
            f'<button class="primary" type="button" data-check-ans>Tekshirish</button></div><div class="fbk" hidden aria-live="polite"></div>'
            f'<details class="sol"><summary>Yechim</summary><p>{sol} Javob: <b>≈ {son(ans)}{bir(u)}</b>{"" if u.endswith(".") else "."}</p></details></div>')


def m3(tid, title, scenes, intro=True):
    """Ko‘p sahnali interaktiv model. Har bir sahna matni oddiy HTML, 3D ko‘rinish faqat tanlanganda yaratiladi."""
    k = tid.lower() + "-s"
    tabs = "".join(f'<button type="button" role="tab" id="{k}{i}t" aria-controls="{k}{i}" aria-selected="{"true" if i == 1 else "false"}" tabindex="{0 if i == 1 else -1}"><i>{i}</i> {s["t"]}</button>' for i, s in enumerate(scenes, 1))
    ps = ""
    for i, s in enumerate(scenes, 1):
        chk = f'<h4>O‘zingiz hisoblang</h4>{savol(s["q"], s["ans"], s["u"], s["sol"])}' if s["q"] else ""
        ps += (f'<div class="m3-pane" role="tabpanel" id="{k}{i}" aria-labelledby="{k}{i}t" data-scene="{s["sc"]}" data-p=\'{attr(s["p"])}\' data-ctl="{s["ctl"]}"{"" if i == 1 else " hidden"}>'
               f'<p class="m3-k">{i}-SAHNA</p><h3>{s["t"]}</h3><p class="m3-t">{s["tx"]}</p>' + (f'<p class="m3-f">{s["f"]}</p>' if s["f"] else "") + f'<div class="m3-ctl"></div>{chk}</div>')
    head = (f'<p>Model {len(scenes)} ta sahnadan iborat va darslikdagi ketma-ketlikda tuzilgan. Sahnani tanlang, slayderlarni suring, sahnani sichqoncha yoki barmoq bilan aylantiring. '
            f'Klaviaturada: strelkalar aylantiradi, + va − yaqinlashtiradi, 0 ko‘rinishni tiklaydi.</p>') if intro else ""
    return (f'{head}<div class="m3" data-id="{tid}"><div class="m3-tabs" role="tablist" aria-label="Model sahnalari">{tabs}</div>'
            f'<div class="m3-body"><div class="m3-left"><div class="m3-view"><p class="m3-wait">3D model yuklanmoqda…</p></div></div><div class="m3-side">{ps}</div></div>'
            f'<p class="m3-cap" aria-live="polite" hidden></p></div>'
            f'<div class="m3-bar"><button class="primary" type="button" data-m3="tour">▶ Namoyish</button><button class="secondary" type="button" data-m3="full">To‘liq oynada ochish</button></div>')


def rasm(rid, t, n, izoh=""):
    return f'<figure class="fig3"><img src="img/m/{rid}.jpg" alt="{esc("3D modeldan olingan tasvir: " + t)}" width="900" height="558" loading="lazy" decoding="async"><figcaption><b>{n}-rasm.</b> {t}{izoh}{"" if t.endswith(("?", "!")) and not izoh else "."} Tasvir shu sahifadagi 3D modeldan olingan.</figcaption></figure>'


FOTO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "foto.json"), encoding="utf-8"))
assert set(map(int, FOTO)) <= set(range(1, 41))


def foto(km, n):
    """Haqiqiy surat (bo‘lmasa bo‘sh satr): tavsif, muallif, manba va litsenziya gen/foto.json da."""
    p = FOTO.get(str(km))
    if not p:
        return ""
    lit = f'<a href="{esc(p["licurl"])}" target="_blank" rel="noopener license">{esc(p["lic"])}</a>' if p["licurl"] else "jamoat mulki"
    return (f'<figure class="fig3"><img src="img/foto/{km:02d}.webp" alt="{esc(p["alt"])}" width="{p["w"]}" height="{p["h"]}" loading="lazy" decoding="async"><figcaption><b>{n}-rasm.</b> {p["izoh"]} '
            f'<small class="no-alif">Surat: {esc(p["by"])} / <a href="{esc(p["page"])}" target="_blank" rel="noopener">Wikimedia Commons</a>, {lit}.</small></figcaption></figure>')


def birliklar(km):
    return table(["Belgi", "Kattalik", "Birligi"], [(f"<i>{a}</i>", b, c) for a, b, c in QOSH[km]["bir"]]).replace("<thead>", '<caption>Mavzudagi kattaliklar va birliklar</caption><thead>', 1)


def noaniqlik(km):
    tx, f, q, a, u, sol = QOSH[km]["noan"]
    return (f'<p>Har qanday o‘lchash biroz xato bilan bajariladi. Natijani «qiymat ± xato» ko‘rinishida yozish yaxshi odat: shunda uning qanchalik ishonchli ekani ko‘rinadi.</p><p>{tx}</p><div class="formula">{f}</div>'
            f'<h3>Amaliy topshiriq</h3>{savol(q, a, u, sol)}')


def si(t):
    da, ha = QOSH[t["km"]]["si"]; pid = "pr" + str(t["km"]); ter = ", ".join(a for a, _ in t["terms"][:4])
    pr = (f"Sen 11-sinf astronomiya o‘qituvchisisan. Men «{t['title']}» mavzusini o‘rganyapman (tushunchalar: {ter}).\n"
          f"Menga «{t['savol']}» savolining javobini darrov aytma. Buning o‘rniga:\n1) bittadan yo‘naltiruvchi savol ber va javobimni kut;\n2) xato qilsam, qayerda adashganimni ko‘rsat, lekin yechimni o‘zim topay;\n"
          f"3) formula ishlatsang, har bir kattalik birligini yoz;\n4) oxirida bitta hisoblash masalasi ber va javobimni tekshir;\n5) ishonching komil bo‘lmagan sonni «taxminiy» deb belgilab, qayerdan tekshirishim mumkinligini ayt.")
    return (f'<p>Sun’iy intellekt yordamchi, u o‘qituvchi va kitob o‘rnini bosmaydi. Uni javobni ko‘chirish uchun emas, fikrlashni mashq qilish uchun ishlating.</p>'
            f'<div class="prompt-box"><button class="secondary copy" type="button" data-copy="{pid}">Nusxalash</button><pre id="{pid}">{esc(pr)}</pre></div>'
            f'<h3>Javobni qanday tekshiraman?</h3>{ul(["Sonlarni shu sahifadagi formula va 3D model bilan solishtiring.", "Har bir kattalikning birligi borligini va mosligini ko‘ring.", "Muhim ma’lumotni darslikdan yoki boshqa ishonchli manbadan toping."])}'
            f'<div class="callout"><b>Tekshirib ko‘ring</b><p>Sun’iy intellekt sizga shunday desa, rozi bo‘lasizmi? «{da}.»</p><details class="sol"><summary>To‘g‘ri javob</summary><p>{ha}</p></details></div>'
            f'<p class="muted">Xavfsizlik: suhbatga ismingiz, telefon raqamingiz, manzilingiz va parollaringizni yozmang. Yoshga oid cheklovlarga amal qiling, ota-onangiz yoki o‘qituvchingiz bilan maslahatlashing.</p>')


def blits(km):
    return ('<p class="muted">Avval og‘zaki javob bering, keyin savolni ochib tekshiring. Juftlikda bir-biringizga savol berish mumkin.</p><div class="acc">'
            + "".join(f'<details><summary>{i}. {q}</summary><div class="body"><p>{a}</p></div></details>' for i, (q, a) in enumerate(QOSH[km]["blits"], 1)) + "</div>")


MANBA = {1: "IAU (Xalqaro astronomiya ittifoqi) qabul qilgan astronomik birlik va osmon koordinatalari ta’riflari.", 2: "IAU 2012-yil B2-qarori: astronomik birlik ta’rifi, 149 597 870 700 m.",
         3: "CODATA fizik doimiylari: yorug‘lik tezligi, Stefan–Bolsman va Vin doimiylari.", 4: "NASA planetalar ma’lumotnomasi (Planetary Fact Sheet): massa, radius va orbitalar.",
         5: "IAU 2015-yil B3-qarori: Quyoshning nominal radiusi, yorqinligi va harorati.", 6: "«Planck» kosmik teleskopi natijalari (2018): Koinot yoshi va Xabbl doimiysi.",
         7: "CODATA gravitatsion doimiysi va Yer, Oy, planetalarning standart gravitatsion parametrlari (GM)."}


def adabiyot(t, bet):
    return ("<ol>" + "".join(f"<li>{x}</li>" for x in [
        f"Mamadazimov M. Astronomiya. 11-sinf uchun darslik. Toshkent: Davr nashriyoti, 2018. {t['par']}, {t['bet']}-bet.",
        f"Astronomiya. 11-sinf. Mashq daftari. {t['n']}-mashq, {bet}-betdan.",
        "Xalqaro birliklar tizimi (SI), 9-nashr. BIPM, 2019: kattalik va birliklarni yozish qoidalari.", MANBA[t["bob"]]]) + "</ol>"
            '<p class="muted">Matn o‘z so‘zlarimiz bilan yozilgan. 3D modellar va ulardan olingan tasvirlar shu darslik uchun yaratilgan. Haqiqiy suratlarning muallifi va litsenziyasi har bir surat ostida ko‘rsatilgan.</p>')
