# Ish rejasi: 50 mavzuli «Astronomiya 11»

Asos: `11_Ozbekiston_yangi_astronomiya_mundarijasi.pdf` (50 mavzu, 4 chorak, 9 bob) va «Yangi avlod darsliklari» skilli, 3.0.0-versiya.

## Hozirgi bosqich
1.1-mavzu namunasini administrator Dadaxon Melqo‘ziyev tasdiqladi (2026-12-26). Shu andoza bilan qolgan 49 mavzu yaratildi va texnik sinovdan o‘tdi (2026-12-27). Ular administrator ko‘rigini kutmoqda.

## Bosqichlar
| Bosqich | Mavzular | Soni | Saqlanadigan laboratoriya |
|---|---|---|---|
| 0. Namuna (tasdiqlangan) | 1.1 | 1 | |
| 1. I chorak (yaratildi, ko‘rik kutilmoqda) | 1.2–1.7, 2.1–2.4 | 10 | L1 (1.4), L2 (2.3) |
| 2. II chorak (yaratildi, ko‘rik kutilmoqda) | 3.1–3.4, 4.1–4.7 | 11 | L3 (3.2), L4 (4.3) |
| 3. III chorak (yaratildi, ko‘rik kutilmoqda) | 5.1–5.3, 6.1–6.7 | 10 | L5 (6.3) |
| 4. IV chorak (yaratildi, ko‘rik kutilmoqda) | 7.1–7.6, 8.1 | 7 | L6 (7.4) |
| 5. Maxsus yo‘nalish (yaratildi, ko‘rik kutilmoqda) | 9.1–9.11 | 11 | L7 (9.6) |

Har bosqich yakunida: bob BSB ishi, o‘zini baholash, yillik kuzatuv kundaligining navbatdagi sahifasi, 450 qatorli auditni yangilash va administratorga ko‘rsatish.

## Bitta mavzuning tayyor bo‘lish sharti
1. Mavzu bayoni, mashq daftari (kamida 1 ta haqiqiy ma’lumot jadvali) va 12 masala uch tilda.
2. Ovoz: har til uchun MP3. Aytilgan so‘zlar matn bilan solishtirilgan.
3. 3D: ovozli namoyish va mustaqil tajriba (faraz, kamida 4 o‘lchov, jadval, grafik, xatoni topish, xulosa).
4. Suratlar: muallif, yil, manba, litsenziya, o‘zgartirish belgisi.
5. Sinovlar o‘tgan: `tools/yechim.test.js`, `tools/sahifa.test.py`, telefon va kompyuter o‘lchamlari.

## Texnik tartib
Har mavzuning uch tilli matni `gen/mBBMM.py` da (umumiy qismlar `gen/andoza.py`, suratlar `gen/suratlar.py`), 3D sahnalari `js/model-B-M.js` da yoziladi. So‘ng:

    python3 gen/build.py      # sahifalar, tarjima, ovoz ro‘yxati
    python3 gen/ovoz.py       # MP3 (faqat o‘zgargan matn qayta yoziladi)
    node tools/yechim.test.js && python3 tools/sahifa.test.py
    python3 gen/hujjat.py     # moslik jadvali va audit

## Oldindan ma’lum masalalar
- **Hajm.** 50 mavzuning ovozi 1405 MB (24 kbit/s), GitHub Pages’ning 1 GB chegarasidan katta. Qaror kerak: ovozni alohida joyda saqlash yoki hajmni kamaytirish.
- **Eski sayt.** Avvalgi 40 mavzu, suratlar va modellar o‘z joyida turibdi. Yangi nashr `yangi/` papkasida quriladi va tasdiqdan keyingina asosiy sahifaga ulanadi.
