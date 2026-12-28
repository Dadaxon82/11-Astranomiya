"""Tasdiqlangan 1.1-mavzu andozasi: mavzu moduli (gen/mBBMM.py) dagi mazmundan uchta sahifa yig‘adi.
Modulda bo‘ladigan nomlar: N, HAYOT, MAQSAD, ESLA, TUSHUNCHA, FORMULA, nazariya(s), MODEL_NOM, MODEL_T, MODEL_CH, REJA, noaniqlik(s), SI, XATO, TEST, BLITS, LOYIHA, REFLEKS, ADABIYOT, DARS, XARITA, BLUM_T, QIYOS,
MASHQ (lead, maqsad, foto, formula, misol, izoh, model, kuzatuv, xulosa), topshiriq(s), LEAD_M, masalalar(s); ixtiyoriy: qoshimcha(s) — bob yakuni bo‘limlari."""
from metodika import *
from mundarija import MAVZU, CHORAK
from qolip import *

RAQAM = {m[0]: m for m in MAVZU}
CROP = ("o‘lchami kichraytirilgan", "размер уменьшен", "resized")
CROP_L = ("o‘lchami kichraytirilgan, ustiga o‘lchov chiziqlari qo‘shilgan", "размер уменьшен, поверх добавлены измерительные линии", "resized, with measuring lines added")
HIS, OLC, MAL, GR, SIF, LOY, SUR, DAL = ("hisob", "расчёт", "calculation"), ("o‘lchash", "измерение", "measurement"), ("haqiqiy ma’lumot", "реальные данные", "real data"), ("jadval va grafik", "таблица и график", "table and graph"), ("sifat", "качественная", "qualitative"), ("loyiha", "проект", "project"), ("surat bilan", "с фотографией", "with a photograph"), ("dalil bilan", "с доказательством", "evidence-based")
MUAL, KUZ_ = ("mualliflik", "авторская", "original"), ("kuzatuv", "наблюдение", "observation")
SINT = ("o‘quv ma’lumoti", "учебные данные", "practice data")
TAY, ORT, MUR, IJO = ("tayanch", "базовый", "basic"), ("o‘rta", "средний", "intermediate"), ("murakkab", "сложный", "advanced"), ("ijodiy", "творческий", "creative")
DIQ, TAJ, KUN, MURV = ("Diqqatingizni jamlang", "Сосредоточьтесь", "Focus"), ("3D tajriba", "3D-опыт", "3D experiment"), ("Yillik kundalik", "Годовой дневник", "Year-long diary"), ("Murakkab vazifa", "Сложное задание", "Challenge")
OXIR = ("Endi berilganlarni yozing va masalani o‘zingiz bosqichma-bosqich yeching.", "Теперь запишите данные и решите задачу самостоятельно по шагам.", "Now write down the given values and solve the problem yourself, step by step.")
OXIR_O = ("Endi javobingizni dalil bilan yozing, keyin namuna bilan solishtiring.", "Теперь запишите ответ с доказательством, затем сравните с образцом.", "Now write your answer with evidence, then compare it with the sample.")
JAVLAR = ("Javoblar kaliti", "Ключ ответов", "Answer key")
XAVF = ("Xavfsizlik", "Безопасность", "Safety")
KUZ_XAVF = ("Kuzatuvga kattalar bilan chiqing, Quyoshga hech qanday asbob orqali qaramang.", "Выходите на наблюдения со взрослыми и не смотрите на Солнце ни через какие приборы.", "Go out to observe with an adult, and never look at the Sun through any instrument.")
STEAM = [("Tabiiy fan", "Естествознание", "Science"), ("Texnologiya", "Технология", "Technology"), ("Muhandislik", "Инженерия", "Engineering"), ("San’at", "Искусство", "Art"), ("Matematika", "Математика", "Mathematics")]
DAQ = [("0–5", ("Kirish", "Введение", "Introduction")), ("5–12", ("Ovozli namoyish", "Озвученная демонстрация", "Narrated demonstration")), ("12–25", ("Mustaqil tajriba", "Самостоятельный опыт", "Independent experiment")), ("25–35", ("Muhokama", "Обсуждение", "Discussion")), ("35–42", ("Mustahkamlash", "Закрепление", "Practice")), ("42–45", ("Yakun", "Итог", "Wrap-up"))]
FAN = [("Fan", "Наука", "Subject"), ("Astronomiyaga nima beradi?", "Что даёт астрономии?", "What does it give astronomy?"), ("Muhokama uchun savol", "Вопрос для обсуждения", "Question to discuss")]
# mavzuga bog‘liq bo‘lmagan bosqichlar; qolganlari modulning XARITA lug‘atida beriladi
XAR = {2: ("O‘quvchi «Dars oxirida men» ro‘yxatidan o‘z maqsadini tanlaydi.", "Ученик выбирает свою цель из списка «К концу урока я смогу».", "The student picks a personal goal from the “By the end of the lesson I can” list."), 5: ("Kamida to‘rt o‘lchov, har safar faqat bitta shart o‘zgaradi.", "Не менее четырёх измерений, каждый раз меняется только одно условие.", "At least four readings, changing only one condition each time."), 8: ("Jadval qatori grafikdagi nuqta va 3D dagi holat bilan bog‘lanadi.", "Строка таблицы связывается с точкой графика и состоянием 3D-сцены.", "Each table row is linked to a point on the graph and a state of the 3D scene."), 12: ("Jadvaldagi fan savollari guruhlarga bo‘linadi.", "Вопросы по предметам из таблицы распределяются по группам.", "The subject questions in the table are shared out between groups."), 13: ("Avval ovozli namoyish, keyin mustaqil tajriba.", "Сначала озвученная демонстрация, затем самостоятельный опыт.", "First the narrated demonstration, then the independent experiment."), 14: ("Mashq daftari, keyin masalalar daftari.", "Рабочая тетрадь, затем тетрадь задач.", "The workbook, then the problem book."), 15: PISA, 18: ("Ikki savolga yozma javob beriladi.", "Письменные ответы на два вопроса.", "Written answers to two questions."), 19: ("10 savolli test va 8 balli mezon.", "Тест из 10 вопросов и 8-балльные критерии.", "The 10-question test and the 8-mark criteria.")}


