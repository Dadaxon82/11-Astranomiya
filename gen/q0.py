"""Mavzu va mashq sahifalarining qo‘shimcha bo‘limlari uchun qurilmalar.
Javoblar Python ifodasi sifatida yoziladi: son hisoblab chiqiladi, qo‘lda yozilmaydi."""
from math import *
QOSH = {}


def S(t, sc, p, ctl, tx, f, q=None, ans=None, u="", sol=""):
    """Interaktiv model sahnasi: nom, 3D sahna, holat, boshqaruv, izoh, formula, savol, javob, birlik, yechim."""
    return dict(t=t, sc=sc, p=p, ctl=ctl, tx=tx, f=f, q=q, ans=ans, u=u, sol=sol)


def X(km, model, bir, noan, si, blits, hayot, mm):
    """model=(sarlavha, [S…]); bir=[(belgi, kattalik, birlik)]; noan=(matn, formula, savol, javob, birlik, yechim);
    si=(sun’iy intellektning tekshiriladigan da’vosi, to‘g‘risi); blits=[(savol, javob)]; hayot=(sarlavha, matn); mm=S(…)"""
    assert km not in QOSH and len(blits) == 5, km
    QOSH[km] = dict(model=model, bir=bir, noan=noan, si=si, blits=blits, hayot=hayot, mm=mm)
