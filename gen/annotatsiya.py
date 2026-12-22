"""«Darslik haqida» sahifasi: tuzilishi, manbalar, xalqaro talablar, tekshiruv natijalari, cheklovlar."""
from common import ul, table


def bolimlar(n):
    a, r, g = n["avto"]
    return [
        ("tuzilma", "Tuzilishi", f"<p>Darslikda {n['mavzu']} ta mavzu bor. Tartibi, paragraflari va bet raqamlari kitobga mos. Har bir mavzu ikki sahifadan iborat.</p><h3>Mavzu sahifasi</h3>"
         + ul(["Kirish: savol, maqsadlar, tayanch tushunchalar, formulalar.", "Qisqacha nazariya, haqiqiy surat, 3D model rasmlari, kattalik va birliklar jadvali.", "Bir necha sahnali interaktiv 3D model.", "Reja bandlari: har biri 3D holat bilan 7 qadamda o‘rganiladi.",
               "O‘lchash noaniqligi va sun’iy intellekt bilan ishlash.", "Tipik xatolar, 10 savollik nazorat testi, blits-so‘rov, topshiriqlar.", "Laboratoriya (ayrim mavzularda), adabiyotlar, o‘qituvchi uchun dars rejasi."])
         + "<h3>Mashq sahifasi</h3>" + ul(["Maqsadlar, tayanch tushunchalar, formulalar va namuna yechim.", "Uch bosqich: «Diqqatingizni jamlang!», «Amaliy topshiriq», «Murakkab topshiriq».", "Bir-birini baholash, interaktiv 3D model, hayotiy misol, eslatma va o‘zini baholash."])),
        ("model", "3D modellar", f"<p>Mavzularda {n['sahna']} ta sahna, mashqlarda {n['mavzu']} ta model, {n['lab']} ta virtual laboratoriya bor. Modellar brauzerda fizik formulalar bo‘yicha hisoblanadi, tayyor video emas.</p>"
         "<p>Astronomiyada o‘lchamlar juda har xil, shuning uchun ko‘p modelda masshtab ataylab o‘zgartirilgan. Bunday joyda modelning o‘zida yozuv bor.</p>"),
        ("talab", "Qo‘llangan xalqaro talablar", table(["Talab", "Darslikda nima qilindi", "Qanday tekshirildi"], [
            ("WCAG 2.2, AA darajasi (veb-sahifa hamma uchun qulay bo‘lishi)", "Klaviatura bilan boshqarish, kontrast, rasm va modellarga matnli izoh, kattalashganda ham o‘qiladigan sahifa.", f"{n['sahifa']} sahifaning hammasi axe-core dasturi bilan ikki holatda tekshirildi: 1280 piksel yorug‘ va 320 piksel qorong‘i ko‘rinishda, xato topilmadi. 3D modelni klaviaturadan boshqarish namuna sahifalarda sinaldi. Ekran o‘quvchi dastur bilan va ko‘rish imkoniyati cheklangan o‘quvchilar bilan sinov o‘tkazilmagan."),
            ("IEEE LOM va sc<wbr>hema.org LearningResource (o‘quv resursi tavsifi)", "Har bir mavzu va mashqda sinf, til, maqsad, davomiylik va litsenziya yozilgan.", "Avtomatik: hamma mavzu va mashq sahifasida tavsif bor va to‘g‘ri o‘qiladi."),
            ("SI risolasi (BIPM, 9-nashr) va ISO 80000 (kattalik va birliklar)", "Har mavzuda birliklar jadvali. Astronomiyada qabul qilingan a.b., parsek va yorug‘lik yili ham ishlatiladi.", "Muallif ko‘rigi. Birliksiz yoki xato birlikli javob dasturda qabul qilinmaydi."),
            ("CAST UDL 3.0 (hamma o‘quvchi uchun moslashgan o‘qitish)", "Bir g‘oya matn, rasm, 3D model va hisob orqali beriladi. Yordam va yechim bosqichma-bosqich ochiladi, o‘zini baholash bor.", "Muallif ko‘rigi."),
            ("YuNESKO 2019-yilgi tavsiyasi (ochiq ta’lim resurslari)", "Ochiq litsenziya, manbalar ko‘rsatilgan, ro‘yxatdan o‘tish va to‘lov yo‘q.", "Muallif ko‘rigi."),
        ])),
        ("tekshir", "Javoblar qanday tekshiriladi", f"<p>Mashqlardagi {n['mashq']} ta topshiriqda {a} ta sonli band, {r} ta «rost yoki yolg‘on» va {g} ta bo‘sh joyli topshiriqni dastur o‘zi tekshiradi. Qolgan ochiq savollarda o‘quvchi javobini namuna bilan solishtiradi.</p>"
         "<p>Dastur vergul va nuqtani, 10 ning darajasini va teng kuchli birliklarni tushunadi. Sonli javoblarda odatda 2–3 % farqqa ruxsat beriladi.</p>"),
        ("maxfiy", "Maxfiylik", "<p>Darslik shaxsiy ma’lumot so‘ramaydi. Javob va natijalar faqat shu brauzerda saqlanadi, hech qayerga yuborilmaydi. Ularni «Natijalarim» sahifasida o‘chirish mumkin.</p>"),
        ("manba", "Manbalar va litsenziya", ul(["Mamadazimov M. Astronomiya. 11-sinf uchun darslik. Toshkent: Davr nashriyoti, 2018.", "Astronomiya 11. Mashq daftari (shu loyihada tuzilgan).",
            'Dizayn, tuzilish va dastur asosi: D. J. Meliqo‘ziyev, <a href="https://github.com/Dadaxon82/7-Fizika" target="_blank" rel="noopener">7-Fizika</a> (kod MIT, mazmun CC BY-NC-SA 4.0).', "3D grafika: three.js (MIT). Formulalar: KaTeX (MIT).", f"Haqiqiy suratlar ({n['foto']} ta mavzuda): Wikimedia Commons. Ikkitasi rassom chizgan tasvir, bu izohida aytilgan. Muallif va litsenziya har bir surat ostida yozilgan."])
         + "<p>Kitob matni va rasmlari ko‘chirilmagan. Suratlar o‘z litsenziyasida qoladi. Darslik mazmuni CC BY-NC-SA 4.0 litsenziyasi bilan tarqatiladi.</p>"),
        ("cheklov", "Cheklovlar", ul(["Darslik rasmiy tasdiqdan yoki sertifikatlashdan o‘tmagan.", "O‘quvchilar bilan sinfda hali sinab ko‘rilmagan. Qiyinlik darajasi va vaqtlar taxminiy.", "Til faqat o‘zbekcha (lotin). Ruscha va inglizcha tarjima yo‘q.",
            "Tayyor ovozli fayl yo‘q. «Tinglash» tugmasi faqat qurilmada o‘zbekcha ovoz o‘rnatilgan bo‘lsa chiqadi.", "Virtual laboratoriya haqiqiy kuzatuv o‘rnini bosmaydi.", "Quyoshga maxsus filtrsiz hech qachon qaramang."]))]


