"""Mazmun konstruktorlari. Qolip: 7-Fizika elektron darsligi (gen/kitob.py, MIT).
Manba: M. Mamadazimov. Astronomiya. 11-sinf. — Toshkent: Davr nashriyoti, 2018. 176 b.
Matnlar o'z so'zlarimiz bilan yozilgan; paragraf va bet raqamlari kitobdagidek."""


def R(t, sc, p, ctl, q, tx, baj, kuz, tush, xato, yangi):
    """Reja bandi — 7 qadam. tx = (savol, [to'g'ri, noto'g'ri…], izoh): to'g'ri javob doim birinchi yoziladi, sahifada aralashtiriladi.
    xato = (fikr, to'g'rimi, izoh); yangi = (savol, son|None, birlik, yechim)."""
    return dict(t=t, sc=sc, p=p, ctl=ctl, q=q, tx=tx, baj=baj, kuz=kuz, tush=tush, xato=xato, yangi=yangi)


def H(q, ans, birlik, b, t, f, h, si=None, ifo=None, tek=None, tol=.02, cond="", l=""):
    """Hisob topshirig'i: b — berilgan, t — topish kerak, f — formula, h — hisob."""
    return dict(q=q, ans=[(ans, birlik)], sol=dict(b=b, t=t, f=f, q=h, si=si, ifo=ifo, tek=tek), tol=tol, cond=cond, model=None, l=l)


def T(km, par, title, bet, savol, out, terms, formula, th, reja, quiz, savollar, hisob=(), uy="", yul=""):
    """km — kitobdagi mavzu raqami; par — paragraflar; savollar = (bet, [(savol, namuna javob)]);
    quiz = [(savol, [to'g'ri, …], izoh)]; yul — kitobdagi yulduzcha belgisi izohi."""
    assert len(out) == 3 and len(reja) >= 3 and len(quiz) >= 5, title
    return dict(km=km, par=par, title=title, bet=bet, savol=savol, out=out, terms=terms, formula=formula, th=th, reja=reja, quiz=quiz, savollar=savollar, hisob=list(hisob), uy=uy, yul=yul)


def LAB(id, title, km, bet, maqsad, sc, p, equip, demo, cols, rows, xulosa, savol, xavf="", ctl=""):
    return dict(id=id, title=title, km=km, bet=bet, maqsad=maqsad, sc=sc, p=p, equip=equip, demo=demo, cols=cols, rows=rows, xulosa=xulosa, savol=savol, xavf=xavf, ctl=ctl)
