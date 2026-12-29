"""50 mavzuli yangi mundarija (11_Ozbekiston_yangi_astronomiya_mundarijasi.pdf): tartib, raqam, eski mavzu mosligi, uch tilli nomlar va bosh sahifa.
Mavzular ro‘yxatini faqat shu yerda o‘zgartiring: index.html, moslik jadvali va audit shu ro‘yxatdan yasaladi."""
from qolip import *

# (yangi raqam, eski mavzu (N — yangi mavzu), paragraf, (uz, ru, en))
MAVZU = [
    ("1.1", 1, "1", ("Astronomiya: ilmiy dunyoqarash, tarix va Mirzo Ulug‘bek merosi", "Астрономия: научное мировоззрение, история и наследие Мирзо Улугбека", "Astronomy: the scientific world view, history and the legacy of Mirzo Ulugh Beg")),
    ("1.2", 2, "2–5", ("Osmon sferasi, ko‘rinma harakatlar va fasllar", "Небесная сфера, видимые движения и времена года", "The celestial sphere, apparent motions and the seasons")),
    ("1.3", 3, "6–8", ("Osmon koordinatalari, yulduz xaritalari va ko‘rinma kattalik", "Небесные координаты, звёздные карты и видимая звёздная величина", "Celestial coordinates, star maps and apparent magnitude")),
    ("1.4", 4, "9–12", ("Geografik kenglik, kulminatsiya va osmonning aylanishi", "Географическая широта, кульминация и вращение неба", "Latitude, culmination and the rotation of the sky")),
    ("1.5", "N1", "", ("Real osmon kuzatuvi, kundalik va raqamli planetariy", "Наблюдение настоящего неба, дневник и цифровой планетарий", "Observing the real sky, an observing diary and a digital planetarium")),
    ("1.6", 5, "13–14", ("Astronomik vaqt, vaqt mintaqalari va kalendarlar", "Астрономическое время, часовые пояса и календари", "Astronomical time, time zones and calendars")),
    ("1.7", 6, "15–17", ("Oy harakati, fazalar, tutilishlar va hijriy taqvim", "Движение Луны, фазы, затмения и лунный календарь хиджры", "The motion of the Moon, phases, eclipses and the Hijri calendar")),
    ("2.1", 7, "18–21", ("Quyosh tizimi: tuzilish, masshtab va sayyoralar ko‘rinishi", "Солнечная система: строение, масштаб и вид планет", "The Solar System: structure, scale and the appearance of the planets")),
    ("2.2", 8, "22–23", ("Osmon jismlarigacha masofa va o‘lchamlar", "Расстояния до небесных тел и их размеры", "Distances to celestial bodies and their sizes")),
    ("2.3", 9, "24–26", ("Astronomik birliklar, Kepler qonunlari va osmon jismlari massasi", "Астрономические единицы, законы Кеплера и массы небесных тел", "Astronomical units, Kepler’s laws and the masses of celestial bodies")),
    ("2.4", 10, "27", ("Ikki jism masalasi va kosmik tezliklar tushunchasi", "Задача двух тел и понятие космических скоростей", "The two-body problem and the idea of cosmic velocities")),
    ("3.1", 11, "28–32", ("Ko‘p to‘lqinli astronomiya, teleskoplar va Ulug‘bek rasadxonasi", "Многоволновая астрономия, телескопы и обсерватория Улугбека", "Multi-wavelength astronomy, telescopes and Ulugh Beg’s observatory")),
    ("3.2", 12, "33", ("Nurlanish qonunlari, spektr va yulduzlarning fizik tabiati", "Законы излучения, спектр и физическая природа звёзд", "Radiation laws, spectra and the physical nature of stars")),
    ("3.3", "N2", "", ("Raqamli detektorlar va astronomik fotometriya", "Цифровые детекторы и астрономическая фотометрия", "Digital detectors and astronomical photometry")),
    ("3.4", "N3", "", ("Ko‘p xabarchili astronomiya: gravitatsion to‘lqinlar va neytrinolar", "Многоканальная астрономия: гравитационные волны и нейтрино", "Multi-messenger astronomy: gravitational waves and neutrinos")),
    ("4.1", 13, "34–35", ("Quyosh: eng yaqin yulduz, fotosfera va dog‘lar", "Солнце: ближайшая звезда, фотосфера и пятна", "The Sun: our nearest star, the photosphere and sunspots")),
    ("4.2", 14, "36–38", ("Quyosh atmosferasi, energiyasi va kosmik ob-havo", "Атмосфера и энергия Солнца, космическая погода", "The Sun’s atmosphere, its energy and space weather")),
    ("4.3", 15, "39–40", ("Yer guruhidagi sayyoralar va Oy", "Планеты земной группы и Луна", "The terrestrial planets and the Moon")),
    ("4.4", 16, "41", ("Gigant sayyoralar, yo‘ldoshlar va halqalar", "Планеты-гиганты, спутники и кольца", "Giant planets, moons and rings")),
    ("4.5", 17, "42", ("Asteroidlar va mitti sayyoralar", "Астероиды и карликовые планеты", "Asteroids and dwarf planets")),
    ("4.6", 18, "43–44", ("Kometalar, meteorlar va meteoritlar", "Кометы, метеоры и метеориты", "Comets, meteors and meteorites")),
    ("4.7", 19, "45", ("Quyosh tizimining kelib chiqishi va evolutsiyasi", "Происхождение и эволюция Солнечной системы", "The origin and evolution of the Solar System")),
    ("5.1", "N4", "", ("Ekzoplanetalar: tranzit, radial tezlik va ochiq katalog", "Экзопланеты: транзит, лучевая скорость и открытый каталог", "Exoplanets: transits, radial velocity and an open catalogue")),
    ("5.2", "N5", "", ("Astrobiologiya: hayot uchun sharoit va yashashga yaroqlilik", "Астробиология: условия для жизни и обитаемость", "Astrobiology: conditions for life and habitability")),
    ("5.3", "N6", "", ("Biosignaturalar, texnosignaturalar va Yerdan tashqari hayotni ilmiy izlash", "Биосигнатуры, техносигнатуры и научный поиск внеземной жизни", "Biosignatures, technosignatures and the scientific search for life beyond Earth")),
    ("6.1", 20, "46–48", ("Yulduzlar masofasi, o‘lchami, rangi va harorati", "Расстояния до звёзд, их размеры, цвет и температура", "The distances, sizes, colours and temperatures of stars")),
    ("6.2", 21, "49–51", ("Yulduz kattaliklari, spektral sinflar va Gershprung–Rassel diagrammasi", "Звёздные величины, спектральные классы и диаграмма Герцшпрунга–Рассела", "Magnitudes, spectral classes and the Hertzsprung–Russell diagram")),
    ("6.3", 22, "52–53", ("Qo‘shaloq yulduzlar va massani aniqlash", "Двойные звёзды и определение масс", "Binary stars and measuring mass")),
    ("6.4", 23, "54", ("O‘zgaruvchan, sefeid, yangi va o‘tayangi yulduzlar", "Переменные звёзды, цефеиды, новые и сверхновые", "Variable stars, Cepheids, novae and supernovae")),
    ("6.5", 24, "55", ("Yulduzlar evolutsiyasi va yakuniy holatlar", "Эволюция звёзд и их конечные состояния", "Stellar evolution and end states")),
    ("6.6", "N7", "", ("Kimyoviy elementlarning koinotdagi kelib chiqishi", "Происхождение химических элементов во Вселенной", "The origin of the chemical elements in the Universe")),
    ("6.7", "N8", "", ("Ochiq astronomik ma’lumotlarni tahlil qilish va ilmiy xulosa", "Анализ открытых астрономических данных и научный вывод", "Analysing open astronomical data and drawing scientific conclusions")),
    ("7.1", 25, "56–57", ("Somon yo‘li: tuzilish, tarkib, aylanish va yulduz to‘dalari", "Млечный Путь: строение, состав, вращение и звёздные скопления", "The Milky Way: structure, composition, rotation and star clusters")),
    ("7.2", 26, "58", ("Gaz va chang tumanliklari", "Газовые и пылевые туманности", "Gas and dust nebulae")),
    ("7.3", 27, "59–60", ("Tashqi galaktikalar, radiogalaktikalar va kvazarlar", "Внешние галактики, радиогалактики и квазары", "Other galaxies, radio galaxies and quasars")),
    ("7.4", 28, "61", ("Koinotning kengayishi, qizil siljish va Habbl qonuni", "Расширение Вселенной, красное смещение и закон Хаббла", "The expanding Universe, redshift and Hubble’s law")),
    ("7.5", 29, "62", ("Galaktikalar taqsimoti, kosmik to‘r va katta miqyosli tuzilish", "Распределение галактик, космическая сеть и крупномасштабная структура", "The distribution of galaxies, the cosmic web and large-scale structure")),
    ("7.6", "N9", "", ("Katta portlash, relikt nurlanish, qorong‘i modda va qorong‘i energiya", "Большой взрыв, реликтовое излучение, тёмная материя и тёмная энергия", "The Big Bang, the cosmic microwave background, dark matter and dark energy")),
    ("8.1", "N10", "", ("Tinch maqsaddagi kosmik ilm-fan, sun’iy yo‘ldoshlar va kosmik muhitni asrash", "Мирная космическая наука, спутники и защита космической среды", "Peaceful space science, satellites and protecting the space environment")),
    ("9.1", 30, "63", ("Kosmonavtika: tarixi, ilmiy maqsadi va fanlararo aloqasi", "Космонавтика: история, научные цели и связь с другими науками", "Spaceflight: its history, scientific aims and links with other sciences")),
    ("9.2", 31, "64", ("Kosmik parvozning fizik prinsiplari", "Физические принципы космического полёта", "The physics of spaceflight")),
    ("9.3", 32, "65–66", ("Kosmik apparatlar: umumiy tuzilish va ilmiy vazifalar", "Космические аппараты: общее устройство и научные задачи", "Spacecraft: general structure and scientific tasks")),
    ("9.4", 33, "67", ("Markaziy gravitatsion maydondagi orbitalar", "Орбиты в центральном гравитационном поле", "Orbits in a central gravitational field")),
    ("9.5", 34, "68", ("Osmon jismlarining gravitatsion ta’sir sohalari", "Сферы гравитационного влияния небесных тел", "The gravitational spheres of influence of celestial bodies")),
    ("9.6", 35, "69–70", ("Sun’iy yo‘ldoshlarning orbitalari va vaqt o‘tishi bilan o‘zgarishi", "Орбиты искусственных спутников и их изменение со временем", "Satellite orbits and how they change with time")),
    ("9.7", 36, "71–72", ("Orbital missiyalar va kosmik muhit", "Орбитальные миссии и космическая среда", "Orbital missions and the space environment")),
    ("9.8", 37, "73", ("Oyga ilmiy missiyalar", "Научные миссии к Луне", "Scientific missions to the Moon")),
    ("9.9", 38, "74", ("Sayyoralararo ilmiy tadqiqotlar", "Межпланетные научные исследования", "Interplanetary scientific exploration")),
    ("9.10", 39, "75", ("Elliptik o‘tish orbitalari: astronomik tasavvur", "Эллиптические переходные орбиты: астрономическое представление", "Elliptical transfer orbits: an astronomical picture")),
    ("9.11", 40, "76", ("Sayyora yaqinida kosmik ilmiy kuzatuv", "Космические научные наблюдения вблизи планеты", "Scientific observation from space close to a planet")),
]
TAYYOR = {"1.1"}  # sahifalari yaratilgan va tekshirilgan mavzular (administrator tasdig‘i alohida)
CHORAK = {1: "I", 2: "I", 3: "II", 4: "II", 5: "III", 6: "III", 7: "IV", 8: "IV", 9: ""}
LAB = {"1.4": (1, "Joy kengligini kulminatsiya bo‘yicha aniqlash"), "2.3": (2, "Sayyora massasini yo‘ldoshi harakatidan topish"), "3.2": (3, "Yulduz haroratini Vin qonuni bilan aniqlash"), "4.3": (4, "Sayyoralarda erkin tushish tezlanishini o‘lchash"), "6.3": (5, "Qo‘shaloq yulduz massasini aniqlash"), "7.4": (6, "Habbl qonuni bo‘yicha masofani aniqlash"), "9.6": (7, "Sun’iy yo‘ldosh harakatidan Yer massasini aniqlash")}
_BOB = [6, 10, 12, 19, 24, 29, 40]  # avvalgi nashrda boblarning oxirgi mavzulari