def foto(nom, w, h, muallif, yil, fayl, lic, alt, izoh, sayt="Wikimedia Commons", url=None, tur=None, ozg=CROP):
    LU = {"CC BY-SA 4.0": "by-sa/4.0", "CC BY-SA 3.0": "by-sa/3.0", "CC BY 4.0": "by/4.0", "CC BY 3.0": "by/3.0", "CC BY-SA 2.0": "by-sa/2.0", "CC BY 2.0": "by/2.0", "CC BY 2.5": "by/2.5", "CC BY-SA 3.0 IGO": "by-sa/3.0"}
    d = dict(src=f"img/foto/{nom}.webp", w=w, h=h, muallif=muallif, yil=yil, sayt=sayt, url=url or "https://commons.wikimedia.org/wiki/File:" + fayl.replace(" ", "_"), lic=lic, licurl=f"https://creativecommons.org/licenses/{LU[lic]}" if lic in LU else "https://creativecommons.org/publicdomain/zero/1.0" if lic == "CC0" else None, ozgarish=ozg, alt=alt, izoh=izoh)
    if tur:
        d["tur"] = tur
    return d


class Mavzu:
    def __init__(d, m):
        d.m, d.n = m, m.N
        _, d.eski, d.par, d.t = RAQAM[m.N]
        b, k = m.N.split(".")
        d.k, d.b, d.fid, d.model = f"{b}-{k}", int(b), f"A11-B{int(b):02d}-M{int(k):02d}", f"model-{b}-{k}.html"
        d.nom = tuple(f"{m.N}. {x}" for x in d.t)
        c = CHORAK[d.b]
        BN = {1: ("Osmonni kuzatish", "Наблюдение неба", "Observing the sky"), 2: ("Quyosh tizimi va tortishish", "Солнечная система и тяготение", "The Solar System and gravitation"),
              3: ("Nurlanish, asboblar va xabarchilar", "Излучение, приборы и вестники", "Radiation, instruments and messengers"), 4: ("Quyosh tizimi jismlari", "Тела Солнечной системы", "The bodies of the Solar System"),
              5: ("Boshqa dunyolar va hayot", "Другие миры и жизнь", "Other worlds and life"), 6: ("Yulduzlar", "Звёзды", "Stars"), 7: ("Galaktikalar va koinot", "Галактики и Вселенная", "Galaxies and the Universe"),
              8: ("Tinch kosmos", "Мирный космос", "Peaceful space"), 9: ("Kosmonavtika asoslari", "Основы космонавтики", "Foundations of spaceflight")}[d.b]
        d.yon = ("Maxsus yo‘nalish", "Специальное направление", "Specialised course") if d.b == 9 else ("Umumiy yo‘nalish", "Общее направление", "General course")
        d.bob = (f"{b}-BOB · {BN[0]} · {c} chorak", f"ГЛАВА {b} · {BN[1]} · {c} четверть", f"CHAPTER {b} · {BN[2]} · Term {c}") if c else tuple(f"{q} {b} · {x} · {y}" if q != "BOB" else f"{b}-BOB · {x} · {y}" for q, x, y in zip(("BOB", "ГЛАВА", "CHAPTER"), BN, ("maxsus yo‘nalish", "специальное направление", "specialised course")))
        d.bobq = (f"{b}-bob", f"Глава {b}", f"Chapter {b}")

    def yorliq(d, *q):
        return tuple(f"{d.n}. {x}" for x in q)

    # ---------------- mavzu bayoni ----------------
    def mavzu(d, s, oldingi, keyingi):
        m, B = d.m, []
        B.append(("kirish", ("Bugun nimani bilib olaman?", "Что я узнаю сегодня?", "What will I learn today?"),
            s.p(m.HAYOT) + s.h3(("Dars oxirida men:", "К концу урока я смогу:", "By the end of the lesson I can:")) + s.ul(m.MAQSAD) + s.h3(("Avval esga oling", "Сначала вспомните", "Recall first")) + s.ul(m.ESLA)
            + s.h3(("Tayanch tushunchalar", "Ключевые понятия", "Key ideas")) + s.ul(m.TUSHUNCHA) + s.h3(("Asosiy formulalar", "Основные формулы", "Main formulas")) + "".join(s.formula(*f) for f in m.FORMULA)))
        B.append(("nazariya", ("Nazariya", "Теория", "Theory"), m.nazariya(s)))
        B.append(("model3d", m.MODEL_NOM, s.m3d(d.model, m.MODEL_NOM, m.MODEL_T) + s.callout("info", ("Model chegarasi", "Границы модели", "Limits of the model"), m.MODEL_CH)))
        B.append(("reja", ("Reja bandlari (3 ta), 3D model bilan", "Пункты плана (3) с 3D-моделью", "Three guided parts with the 3D model"), s.e("p", ("Har bir band o‘z 3D sahnasini ochadi. Qadamlarni ketma-ket bajaring: taxminingiz saqlanadi va «Tushuntir» qadamida tekshiriladi.", "Каждый пункт открывает свою 3D-сцену. Выполняйте шаги по порядку: ваше предположение сохранится и будет проверено на шаге «Объясни».", "Each part opens its own 3D scene. Work through the steps in order: your prediction is saved and checked at the “Explain” step."), 'class="muted"')
            + "".join(s.reja(f"{d.fid}-R{i + 1}", r, d.model) for i, r in enumerate(m.REJA))))
        B.append(("noaniqlik", ("O‘lchash noaniqligi", "Погрешность измерения", "Measurement uncertainty"), m.noaniqlik(s)))
        B.append(("si", ("Sun’iy intellekt javobini tekshirish", "Проверка ответа искусственного интеллекта", "Checking an AI answer"), s.p(m.SI[0]) + s.ul(m.SI[1], "ol")))
        B.append(("xatolar", ("Noto‘g‘ri tasavvurlar", "Ошибочные представления", "Misconceptions"), s.jadval([("Fikr", "Мнение", "Idea"), ("Dalil nima deydi?", "Что говорят факты?", "What does the evidence say?")], m.XATO, th=True)))
        assert len(m.TEST) == 10
        B.append(("test", ("Nazorat testi (10 savol)", "Контрольный тест (10 вопросов)", "Test (10 questions)"), s.e("p", ("10 savol: bilish (1–3), qo‘llash (4–7), tahlil (8–10). Tekshirgandan keyin to‘g‘ri javob va izohi chiqadi.", "10 вопросов: знание (1–3), применение (4–7), анализ (8–10). После проверки появятся верный ответ и пояснение.", "10 questions: knowledge (1–3), application (4–7), analysis (8–10). After checking you will see the correct answer and an explanation."), 'class="muted"')
            + s.test(d.fid, [((BILISH, QOLLASH, TAHLIL)[(i > 2) + (i > 6)], *q) for i, q in enumerate(m.TEST)])))
        B.append(("blits", ("Blits-so‘rov", "Блиц-опрос", "Quick-fire questions"), s.e("p", ("Og‘zaki savollar: javobni ovoz chiqarib ayting, keyin «O‘qituvchi uchun» bo‘limidagi javoblar bilan solishtiring.", "Устные вопросы: ответьте вслух, затем сравните с ответами в разделе «Для учителя».", "Oral questions: say your answer aloud, then compare it with the answers in the “For the teacher” section."), 'class="muted"') + s.ul([q for q, _ in m.BLITS], "ol")))
        if hasattr(m, "qoshimcha"):
            B += m.qoshimcha(s)
        B.append(("loyiha", ("STEAM loyihasi va refleksiya", "STEAM-проект и рефлексия", "STEAM project and reflection"), s.p(m.LOYIHA[0]) + s.jadval([("Yo‘nalish", "Направление", "Area"), ("Guruh nima qiladi", "Что делает группа", "What the group does")], [[a, b] for a, b in zip(STEAM, m.LOYIHA[1])], th=True) + s.callout("warn", XAVF, m.LOYIHA[2])
            + s.h3(("Refleksiya", "Рефлексия", "Reflection")) + "".join(s.p(q) + f'<textarea class="mtext" rows="2" {s.a(aria_label=JAVOBINGIZ)}></textarea>' for q in m.REFLEKS)))
        B.append(("adabiyot", ("Adabiyotlar", "Литература", "References"), '<ul class="novoice manbalar">' + "".join(f'<li translate="no">{x}</li>' for x in m.ADABIYOT) + "</ul>"))
        tch = lambda bosh, ich: f'<details class="teacher"><summary{s.i(bosh)}{s.v(bosh)}>{bosh[0]}</summary>{ich}</details>'
        BF = [("Bosqich", "Этап", "Stage"), ("Faoliyat", "Деятельность", "Activity")]
        o = tch(("45 daqiqalik dars rejasi", "План урока на 45 минут", "Plan for a 45-minute lesson"), s.jadval([("Daqiqa", "Минуты", "Minutes"), *BF], [[a, b, c] for (a, b), c in zip(DAQ, m.DARS)]))
        X = {**XAR, **m.XARITA}
        assert len(X) == 20 and len(m.DARS) == 6, sorted(set(range(20)) - set(X))
        o += tch(("20 bosqichli dars xaritasi", "Карта урока из 20 этапов", "Lesson map in 20 stages"), s.jadval([("№", "№", "No."), *BF], [[str(i + 1), b, X[i]] for i, b in enumerate(BOSQICH)]))
        o += tch(("Blum bo‘yicha olti kognitiv daraja", "Шесть когнитивных уровней по Блуму", "Bloom’s six cognitive levels"), s.jadval([("Daraja", "Уровень", "Level"), ("O‘quvchi nima qiladi", "Что делает ученик", "What the student does")], [[b, r] for b, r in zip(BLUM, m.BLUM_T)]))
        o += tch(("Tajriba va loyihani baholash: 4 mezon, 8 ball", "Оценивание опыта и проекта: 4 критерия, 8 баллов", "Assessing the experiment and project: 4 criteria, 8 marks"), s.jadval(MEZON[0], MEZON[1:]) + s.p(BALL))
        o += s.h3(("Xorijiy dasturlar bilan qiyos", "Сравнение с зарубежными программами", "Comparison with programmes abroad")) + s.jadval([("Manba", "Источник", "Source"), ("U yerda qanday o‘tiladi", "Как это изучают там", "How it is taught there"), ("Bizda qanday qo‘llandi", "Как применили мы", "How we used it")], m.QIYOS)
        o += s.p(("Qiyos mazmun izchilligi bo‘yicha qilingan. U rasmiy muvofiqlik sertifikatini anglatmaydi.", "Сравнение сделано по последовательности содержания. Оно не означает официального сертификата соответствия.", "The comparison is about the order of content. It is not an official certificate of equivalence."))
        o += s.h3(("Blits-so‘rov javoblari", "Ответы на блиц-опрос", "Quick-fire answers")) + s.ul([tuple(f"<b>{a}</b> {b}" for a, b in zip(T(q), T(j))) for q, j in m.BLITS], "ol")
        o += s.h3(("Uy vazifasi", "Домашнее задание", "Homework")) + s.p(("Mashq daftaridagi 5–7-topshiriqlar va masalalar daftaridan kamida uch daraja bo‘yicha bittadan masala. Yillik kuzatuv kundaligini davom ettiring.", "Задания 5–7 из рабочей тетради и по одной задаче не менее чем трёх уровней из тетради задач. Продолжайте годовой дневник наблюдений.", "Tasks 5–7 from the workbook and one problem from each of at least three levels of the problem book. Continue your year-long observing diary."))
        B.append(("oqituvchi", ("O‘qituvchi uchun", "Для учителя", "For the teacher"), o))
        old = (f"mavzu-{oldingi.k}.html", oldingi.nom) if oldingi else ("index.html", MUND)
        ox = pager(s, old, (f"mashq-{d.k}.html", d.yorliq("Mashq daftari", "Рабочая тетрадь", "Workbook")))
        ek = (f"2018-yil darsligi: {d.eski}-mavzu, {d.par}-§", f"Учебник 2018 года: тема {d.eski}, § {d.par}", f"2018 textbook: topic {d.eski}, § {d.par}") if isinstance(d.eski, int) else ("Yangi mavzu", "Новая тема", "New topic")
        body = hero(s, [(d.bobq, f"index.html#bob{d.b}"), (d.n, None)], d.bob, d.nom, m.HAYOT, [(d.fid, "c"), (ek, "g"), (d.yon, "a")]) + uchlik(s, d.k, "mavzu") + hujjat(s, B, ox)
        return s.html(d.nom, m.HAYOT, body, SKRIPT)

    # ---------------- mashq daftari ----------------
    def mashq(d, s, *_):
        m, q = d.m, d.m.MASHQ
        tp = d.tops(s)
        assert len(tp) == 7
        k = [s.karta(t, d.model) for t in tp]
        H1 = d.yorliq("Mashq daftari", "Рабочая тетрадь", "Workbook")
        B = [("maqsad", ("Ushbu mashqda", "В этой работе", "In this workbook"), s.ul(q["maqsad"]) + s.foto(*q["foto"])),
            ("tushuncha", ("Eslab oling", "Запомните", "Remember"), s.formula(*q["formula"]) + s.callout("info", ("Misol", "Пример", "Example"), q["misol"])),
            ("diqqat", ("Diqqatingizni jamlang!", "Сосредоточьтесь!", "Focus!"), k[0] + k[1]),
            ("malumot", ("Haqiqiy ma’lumot bilan ishlash", "Работа с реальными данными", "Working with real data"), s.e("p", q["izoh"], 'class="muted"') + k[2] + k[3]),
            ("model3d", m.MODEL_NOM, s.m3d(d.model, m.MODEL_NOM, m.MODEL_T, q["model"]) + k[4]),
            ("kuzatuv", ("Osmon ostida: amaliy kuzatuv", "Под небом: практическое наблюдение", "Under the sky: practical observation"), (s.foto(*q["kuzatuv"]) if q.get("kuzatuv") else "") + k[5]),
            ("murakkab", ("Murakkab topshiriq", "Сложное задание", "Challenge task"), k[6] + s.h3(("Bir-birini baholash", "Взаимооценка", "Peer review")) + s.p(("Yechimingizni sherigingizniki bilan almashing. Birliklar hamma qadamda yozilganmi? Xulosa o‘lchangan songa tayanadimi? Bitta kuchli tomonini va bitta taklifni yozing.", "Обменяйтесь решениями с соседом. На всех ли шагах записаны единицы? Опирается ли вывод на измеренное число? Напишите одну сильную сторону и одно предложение.", "Swap solutions with a partner. Are the units written at every step? Does the conclusion rest on a measured number? Write one strength and one suggestion."))),
            ("xulosa", ("Mustaqil xulosa", "Самостоятельный вывод", "Your own conclusion"), s.p(q["xulosa"]) + f'<textarea class="mtext" rows="4" {s.a(aria_label=("Xulosam", "Мой вывод", "My conclusion"))}></textarea>'
                + s.ul([("Dalilda son va birlik bormi?", "Есть ли в доказательстве число и единица?", "Does the evidence include a number and a unit?"), ("Taxminni o‘lchangan natijadan ajratdingizmi?", "Отделили ли вы предположение от измеренного результата?", "Have you separated the prediction from the measured result?"), ("Xulosa boshidagi savolga javob beradimi?", "Отвечает ли вывод на исходный вопрос?", "Does the conclusion answer the original question?")])
                + s.p(("Endi o‘zingizni 8 balli mezon bo‘yicha baholang: faraz va reja, o‘lchash, tahlil, xulosa. Har biri 0 dan 2 ballgacha.", "Теперь оцените себя по 8-балльным критериям: гипотеза и план, измерение, анализ, вывод. Каждый от 0 до 2 баллов.", "Now mark yourself with the 8-mark criteria: prediction and plan, measuring, analysis, conclusion. Each is worth 0 to 2 marks.")))]
        ox = pager(s, (f"mavzu-{d.k}.html", d.yorliq("Mavzu bayoni", "Изложение темы", "Lesson")), (f"masala-{d.k}.html", d.yorliq("Masalalar daftari", "Тетрадь задач", "Problem book")))
        body = hero(s, [(d.bobq, f"index.html#bob{d.b}"), (d.n, f"mavzu-{d.k}.html"), (("Mashq daftari", "Рабочая тетрадь", "Workbook"), None)], d.bob, H1, q["lead"], [(f"{d.fid} · T01–T07", "c"), (("7 ta topshiriq", "7 заданий", "7 tasks"), "g")]) + uchlik(s, d.k, "mashq") + hujjat(s, B, ox)
        return s.html(H1, q["lead"], body, SKRIPT_Y)

    # ---------------- masalalar daftari ----------------
    def masala(d, s, oldingi, keyingi):
        M = d.mass(s)
        assert len(M) == 12
        K = [s.karta(m, d.model) for m in M]
        H1 = d.yorliq("Masalalar daftari", "Тетрадь задач", "Problem book")
        lead = ("12 ta mualliflik masalasi, to‘rt daraja: 3D sahna, ovozli shart va bosqichma-bosqich tekshiruv.", "12 авторских задач, четыре уровня: 3D-сцена, озвученное условие и проверка по шагам.", "12 original problems at four levels: a 3D scene, a narrated problem and step-by-step checking.")
        kal = [[m["id"][-3:], tuple(" ".join(T(y)[j] for b in m["band"] for y in b["yech"]) for j in range(3))] for m in M]
        B = [("boshlash", ("Qanday ishlaymiz?", "Как мы работаем?", "How do we work?"), s.p(("Har bir masalada 3D sahna va ovozli shart ochiladi. Yechimni qadamlab yozing. «Bajardim, tekshir» tugmasi birinchi xato qadamni ko‘rsatadi va nimani tuzatishni aytadi.", "В каждой задаче открываются 3D-сцена и озвученное условие. Записывайте решение по шагам. Кнопка «Готово, проверить» покажет первый ошибочный шаг и подскажет, что исправить.", "Each problem opens a 3D scene and a narrated statement. Write your solution step by step. The “Done, check” button shows the first wrong step and tells you what to fix.")) + s.ul([("Avval shartni tinglang yoki o‘qing va javobni chamalab ko‘ring.", "Сначала прослушайте или прочитайте условие и прикиньте ответ.", "First listen to or read the problem and estimate the answer."), ("Birliklarni har qadamda yozing. Kerakli belgilar tahrir oynasidagi tugmalarda bor.", "Записывайте единицы на каждом шаге. Нужные знаки есть на кнопках редактора.", "Write the units at every step. The symbols you need are on the editor’s buttons."), ("Yechgach, «O‘xshash yangi masala»ni ham bajaring: vaziyat o‘sha, sonlar boshqa.", "После решения выполните и «Похожую новую задачу»: ситуация та же, числа другие.", "After solving, try the “Similar new problem” too: same situation, different numbers.")])),
            ("tayanch", ("Tayanch masalalar", "Базовые задачи", "Basic problems"), "".join(K[:3])), ("orta", ("O‘rta darajadagi masalalar", "Задачи среднего уровня", "Intermediate problems"), "".join(K[3:7])), ("murakkab", ("Murakkab masalalar", "Сложные задачи", "Advanced problems"), "".join(K[7:10])), ("ijodiy", ("Ijodiy va tadqiqot masalalari", "Творческие и исследовательские задачи", "Creative and research problems"), "".join(K[10:])),
            ("oqituvchi", ("O‘qituvchi uchun", "Для учителя", "For the teacher"), f'<details class="teacher"><summary{s.i(JAVLAR)}{s.v(JAVLAR)}>{JAVLAR[0]}</summary>' + s.jadval([("Masala", "Задача", "Problem"), ("Javob va yechim", "Ответ и решение", "Answer and solution")], kal, th=True) + "</details>" + s.p(("Masalalar rasmiy imtihon savollari emas, ular shu mavzu uchun yozilgan. Ochiq savollarda javobning dalili baholanadi.", "Задачи не являются официальными экзаменационными вопросами, они написаны для этой темы. В открытых вопросах оценивается доказательство ответа.", "The problems are not official exam questions; they were written for this topic. In open questions the evidence for the answer is assessed.")))]
        kk = (f"mavzu-{keyingi.k}.html", keyingi.nom) if keyingi else ("index.html", MUND)
        ox = pager(s, (f"mashq-{d.k}.html", d.yorliq("Mashq daftari", "Рабочая тетрадь", "Workbook")), kk)
        body = hero(s, [(d.bobq, f"index.html#bob{d.b}"), (d.n, f"mavzu-{d.k}.html"), (("Masalalar daftari", "Тетрадь задач", "Problem book"), None)], d.bob, H1, lead, [(f"{d.fid} · O01–O12", "c"), (("12 ta masala", "12 задач", "12 problems"), "g"), (("4 daraja", "4 уровня", "4 levels"), "a")]) + uchlik(s, d.k, "masala") + hujjat(s, B, ox)
        return s.html(H1, lead, body, SKRIPT_Y)

    def _r(d, L, h):
        for i, x in enumerate(L):
            x["id"] = f"{d.fid}-{h}{i + 1:02d}"
        return L

    def tops(d, s):
        return d._r(d.m.topshiriq(s), "T")

    def mass(d, s):
        L = d._r(d.m.masalalar(s), "O")
        for i, x in enumerate(L):
            x["chips"] = [((TAY, TAY, TAY, ORT, ORT, ORT, ORT, MUR, MUR, MUR, IJO, IJO)[i], ""), (x.pop("tur"), "v"), (MUAL, "a")]
        return L