# Bob raqami -> (Edexcel 1AS0, Cambridge 9702, IB Physics 2025, NGSS)
_MOS = {
    1: ("1 Planet Earth; 3 The Earth–Moon–Sun system; 4 Time and the Earth–Moon–Sun cycles; 6 Celestial observation", "—", "—", "MS-ESS1-1"),
    2: ("7 Early models of the Solar System; 8 Planetary motion and gravity", "13 Gravitational fields", "D.1 Gravitational fields", "HS-ESS1-4, HS-PS2-4"),
    3: ("13 Exploring starlight", "25 Astronomy and cosmology", "B.1 Thermal energy transfers; C.5 Doppler effect; E.1 Structure of the atom", "HS-ESS1-2, HS-ESS1-3"),
    4: ("10 Solar astronomy; 11 Exploring the Solar System; 12 Formation of planetary systems", "—", "E.5 Fusion and stars", "HS-ESS1-1, HS-ESS1-6"),
    5: ("13 Exploring starlight; 14 Stellar evolution", "25 Astronomy and cosmology", "E.5 Fusion and stars", "HS-ESS1-1, HS-ESS1-3"),
    6: ("15 Our place in the Galaxy; 16 Cosmology", "25 Astronomy and cosmology", "C.5 Doppler effect", "HS-ESS1-2"),
    7: ("8 Planetary motion and gravity; 9 Exploring the Moon; 11 Exploring the Solar System", "13 Gravitational fields", "A.2 Forces and momentum; D.1 Gravitational fields", "HS-ESS1-4, HS-PS2-1"),
}


