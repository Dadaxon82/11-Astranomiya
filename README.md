# Astronomiya 11

O‘zbekiston umumta’lim maktablarining 11-sinf o‘quvchilari uchun interaktiv elektron darslik.

**Sayt:** https://dadaxon82.github.io/11-Astranomiya/ (GitHub Pages yoqilgandan keyin ochiladi)

## Nima bor

- 7 bob, 40 mavzu. Har mavzuda nazariya, haqiqiy astronomik surat, interaktiv 3D model, bosqichma-bosqich tajriba va 10 savollik test.
- 40 mashq: javoblarni birligi bilan tekshiradi, yechim va namuna javoblar bor.
- 7 virtual laboratoriya, masalalar to‘plami, formulalar va glossariy.
- O‘qituvchi uchun dars rejalari va baholash mezonlari.
- [Xalqaro standartlarga moslik jadvali](standartlar.html): Edexcel 1AS0, Cambridge 9702, IB Physics, NGSS.

Mavzular tartibi: M. Mamadazimov, «Astronomiya», 11-sinf uchun darslik, Toshkent, 2018. Matn qayta yozilgan, kitob rasmlari ko‘chirilmagan.

## Papkalar

| Joy | Vazifasi |
|---|---|
| `gen/` | Darslik matni va sahifalarni yasaydigan Python dasturi |
| `gen/b1.py` … `b7.py` | Boblar matni |
| `gen/test10.py` | Testlarning qo‘shimcha savollari |
| `gen/foto.json`, `img/foto/` | Haqiqiy astronomik suratlar, izohi, muallifi va litsenziyasi |
| `js/`, `css/`, `vendor/` | Sayt dasturi, ko‘rinishi va kutubxonalar (three.js, KaTeX, shriftlar) |
| `tools/check_pages.py` | Ichki havolalarni tekshiradi |

## O‘zgartirish

HTML fayllarni qo‘lda tahrirlamang: ular har safar qayta yasaladi. `gen/` ichidagi matnni o‘zgartiring, so‘ng:

```bash
python3 -B gen/build.py .          # hamma sahifani qayta yasaydi
python3 tools/check_pages.py .     # havolalarni tekshiradi
python3 -m http.server             # http://localhost:8000 da ko‘rish
```

`css/` yoki `js/` o‘zgarsa, `gen/common.py` dagi `V` raqamini oshiring. Matn eski lotin imlosida (o‘, g‘, sh, ch) yoziladi, saytda ö, ğ, ş, ç ga dastur o‘zi o‘tkazadi.

## Muallif va litsenziya

Muallif: Meliqo‘ziyev D.J. Mazmun [CC BY-NC-SA 4.0](LICENSE), kod [MIT](LICENSE-CODE). `img/foto/` dagi suratlar o‘z mualliflarining litsenziyasida.
