# Astronomiya — 11-sinf uchun interaktiv elektron darslik

Umumta’lim maktablarining 11-sinf o‘quvchilari uchun xalqaro talablar (IB, Cambridge, Pearson Edexcel, NGSS, IAU OAE) asosidagi ochiq elektron darslik. Tuzilma va dizayn «[Umumiy fizika](https://github.com/Dadaxon82/Umumiy-fizika)» darsligi asosida.

Sayt: https://dadaxon82.github.io/11-Astranomiya/ (GitHub Pages yoqilgandan keyin)

## Tarkibi

| Bo‘lim | Fayllar |
|---|---|
| Bosh sahifa | `index.html` |
| 30 ta mavzu, 6 modul (osmon sferasi → osmon mexanikasi → astrofizika usullari → Quyosh tizimi → yulduzlar → galaktikalar va kosmologiya) | `mavzu1.html` … `mavzu30.html` |
| Laboratoriyaga kirish va 9 ta laboratoriya ishi (kuzatish, tajriba, virtual) | `laboratoriya.html`, `lab1.html` … `lab9.html` |
| Annotatsiya va tuzilma | `annotatsiya.html` |
| Xalqaro dasturlarga muvofiqlik | `standartlar.html` |

Hozircha mavzu va laboratoriya sahifalari — skelet: maqsad, reja va tayanch tushunchalar to‘ldirilgan, qolgan bo‘limlar «Tayyorlanmoqda» deb belgilangan.

## Sahifalarni yangilash

HTML sahifalar qo‘lda tahrirlanmaydi — ular generator bilan yasaladi:

```
python gen/build.py .
python tools/check_pages.py .   # ichki havolalarni tekshirish
```

- `gen/mavzular.py` — modullar va mavzular (sarlavha, maqsad, reja, tayanch tushunchalar)
- `gen/labs.py` — laboratoriya ishlari
- `gen/build.py` — sahifa shablonlari, `gen/common.py` — sarlavha, menyu, footer

## Litsenziya

Darslik matni — CC BY-NC-SA 4.0; dastur kodi (`js/`, `gen/`, `tools/`) — MIT (`LICENSE-CODE`). `vendor/` dagi KaTeX va shriftlar — o‘z litsenziyalari asosida.