def malumot(M):
    """data/masala-B-M.json: 3D sahna holati va ovozli shart"""
    o = {}
    for m in M:
        giv = {}
        for b in m["band"]:
            giv.update(b.get("y", {}).get("giv", {}))
        savol = tuple(" ".join(T(b["q"])[j] for b in m["band"]) for j in range(3))
        o[m["id"]] = dict(s=m["s"], P=m["P"], h=m["h"], giv=giv, say=[list(T(m["shart"])), list(savol), list(OXIR if any("y" in b or "ans" in b for b in m["band"]) else OXIR_O)])
        if "pm" in m:
            o[m["id"]]["pm"] = m["pm"]
    return o


# ---------------- qisqa yozuv ----------------
def K(shart, s, P, h, *band, tur=None, chips=None, rasm="", **kw):
    """karta: tur — masala turi (masalalar daftari), chips — mashq belgilari"""
    d = dict(shart=shart, s=s, P=P, h=h, band=list(band), rasm=rasm, **kw)
    if tur:
        d["tur"] = tur
    if chips:
        d["chips"] = [(c, ("v", "c", "a")[i % 3]) for i, c in enumerate(chips)]
    return d


def Y(q, giv, rel, ans, g, yech, conv=0, xul=None, **kw):
    """qadamli tekshiriladigan savol; rel — bir yoki bir necha bog‘lanish, oxirgisining chap tomoni topiladi"""
    rel = [rel] if isinstance(rel, str) else rel
    y = dict(giv={k: list(v) for k, v in giv.items()}, rel=rel, find=rel[-1].split("=")[0], ans=list(ans), conv=conv, g=list(g), **kw)
    if xul:
        y["xul"] = list(xul)
    return dict(q=q, y=y, yech=yech if isinstance(yech, list) else [yech])


