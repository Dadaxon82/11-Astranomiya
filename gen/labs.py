"""11-sinf Astronomiya: laboratoriya va kuzatish ishlari ro'yxati (tuzilma).
`lec` — nazariy asos bo'lgan mavzu raqami; `kind` — ish turi (build.KIND). Bajarish tartibi, jadval va hisob keyingi bosqichda qo'shiladi."""

_B = [
    (1, "Yulduz xaritasi va Stellarium bilan ishlash", 3, "virtual",
     "Harakatlanuvchi yulduz xaritasi va Stellarium dasturi yordamida berilgan sana va vaqtda osmon ko‘rinishini aniqlash, yoritqichlarning koordinatalarini o‘lchash.",
     ["Harakatlanuvchi yulduz xaritasi", "Kompyuter yoki planshet, Stellarium (bepul dastur)", "Kuzatish daftari"]),
    (2, "Gnomon yordamida Quyosh balandligi va geografik kenglikni aniqlash", 4, "kuzatish",
     "Gnomon soyasining uzunligi bo‘yicha Quyoshning tush paytidagi balandligini o‘lchash va maktab joylashgan joyning geografik kengligini hisoblash.",
     ["Vertikal tayoq (gnomon) yoki shtativ", "Ruletka, shovun, kompas", "Gorizontal tekis sirt", "Aniq vaqt manbai (telefon)"]),
    (3, "Oy fazalarini kuzatish va sinodik oyni aniqlash", 13, "kuzatish",
     "Bir oy davomida Oy fazalari va uning yulduzlarga nisbatan siljishini kuzatib, sinodik oy davomiyligini baholash.",
     ["Kuzatish daftari va Oy fazalari jadvali", "Durbin (ixtiyoriy)", "Stellarium yoki Oy taqvimi (tekshirish uchun)"]),
    (4, "Linzali teleskop modelini yig‘ish va kattalashtirishni aniqlash", 15, "tajriba",
     "Ikki linzadan Kepler teleskopi modelini yig‘ish, uning kattalashtirishini fokus masofalari orqali hisoblash va tajribada tekshirish.",
     ["Ikki yig‘uvchi linza (F₁ ≈ 50 sm, F₂ ≈ 5 sm)", "Optik skamya yoki karton quvur", "Chizg‘ich, uzoqdagi shkala (nishon)"]),
    (5, "Yupiter yo‘ldoshlari orqali Kepler III qonunini tekshirish va Yupiter massasini aniqlash", 10, "virtual",
     "Galiley yo‘ldoshlarining Yupiterdan uzoqlashishini bir necha kecha davomida o‘lchab (Stellarium yoki tayyor tasvirlar), davr va orbita radiusini aniqlash va Yupiter massasini hisoblash.",
     ["Stellarium yoki Yupiter tasvirlari to‘plami", "Jadval muharriri yoki Python (Google Colab)", "Kalkulyator"]),
    (6, "Quyosh dog‘lari bo‘yicha Quyoshning aylanish davrini aniqlash", 20, "virtual",
     "Ketma-ket kunlarda olingan Quyosh tasvirlarida (SDO/SOHO arxivi) dog‘lar siljishini o‘lchab, Quyoshning ekvatordagi aylanish davrini aniqlash.",
     ["Quyosh tasvirlari (NASA SDO arxivi) yoki proyeksion ekranli teleskop", "Shaffof koordinata to‘ri", "Chizg‘ich, transportir"]),
    (7, "Yulduzlar spektrlarini tasniflash va Gershprung–Rassel diagrammasini qurish", 22, "virtual",
     "Yulduzlar spektrlari namunalarini spektral sinflarga ajratish va yorqin yulduzlar ma’lumotlari bo‘yicha G–R diagrammasini qurish.",
     ["Yulduz spektrlari atlasi (raqamli)", "Yaqin va yorqin yulduzlar katalogidan jadval", "Jadval muharriri yoki Python"]),
    (8, "Tranzit egri chizig‘i bo‘yicha ekzosayyora o‘lchamini aniqlash", 25, "virtual",
     "Kosmik teleskop (Kepler/TESS) yorqinlik egri chizig‘idan tranzit chuqurligi va davrini o‘lchab, ekzosayyora radiusini va orbitasini baholash.",
     ["Tranzit yorqinlik egri chizig‘i ma’lumotlari", "Jadval muharriri yoki Python (Google Colab)", "Yulduz parametrlari jadvali"]),
    (9, "Galaktikalar spektrlari bo‘yicha Xabbl doimiysi va Koinot yoshini aniqlash", 28, "virtual",
     "Galaktikalar spektridagi qizilga siljishni o‘lchash, ularning masofalari bilan taqqoslab Xabbl doimiysini topish va Koinot yoshini baholash.",
     ["Galaktikalar spektrlari va masofalari jadvali", "Jadval muharriri yoki Python", "Kalkulyator"]),
]

B = [dict(n=n, title=t, lec=l, kind=k, goal=g, equip=e) for n, t, l, k, g, e in _B]
