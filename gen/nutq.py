"""Ekrandagi matn → ovoz matni: son, birlik, formula va belgilar so‘z bilan yoziladi (UZ / RU / EN).
7-Fizika darsligidagi tools/ovoz.py ning matn qismi (MIT); astronomiya birliklari qo‘shilgan: ′, ″, yil, sutka."""
import html, json, os, re

LANGS = ("uz", "ru", "en")

# ======================= Sonlar so‘z bilan =======================
UZ1 = ["nol", "bir", "ikki", "uch", "to‘rt", "besh", "olti", "yetti", "sakkiz", "to‘qqiz"]
UZ10 = ["", "o‘n", "yigirma", "o‘ttiz", "qirq", "ellik", "oltmish", "yetmish", "sakson", "to‘qson"]


def uz_int(n):
    if n == 0:
        return "nol"
    big = n >= 1000
    out = []
    for sc, name in ((10**9, "milliard"), (10**6, "million"), (1000, "ming")):
        q, n = divmod(n, sc)
        if q:
            out.append(name if (sc == 1000 and q == 1) else uz_small(q, big) + " " + name)
    if n:
        out.append(uz_small(n, big))
    return " ".join(out)


def uz_small(n, big=False):
    h, r = divmod(n, 100)
    out = []
    if h:
        out.append(("bir yuz" if big else "yuz") if h == 1 else UZ1[h] + " yuz")
    t, o = divmod(r, 10)
    if t:
        out.append(UZ10[t])
    if o:
        out.append(UZ1[o])
    return " ".join(out)


def uz_ord(words):
    return words + ("nchi" if words[-1] in "aeiou" else "inchi")


UZ_DEN = {1: "o‘n", 2: "yuz", 3: "ming", 4: "o‘n ming", 5: "yuz ming", 6: "million"}

RU1 = ["ноль", "один", "два", "три", "четыре", "пять", "шесть", "семь", "восемь", "девять"]
RU1G = ["ноля", "одного", "двух", "трёх", "четырёх", "пяти", "шести", "семи", "восьми", "девяти"]
RU11 = ["десять", "одиннадцать", "двенадцать", "тринадцать", "четырнадцать", "пятнадцать", "шестнадцать", "семнадцать", "восемнадцать", "девятнадцать"]
RU11G = [w[:-1] + "и" for w in RU11]
RU10 = ["", "", "двадцать", "тридцать", "сорок", "пятьдесят", "шестьдесят", "семьдесят", "восемьдесят", "девяносто"]
RU10G = ["", "", "двадцати", "тридцати", "сорока", "пятидесяти", "шестидесяти", "семидесяти", "восьмидесяти", "девяноста"]
RU100 = ["", "сто", "двести", "триста", "четыреста", "пятьсот", "шестьсот", "семьсот", "восемьсот", "девятьсот"]
RU100G = ["", "ста", "двухсот", "трёхсот", "четырёхсот", "пятисот", "шестисот", "семисот", "восьмисот", "девятисот"]


def ru_form(n):
    """0 — 1 сантиметр, 1 — 2 сантиметра, 2 — 5 сантиметров."""
    n = abs(int(n))
    if 11 <= n % 100 <= 14:
        return 2
    return 0 if n % 10 == 1 else 1 if 2 <= n % 10 <= 4 else 2


def ru_small(n, g="m", case="nom"):
    h, r = divmod(n, 100)
    gen = case == "gen"
    out = [(RU100G if gen else RU100)[h]] if h else []
    if 10 <= r < 20:
        out.append((RU11G if gen else RU11)[r - 10])
    else:
        t, o = divmod(r, 10)
        if t:
            out.append((RU10G if gen else RU10)[t])
        if o:
            w = (RU1G if gen else RU1)[o]
            if g == "f" and o in (1, 2):
                w = ("одной" if gen else "одна") if o == 1 else ("двух" if gen else "две")
            out.append(w)
    return " ".join(out)


def ru_int(n, g="m", case="nom"):
    if n == 0:
        return "ноля" if case == "gen" else "ноль"
    out = []
    for sc, forms, fg in ((10**9, ("миллиард", "миллиарда", "миллиардов"), "m"), (10**6, ("миллион", "миллиона", "миллионов"), "m"),
                          (1000, ("тысяча", "тысячи", "тысяч"), "f")):
        q, n = divmod(n, sc)
        if q:
            if case == "gen":
                noun = {"тысяча": "тысячи", "миллион": "миллиона", "миллиард": "миллиарда"}[forms[0]] if q % 10 == 1 and q % 100 != 11 else ("тысяч" if fg == "f" else forms[2])
            else:
                noun = forms[ru_form(q)]
            out.append(ru_small(q, fg, case) + " " + noun)
    if n:
        out.append(ru_small(n, g, case))
    return " ".join(out)


RU_DEN = {1: "десят", 2: "сот", 3: "тысячн", 4: "десятитысячн", 5: "стотысячн", 6: "миллионн"}

EN1 = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen",
       "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
EN10 = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]