def eski_fayl(n):
    """avvalgi nashrdagi sahifa: 5 → 1-5, 7 → 2-1"""
    bosh = 0
    for b, oxir in enumerate(_BOB, 1):
        if n <= oxir:
            return f"{b}-{n - bosh}"
        bosh = oxir


def index(s, eski=True):
    H1 = ("Astronomiya 11", "Астрономия 11", "Astronomy 11")
    lead = ("Uch tilli interaktiv darslik: haqiqiy suratlar, ovozli 3D modellar, kuzatuv va tekshiriladigan masalalar.", "Интерактивный учебник на трёх языках: реальные фотографии, озвученные 3D-модели, наблюдения и задачи с проверкой.", "An interactive textbook in three languages: real photographs, narrated 3D models, observing tasks and problems that are checked for you.")
    eyebrow = ("11-sinf · umumiy va maxsus yo‘nalish", "11 класс · общее и специальное направление", "Grade 11 · general and specialised course")
    body = (f'<section class="page-hero"><div class="container"><div class="hero-tools"><button class="voice-btn" type="button" data-f7-listen="">{SPK}<span>Tinglash</span></button></div><div class="eyebrow"{s.i(eyebrow)}>{eyebrow[0]}</div>{s.e("h1", H1)}{s.e("p", lead, "class=\"lead\"")}<div class="chips">'
            + "".join(f'<span class="chip {c}"{s.i(t)}>{t[0]}</span>' for t, c in ((("9 bob · 50 mavzu", "9 глав · 50 тем", "9 chapters · 50 topics"), "c"), (("39 umumiy · 11 maxsus", "39 общих · 11 специальных", "39 general · 11 specialised"), "g"), ((f"Yaratilgan: {len(TAYYOR)} mavzu", f"Создано тем: {len(TAYYOR)}", f"Topics made: {len(TAYYOR)}"), "a"))) + "</div></div></section>")
    body += '<div class="container" style="padding:1.5rem 0 3rem"><section class="doc-sec" id="mavzular">' + f'<h2{s.i(MAVZULAR)}{s.v(MAVZULAR)}>{MAVZULAR[0]}</h2>'
    for b in range(1, 10):
        nom = (f"{b}-bob, {CHORAK[b]} chorak", f"Глава {b}, {CHORAK[b]} четверть", f"Chapter {b}, Quarter {CHORAK[b]}") if b < 9 else ("9-bob. Maxsus yo‘nalish", "Глава 9. Специальное направление", "Chapter 9. Specialised course")
        body += f'<div class="card bobk{" maxsus" if b == 9 else ""}" id="bob{b}">{s.h3(nom)}'
        if b == 9:
            body += s.p(("Chuqurlashtirilgan 11 mavzu. Umumiy yo‘nalish uchun majburiy emas.", "11 углублённых тем. Для общего направления не обязательны.", "11 advanced topics. They are not required for the general course."), attr='class="muted"')
        body += "<ul class=\"mavzu-royxat\">"
        for r, old, par, t in MAVZU:
            if int(r.split(".")[0]) != b:
                continue
            tt = tuple(f"{r}. {x}" for x in t)
            if r in TAYYOR:
                k = r.replace(".", "-")
                body += f'<li class="tayyor"><b{s.i(tt)}{s.v(tt)}>{tt[0]}</b><span class="uch-link">' + "".join(f'<a class="btn {c}" href="{f}-{k}.html"{s.i(n)}>{n[0]}</a>' for f, n, c in (("mavzu", ("Mavzu bayoni", "Изложение темы", "Lesson"), "primary"), ("mashq", ("Mashq daftari", "Рабочая тетрадь", "Workbook"), "secondary"), ("masala", ("Masalalar daftari", "Тетрадь задач", "Problem book"), "secondary"))) + "</span></li>"
            else:
                body += f'<li><span{s.i(tt)}{s.v(tt)}>{tt[0]}</span>'
                if isinstance(old, int) and eski:
                    e = ("Avvalgi nashr sahifasi (o‘zbekcha)", "Страница прежнего издания (на узбекском)", "Page of the earlier edition (in Uzbek)")
                    body += f'<a class="eski" href="../mavzu-{eski_fayl(old)}.html"{s.i(e)}>{e[0]}</a>'
                elif not isinstance(old, int):
                    e = ("Yangi mavzu, hali yaratilmagan", "Новая тема, ещё не создана", "New topic, not made yet")
                    body += f'<small class="muted"{s.i(e)}>{e[0]}</small>'
                body += "</li>"
        body += "</ul></div>"
    body += "</section>"
    body += f'<section class="doc-sec" id="haqida" style="margin-top:1.2rem"><h2{s.i(HAQIDA)}{s.v(HAQIDA)}>{HAQIDA[0]}</h2>' + s.ul([
        ("Muallif: Meliqo‘ziyev D.J. Mundarija: 40 ta avvalgi mavzu (76 paragraf) va 10 ta yangi mavzu.", "Автор: Меликузиев Д. Ж. Содержание: 40 прежних тем (76 параграфов) и 10 новых.", "Author: Meliqo‘ziyev D.J. Contents: 40 earlier topics (76 sections) and 10 new ones."),
        ("Har bir haqiqiy suratning ostida muallifi, yili, manbasi va litsenziyasi yozilgan. 3D modellar va chizmalar sxema deb belgilangan.", "Под каждой реальной фотографией указаны автор, год, источник и лицензия. 3D-модели и рисунки помечены как схемы.", "Each real photograph has its author, year, source and licence below it. 3D models and drawings are marked as diagrams."),
        ("Matn uch tilda sun’iy nutq bilan oldindan yozib qo‘yilgan audio fayllardan o‘qiladi. Brauzer ovozi ishlatilmaydi.", "Текст на трёх языках звучит из заранее записанных аудиофайлов с синтезированной речью. Голос браузера не используется.", "The text is read in three languages from audio files recorded in advance with synthetic speech. The browser’s own voice is not used."),
        ("3D modeldagi Yer yuzasi xaritasi NASA Goddard kosmik markazining «Blue Marble» tasviridan olingan.", "Карта поверхности Земли в 3D-модели взята из изображения «Blue Marble» Центра космических полётов Годдарда NASA.", "The map of Earth’s surface in the 3D model comes from the “Blue Marble” image by NASA Goddard Space Flight Center."),
        ("Javoblaringiz va kuzatuvlaringiz faqat shu qurilmada saqlanadi.", "Ваши ответы и наблюдения хранятся только на этом устройстве.", "Your answers and observations are stored only on this device.")]) + "</section>"
    body += (f'<section class="doc-sec" id="muallif" style="margin-top:1.2rem"><h2{s.i(MUALLIF)}>{MUALLIF[0]}</h2><div class="author"><img src="img/muallif.webp" width="96" height="96" loading="lazy" {s.a(alt=("Muallif surati", "Фото автора", "Photo of the author"))}><div><b translate="no">Meliqo‘ziyev D.J.</b>'
             + s.e("p", ("Elektron darslik muallifi va tuzuvchisi.", "Автор и составитель электронного учебника.", "Author and editor of this electronic textbook."), 'class="muted"', v=False) + "</div></div></section></div>")
    return s.html(H1, lead, body, SKRIPT)


