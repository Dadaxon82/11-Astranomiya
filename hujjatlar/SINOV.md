# Sinov hisoboti: 50 mavzu (2026-12-27)

Faqat bajarilgan sinovlar yozilgan. Qamrov: 1.1–9.11, 150 sahifa, uch til, ya’ni 450 sahifa-til kombinatsiyasi ([audit](audit-450.csv)). Administrator hozircha faqat 1.1-mavzuni tasdiqlagan.

| Nima | Soni |
|---|---|
| Mavzu bayoni, mashq daftari, masalalar daftari | 50 + 50 + 50 |
| Masalalar (har mavzuda 12, to‘rt daraja) | 600 |
| Mashq topshiriqlari | 350 |
| Test savollari (to‘qqiz BSB bilan) | 572 |
| 3D modellar va sahnalar | 50 va 201 |
| Laboratoriyalar | L1 (1.4), L2 (2.3), L3 (3.2), L4 (4.3), L5 (6.3), L6 (7.4), L7 (9.6) |
| Ovoz, daqiqa | UZ 2591.8, RU 2229.2, EN 2585.9 |

## Sinovlar
| Nima tekshirildi | Qanday | Natija |
|---|---|---|
| Masala va topshiriq yechimlari | `tools/yechim.test.js`: to‘g‘ri yechim qabul qilinadi, 10 % xato javob rad etiladi, odatiy xatolar aniq qadamni ko‘rsatadi | 1367/1367 |
| Bitta javobli savollar | `tools/javob.test.js`: to‘g‘ri son va birlik qabul qilinadi, birliksiz va xato javob rad etiladi, uch tilda | 1551/1551. Bu sinov yakunda qo‘shildi: 1.2–9.11 dagi ayrim savollar «km/s», «a.b.», «pk» kabi birlikli to‘g‘ri javobni qabul qilmayotgan edi, tuzatildi |
| Tarjima | har bir matn kaliti RU va EN lug‘atida bor, boshqa til aralashmagan | 81506 matn, 0 ta kamchilik |
| Ovoz fayllari | har bir ovozli bo‘lak uch tilda bor va vaqti fayl ichida | 64341 bo‘lak, 0 ta kamchilik |
| Ovoz va matn mosligi, UZ va EN | nutq xizmati qaytargan so‘zlar yuborilgan matn bilan harfma-harf solishtirildi | hammasi mos |
| Ovoz va matn mosligi, RU | matn va ovoz bir manbadan; I chorakdan 37 ta tasodifiy bo‘lak nutqni taniydigan dastur bilan qayta yozilgan | II chorakdan boshlab ruscha ovoz bunday dastur bilan tekshirilmagan, inson tinglashi kerak |
| O‘qilmaydigan belgi (², ₁, √, ° …) | ovoz matnida qolgan bo‘lsa, yozish to‘xtaydi | 0 ta |
| Ichki havolalar | fayl, langar, 3D sahna nomi | 7741 ta, 0 ta xato |
| Tashqi manbalar | qidiruvda topilgan yoki ochib ko‘rilgan; yakunda 15 ta shubhali manzil qayta ochildi | ikkitasi yangi manzilga almashtirildi. Science, Nature, Britannica va SIMBAD avtomatik so‘rovni rad etadi, ularni qo‘lda ochib ko‘rish kerak |
| Ko‘rinish | Chrome, 390 va 1280 px, uch til, 150 sahifa | yon tomonga chiqib ketish, buzilgan surat, tarjimasiz matn yo‘q |
| 3D namoyish | 50 modelning har qadami brauzerda ovozsiz, tezlashtirib oxirigacha yurgizildi | 393 qadam, hammasi yakunlandi, xato yo‘q |
| Mustaqil tajriba | har mavzu yaratilganda boshidan oxirigacha: faraz, o‘lchovlar, xato qatorni topish, xulosa | hammasi yakunlandi |

## Qayta tekshiruv (2026-12-29, saytga joylangandan keyin)
| Nima topildi | Holati |
|---|---|
| Ovoz papkalari `audio/` ichida emas, asosiy papkada edi: bosh sahifa va masala yechimi izohlaridan boshqa hech bir sahifada ovoz chiqmasdi | tuzatildi |
| `gen/build.py` yo‘q faylga (`foto.json`) murojaat qilib to‘xtardi | tuzatildi |
| Formulalar, lug‘at, muallif bo‘limi, 404 sahifasi va LICENSE yangi nashrga o‘tmagan edi | qo‘shildi |
| Til tugmasi kontrasti, tinglash tugmasi nomi, jadvalni klaviatura bilan surish (WCAG 2.2 AA) | tuzatildi |

Tuzatishdan keyin: 203 sahifa va 404 sahifasi Chrome’da RU 390 px (qorong‘i) va EN 320 px (yorug‘) da ochildi: konsol xatosi, yon tomonga chiqish, tarjimasiz matn va axe xatosi yo‘q. 50 mavzuning hammasida 3D ovozli namoyish bosildi, ovoz va subtitr boshlandi. Tinglash tugmasi 5 sahifada uch tilda sinaldi. 1.1–9.11 test savollarining javobi va izohi qayta o‘qildi, xato javob topilmadi.

## Tekshirilmagan
- Haqiqiy telefon va planshet (telefon o‘lchami kompyuterdagi brauzerda sinaldi), Safari va Firefox.
- Sinfda sinab ko‘rish; ruscha va inglizcha matnni til mutaxassisi o‘qib chiqishi.
- Ovoz inson tomonidan boshidan oxirigacha tinglanmagan; ruscha urg‘ular ham. Ovozli namoyish real vaqtda to‘liq kuzatilmagan.

## Hajm
Ovoz 7407 daqiqa, 1405 MB (24 kbit/s MP3). GitHub Pages chegarasi 1 GB, shuning uchun ovozni alohida joyda saqlash yoki hajmni kamaytirish haqida qaror kerak.