def en_small(n):
    h, r = divmod(n, 100)
    out = [EN1[h] + " hundred"] if h else []
    if r:
        w = EN1[r] if r < 20 else EN10[r // 10] + ("-" + EN1[r % 10] if r % 10 else "")
        out.append(("and " if h else "") + w)
    return " ".join(out)


def en_int(n):
    if n == 0:
        return "zero"
    out = []
    for sc, name in ((10**9, "billion"), (10**6, "million"), (1000, "thousand")):
        q, n = divmod(n, sc)
        if q:
            out.append(en_small(q) + " " + name)
    if n:
        out.append(("and " if out and n < 100 else "") + en_small(n))
    return ", ".join(out) if len(out) > 1 and not out[-1].startswith("and ") else " ".join(out)


# ======================= Birliklar =======================
# uz: so‘z; ru: (1, 2–4, 5+, kasr/1 dan keyin qaratqich, «в» dan keyin ko‘plik, «в 1» dan keyin birlik); en: (birlik, ko‘plik)
def _ru(stem, adj=None):
    a = (lambda e: adj + e + " ") if adj else (lambda e: "")
    if adj:
        pl = "их" if adj == "кубическ" else "ых"
        return (a("ий" if adj == "кубическ" else "ый") + stem, a(pl) + stem + "а", a(pl) + stem + "ов", a("ого") + stem + "а",
                a(pl) + stem + "ах", a("ом") + stem + "е")
    return (stem, stem + "а", stem + "ов", stem + "а", stem + "ах", stem + "е")


UNITS = [
    # belgi (uz/en), belgi (ru), uz, ru-shakllar, en (birlik, ko‘plik)
    ("km²", "км²", "kvadrat kilometr", _ru("километр", "квадратн"), ("square kilometre", "square kilometres")),
    ("cm²", "см²", "kvadrat santimetr", _ru("сантиметр", "квадратн"), ("square centimetre", "square centimetres")),
    ("mm²", "мм²", "kvadrat millimetr", _ru("миллиметр", "квадратн"), ("square millimetre", "square millimetres")),
    ("m²", "м²", "kvadrat metr", _ru("метр", "квадратн"), ("square metre", "square metres")),
    ("cm³", "см³", "santimetr kub", _ru("сантиметр", "кубическ"), ("cubic centimetre", "cubic centimetres")),
    ("mm³", "мм³", "millimetr kub", _ru("миллиметр", "кубическ"), ("cubic millimetre", "cubic millimetres")),
    ("dm³", "дм³", "detsimetr kub", _ru("дециметр", "кубическ"), ("cubic decimetre", "cubic decimetres")),
    ("m³", "м³", "metr kub", _ru("метр", "кубическ"), ("cubic metre", "cubic metres")),
    ("km", "км", "kilometr", _ru("километр"), ("kilometre", "kilometres")),
    ("cm", "см", "santimetr", _ru("сантиметр"), ("centimetre", "centimetres")),
    ("mm", "мм", "millimetr", _ru("миллиметр"), ("millimetre", "millimetres")),
    ("dm", "дм", "detsimetr", _ru("дециметр"), ("decimetre", "decimetres")),
    ("µm", "мкм", "mikrometr", _ru("микрометр"), ("micrometre", "micrometres")),
    ("ml", "мл", "millilitr", _ru("миллилитр"), ("millilitre", "millilitres")),
    ("kg", "кг", "kilogramm", ("килограмм", "килограмма", "килограммов", "килограмма", "килограммах", "килограмме"), ("kilogram", "kilograms")),
    ("m", "м", "metr", _ru("метр"), ("metre", "metres")),
    ("l", "л", "litr", _ru("литр"), ("litre", "litres")),
    ("g", "г", "gramm", ("грамм", "грамма", "граммов", "грамма", "граммах", "грамме"), ("gram", "grams")),
    ("kg/m³", "кг/м³", "kilogramm bo‘lingan metr kub", tuple(f + " на кубический метр" for f in ("килограмм", "килограмма", "килограммов", "килограмма", "килограммах", "килограмме")),
     ("kilogram per cubic metre", "kilograms per cubic metre")),
    ("kg/dm³", "кг/дм³", "kilogramm bo‘lingan detsimetr kub", tuple(f + " на кубический дециметр" for f in ("килограмм", "килограмма", "килограммов", "килограмма", "килограммах", "килограмме")),
     ("kilogram per cubic decimetre", "kilograms per cubic decimetre")),
    ("g/cm³", "г/см³", "gramm bo‘lingan santimetr kub", tuple(f + " на кубический сантиметр" for f in ("грамм", "грамма", "граммов", "грамма", "граммах", "грамме")),
     ("gram per cubic centimetre", "grams per cubic centimetre")),
    ("min", "мин", "minut", ("минута", "минуты", "минут", "минуты", "минутах", "минуте"), ("minute", "minutes")),
    ("s", "с", "sekund", ("секунда", "секунды", "секунд", "секунды", "секундах", "секунде"), ("second", "seconds")),
    ("%", "%", "foiz", ("процент", "процента", "процентов", "процента", "процентах", "проценте"), ("percent", "percent")),
    ("°", "°", "gradus", ("градус", "градуса", "градусов", "градуса", "градусах", "градусе"), ("degree", "degrees")),
]
def _qosh(b, r, uz, ru_suf, en_suf):
    """Mavjud yoki yangi birlikdan qo‘shma birlik: «m/s» = metr + sekundiga."""
    u = next(x for x in UNITS if x[0] == b[0])
    UNITS.append((b[1], r, uz.format(u[2]), tuple(f + ru_suf for f in u[3]), (u[4][0] + en_suf, u[4][1] + en_suf)))


for _b, _r, _uz, _ruf, _en in (
        ("N", "Н", "nyuton", _ru("ньютон"), "newton"), ("Pa", "Па", "paskal", ("паскаль", "паскаля", "паскалей", "паскаля", "паскалях", "паскале"), "pascal"),
        ("J", "Дж", "joul", ("джоуль", "джоуля", "джоулей", "джоуля", "джоулях", "джоуле"), "joule"), ("W", "Вт", "vatt", ("ватт", "ватта", "ватт", "ватта", "ваттах", "ватте"), "watt")):
    UNITS.append((_b, _r, _uz, _ruf, (_en, _en + "s")))
    for _k, _kr, _ku, _krw, _ke in (("k", "к", "kilo", "кило", "kilo"), ("M", "М", "mega", "мега", "mega")):
        UNITS.append((_k + _b, _kr + _r, _ku + _uz, tuple(_krw + f for f in _ruf), (_ke + _en, _ke + _en + "s")))
UNITS += [("h", "ч", "soat", ("час", "часа", "часов", "часа", "часах", "часе"), ("hour", "hours")), ("t", "т", "tonna", ("тонна", "тонны", "тонн", "тонны", "тоннах", "тонне"), ("tonne", "tonnes")),
          ("N·m", "Н·м", "nyuton-metr", _ru("ньютон-метр"), ("newton metre", "newton metres")),
          ("kN·m", "кН·м", "kilonyuton-metr", _ru("килоньютон-метр"), ("kilonewton metre", "kilonewton metres")), ("N·cm", "Н·см", "nyuton-santimetr", _ru("ньютон-сантиметр"), ("newton centimetre", "newton centimetres")),
          ("kW·h", "кВт·ч", "kilovatt-soat", ("киловатт-час", "киловатт-часа", "киловатт-часов", "киловатт-часа", "киловатт-часах", "киловатт-часе"), ("kilowatt-hour", "kilowatt-hours")), ("N·s", "Н·с", "nyuton-sekund", ("ньютон-секунда", "ньютон-секунды", "ньютон-секунд", "ньютон-секунды", "ньютон-секундах", "ньютон-секунде"), ("newton second", "newton seconds")),
          ("kg·m", "кг·м", "kilogramm-metr", _ru("килограмм-метр"), ("kilogram metre", "kilogram metres"))]
for _q in ((("m", "m/s"), "м/с", "{} taqsim sekund", " в секунду", " per second"), (("m", "m/s²"), "м/с²", "{} taqsim sekund kvadrat", " на секунду в квадрате", " per second squared"),
           (("km", "km/h"), "км/ч", "{} taqsim soat", " в час", " per hour"), (("km", "km/s"), "км/с", "{} taqsim sekund", " в секунду", " per second"), (("cm", "cm/s"), "см/с", "{} taqsim sekund", " в секунду", " per second"),
           (("kg·m", "kg·m/s"), "кг·м/с", "{} taqsim sekund", " в секунду", " per second"), (("N", "N/kg"), "Н/кг", "{} taqsim kilogramm", " на килограмм", " per kilogram"), (("N", "N/m"), "Н/м", "{} taqsim metr", " на метр", " per metre"),
           (("N", "N/cm"), "Н/см", "{} taqsim santimetr", " на сантиметр", " per centimetre"), (("N", "N/m²"), "Н/м²", "{} taqsim metr kvadrat", " на квадратный метр", " per square metre"), (("N", "N/cm²"), "Н/см²", "{} taqsim santimetr kvadrat", " на квадратный сантиметр", " per square centimetre"), (("J", "J/s"), "Дж/с", "{} taqsim sekund", " в секунду", " per second")):
    _qosh(*_q)
UNITS += [
    ("′", "′", "yoy minuti", ("минута дуги", "минуты дуги", "минут дуги", "минуты дуги", "минутах дуги", "минуте дуги"), ("arcminute", "arcminutes")),
    ("″", "″", "yoy sekundi", ("секунда дуги", "секунды дуги", "секунд дуги", "секунды дуги", "секундах дуги", "секунде дуги"), ("arcsecond", "arcseconds")),
    ("″/yil", "″/год", "yoy sekundi yiliga", ("секунда дуги в год", "секунды дуги в год", "секунд дуги в год", "секунды дуги в год", "секундах дуги в год", "секунде дуги в год"), ("arcsecond per year", "arcseconds per year")),
    ("sutka", "сут", "sutka", ("сутки", "суток", "суток", "суток", "сутках", "сутках"), ("day", "days")),
    ("yil", "лет", "yil", ("год", "года", "лет", "года", "годах", "году"), ("year", "years")),
]
UNIT_BY = {lang: {(u[1] if lang == "ru" else u[0]): u for u in UNITS} for lang in LANGS}
SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")
SUB = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
LETTERS = {
    "uz": dict(A="a", B="be", C="se", D="de", E="e", F="ef", G="ge", H="ha", I="i", K="ka", L="el", M="em", N="en", P="pe", R="er",
               S="es", T="te", V="ve", W="dubl-ve", X="iks", Y="igrek", Z="zet", Q="qe", U="u", J="je", O="o"),
    "ru": dict(A="а", B="бэ", C="цэ", D="дэ", E="е", F="эф", G="же", H="аш", I="и", K="ка", L="эль", M="эм", N="эн", P="пэ", R="эр",
               S="эс", T="тэ", V="вэ", W="дубль-вэ", X="икс", Y="игрек", Z="зет", Q="ку", U="у", J="йот", O="о"),
}
WORDS = {
    "uz": {"=": "teng", "×": "ko‘paytirilgan", "·": "ko‘paytirilgan", ":": "bo‘lingan", "/": "bo‘lingan", "+": "plyus", "−": "minus",
           "±": "plyus-minus", "≈": "taxminan", "sq": "kvadrat", "cb": "kub", "point": "nuqta", "minus": "minus"},
    "ru": {"=": "равно", "×": "умножить на", "·": "умножить на", ":": "разделить на", "/": "разделить на", "+": "плюс", "−": "минус",
           "±": "плюс-минус", "≈": "приблизительно", "sq": "в квадрате", "cb": "в кубе", "point": "точка", "minus": "минус"},
    "en": {"=": "equals", "×": "times", "·": "times", ":": "divided by", "/": "divided by", "+": "plus", "−": "minus",
           "±": "plus or minus", "≈": "approximately", "sq": "squared", "cb": "cubed", "point": "point", "minus": "minus"},
}
RU_ORD_F_PREP = ["", "первой", "второй", "третьей", "четвёртой", "пятой", "шестой", "седьмой", "восьмой", "девятой", "десятой",
                 "одиннадцатой", "двенадцатой"]
EN_ORD = ["", "first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth", "eleventh", "twelfth"]

NUM = r"[-−]?\d{1,3}(?:[  ]\d{3})+(?:[.,]\d+)?|[-−]?\d+(?:[.,]\d+(?:[  ]\d{3})*)?"


def parse_num(s, lang):
    """«3 118,5» → (int_part, frac_digits_str, neg). Kasr ajratgich: UZ/RU vergul, EN nuqta."""
    s = s.replace(" ", "").replace(" ", "").replace("−", "-")
    neg = s.startswith("-")
    s = s.lstrip("-")
    sep = "." if lang == "en" else ","
    if sep in s:
        i, f = s.split(sep, 1)
    else:
        i, f = s, ""
    f = f.rstrip("0")
    return int(i or 0), f, neg


def num_words(s, lang, g="m", case="nom"):
    if lang != "en" and "." in s:  # jadval va bo‘lim raqami: «3.1» → «uch bir»
        return " ".join(num_words(x, lang) for x in s.split("."))
    i, f, neg = parse_num(s, lang)
    if lang == "uz":
        w = uz_int(i) + (f" butun {UZ_DEN.get(len(f), 'o‘n')}dan {uz_int(int(f))}" if f else "")
    elif lang == "ru":
        if f:
            cel = "целая" if ru_form(i) == 0 else "целых"
            den = RU_DEN.get(len(f), "десят") + ("ая" if ru_form(int(f)) == 0 else "ых")
            w = f"{ru_int(i, 'f')} {cel} {ru_int(int(f), 'f')} {den}"
        else:
            w = ru_int(i, g, case)
    else:
        w = en_int(i) + ((" point " + " ".join(EN1[int(d)] for d in f)) if f else "")
    return (WORDS[lang]["minus"] + " " if neg else "") + w


def unit_words(u, s, lang, case="nom"):
    """Son bilan kelishilgan birlik so‘zi."""
    row = UNIT_BY[lang][u]
    if lang == "uz":
        return row[2]
    if lang == "en":
        i, f, _ = parse_num(s, lang)
        return row[4][0] if (i == 1 and not f) else row[4][1]
    i, f, _ = parse_num(s, lang)
    forms = row[3]
    if f:
        return forms[3]
    if case == "gen":
        return forms[3] if ru_form(i) == 0 else forms[2]
    return forms[ru_form(i)]


def power_words(k, lang):
    k = int(k)
    neg = k < 0
    k = abs(k)
    if lang == "uz":
        return "o‘nning " + ("minus " if neg else "") + uz_ord(uz_int(k)) + " darajasi"
    if lang == "ru":
        if k < len(RU_ORD_F_PREP):
            o = RU_ORD_F_PREP[k]
        else:
            d = k if k <= 20 or k % 10 == 0 else k % 10
            o = (ru_int(k - d) + " " if k != d else "") + ("третьей" if d == 3 else RU_ORD[d] + "ой")
        return "десять в " + ("минус " if neg else "") + o + " степени"
    return "ten to the power of " + ("minus " if neg else "") + en_int(k)


# ======================= Matnni ovozga tayyorlash =======================
def new_to_old(s):
    """Saytning yangi yozuvi → ovoz uchun odatiy lotin yozuvi (o‘, g‘, sh, ch)."""
    for a, b in (("Ö", "O‘"), ("ö", "o‘"), ("Ğ", "G‘"), ("ğ", "g‘"), ("Ş", "Sh"), ("ş", "sh"), ("Ç", "Ch"), ("ç", "ch")):
        s = s.replace(a, b)
    return s


def tex_to_plain(t):
    t = t.replace("\\qquad", ", ").replace("\\quad", ", ").replace("\\,", " ").replace("\\ ", " ").replace("\\cdot", "·").replace("\\times", "×").replace("\\approx", "≈").replace("\\theta", "θ").replace("\\tan", "tan ").replace("\\propto", "∝").replace("\\pm", "±")
    t = re.sub(r"\\bar\s+(\w)", r"\\bar{\1}", t)
    t = re.sub(r"\\bar\{([^}]*)\}", r"⟨bar⟩\1", t)
    t = t.replace("{,}", ",").replace("{.}", ".").replace("\\%", "%")  # 4{,}2875
    t = re.sub(r"_\{(\d+)\}", lambda m: m.group(1).translate(str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")), t)  # t_{10}
    t = re.sub(r"\\(lt|gt|le|ge)(?![a-zA-Z])", r"⟨\1⟩", t)
    t = t.replace("\\rho", "ρ").replace("\\pi", "π").replace("\\Delta", "Δ")
    t = re.sub(r"_\\text\{([^}]*)\}", r" \1", t)  # kasr ichidagi \text{} kasrdan oldin ochiladi
    t = re.sub(r"\\text\{([^}]*)\}", r"\1", t)
    t = re.sub(r"\\[dt]?frac(\d)(\d)", r"\1/\2 ", t)  # \tfrac43 → 4/3
    t = re.sub(r"\\[dt]?frac\{([^{}]*)\}\{([^{}]*)\}", lambda m: (m.group(1) if re.fullmatch(r"\S+", m.group(1).strip()) else "(" + m.group(1) + ")") + " ÷ " + m.group(2), t)
    t = t.replace("\\ldots", "⋯").replace("\\dots", "⋯")
    t = re.sub(r"_\{?([^\W\d][\w‘’ʻ]*)\}?", r" \1", t)
    t = re.sub(r"_\\text\{([^}]*)\}", r" \1", t)
    t = re.sub(r"\\text\{([^}]*)\}", r"\1", t)
    t = re.sub(r"_\{?(\d)\}?", lambda m: m.group(1).translate(str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")), t)
    t = re.sub(r"\\sqrt\{([^{}]*)\}", r"√(\1)", t)
    t = re.sub(r"\^\{?2\}?", "²", t)
    t = re.sub(r"\^\{?3\}?", "³", t)
    t = re.sub(r"(?<=\s)-(?=\s)", "−", t)
    return t


def html_to_text(h):
    h = re.sub(r"\\\((.+?)\\\)|\$\$(.+?)\$\$", lambda m: " " + tex_to_plain(m.group(1) or m.group(2)) + " ", h, flags=re.S)
    h = re.sub(r'<span class="lvl">.*?</span>', " ", h)  # «bilish / qo‘llash / tahlil» darajasi o‘qilmaydi
    h = re.sub(r"<br\s*/?>", ". ", h)
    h = re.sub(r"</(?:b|i|em|strong|span|a|sub|sup|small)>(?=[:;,.!?)])", "", h)  # «<b>birlik</b>:» — tinish belgisidan oldin bo‘shliq qo‘shilmasin
    h = re.sub(r"<[^>]+>", " ", h)
    return re.sub(r"\s+", " ", html.unescape(h)).strip()


LEX = None


def lexicon():
    global LEX
    if LEX is None:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "talaffuz.json"), encoding="utf-8") as fh:
            LEX = json.load(fh)
    return LEX


def apply_lex(s, lang):
    for a, b in lexicon().get(lang, []):
        if a.startswith("re:"):
            s = re.sub(a[3:], b, s)
        else:
            s = re.sub(r"(?<![\w-])" + re.escape(a) + r"(?![\w])", b.replace("\\", "\\\\"), s)
    return s


def letter(ch, lang, mark):
    if lang == "en":
        return f"⟦{ch}⟧" if mark else ch  # SSML da harf sifatida (say-as characters)
    return LETTERS[lang].get(ch.upper(), ch)


RU_ORD = {1: "перв", 2: "втор", 3: "треть", 4: "четвёрт", 5: "пят", 6: "шест", 7: "седьм", 8: "восьм", 9: "девят", 10: "десят", 11: "одиннадцат", 12: "двенадцат", 13: "тринадцат", 14: "четырнадцат",
          15: "пятнадцат", 16: "шестнадцат", 17: "семнадцат", 18: "восемнадцат", 19: "девятнадцат", 20: "двадцат", 30: "тридцат", 40: "сороков", 50: "пятидесят", 60: "шестидесят", 70: "семидесят", 80: "восьмидесят", 90: "девяност"}


def ru_yil(n, kelishik):
    """1437, «году» → «тысяча четыреста тридцать седьмом»"""
    oxir = n % 100
    if oxir == 0:
        return ru_int(n)
    d = oxir if oxir <= 20 or oxir % 10 == 0 else oxir % 10
    bosh = ru_int(n - d).replace("одна тысяча", "тысяча")
    if d == 3:
        q = {"год": "третий", "года": "третьего", "году": "третьем"}[kelishik]
    else:
        q = RU_ORD[d] + {"год": "ой" if d in (2, 6, 7, 8, 40) else "ый", "года": "ого", "году": "ом"}[kelishik]
    return bosh + " " + q


def en_yil(n):
    a, b = divmod(n, 100)
    if 2000 <= n < 2010:
        return "two thousand" + (" and " + en_small(n - 2000) if n > 2000 else "")
    return en_small(a) + " " + ("hundred" if b == 0 else ("oh " if b < 10 else "") + en_small(b))


def yillar(s, lang):
    """Yillar: RU tartib son, EN ikki bo‘lakli o‘qish. Birligi yoki amali bor son yil emas."""
    s = re.sub(r"\b(1\d{3}|20\d\d)–(1\d{3}|20\d\d)\b", {"uz": r"\1, \2", "ru": r"\1, \2", "en": r"\1 to \2"}[lang], s)
    if lang == "ru":
        s = re.sub(r"\b(1\d{3}), (1\d{3})\b", lambda m: f"с {ru_yil(int(m.group(1)), 'года')} по {ru_yil(int(m.group(2)), 'год')} год", s)
        s = re.sub(r"^(1\d{3})$|^(1\d{3})(?=\. )", lambda m: ru_yil(int(m.group(1) or m.group(2)), "год") + " год", s)
        s = re.sub(r"(?<![\d.,] )(?<![\d.,])(1\d{3}|20\d\d)[  ](год|года|году)(?![а-яё])", lambda m: ru_yil(int(m.group(1)), m.group(2)) + " " + m.group(2), s)
        return s
    if lang == "en":
        return re.sub(r"(?<![\d.,÷×−+] )(?<![\d.,(])(1[1-9]\d\d|20\d\d)(?![\d′″°%]|[.,]\d| ?(?:mm|cm|m|km|s|kg|days|÷|×|−|\d)(?![a-z]))", lambda m: en_yil(int(m.group(1))), s)
    return s


def topshiriq_raqami(s, lang):
    """O02 → «masala ikki», T05 → «topshiriq besh»; takror so‘z aytilmaydi"""
    q = {"uz": ("masala", "topshiriq"), "ru": ("задача", "задание"), "en": ("problem", "task")}[lang]
    def f(m):
        n = str(int(m.group(2)))
        return n if re.search(r"(?:masala|задач|roblem|,|и|va|and)\w*\s*$", s[: m.start()], re.I) else q[m.group(1) == "T"] + " " + n
    s = re.sub(r"(?:A11-B\d\d-M\d\d-)", "", s)
    return re.sub(r"\b([OT])([01]\d)\b", f, s)


def _soni(n):
    """ruscha kelishik uchun: 0 — «1», 1 — «2–4» va kasrlar, 2 — qolganlari"""
    if re.search(r"[.,]", n):
        return 1
    k = int(re.sub(r"\s", "", n))
    return 0 if k % 10 == 1 and k % 100 != 11 else 1 if 2 <= k % 10 <= 4 and not 12 <= k % 100 <= 14 else 2


# ruscha ovoz lotincha qisqartma va nomlarni o‘qiy olmaydi: kirillcha talaffuzi
RU_NOM = tuple(tuple(x.split("=")) for x in """LIGO=ЛИГО|Virgo=Вирго|KAGRA=КАГРА|LISA=ЛИСА|NGC=эн джи си|CCD=си си ди|ELT=и эл ти|SOFIA=СОФИЯ|NGSS=эн джи эс эс|GCSE=джи си эс и|Astronomy=Астрономи|Edexcel=Эдексел|IB=ай би|AAVSO=а а вэ эс о|NIST=НИСТ|IMB=ай эм би|(UT)=по всемирному времени|UT=всемирное время|AstroImageJ=Астроимидж джей|IceCube=АйсКьюб|ESO=ЕСО|ESA=ЕКА|TESS=ТЕСС|св. лет=световых лет|SOHO=СОХО|SDO=эс ди о|WASP=ВОСП|HD=эйч ди|HR=эйч ар|IC=ай си|BAO=БАО|CMB=си эм би|EHT=и эйч ти|SLS=эс эл эс|LCROSS=ЭЛКРОСС|LRO=эл эр о|OSIRIS=ОСИРИС|NEO=НЕО|CNEOS=СНЕОС|MPC=эм пи си|SETI=СЕТИ|DNA=ди эн эй|AGN=эй джи эн|TRAPPIST=ТРАППИСТ|HL Tau=эйч эл тау|SILSO=СИЛСО|NOAA=НОАА|ALMA=АЛМА|JPL=джей пи эл|IMO=ай эм о|REx=рэкс|Dawn=Доун|AR=эй ар|Solar Wind=солар винд|SWPC=эс дабл ю пи си|MESSENGER=Мессенджер|Vesta=Веста|Pallas=Паллада|Eros=Эрос|Bennu=Бенну|Didymos=Дидим|ASTER=Астер|Meteoritical Bulletin=Метеоритикал Буллетин|HMI Intensitygram=эйч эм ай интенситиграм|SNO=эс эн о|InSight=Инсайт|MAVEN=Мэйвен|Mars Trek=Марс Трек|A-level Physics=эй левел физикс|Europa Clipper=Юропа Клиппер|JUICE=Джус|Hera=Гера|International Astronomical Search Collaboration=Интернэшнл Астрономикал Сёрч Коллаборейшн|IASC=ай эй эс си|NSW=эн эс дабл ю|Year=Йер|Earth and Environmental Science=Ёрс энд Энвайронментал Сайенс|New Horizons=Нью Хорайзонс|IAU=ай эй ю|PDS=пи ди эс|TrES=Трес|Kepler=Кеплер|GJ=джи джей|Proxima=Проксима|Exoplanet Archive=Экзопланет Аркайв|Wow!=Вау|51 Peg=пятьдесят один Пегаса|Diploma=Диплома|Physics=Физикс|AQA=эй кью эй|mm/с=миллиметров в секунду""".split("|"))


def belgilar(s, lang):
    """nm, ms, lg, daraja ko‘rsatkichi, GW150914 kabi belgi va nomlar"""
    s = re.sub(r"(?<!\w)GW(\d\d)(\d\d)(\d\d)", lambda m: {"uz": "ge ve ", "ru": "джи дабл ю ", "en": "G W "}[lang] + ", ".join(("0 " + x[1]) if x[0] == "0" else x for x in m.groups()), s)
    s = re.sub(r"(?<!\w)(HS|MS)-(PS|ESS|LS|ETS)(\d)-(\d)", lambda m: ({"HS": "эйч эс", "MS": "эм эс"}[m[1]] + " " + {"PS": "пи эс", "ESS": "и эс эс", "LS": "эл эс", "ETS": "и ти эс"}[m[2]] if lang == "ru" else " ".join(m[1]) + " " + " ".join(m[2])) + f" {m[3]}, {m[4]}", s)
    if lang == "ru":
        s = re.sub(r"(?<=\d)\s?(нм|мс|мкс)(?!\w)", lambda m: " " + (lambda n, w: w[2] if ("," in n or n[-1] in "056789" or n[-2:-1] == "1") and "," not in n else w[1] if "," in n or n[-1] in "234" else w[0])(re.search(r"[\d,]+$", s[: m.start()])[0].rstrip(","), {"нм": ("нанометр", "нанометра", "нанометров"), "мс": ("миллисекунда", "миллисекунды", "миллисекунд"), "мкс": ("микросекунда", "микросекунды", "микросекунд")}[m[1]]), s)
        s = re.sub(r"\bв нм(?!\w)", "в нанометрах", s)
        s = re.sub(r"\bв мс(?!\w)", "в миллисекундах", s)
        s = re.sub(r"(?<!\w)нм(?!\w)", "нанометры", s)
        s = re.sub(r"(?<!\w)мс(?!\w)", "миллисекунд", s)
        s = re.sub(r"(?<!\w)M(\d{1,3})(?!\w)", r"эм \1", s)
        s = re.sub(r"(\d)D(?!\w)", r"\1 дэ", s)
        s = re.sub(r"(\d{4})A(?!\w)", r"\1 а", s)
    else:
        for a, c in (("nm", "nanometr" if lang == "uz" else "nanometres"), ("ms", "millisekund" if lang == "uz" else "milliseconds")):
            s = re.sub(r"(?:(?<=\d)|(?<!\w))\s?" + a + r"(?![\w²³/])", " " + c, s)
    s = re.sub(r"(?<=[\s(])(?<!′ )″(?:\s?·\s?[mм])?", lambda m: {"uz": "yoy sekundi", "ru": "угловые секунды", "en": "arcseconds"}[lang] + ({"uz": " koʻpaytirilgan metr", "ru": " на метр", "en": " times metres"}[lang] if len(m[0]) > 1 else ""), s)
    s = re.sub(r"К⁴", "кельвин в четвёртой степени", s)
    s = re.sub(r"(?<!\w)lg(?!\w)", {"uz": " logarifm ", "ru": " логарифм ", "en": " log "}[lang], s)
    s = re.sub(r"\s?\^¼", {"uz": ", toʻrtinchi darajali ildiz,", "ru": ", корень четвёртой степени,", "en": ", the fourth root,"}[lang], s)
    s = re.sub(r"\s?\^\(?(−?[\d.,/]*\d)\)?", lambda m: {"uz": " ning {} darajasi", "ru": " в степени {}", "en": " to the power {}"}[lang].format(m[1]), s)
    s = re.sub(r"(?<=[A-Za-z)])⁴", {"uz": " toʻrtinchi daraja", "ru": " в четвёртой степени", "en": " to the fourth power"}[lang], s)
    s = re.sub(r"(?<![\d.,])(?!10⁴)(\d+(?:[.,]\d+)?)⁴(?![⁰¹²³⁴-⁹])", lambda m: m[1] + {"uz": " ning toʻrtinchi darajasi", "ru": " в четвёртой степени", "en": " to the fourth power"}[lang], s)
    return re.sub(r"(?<=\S) {2,}", " ", s)


KASR = {"⅓": ("uchdan bir", "одна третья", "one third"), "⅔": ("uchdan ikki", "две третьих", "two thirds"), "¼": ("to‘rtdan bir", "одна четвёртая", "one quarter"), "½": ("ikkidan bir", "одна вторая", "one half"), "¾": ("to‘rtdan uch", "три четвёртых", "three quarters"), "⅖": ("beshdan ikki", "две пятых", "two fifths")}
KIMYO = "CO₂|CO|H₂O|CH₄|O₂|O₃|N₂O|NH₃|SO₂|H₂SO₄|PH₃|HCN|C₂H₆|DMS"
YADRO = {"H": ("vodorod", "водород", "hydrogen"), "He": ("geliy", "гелий", "helium"), "C": ("uglerod", "углерод", "carbon"), "O": ("kislorod", "кислород", "oxygen"), "N": ("azot", "азот", "nitrogen"), "Fe": ("temir", "железо", "iron"), "Be": ("berilliy", "бериллий", "beryllium"), "Ni": ("nikel", "никель", "nickel"), "Li": ("litiy", "литий", "lithium"), "Si": ("kremniy", "кремний", "silicon"), "Ne": ("neon", "неон", "neon"), "Mg": ("magniy", "магний", "magnesium")}


hf_ = lambda c, lang: c.upper() if lang == "en" else letter(c, lang, False)


ELEM = {"H": ("vodorod", "водород", "hydrogen"), "He": ("geliy", "гелий", "helium"), "Be": ("berilliy", "бериллий", "beryllium"), "C": ("uglerod", "углерод", "carbon"), "N": ("azot", "азот", "nitrogen"),
        "O": ("kislorod", "кислород", "oxygen"), "Ne": ("neon", "неон", "neon"), "Mg": ("magniy", "магний", "magnesium"), "Si": ("kremniy", "кремний", "silicon"), "Fe": ("temir", "железо", "iron"), "Ni": ("nikel", "никель", "nickel"),
        "Pt": ("platina", "платина", "platinum"), "Au": ("oltin", "золото", "gold"), "Pb": ("qo‘rg‘oshin", "свинец", "lead"), "Th": ("toriy", "торий", "thorium"), "U": ("uran", "уран", "uranium"), "K": ("kaliy", "калий", "potassium"), "Tc": ("texnetsiy", "технеций", "technetium")}
RU_LOTIN = {"Abell": "Абелль", "OpenStax": "Опенстакс", "artist’s": "артистс", "concept": "консепт", "International": "Интернэшнл", "Level": "Левел", "Pearson": "Пирсон", "NEOWISE": "неовайз", "Galaxy": "гэлакси", "Zoo": "зу", "Zooniverse": "зуниверс", "barred": "бард", "Worldview": "уорлдвью", "Copernicus": "Коперникус", "Browser": "браузер", "const": "константа", "CLG": "си эл джи", "SDSS": "эс ди эс эс", "Gaia": "Гайя", "SkyServer": "скай сервер", "Archive": "архив", "Exoplanet": "экзопланет", "Explorers": "эксплорерс", "Johnson": "Джонсон", "Science": "сайенс", "Astrophysics": "астрофизикс",
            "GALEX": "галекс", "SIMBAD": "симбад", "LIGO": "лиго", "Virgo": "вирго", "UTC": "ю тэ цэ"}


def yulduz_belgi(s, lang):
    """yulduz va galaktika boblari belgilari: M³·⁵, a″, T☉, m₂, rₛ, 5,97e24, He-4, II tur"""
    j = LANGS.index(lang)
    vr = "." if lang == "en" else ","
    s = re.sub(r"(?<!\w)J(\d\d)(\d\d)(\d?)[−+-](\d\d)(\d\d)(\d?)", lambda m: "J " + ", ".join(("0 " + x[1]) if x[0] == "0" else x for x in m.groups() if x), s)
    s = re.sub(r"(?<!\w)(S[abc]|Sbc|SB[abc]?|Irr)(?!\w)", lambda m: ("notoʻgʻri", "неправильная", "irregular")[j] if m[1] == "Irr" else " ".join(letter(c, lang, False) for c in m[1]), s)
    s = s.replace("Astronomy 2e", "Astronomy " + ("tu i", "ту и", "two E")[j])
    if lang == "uz":
        s = re.sub(r"(?<!\w)(VII|VIII|IX)(?= bob)", lambda m: {"VII": "yettinchi", "VIII": "sakkizinchi", "IX": "to‘qqizinchi"}[m[1]], s)
        s = re.sub(r"(?<=\d )MHz", "megagers", s)
    s = s.replace("H₀d", "H₀ d").replace("≠", ("teng emas", "не равно", "is not equal to")[j]).replace("GM☉", "G · M☉")
    s = re.sub(r"(?<!\w)(k|c)(x|z)(?!\w)", r"\1 \2", s)
    s = re.sub(r"²(?=[a-z])", "² ", s)
    s = re.sub(r"10\^\(\(", ("oʻnning darajasi, koʻrsatkichi ((", "десять в степени ((", "ten to the power of ((")[j], s)
    for q, w in (("2MASS", ("tu mass", "ту масс", "two mass")), ("2dF", ("tu di ef", "ту ди эф", "two D F")), ("CfA", ("si ef ey", "си эф эй", "C F A")), ("MoM-z14", ("mom zet 14", "мом зет 14", "mom Z 14")), ("1AS0", ("bir a es nol", "один эй эс ноль", "one A S zero")), ("H0DN", ("ha nol de en", "эйч ноль ди эн", "H zero D N")), ("3C 273", ("uch se 273", "три си 273", "three C 273"))):
        s = s.replace(q, w[j])
    s = re.sub(r"10([⁻⁰¹²³⁴-⁹]+)·([⁰¹²³⁴-⁹]+)", lambda m: ("oʻnning {} darajasi", "десять в степени {}", "ten to the power of {}")[j].format(m.group(1).translate(SUP).replace("-", "−") + vr + m.group(2).translate(SUP)), s)
    s = re.sub(r"([⁻⁰¹²³⁴-⁹]+)·([⁰¹²³⁴-⁹]+)", lambda m: "^(" + m.group(1).translate(SUP) + vr + m.group(2).translate(SUP) + ")", s)
    s = re.sub(r"(?<=[2-9\d]0)¹(?![⁰¹²³⁴-⁹\w])", "^(1)", s)
    s = re.sub(r"(?<!\w)([a-zA-Z])″", lambda m: m.group(1) + (" ikki shtrix", " два штриха", " double prime")[j], s)
    s = s.replace("T☉", ("Quyosh harorati", "температура Солнца", "the Sun’s temperature")[j])
    s = re.sub(r"(?<=\d)(?=[A-Za-z][₀-₉ₛⱼₐₙ])", " ", s)
    s = re.sub(r"(?<=[A-Za-z])ₛ", " s", s)
    s = re.sub(r"\bM(?:ⱼ|♃)", ("Yupiter massasi", "масс Юпитера", "Jupiter masses")[j], s)
    s = re.sub(r"(?<=\d)[eE]([-−]?\d+)(?!\w)", lambda m: " · 10" + m.group(1).replace("−", "-").translate(str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")), s)
    s = re.sub(r"\b(" + "|".join(sorted(ELEM, key=len, reverse=True)) + r")-(?=\d)", lambda m: ELEM[m.group(1)][j] + " ", s)
    if lang == "ru":
        s = re.sub(r"(?<![\w-])(Fe|Au|Be|He|Mg|Si|Pt|Ni|Ne|Pb|Th)(?![\w-])", lambda m: ELEM[m.group(1)][j], s)
    s = re.sub(r"N·m²/kg²|Н·м²/кг²", ("nyuton metr kvadrat taqsim kilogramm kvadrat", "ньютон на метр в квадрате на килограмм в квадрате", "newton metres squared per kilogram squared")[j], s)
    s = re.sub(r"(?:Mbit/s|Мбит/с)", ("megabit taqsim sekund", "мегабит в секунду", "megabits per second")[j], s)
    s = re.sub(r"(?:bits?/s|бит/с)", ("bit taqsim sekund", "бит в секунду", "bits per second")[j], s)
    s = re.sub(r"(?<=\d )(?:TB|ТБ)(?!\w)", ("terabayt", "терабайт", "terabytes")[j], s)
    s = re.sub(r"(?<!\w)(?:kpk|кпк|kpc)(?!\w)", ("kiloparsek", "килопарсек", "kiloparsecs")[j], s)
    s = re.sub(r"(?<!\w)(?:Mpk|Мпк|Mpc)(?!\w)", ("megaparsek", "мегапарсек", "megaparsecs")[j], s)
    s = re.sub(r"(?<=\d )(?:ms|мс)(?!\w|/)", ("millisekund", "миллисекунд", "milliseconds")[j], s)
    s = re.sub(r"\((?:ms|мс)\)", ("(millisekund)", "(миллисекунды)", "(milliseconds)")[j], s)
    s = re.sub(r"(?<=\d)(?=(?:GM|m|n)(?:[ ,.;)=:÷²]|$))(?!m[²,.;) ])", " ", s)
    s = re.sub(r"(?<=, )(?:ms|мс)(?= )|(?<=\d )(?:ms|мс)(?= )", ("millisekund", "миллисекунд", "milliseconds")[j], s)
    s = re.sub(r"(?<!\w)([A-E])\.(\d)(?!\d|\.\d)", r"\1 \2", s)
    if lang == "ru":
        s = re.sub(r"(?<!\w)([A-Z]{1,2})(\d+)(?!\w)", lambda m: " ".join(letter(c, lang, False) for c in m.group(1)) + " " + m.group(2), s)
    s = re.sub(r"(?<!\w)Ia(?!\w)", ("bir a", "один а", "one A")[j], s)
    s = re.sub(r"(?<!\w)II(?= (?:va|и|and|tur|тип|type)\b)", ("ikkinchi", "два", "two")[j], s)
    if lang == "uz":
        s = re.sub(r"(?<!\w)(IX|XI|XII|XIV|X)(?= asr)", lambda m: {"IX": "to‘qqizinchi", "X": "o‘ninchi", "XI": "o‘n birinchi", "XII": "o‘n ikkinchi", "XIV": "o‘n to‘rtinchi"}[m.group(1)], s)
    return s


KOSMIK = {
    "uz": (("AQSh", "Amerika Qo‘shma Shtatlari"), ("XKS", "xe-ka-es"), ("GPS", "ji-pi-es"), ("FIK", "foydali ish koeffitsiyenti"), ("LAGEOS", "Lageos"), ("SOHO", "Soho"), ("SLS", "es-el-es"), ("MRO", "em-ar-o"), ("CTX", "si-ti-eks"), ("MMX", "em-em-eks"), ("LCROSS", "Elkross"), ("OSIRIS-REx", "Oziris Reks"), ("SEP", "es-i-pi"), ("HiRISE", "Hay Rayz"), ("CRISM", "Krizm"), ("SHARAD", "Sharad"), ("THEMIS", "Temis"), ("MESSENGER", "Messenjer"), ("BepiColombo", "Bepi Kolombo"), ("GRAIL", "Greyl"), ("NAC", "en-ey-si"), ("LRO", "el-ar-o"), ("UTT", "u-te-te"), ("NASA", "Nasa"), ("NGSS", "en-ji-es-es"), ("ESA", "Esa"), ("LINK", "Link"), ("TV", "televizion"), ("Spot the Station", "Spot ze Steyshn")),
    "ru": (("LAGEOS", "Лагеос"), ("OSIRIS-REx", "Озирис Рекс"), ("LCROSS", "Элкросс"), ("InSight", "Инсайт"), ("CTX", "си ти экс"), ("MMX", "эм эм экс"), ("MRO", "эм ар о"), ("HiRISE", "Хай Райз"), ("CRISM", "Кризм"), ("SHARAD", "Шарад"), ("THEMIS", "Темис"), ("MESSENGER", "Мессенджер"), ("BepiColombo", "Бепи Коломбо"), ("GRAIL", "Грейл"), ("NAC", "эн эй си"), ("Mars Odyssey", "Марс Одиссей"), ("Sentinel", "Сентинел"), ("Spot the Station", "Спот зе Стэйшн"), ("Landsat", "Ландсат"), ("Michael Freilich", "Майкл Фрайлих"), ("Mechanics", "Механикс"), ("rocket motor", "рокет мотор"), ("Shorts", "Шортс")),
    "en": (("LAGEOS", "Lageos"), ("OSIRIS-REx", "Osiris Rex"), ("Hayabusa2", "Hayabusa two"), ("LCROSS", "L-Cross"), ("HiRISE", "High Rise"), ("CRISM", "Crism"), ("SHARAD", "Sharad"), ("THEMIS", "Themis"), ("GRAIL", "Grail"), ("NAC", "N A C"))}


def mikro_belgi(s, lang, j):
    """mikrosekund va qo‘sh birliklar (mm/km, mm/m, m/µs, µs/m, m³/s²) so‘z bilan"""
    ru_son = lambda n, bir, ikki, kop: bir if n == "1" else ikki if "," in n or n in "234" else kop
    if lang == "ru":
        s = re.sub(r"(\d+(?:,\d+)?) мкс/м(?!\w)", lambda m: m.group(1) + " " + ru_son(m.group(1), "микросекунда", "микросекунды", "микросекунд") + " на метр", s)
        s = re.sub(r"(?<!\w)мкс/м(?!\w)", "микросекунд на метр", s)
        s = re.sub(r"(?<=за )1 мкс(?!\w)", "одну микросекунду", s)
        s = re.sub(r"(?<![\d,])1 мкс(?!\w)", "одна микросекунда", s)
        s = re.sub(r"(?<![\d,])2 мкс(?!\w)", "две микросекунды", s)
        s = re.sub(r"(\d+(?:,\d+)?) мкс(?!\w)", lambda m: m.group(1) + " " + ru_son(m.group(1), "микросекунда", "микросекунды", "микросекунд"), s)
        s = re.sub(r"(\d+(?:,\d+)?) мм/(км|м)(?!\w)", lambda m: m.group(1) + " " + ru_son(m.group(1), "миллиметр", "миллиметра", "миллиметров") + (" на километр" if m.group(2) == "км" else " на метр"), s)
        s = s.replace("мм/км", "миллиметрах на километр").replace(" м/мкс", " метров в микросекунду").replace("мкс", "микросекунды")
        return s.replace("м³/с²", "кубических метров на секунду в квадрате")
    if lang == "uz":
        s = re.sub(r"(?<!\w)m/mks(?!\w)", "metr taqsim mikrosekund", s)
        s = re.sub(r"(?<!\w)mks/m(?!\w)", "mikrosekund taqsim metr", s)
        s = re.sub(r"(?<!\w)mm/(km|m)(?!\w)( ni)?", lambda m: "millimetr taqsim " + ("kilometr" if m.group(1) == "km" else "metr") + ("ni" if m.group(2) else ""), s)
        s = re.sub(r"(?<!\w)mks (da|ga|ni)(?!\w)", r"mikrosekund\1", s)
        s = re.sub(r"(?<!\w)mks(?!\w)", "mikrosekund", s)
        return s.replace("m³/s²", "metr kub taqsim sekund kvadrat")
    s = re.sub(r"(?<!\w)m/µs(?!\w)", "metres per microsecond", s)
    s = re.sub(r"(?<!\w)µs/m(?!\w)", "microseconds per metre", s)
    s = re.sub(r"(?<!\w)mm/(km|m)(?!\w)", lambda m: "millimetres per " + ("kilometre" if m.group(1) == "km" else "metre"), s)
    s = re.sub(r"(?<![\d.])1 µs(?!\w)", "1 microsecond", s)
    s = re.sub(r"(?<!\w)µs(?!\w)", "microseconds", s)
    return s.replace("m³/s²", "cubic metres per second squared")


def kosmik_belgi(s, lang, j):
    """9-bob belgilari: v⊥, v∞, ψ, ln, 3I/ATLAS, L1–L5 va missiya qisqartmalari"""
    s = re.sub(r"\s?⊥", (" perpendikulyar", " перпендикулярное", " perpendicular")[j], s)
    s = re.sub(r"(?<=[A-Za-z])\s?∞", (" cheksizlik", " на бесконечности", " infinity")[j], s)
    s = re.sub(r"(?<!\w)ψ(?!\w)", ("psi", "пси", "psi")[j], s)
    s = re.sub(r"(?<!\w)3I/ATLAS", ("uch-ay Atlas", "три ай Атлас", "three I Atlas")[j], s)
    s = re.sub(r"(?<!\w)ln(?!\w)", ("natural logarifm", "натуральный логарифм", "natural log of")[j], s)
    s = re.sub(r"(natural log) of(?= key|[.,;)]|$)", r"\1", s)
    s = re.sub(r"\(°/", ("(gradus/", "(градусы/", "(degrees/")[j], s)
    s = re.sub(r"(?<![\w)])−(?=[A-Z])", (" minus ", " минус ", " minus ")[j], s)
    s = re.sub(r"(?<![\w,.])(\d)([dE])(?![\w])", r"\1 \2", s)
    s = re.sub(r"(?<!\w)mv(?![\w²])", "m v", s)
    if lang == "uz":
        s = re.sub(r"(?<!\w)L([1-5])(?=\D|$)", lambda m: "el " + ("bir", "ikki", "uch", "to‘rt", "besh")[int(m.group(1)) - 1], s)
    s = re.sub(r"(?:kbit|кбит)/(?:s|с)(?!\w)", ("kilobit taqsim sekund", "килобит в секунду", "kilobits per second")[j], s)
    s = re.sub(r"(?<!\w)(?:kbit|кбит)(?!\w)", ("kilobit", "килобит", "kilobits")[j], s)
    s = re.sub(r"(?<!\w)(?:Mbit|Мбит)(?!\w)", ("megabit", "мегабит", "megabits")[j], s)
    s = re.sub(r"(?<!\w)(?:Gbit|Гбит)(?!\w)", ("gigabit", "гигабит", "gigabits")[j], s)
    if lang == "uz":
        s = re.sub(r"(?<=\d) ?sm/s(?!\w)", " santimetr taqsim sekund", s)
    s = re.sub(r"(?<!\w)A\*", ("A yulduzcha", "А со звёздочкой", "A star")[j], s)
    s = s.replace("M\u0307", "Ṁ").replace("Ṁ", ("em nuqta", "эм с точкой", "M dot")[j])
    s = re.sub(r"[µμ]K²", ("mikrokelvin kvadrat", "микрокельвинов в квадрате", "microkelvins squared")[j], s)
    s = mikro_belgi(s, lang, j)
    s = re.sub(r"(?<=AS) & (?=A)", (" va ", " и ", " and ")[j], s)
    for a, b in KOSMIK[lang]:
        s = re.sub(r"(?<!\w)" + a + (r"(?=[a-z]|\b)" if lang == "uz" else r"(?!\w)"), b, s)
    return s


def fan_belgi(s, lang):
    """kimyoviy formula, izotop, daraja, chaqnash va spektr sinfi, birlashgan harflar (GM, gt, mc²) so‘z bilan"""
    j = LANGS.index(lang)
    s = kosmik_belgi(s, lang, j)
    s = yulduz_belgi(s, lang)
    s = re.sub(r"(?<=[A-Za-z][²³])(?=[A-Z])", " ", s)  # R²T⁴
    s = re.sub(r"⁴√\(", ("toʻrtinchi darajali ildiz ostida (", "корень четвёртой степени из (", "the fourth root of (")[j], s)
    s = re.sub(r"⁴√", ("toʻrtinchi darajali ildiz ostida ", "корень четвёртой степени из ", "the fourth root of ")[j], s)
    for a, b in (("(−)", ("(minus)", "(минус)", "(minus)")), ("−(", ("minus (", "минус (", "minus (")), ("∛", ("kub ildiz ostida ", "кубический корень из ", "the cube root of ")), ("≥", ("katta yoki teng", "не меньше", "at least")), ("≤", ("kichik yoki teng", "не больше", "at most")), ("∼", ("proporsional", "пропорционально", "is proportional to")), ("ν", ("nyu", "ню", "nu")), ("ζ", ("dzeta", "дзета", "zeta"))):
        s = s.replace(a, " " + b[j] + (" " if a in "≥≤∼" else ""))
    s = re.sub(r"(?:mln|млн|million)⁻¹", ("milliondan ulush", "миллионных доли", "parts per million")[j], s)
    s = re.sub(r"(?<!\w)ppm(?!\w)", "parts per million", s)
    s = re.sub(r"(?<!\w)([A-Za-z])_([a-z])(?!\w)", lambda m: hf_(m.group(1), lang) + " " + hf_(m.group(2), lang), s)
    s = s.replace("R★", ("yulduz radiusi", "радиус звезды", "the radius of the star")[j])
    s = re.sub(r"(?<=\d)\s?(?:TW|ТВт)(?!\w)", (" teravatt", " тераватт", " terawatts")[j], s)
    if lang == "uz":
        s = re.sub(r"(?<!\w)mkm(?!\w)", "mikrometr", s)
    for q, bir, kop in (("M", ("Quyosh massasi", "масса Солнца", "the mass of the Sun"), ("Quyosh massasi", "масс Солнца", "solar masses")), ("L", ("Quyosh yorqinligi", "светимость Солнца", "the luminosity of the Sun"), ("Quyosh yorqinligi", "светимостей Солнца", "solar luminosities")), ("R", ("Quyosh radiusi", "радиус Солнца", "the radius of the Sun"), ("Quyosh radiusi", "радиусов Солнца", "solar radii"))):
        s = re.sub(r"(\d ?)?" + q + "☉", lambda m: (m.group(1).strip() + " " + kop[j]) if m.group(1) else bir[j], s)
        yer = ("Yer massasi", "масса Земли", "the mass of the Earth") if q == "M" else ("Yer radiusi", "радиус Земли", "the radius of the Earth")
        s = s.replace(q + "⊕", yer[j])
    hf = lambda c: c if lang == "en" else letter(c, lang, False)
    ajrat = lambda w: " ".join(hf(c) if c.isalpha() else c.translate(SUB) for c in w)
    s = re.sub(r"(?<!\w)(?:" + KIMYO + r")(?![\w₀-₉])", lambda m: ajrat(m.group(0)), s)
    s = re.sub(r"([⁰¹²³⁴⁵⁶⁷⁸⁹]+)(" + "|".join(sorted(YADRO, key=len, reverse=True)) + r")(?!\w)", lambda m: YADRO[m.group(2)][j] + " " + m.group(1).translate(SUP), s)

    def dar(a, k):
        k = KASR[k][j] if k in KASR else k.translate(SUP).strip("()")
        k = re.sub(r"^[-−]", {"uz": "minus ", "ru": "минус ", "en": "minus "}[lang], k)
        if lang == "uz":
            return a + (" ning " if a[-1:] != ")" else ", ") + k + " darajasi"
        return a + ({"ru": " в степени ", "en": " to the power of "}[lang]) + k
    s = re.sub(r"(?<![\w.,])((?!10\b|10[⁰¹²³⁴-⁹⁻^])\d+(?:[.,]\d+)?|[A-Za-z]|)(\))?(?:\^(\([^()]*\)|[⅓⅔¼½¾⅖])|(?<=\d)([⁴⁵⁶⁷⁸⁹⁻][⁰¹²³⁴-⁹]*)(?![A-Z]))", lambda m: dar(m.group(1) + (m.group(2) or ""), m.group(3) or m.group(4)), s)
    s = re.sub(r"(?<=\))\^(\([^()]*\)|[⅓⅔¼½¾⅖])", lambda m: dar(")", m.group(1))[1:], s)
    if lang == "uz":
        s = re.sub(r"(\d[\d  ]*(?:,\d+)?) ning (?=.{1,30}darajasi)", lambda m: num_words(m.group(1), lang) + "ning ", s)
    s = re.sub(r"(?<!\w)([OBAFGKMXC])(\d+(?:[.,]\d+)?)(V?)(?!\w|[.,]\d)", lambda m: f"{hf(m.group(1))} {m.group(2)}" + (" " + hf("V") if m.group(3) else ""), s) if lang != "en" else re.sub(r"(?<!\w)([XMG])(\d+(?:\.\d+)?)(?!\w|\.\d)", r"\1 \2", s)
    s = re.sub(r"(?<!\w)(G)(M|m)(?![a-z])", r"\1 \2", s)
    s = re.sub(r"(?<!\w)(m)([gc])(?=[²\s.,;:)?!]|$)", lambda m: m.group(1) + " " + m.group(2) if lang != "uz" or not re.search(r"\d\s?$", s[: m.start()]) else m.group(0), s)
    s = re.sub(r"(?<!\w)gt(?=²)", "g t", s)
    s = re.sub(r"(?<!\w)(GT)(?=²)", "G T", s)
    s = re.sub(r"(?<!\w)vt(?!\w)", "v t", s)
    s = re.sub(r"= ?(\d+)g(?= ?[+−-])", r"= \1 g", s)
    if lang == "uz":
        s = re.sub(r"(?<!\w)(XVIII|XIX|XVII|XVI|XV|XX|XXI)(?= asr)", lambda m: {"XV": "o‘n beshinchi", "XVI": "o‘n oltinchi", "XVII": "o‘n yettinchi", "XVIII": "o‘n sakkizinchi", "XIX": "o‘n to‘qqizinchi", "XX": "yigirmanchi", "XXI": "yigirma birinchi"}[m.group(1)], s)
    if lang == "ru":
        s = re.sub(r"(?<!\w)(XVIII|XIX|XVII|XVI|XV|XX|XXI)(?= век)", lambda m: {"XV": "пятнадцат", "XVI": "шестнадцат", "XVII": "семнадцат", "XVIII": "восемнадцат", "XIX": "девятнадцат", "XX": "двадцат", "XXI": "двадцать перв"}[m.group(1)] + ("ого" if s[m.end():].startswith(" века") else "ом" if s[m.end():].startswith(" веке") else "ый"), s)
    s = re.sub(r"(?<!\w)(\d)h(?=\s?[/:÷])", r"\1 h", s)
    s = re.sub(r"(?<!\w)Kp(?!\w)", {"uz": "ka pe", "ru": "ка пэ", "en": "K P"}[lang], s)
    if lang == "uz":
        s = re.sub(r"(?<!\w)mlrd(?!\w)", "milliard", s)
        s = re.sub(r"(?<!\w)mln(?!\w)", "million", s)
        s = re.sub(r"(?<!\w)g/sm³", "gramm taqsim santimetr kub", s)
        s = re.sub(r"(?<!\w)sm³", "santimetr kub", s)
        s = re.sub(r"(?<!\w)km³/s²", "kilometr kub taqsim sekund kvadrat", s)
        s = re.sub(r"(?<!\w)km³", "kilometr kub", s)
    if lang == "ru":
        def mlr(m):
            n, so = m.group(1), {"млрд": "миллиард", "млн": "миллион"}[m.group(2)]
            if not n:
                return so + "ов"
            return n + " " + so + ("а" if "," in n else ("", "а", "ов")[_soni(n)])
        s = re.sub(r"(?:(\d[\d  ]*(?:,\d+)?)\s)?(?<!\w)(млрд|млн)(?!\w)\.?(?=\s\w|[,;:)?!]|$)", mlr, s)
        s = re.sub(r"(?<!\w)tan(?!\w)", "тангенс", s)
        s = re.sub(r"(?<!\w)[a-z]+(?:\.[a-z]+)*\.(?:gov|org|edu|int|uz|com|net)(?:/[\w/-]*)?(?!\w)", lambda m: sayt_ru(m.group(0)), s)
    return s


def sayt_ru(u):
    S = {"nasa": "наса", "noaa": "ноаа", "gov": "гов", "org": "орг", "com": "ком", "int": "инт", "edu": "эду", "net": "нэт", "uz": "уз", "trek": "трек", "mars": "марс", "science": "сайенс", "solar": "солар", "system": "систем", "exoplanetarchive": "экзопланет архив", "caltech": "калтек", "eso": "есо", "esa": "еса", "stellarium": "стеллариум", "sdo": "эс ди о", "swpc": "эс дабл ю пи си", "gsfc": "джи эс эф си", "jpl": "джей пи эл", "ssd": "эс эс ди", "web": "веб", "moon": "мун", "www": "три дабл ю", "imo": "имо", "minorplanetcenter": "майнор плэнет сентр", "heavens": "хэвенс", "above": "эбав"}
    return " ".join("точка" if x == "." else "дефис" if x == "-" else "слэш" if x == "/" else S.get(x, " ".join(letter(c, "ru", False) for c in x)) for x in re.findall(r"[a-z]+|[./-]", u))


def astro_birlik(s, lang):
    """a.b., pk, km³/s², sin/cos, 5h 17m kabi qisqartmalar to‘liq so‘z bilan o‘qiladi"""
    s = re.sub(r"\s*\((?:pk|пк|pc|a\.b\.|а\.е\.|AU)\)(?=[:,])", "", s)  # «Parsek (pk):»
    s = fan_belgi(s, lang)
    N = r"(\d+(?:\s\d{3})*(?:[.,]\d+)?)\s?"
    s = re.sub(r"(\d+)\s?(?:h|ʰ|ч)\s?(\d+)\s?(?:m|ᵐ|м)(?![\w/²³])", lambda m: {"uz": "{} soat {} minut", "ru": "{} ч {} мин", "en": "{} h {} min"}[lang].format(m.group(1), m.group(2)), s)
    s = re.sub(r"(?<![\w])(\d)([abcxy])(?![\w)’‘'])", r"\1 \2", s)  # 2a, 2c
    if lang == "uz":
        s = re.sub(r"\ba\.\s?b\.(?=\s+[A-Z]|$)", "astronomik birlik.", s)
        s = re.sub(r"\ba\.\s?b\.?(?!\w)", "astronomik birlik", s)
        J = (("km³/s²", "kilometr kub taqsim sekund kvadrat"), ("km³", "kilometr kub"), ("pk", "parsek"), ("sin", "sinus"), ("cos", "kosinus"), ("tg", "tangens"))
        s = re.sub(r"(?<=\d) ?sm(?![\w²³/])", " santimetr", s)
        s = re.sub(r"\(sm\)", "(santimetr)", s)
    elif lang == "ru":
        for q, w in ((r"а\.\s?е\.", ("астрономическая единица", "астрономической единицы", "астрономических единиц", "астрономических единицах")), (r"пк(?!\w)", ("парсек", "парсека", "парсеков", "парсеках"))):
            def b(m):
                nuqta = "." if m.group(0).endswith(".") and re.match(r"\s+[А-ЯЁA-Z]|$", s[m.end():]) else ""
                n = m.group(1)
                if n == "1":  # «1 а.е. = …» — jins va kelishik
                    return ("одна " if w[0].startswith("а") else "один ") + w[0] + nuqta
                if n:
                    k = _soni(n)
                    x = w[k] if not (k == 1 and "," not in n and "." not in n) else {"а": "астрономические единицы"}.get(q[0], w[1])
                    return n + " " + x + nuqta
                return (w[3] if re.search(r"(?:^|\s)в\s*$", s[: m.start()], re.I) else w[0]) + nuqta
            s = re.sub(r"(?<![\w.])(?:" + N + ")?" + q, b, s)
        s = re.sub(r"\bв тыс\.", "в тысячах", s)
        s = re.sub(r"\bтыс\.", "тысяч", s)
        s = s.replace("до н. э.", "до нашей эры").replace("н. э.", "нашей эры")
        for a, c in (("в III веке", "в третьем веке"), ("В III веке", "В третьем веке"), ("XVIII век", "восемнадцатый век"), ("главе II", "главе два"), ("главе I", "главе один"), ("главы II", "главы два"), ("главы I", "главы один")):
            s = re.sub(a + r"(?!\w)", c, s)
        J = (("км³/с²", "кубических километров на секунду в квадрате"), ("км³", "кубических километров"), ("sin", "синус"), ("cos", "косинус"), ("tg", "тангенс"))
    else:
        s = re.sub(r"(?<![\d.,])1 (AU|pc)\b", lambda m: "1 " + {"AU": "astronomical unit", "pc": "parsec"}[m.group(1)], s)
        J = (("km³/s²", "cubic kilometres per second squared"), ("km³", "cubic kilometres"), ("AU", "astronomical units"), ("pc", "parsecs"), ("sin", "sine"), ("cos", "cosine"), ("tan", "tangent"))
    s = s.replace("ₚ", " p").replace("ₐ", " a")
    s = belgilar(s, lang)
    if lang == "ru":
        R = RU_NOM + (("NASA", "НАСА"), ("UTC", "ю ти си"), ("GPS", "джи пи эс"), ("DART", "ДАРТ"), ("Stellarium", "Стеллариум"), ("SIMBAD", "Симбад"), ("J2000", "джей две тысячи"), ("XVIII веке", "восемнадцатом веке"), ("XI веке", "одиннадцатом веке"), ("XVI веку", "шестнадцатому веку"), ("нс", "наносекунд"), ("лк", "люкс"), ("кд", "кандел"))
    elif lang == "uz":
        R = (("ns", "nanosekund"), ("lx", "lyuks"), ("sm", "santimetr"))
    else:
        R = ()
    for a, c in R:
        s = re.sub(r"(?<!\w)" + a + r"(?![\w²³/])", c, s)
    if lang != "en":
        s = re.sub(r"(?<!\w)([A-D])(\d)(?=\.)", lambda m: letter(m.group(1), lang, False) + " " + m.group(2), s)  # BSB: C1.
        s = re.sub(r"(?<=\d)P(?!\w)", " " + letter("P", lang, False), s)  # 67P
    s = re.sub(r"(?<!\w)mv²", "m v²", s)
    s = re.sub(r"(?<!\w)ct(?!\w)", "c t", s)
    for a, c in J:
        s = re.sub(r"(?<![^\W\d_])" + re.escape(a) + r"(?![\w²³/])", " " + c + " ", s)
    s = s.replace("Gregory H. Revera", "Gregory Revera")
    return re.sub(r" +(?=[ ,.;)?!])", "", s)  # « : » bo‘lish belgisi, unga tegilmaydi


def speak_text(h, lang):
    """Ekrandagi HTML → ovoz uchun matn (harf belgisi ⟦x⟧ faqat EN SSML uchun)."""
    s = html_to_text(h.replace("{,}", ".") if lang == "en" else h)  # EN: formulalarda ham o‘nli nuqta
    if lang == "uz":
        s = new_to_old(s)
    s = astro_birlik(s, lang)
    s = re.sub(r"([°′])(?=\d)", r"\1 ", s)  # 39°37′33″ → gradus, minut, sekund alohida
    if lang == "en":
        s = s.replace("/yr", "/yil")
    s = topshiriq_raqami(s, lang)
    s = yillar(s, lang)
    s = apply_lex(s, lang)
    s = re.sub(r"(?<=\w)\s+(?=[²³])", "", s)  # F<sub>x</sub>²
    W = WORDS[lang]
    s = re.sub(r"(?<=[\wρπ])\s*/\s*(?=[ρπΔ])|(?<=[ρπ])\s*/\s*(?=\w)", " ÷ ", s)  # m/ρ
    s = re.sub(r"(?<![\w])([A-Za-z])\s*/\s*(\d+)(?![\w,.]\d)", r"\1 ÷ \2", s)  # d/2
    s = re.sub(r"(?<=[^\W\d_]{2})\s*·\s*(?=[^\W\d_]{2})", ", ", s)  # ro‘yxat: «vodorod · geliy» (ko‘paytirish emas)
    s = re.sub(r"\s?°C\b", " " + {"uz": "gradus Selsiy", "ru": "градусов Цельсия", "en": "degrees Celsius"}[lang], s)
    s = re.sub(r"([ωβηρπΔθφδεαλσ])([²³])", lambda m: f" {m.group(1)} {W['sq' if m.group(2) == '²' else 'cb']} ", s)  # 4π²a³
    s = re.sub(r"([a-zA-Z][₀-₉]+)(?=[a-zA-Z][₀-₉])", r"\1 ", s)  # m₁r₁
    s = re.sub(r",\s*°(?![\w])", ", " + {"uz": "gradus", "ru": "градусы", "en": "degrees"}[lang], s)  # jadval boshi: «p, °»
    for g, w in (("ω", {"uz": "omega", "ru": "омега", "en": "omega"}), ("β", {"uz": "beta", "ru": "бета", "en": "beta"}), ("η", {"uz": "eta", "ru": "эта", "en": "eta"}), ("μ", {"uz": "myu", "ru": "мю", "en": "mu"}), ("ρ", {"uz": "ro", "ru": "ро", "en": "rho"}), ("π", {"uz": "pi", "ru": "пи", "en": "pi"}), ("Δ", {"uz": "delta", "ru": "дельта", "en": "delta"}), ("θ", {"uz": "teta", "ru": "тета", "en": "theta"}), ("φ", {"uz": "fi", "ru": "фи", "en": "phi"}), ("δ", {"uz": "delta", "ru": "дельта", "en": "delta"}), ("ε", {"uz": "epsilon", "ru": "эпсилон", "en": "epsilon"}), ("α", {"uz": "alfa", "ru": "альфа", "en": "alpha"}), ("λ", {"uz": "lyambda", "ru": "лямбда", "en": "lambda"}), ("σ", {"uz": "sigma", "ru": "сигма", "en": "sigma"}), ("∝", {"uz": "proporsional", "ru": "пропорционально", "en": "is proportional to"}),
                 ("Σ", {"uz": "jami", "ru": "сумма", "en": "the sum of"}), ("½", {"uz": "yarim", "ru": "одна вторая", "en": "one half"})):
        s = re.sub(g + r"([₀-₉]+)?", lambda m: " " + w[lang] + (" " + num_words(m.group(1).translate(SUB), lang) if m.group(1) else "") + " ", s)
    s = re.sub(r"(\S[²³])\s*/\s*(\d+)", r"\1 ÷ \2", s)  # 4πr³/3
    U = sorted(UNIT_BY[lang], key=len, reverse=True)
    UNIT_RE = "|".join(re.escape(u) for u in U)
    s = re.sub(r"(?<![\w])(" + UNIT_RE + r")\s*/\s*(" + UNIT_RE + r")(?![\w²³])", lambda m: m.group(0) if m.group(0).replace(" ", "") in UNIT_BY[lang] else m.group(1) + " ÷ " + m.group(2), s)  # m³/kg
    formula = bool(re.search(r"[=×·≈±]|\b[a-zA-Z][₀-₉²³]", s))

    # 1) Variant/band belgilari: «a)», «d1)», «ii)», «A)»
    def lab(m):
        x = m.group(1)
        if x in ("i", "ii", "iii"):
            n = len(x)
            return m.group(0)[: m.start(1) - m.start(0)] + {"uz": uz_ord(uz_int(n)), "ru": ru_int(n), "en": en_int(n)}[lang] + ","
        w = letter(x[0], lang, True) + ((" " + num_words(x[1:], lang)) if x[1:] else "")
        return m.group(0)[: m.start(1) - m.start(0)] + w + ","
    s = re.sub(r"(?:^|(?<=[\s(]))(?<!,\s)((?:[a-dA-D]\d?)|i{1,3})\)", lab, s)

    s = re.sub(r"(?<=\d)([a-zA-Z])(?=[²³])", r" \1", s)  # 6a² → 6 a²

    # 2) Daraja: 1 × 10^6, 4,29 × 10¹⁰ mm³
    def pw(m):
        k = (m.group(3) or m.group(4) or "").translate(SUP)
        out = (num_words(m.group(1), lang) + " " + W["×"] + " " if m.group(1) else "") + power_words(k, lang)
        if m.group(5):
            out += " " + unit_words(m.group(5), "5", lang)
        return out
    s = re.sub(r"(?:(" + NUM + r")\s*[×x·]\s*)?(10)(?:\^\{?([-−]?\d+)\}?|([⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+))(?:\s?(" + UNIT_RE + r")(?![\w²³]))?", pw, s)

    # 3) Son (yoki oraliq) + birlik / tartib qo‘shimchasi
    PREP_GEN = {"до", "с", "от", "около", "из", "после"}
    s = re.sub(r"\s*\((?:" + UNIT_RE + r")\)", "", s)  # «metr (m)» — qavsdagi birlik belgisi o‘qilmaydi
    if lang == "en":
        s = re.sub(r"\b(\d{1,2})(?:st|nd|rd|th)\b", lambda m: EN_ORD[int(m.group(1))] if 0 < int(m.group(1)) < len(EN_ORD) else m.group(0), s)

    def nm(m):
        a, b, u, suf = m.group(1), m.group(2), m.group(3), m.group(4)
        pre = s[max(0, m.start() - 8): m.start()].split()
        case = "gen" if lang == "ru" and pre and pre[-1].lower() in PREP_GEN else "nom"
        g = "f" if lang == "ru" and u in ("с", "мин", "′", "″", "″/год") else "m"  # секунда, минута
        last = b or a
        if lang == "uz" and suf:  # «14-bet» → «o‘n to‘rtinchi bet»; «1.1-mashq» → «bir nuqta bir mashq»
            def ordw(x):
                if "." in x:
                    p = x.split(".")
                    return (" " + W["point"] + " ").join(uz_int(int(q)) for q in p)
                if "," in x:  # «9,7-sutka»: kasr sondan keyin tartib qo‘shimchasi yo‘q
                    return num_words(x, lang)
                return uz_ord(uz_int(int(x)))
            w = ordw(a) + ("–" + ordw(b) if b else "")
            return w + " " + suf[1:]
        def one(x):
            if lang != "en" and re.fullmatch(r"\d+\.\d+(?:\.\d+)?", x):  # bo‘lim raqami: 1.1
                return (" " + W["point"] + " ").join(num_words(q, lang) for q in x.split("."))
            if lang == "ru" and pre and pre[-1].lower() == "в" and re.fullmatch(r"1", x) and not b:
                return "одном"
            return num_words(x, lang, g, case)
        w = one(a) + ((" to " if lang == "en" else "–") + one(b) if b else "")
        if u and lang != "en" and "." in last:  # «из таблицы 3.1 с …» — «с» predlog, soniya emas
            w += " " + u
        elif u:
            if lang == "ru" and pre and pre[-1].lower() == "в" and last == "1" and not b:
                w += " " + UNIT_BY["ru"][u][3][5]
            else:
                w += " " + unit_words(u, last, lang, case)
        return w + (suf or "")
    s = re.sub(r"(?<![\w.,])(" + NUM + r")(?:\s?[–-]\s?(" + NUM + r"))?(?:\s?(" + UNIT_RE + r")(?![\w²³]))?(-[a-zA-Z‘’ʻ]+)?", nm, s)

    # 4) Yolg‘iz birlik belgilari (sonsiz): «cm² da», «в мм³», «число см²»
    def lone(m):
        u = m.group(1)
        if lang == "uz":
            return UNIT_BY[lang][u][2]
        if lang == "en":
            return UNIT_BY[lang][u][4][1]
        pre = s[max(0, m.start() - 3): m.start()].split()
        return UNIT_BY[lang][u][3][4 if pre and pre[-1].lower() == "в" else 2]
    multi = [u for u in U if len(u) > 1 and u not in ("%",)]
    s = re.sub(r"(?<![\w])(" + "|".join(re.escape(u) for u in multi) + r")(?![\w])", lone, s)

    # 5) Daraja belgilari: 350², a³
    s = re.sub(r"(\S)²", lambda m: m.group(1) + " " + W["sq"], s)
    s = re.sub(r"(\S)³", lambda m: m.group(1) + " " + W["cb"], s)

    s = re.sub(r"(?<![\w])([A-Za-z]|\d+)\s*/\s*([A-Za-z]|\d+)(?![\w])", r"\1 ÷ \2", s)
    s = re.sub(r"(\w{2,})\s*/\s*(\w{2,})", lambda m: m.group(1) + {"uz": " yoki ", "ru": " или ", "en": " or "}[lang] + m.group(2), s)
    s = re.sub(r"⟨bar⟩\s*(\w)", lambda m: {"uz": "oʻrtacha ", "ru": "среднее ", "en": "mean "}[lang] + m.group(1), s)

    # 6) Harfli kattaliklar: V₁, V, abc, D/N
    def var(m):
        x, sub = m.group(1), m.group(2) or ""
        if lang == "uz" and x in ("u", "o", "e", "i"):
            return m.group(0)
        if lang == "en" and not formula:
            return m.group(0)
        w = " ".join(letter(c, lang, True) for c in x)
        if sub:
            w += " " + num_words(sub.translate(SUB), lang)
        return w
    s = re.sub(r"(?<![\w‘’ʻʼ\-⟦])([A-Za-z]|abc|ab)([₀-₉]+)?(?![\w‘’ʻʼ\-⟧])", var, s)

    # 7) Belgilar
    s = re.sub(r"\s:\s", " " + W[":"] + " ", s)
    s = re.sub(r"\s÷\s", " " + W[":"] + " ", s)
    for sym in ("=", "×", "·", "±", "≈", "+"):
        s = s.replace(sym, " " + W[sym] + " ")
    s = re.sub(r"(?<=\s)[−-](?=\s)", " " + W["−"] + " ", s)
    CMP = {"uz": ("kichik", "katta", "kichik yoki teng", "katta yoki teng"), "ru": ("меньше", "больше", "меньше или равно", "больше или равно"),
           "en": ("is less than", "is greater than", "is less than or equal to", "is greater than or equal to")}[lang]
    for k, w in zip(("⟨lt⟩", "⟨gt⟩", "⟨le⟩", "⟨ge⟩"), CMP):
        s = s.replace(k, " " + w + " ")
    s = re.sub(r"(?<=\s)<(?=\s)", " " + CMP[0] + " ", s)
    s = re.sub(r"(?<=\s)>(?=\s)", " " + CMP[1] + " ", s)
    s = s.replace("~", " " + W["≈"] + " ")
    s = s.replace("↔", ",").replace("\u0301", "")  # urg‘u belgisi (бо́льшая): Edge ovozi shu bilan uziladi
    s = s.replace("⋯", {"uz": " va hokazo ", "ru": " и так далее ", "en": " and so on "}[lang])
    s = s.replace("→", ",").replace("…", "").replace("↗", "").replace("←", "")
    s = re.sub(r"\s+([,.;:!?])", r"\1", s)
    s = re.sub(r"\(\s+", "(", s)
    s = re.sub(r"\s+\)", ")", s)
    s = re.sub(r"([,.])\1+", r"\1", s)
    s = re.sub(r"\s+", " ", s).strip()
    if lang == "uz":  # yolg‘iz qo‘shimchalar oldingi so‘zga qo‘shiladi: «cm³ ga» → «santimetr kubga»
        s = re.sub(r"(\w) (ga|da|dan|gacha|li|ni|ning|lik)(?![\w‘’])", r"\1\2", s)
        s = s.replace("‘", "ʻ").replace("’", "ʼ").replace("'", "ʼ")
    return s


def plain(s):
    return re.sub(r"⟦(.)⟧", r"\1", s)




def ovoz_matni(h, lang):
    """TTS ga beriladigan yakuniy matn: EN da artikl «a» harf nomidan ajratiladi, harflar bosh harf bilan yoziladi"""
    if lang == "en":
        h = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", h)  # 149,600,000 → 149600000
    s = speak_text(h, lang)
    if lang == "en":
        amal = r"(?:equals|times|divided|minus|plus|squared|cubed|approximately|is|in)\b"
        s = re.sub(r"⟦([Aa])⟧(?= (?!" + amal + r")[a-z])", lambda m: m.group(1), s)
        s = re.sub(r"⟦(.)⟧", lambda m: m.group(1).upper(), s)
        s = re.sub(r"(?<![\w'’-])([b-hj-z])(?![\w'’-])", lambda m: m.group(1).upper(), s)
    elif lang == "ru":
        s = re.sub(r"[A-Za-z]{3,}", lambda m: RU_LOTIN.get(m.group(0), m.group(0)), s)
        s = re.sub(r"(?<![\w'’])([A-Z]{1,5})(?![\w'’])", lambda m: " ".join(letter(c, lang, False) for c in m.group(1)), s)
        s = re.sub(r"(?<![\w'’-])([A-Za-z])(?![\w'’-])", lambda m: letter(m.group(1), lang, False), s)
    return s