def royxat(s, h1, lead, modullar, ich):
    """Formulalar va lug‘at: hamma mavzudagi tayyor ro‘yxatlar boblar bo‘yicha bir sahifada. Ovozi yozilmagan, shuning uchun data-v yo‘q."""
    boblar = {}
    for r, _, _, t in MAVZU:
        k, tt = r.replace(".", "-"), tuple(f"{r}. {x}" for x in t)
        boblar.setdefault(r.split(".")[0], []).append(f'<h3 id="m{k}"><a href="mavzu-{k}.html"{s.i(tt)}>{tt[0]}</a></h3>{ich(modullar[r])}')
    body = (f'<section class="page-hero"><div class="container"><nav class="crumbs" {s.a(aria_label=YOL)}><a href="index.html"{s.i(BOSH)}>{BOSH[0]}</a> / <span{s.i(h1)}>{h1[0]}</span></nav>'
            + s.e("h1", h1, v=False) + s.e("p", lead, 'class="lead"', v=False) + "</div></section>")
    nom = lambda b: (f"{b}-bob", f"Глава {b}", f"Chapter {b}")
    toc = "".join(f'<li><a href="#bob{b}"{s.i(nom(b))}>{nom(b)[0]}</a></li>' for b in boblar)
    body += (f'<div class="container doc-layout"><aside class="toc" {s.a(aria_label=SAHM)}><h2{s.i(MUND)}>{MUND[0]}</h2><ol>{toc}</ol></aside><div class="doc">'
             + "".join(f'<section class="doc-sec" id="bob{b}"><h2{s.i(nom(b))}>{nom(b)[0]}</h2>{"".join(x)}</section>' for b, x in boblar.items()) + "</div></div>")
    return s.html(h1, lead, body, SKRIPT)