def A(q, ans, yech, tol=.02):
    return dict(q=q, ans=[list(ans)], tol=tol, yech=[T(yech)])


def O(q, *yech):
    return dict(q=q, yech=list(yech))


# ---------------- bob yakuni: BSB, o‘zini baholash, yillik kundalik ----------------
def ochiq(s, savol, namuna):
    """yozma savol: namuna javob va o‘zini tekshirish tugmalari"""
    return f'<div class="sub" data-model="1">{s.p(savol)}<textarea class="mtext" rows="4" {s.a(aria_label=JAVOBINGIZ)}></textarea><details class="sol"><summary{s.i(NAMUNA)}>{NAMUNA[0]}</summary>{s.p(namuna)}<div class="ans-row"><button class="secondary" type="button" data-self="ok"{s.i(MOS)}>{MOS[0]}</button><button class="secondary" type="button" data-self="re"{s.i(QAYTAO)}>{QAYTAO[0]}</button></div></details></div>'


def bob_yakuni(s, bob, test, hisob, yozma, malaka, kundalik_ich):
    """test — 8 ta (daraja, savol, variantlar, javob, izoh); hisob — 3 ta s.sub; yozma — 3 ta (savol, namuna); malaka — (men qila olaman, qayta o‘qish) juftlari"""
    assert len(test) == 8 and len(hisob) == 3 and len(yozma) == 3
    b1 = s.p(("Bob bo‘yicha summativ baholash (BSB). Vaqt 40 minut, jami 20 ball. A qism: 8 ta test, har biri 1 ball. B qism: 3 ta hisob, har biri 2 ball. C qism: 3 ta yozma javob, har biri 2 ball.", "Суммативное оценивание по главе. Время 40 минут, всего 20 баллов. Часть A: 8 тестовых вопросов по 1 баллу. Часть B: 3 расчёта по 2 балла. Часть C: 3 письменных ответа по 2 балла.", "Summative assessment for the chapter. Time: 40 minutes, 20 marks in total. Part A: 8 multiple-choice questions, 1 mark each. Part B: 3 calculations, 2 marks each. Part C: 3 written answers, 2 marks each.")) \
        + s.h3(("A qism. Test", "Часть A. Тест", "Part A. Multiple choice")) + s.test(f"A11-B{bob:02d}-BSB", test) \
        + s.h3(("B qism. Hisob", "Часть B. Расчёты", "Part B. Calculations")) + "".join(s.sub(q) for q in hisob) \
        + s.h3(("C qism. Yozma javob", "Часть C. Письменный ответ", "Part C. Written answers")) + s.p(("Har bir javob uchun: 1 ball to‘g‘ri fikrga, 1 ball dalil yoki songa.", "За каждый ответ: 1 балл за верную мысль, 1 балл за доказательство или число.", "For each answer: 1 mark for a correct idea and 1 mark for evidence or a number.")) + "".join(ochiq(s, q, n) for q, n in yozma) \
        + s.jadval([("Ball", "Баллы", "Marks"), ("Daraja", "Уровень", "Level"), ("Keyingi qadam", "Следующий шаг", "Next step")], [
            ["18–20", ("a’lo", "отлично", "excellent"), ("Masalalar daftarining ijodiy qismini bajaring.", "Выполните творческую часть тетради задач.", "Do the creative part of the problem book.")],
            ["14–17", ("yaxshi", "хорошо", "good"), ("Xato qilgan savollaringiz mavzusini qayta ko‘ring.", "Повторите темы, где были ошибки.", "Look again at the topics where you made mistakes.")],
            ["9–13", ("qoniqarli", "удовлетворительно", "satisfactory"), ("3D namoyishlarni qayta ko‘ring va tayanch masalalarni ishlang.", "Пересмотрите 3D-демонстрации и решите базовые задачи.", "Watch the 3D demonstrations again and solve the basic problems.")],
            ["0–8", ("hali yetarli emas", "пока недостаточно", "not yet enough"), ("O‘qituvchi bilan birga har mavzuning tayanch tushunchalaridan boshlang.", "Начните с учителем с ключевых понятий каждой темы.", "Start with your teacher from the key ideas of each topic.")]], ("Baholash jadvali tavsiya sifatida berilgan, rasmiy BSB topshirig‘i o‘rnini bosmaydi.", "Шкала рекомендательная и не заменяет официальное задание.", "The scale is a recommendation and does not replace an official assessment."), th=True)
    b2 = s.p(("Har bir qatorni o‘qing va daftaringizga 0, 1 yoki 2 yozing: 0 hali emas, 1 yordam bilan, 2 mustaqil. 1 yoki 0 bo‘lsa, ko‘rsatilgan mavzuga qayting.", "Прочитайте каждую строку и запишите в тетрадь 0, 1 или 2: 0 — пока нет, 1 — с помощью, 2 — самостоятельно. Если 1 или 0, вернитесь к указанной теме.", "Read each line and write 0, 1 or 2 in your notebook: 0 means not yet, 1 with help and 2 on my own. If it is 1 or 0, go back to the topic shown.")) \
        + s.jadval([("Men qila olaman", "Я умею", "I can"), ("Mavzu", "Тема", "Topic")], [list(x) for x in malaka], th=True) + s.p(("Eng katta yutug‘im va keyingi maqsadim:", "Моё главное достижение и следующая цель:", "My biggest success and my next goal:")) + f'<textarea class="mtext" rows="3" {s.a(aria_label=JAVOBINGIZ)}></textarea>'
    return [("bsb", (f"{bob}-bob yakuni: BSB", f"Итог главы {bob}: суммативное оценивание", f"End of chapter {bob}: summative assessment"), b1), ("baho", ("O‘zini baholash", "Самооценка", "Self-assessment"), b2), ("kundalik", ("Yillik kuzatuv kundaligi", "Годовой дневник наблюдений", "Year-long observing diary"), kundalik_ich)]