def standartlar(boblar):
    en = lambda s: s if s == "—" else f'<span lang="en">{s}</span>'
    h = lambda u, t: f'<a href="{u}" target="_blank" rel="noopener"><span lang="en">{t}</span></a>'
    return [
        ("jadval", "Boblar bo‘yicha moslik", "<p>Har bir qatorda bob mazmuniga eng yaqin bo‘limlar ko‘rsatilgan. Bo‘lim nomlari asl tilida qoldirilgan. Chiziqcha shu dasturda alohida mos bo‘lim yo‘qligini bildiradi.</p>"
         + table(["Bob", "Edexcel GCSE Astronomy (1AS0)", "Cambridge A Level Physics (9702)", "IB Physics (2025)", "NGSS (AQSh)"],
                 [(f'<a href="bob-{b.BOB["n"]}.html">{b.BOB["n"]}. {b.BOB["title"]}</a>', *map(en, _MOS[b.BOB["n"]][:3]), _MOS[b.BOB["n"]][3].replace("-", "\u2011")) for b in boblar])),
        ("ngss", "NGSS kodlari nimani bildiradi", table(["Kod", "Kutilgan natija"], [
            ("MS-ESS1-1", "Yer, Oy va Quyosh modeli bilan Oy fazalari, tutilishlar va fasllarni tushuntirish."), ("HS-ESS1-1", "Quyosh umri va yadrodagi sintez energiyasini model bilan tushuntirish."),
            ("HS-ESS1-2", "Katta portlash nazariyasini spektr, galaktikalar harakati va modda tarkibi bilan asoslash."), ("HS-ESS1-3", "Yulduzlar hayoti davomida elementlar qanday hosil bo‘lishini tushuntirish."),
            ("HS-ESS1-4", "Quyosh sistemasida orbital harakatni matematik ifodalash va oldindan hisoblash."), ("HS-ESS1-6", "Meteoritlar va boshqa jismlar asosida Yerning ilk tarixini asoslash."),
            ("HS-PS2-1", "Kuch, massa va tezlanish bog‘lanishini tahlil qilish."), ("HS-PS2-4", "Butun olam tortishish qonuni bilan kuchlarni hisoblash.")])),
        ("izoh", "Moslikning chegarasi", ul(["Jadval mavzular yaqinligini ko‘rsatadi. U rasmiy akkreditatsiya yoki sertifikat emas.", "Darslik tartibi O‘zbekistonning 11-sinf dasturi va darsligiga mos. Xorijiy imtihonga tayyorlanayotgan o‘quvchi shu imtihonning rasmiy dasturini ham ko‘rib chiqishi kerak.",
            "Kosmonavtika bobidagi raketa va Gomon orbitalari yuqoridagi dasturlarning ko‘pidan chuqurroq berilgan."])),
        ("manbalar", "Rasmiy hujjatlar", ul([h("https://qualifications.pearson.com/en/qualifications/edexcel-gcses/astronomy-2017.html", "Pearson Edexcel GCSE (9–1) Astronomy, 1AS0"), h("https://www.cambridgeinternational.org/Images/664565-2025-2027-syllabus.pdf", "Cambridge International AS & A Level Physics 9702, 2025–2027"),
            h("https://www.ibo.org/programmes/diploma-programme/curriculum/sciences/physics/", "IB Diploma Programme: Physics"), h("https://www.nextgenscience.org/", "Next Generation Science Standards")])),
    ]
