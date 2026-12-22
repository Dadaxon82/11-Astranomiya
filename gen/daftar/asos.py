"""Mashq daftari uchun konstruktorlar va son formatlash."""
import math
from math import sqrt, pi, sin, cos, tan, radians, degrees, log, log10, exp, asin, atan


def n(x, d=0):
    """Sonni o'zbekcha yozish: 39 960 ; 1,52"""
    if d < 0:
        x, d = round(x, d), 0
    s = f"{abs(x):,.{d}f}".replace(",", " ").replace(".", ",")
    return ("−" if x < 0 and float(f"{x:.{d}f}") != 0 else "") + s


def e(x, d=2):
    """Standart ko'rinish: 1,90·10²⁷"""
    k = math.floor(log10(abs(x)))
    m = round(x / 10**k, d)
    if abs(m) >= 10:
        m /= 10; k += 1
    return f"{n(m, d)}·10<sup>{str(k).replace('-', '−')}</sup>"


def Q(t, k=2, a="", parts=(), fig="", cap="", tab="", tcap="", after="", figa="", ext=False):
    """Savol. k — javob uchun qatorlar soni (0 — qator yo'q, -1 — shu qatorning o'zida).
    parts = [(matn, qatorlar, javob[, chizma])]. @r — shu savol rasmi raqami, @j — jadvali raqami."""
    return dict(t=t, k=k, a=a, parts=list(parts), fig=fig, cap=cap, tab=tab, tcap=tcap, after=after, figa=figa, ext=ext)


def tb(head, rows, w=None, sample=False):
    """Jadval; bo'sh katak uchun ''."""
    if not w:
        k = len(head) - 1; b = 24 if k > 4 else 28 if k > 2 else 34
        w = [b] + [(100 - b) / k] * k
    col = "".join(f'<col style="width:{x}%">' for x in w) if w else ""
    h = "".join(f"<th>{c}</th>" for c in head)
    r = "".join(f'<tr{" class=nam" if sample and i == 0 else ""}>' + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for i, row in enumerate(rows))
    return f"<table class=t>{'<colgroup>' + col + '</colgroup>' if col else ''}<thead><tr>{h}</tr></thead><tbody>{r}</tbody></table>"


def RY(t, items, ext=False):
    """Rost/yolg'on. items = [(gap, True/False, izoh)]"""
    parts = [(f'{s} <span class=ry>ROST / YOLG\'ON</span>', 0 if ok else 1, ("Rost." if ok else "Yolg'on.") + (" " + c if c else "")) for s, ok, c in items]
    return Q(t, 0, parts=parts, ext=ext)


def GP(t, text, a, soz=""):
    """Bo'sh joyni to'ldirish: ___ belgisi nuqtali bo'sh joyga aylanadi."""
    body = text.replace("___", '<span class=gap></span>')
    s = f'<div class=soz>{soz}</div>' if soz else ""
    return Q(t, 0, a, after=f"{s}<p class=gp>{body}</p>")


def M(km, goals, D, A, K, note="", baho=""):
    return dict(km=km, goals=goals, D=D, A=A, K=K, note=note, baho=baho)
