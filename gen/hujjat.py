"""Hujjatlar: moslik jadvali, ish rejasi va 450 qatorli audit (gen/mundarija.py ro‘yxatidan). Holatlar qo‘lda emas, fayllar va hujjatlar/sinov.json dan olinadi."""
import csv, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mundarija import MAVZU, CHORAK, LAB, eski_fayl
from qolip import ROOT

H = os.path.join(ROOT, "hujjatlar")
TUR = [("mavzu", "Mavzu bayoni"), ("mashq", "Mashq daftari"), ("masala", "Masalalar daftari")]
TILLAR = [("uz", "O‘zbekcha"), ("ru", "Ruscha"), ("en", "Inglizcha")]


def bor(*p):
    return os.path.exists(os.path.join(ROOT, *p))


def yoz(nom, bosh, qator):
    with open(os.path.join(H, nom), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(bosh)
        w.writerows(qator)
    print(nom, len(qator), "qator")


if __name__ == "__main__":
    os.makedirs(H, exist_ok=True)
    assert len(MAVZU) == 50 and [m[1] for m in MAVZU if isinstance(m[1], int)] == list(range(1, 41)) and sum(isinstance(m[1], str) for m in MAVZU) == 10
    ms = []
    for r, old, par, t in MAVZU:
        b = int(r.split(".")[0])
        lab = LAB.get(r)
        ms.append([r, b, CHORAK[b] or "—", "umumiy" if b < 9 else "maxsus", t[0], t[1], t[2], old if isinstance(old, int) else "yangi (" + old + ")", "§" + par if par else "—", f"mavzu-{eski_fayl(old)}.html" if isinstance(old, int) else "—", f"L{lab[0]}. {lab[1]}" if lab else ""])
    yoz("moslik-jadvali.csv", ["Yangi raqam", "Bob", "Chorak", "Yo‘nalish", "Mavzu (UZ)", "Mavzu (RU)", "Mavzu (EN)", "Eski mavzu", "Paragraf", "Eski sahifa", "Saqlanadigan laboratoriya"], ms)
    with open(os.path.join(H, "sinov.json"), encoding="utf-8") as fh:
        S = json.load(fh)
    TASDIQ = {"1.1"}  # administrator tasdiqlagan mavzular
    au = []
    for r, old, par, t in MAVZU:
        k = r.replace(".", "-")
        for f, fn in TUR:
            for l, ln in TILLAR:
                sah = f"{f}-{k}"
                if not bor(sah + ".html"):
                    au.append([r, t[0], fn, ln, sah + ".html"] + ["yaratilmagan"] * 8 + ["boshlanmagan"])
                    continue
                q = S.get(sah, {})
                v = lambda x: q.get(x, {}).get(l, "tekshirilmagan") if isinstance(q.get(x), dict) else q.get(x, "tekshirilmagan")
                h = [v(x) for x in ("matn", "ovoz", "3d", "yechim", "formula", "test", "havola", "olcham")]
                tay = all(x.startswith(("o‘tdi", "yo‘q")) for x in h)
                au.append([r, t[0], fn, ln, sah + ".html"] + h + ["tekshiruv tugamagan" if not tay else "texnik tekshiruvdan o‘tdi, administrator tasdiqlagan" if r in TASDIQ else "texnik tekshiruvdan o‘tdi, administrator tasdig‘i kutilmoqda"])
    assert len(au) == 450
    yoz("audit-450.csv", ["Mavzu", "Nomi", "Sahifa turi", "Til", "Fayl", "Matn va tarjima", "Ovoz fayli", "3D sahna", "Masala yechimi", "Formulalar", "Test", "Ichki havolalar", "Telefon va kompyuter (emulyatsiya)", "Holat"], au)