def formulalar(s, modullar):
    ich = lambda m: "".join(f'<div class="formula"{s.i(f)}>{f[0]}</div>' + s.e("p", soz, 'class="muted"', v=False) for tex, soz in m.FORMULA for f in [T(rf"\({tex}\)" if isinstance(tex, str) else tuple(rf"\({x}\)" for x in tex))])
    return royxat(s, FORMULALAR, ("Hamma mavzudagi asosiy formulalar va ularning so‘z bilan o‘qilishi. Mavzu nomini bossangiz, uning sahifasi ochiladi.", "Основные формулы всех тем и их чтение словами. Нажмите на название темы, чтобы открыть её страницу.", "The main formulas of every topic, with each one in words. Select a topic title to open its page."), modullar, ich)


def lugat(s, modullar):
    return royxat(s, LUGAT, ("Hamma mavzudagi tayanch tushunchalar va ularning ta’rifi. Mavzu nomini bossangiz, uning sahifasi ochiladi.", "Ключевые понятия всех тем и их определения. Нажмите на название темы, чтобы открыть её страницу.", "The key ideas of every topic and what they mean. Select a topic title to open its page."), modullar, lambda m: "<ul>" + "".join(s.e("li", t, v=False) for t in m.TUSHUNCHA) + "</ul>")
