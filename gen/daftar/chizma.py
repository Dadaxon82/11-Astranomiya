"""Mashq daftari chizmalari (o'zimiz chizgan SVG)."""
import random
from math import sqrt, pi, sin, cos, tan, radians, degrees, exp, atan2
from alifbo import to_new
INK, GR, LG, AC = "#1b1f2a", "#7d8494", "#dfe3ea", "#23408e"


def S(w, h, body, mw=None):
    return f'<svg class=fig viewBox="0 0 {w} {h}" style="width:{(mw or w)*0.27:.0f}mm;max-width:100%" xmlns="http://www.w3.org/2000/svg"><defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{INK}"/></marker></defs>{body}</svg>'


def L(x1, y1, x2, y2, c=INK, w=1.3, d="", ar=0):
    m = {0: "", 1: ' marker-end="url(#ar)"', 2: ' marker-end="url(#ar)" marker-start="url(#ar)"'}[ar]
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}"{f" stroke-dasharray={chr(34)}{d}{chr(34)}" if d else ""}{m}/>'


def C(x, y, r, f="none", c=INK, w=1.3, d=""):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{f}" stroke="{c}" stroke-width="{w}"{f" stroke-dasharray={chr(34)}{d}{chr(34)}" if d else ""}/>'


def E(x, y, rx, ry, f="none", c=INK, w=1.3, d="", rot=0):
    return f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{f}" stroke="{c}" stroke-width="{w}"{f" stroke-dasharray={chr(34)}{d}{chr(34)}" if d else ""}{f" transform={chr(34)}rotate({rot} {x} {y}){chr(34)}" if rot else ""}/>'


def P(d, f="none", c=INK, w=1.3, da="", ar=0):
    return f'<path d="{d}" fill="{f}" stroke="{c}" stroke-width="{w}"{f" stroke-dasharray={chr(34)}{da}{chr(34)}" if da else ""}{" marker-end=" + chr(34) + "url(#ar)" + chr(34) if ar else ""}/>'


def T(x, y, s, sz=13, a="middle", b=0, c=INK, i=0, rot=0):
    s = to_new(s).replace("'", "’") if isinstance(s, str) and "<" not in s else s
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{sz}" text-anchor="{a}" fill="{c}"{" font-weight=700" if b else ""}{" font-style=italic" if i else ""}{f" transform={chr(34)}rotate({rot} {x} {y}){chr(34)}" if rot else ""}>{s}</text>'


def N(x, y, k, r=10):
    """Raqamli belgi"""
    return C(x, y, r, "#fff", AC, 1.4) + T(x, y + 4.5, k, 12, b=1, c=AC)


def poly(pts):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)


def graph(xr, yr, xl, yl, w=470, h=270, pts=(), line=None, curve=None, minor=2, xf=None, yf=None, bars=None, lab=(), xt=None, sq=True):
    """Millimetrli to'r va o'qlar. xr=(min,max,qadam). pts — nuqtalar, curve=[(x,y)] — egri chiziqlar ro'yxati."""
    X0, Y0, W, H = 58, 14, w - 74, h - 62
    fx = lambda x: X0 + (x - xr[0]) / (xr[1] - xr[0]) * W
    fy = lambda y: Y0 + H - (y - yr[0]) / (yr[1] - yr[0]) * H
    fmt = lambda v: f"{round(v, 6):g}".replace(".", ",").replace("-", "−")
    xf, yf = xf or fmt, yf or fmt
    b = ""
    def ticks(r):
        k = round((r[1] - r[0]) / r[2]); return [r[0] + i * r[2] for i in range(k + 1)]
    for r, f, hor in ((xr, fx, 0), (yr, fy, 1)):
        t = ticks(r)
        for i, v in enumerate(t):
            for j in range(minor if i < len(t) - 1 else 1):
                p = f(v + r[2] * j / minor); c, ww = ("#b9c0cc", .9) if j == 0 else ("#dfe3ea", .6)
                b += L(X0, p, X0 + W, p, c, ww) if hor else L(p, Y0, p, Y0 + H, c, ww)
            if hor: b += T(X0 - 6, f(v) + 4, yf(v), 11.5, "end")
            elif not bars: b += T(f(v), Y0 + H + 16, xf(v), 11.5)
    if bars:
        bw = W / len(bars) * .66
        for i, (k, v) in enumerate(bars):
            x = X0 + W * (i + .5) / len(bars)
            b += f'<rect x="{x-bw/2:.1f}" y="{fy(v):.1f}" width="{bw:.1f}" height="{Y0+H-fy(v):.1f}" fill="#5c6b94"/>' + T(x, Y0 + H + 16, k, 10.5)
    b += L(X0, Y0 + H, X0 + W, Y0 + H, INK, 1.5) + L(X0, Y0, X0, Y0 + H, INK, 1.5)
    for cv in curve or []: b += P(poly([(fx(x), fy(y)) for x, y in cv]), w=1.9, c=AC)
    for x, y in pts: b += C(fx(x), fy(y), 3.4, INK)
    for x, y, s in lab: b += T(fx(x), fy(y), s, 13, b=1)
    b += T(X0 + W / 2, h - 12, xl, 12.5) + T(14, Y0 + H / 2, yl, 12.5, rot=-90)
    return S(w, h, b)


def eratosfen():
    cx, cy, R = 150, 300, 230
    b = P(f"M{cx-60} {cy-R*cos(radians(15.1)):.0f}A{R} {R} 0 0 1 {cx+R*sin(radians(52)):.0f} {cy-R*cos(radians(52)):.0f}", "#eef1f6")
    for i in range(6): b += L(110 + i * 45, 12, 110 + i * 45, 44, GR, 1, ar=1)
    b += T(385, 30, "Quyosh nurlari", 12.5, "start")
    for a, nm in ((0, "A"), (36, "B")):
        s, c = sin(radians(a)), cos(radians(a))
        b += L(cx, cy, cx + R * s, cy - R * c, GR, 1, "4 3") + L(cx + R * s, cy - R * c, cx + (R + 28) * s, cy - (R + 28) * c, INK, 3.4)
        b += T(cx + (R + 16) * s - 16 + (34 if a else 0), cy - (R + 16) * c + 6, nm, 14, b=1)
    bx, by = cx + (R + 28) * sin(radians(36)), cy - (R + 28) * cos(radians(36))
    b += L(bx, by, bx, by + 30, "#c98a00", 1.4, "3 2") + C(cx, cy, 3, INK) + T(cx - 14, cy + 2, "O", 14, b=1)
    return S(500, 310, b, 400)


def sfera():
    cx, cy, R = 230, 165, 135
    f = radians(41)
    px, py = cx - R * cos(f), cy - R * sin(f)
    b = C(cx, cy, R, "#fbfcfe") + E(cx, cy, R, 34, "none") + L(cx, cy - R, cx, cy + R, GR, 1.1, "5 3")
    b += L(px, py, 2 * cx - px, 2 * cy - py, INK, 1.5) + E(cx, cy, R, 30, c=AC, w=1.6, rot=-49)
    b += C(cx, cy, 4, INK)
    z = [(cx, cy - R - 15, 1), (cx, cy + R + 15, 2), (px - 12, py - 10, 3), (2 * cx - px + 12, 2 * cy - py + 10, 4), (cx + 100, cy - 115, 5), (cx + 45, cy + 32, 6), (cx - R - 15, cy, 7), (cx + R + 15, cy, 8)]
    for x, y, k in z: b += N(x, y, k)
    b += "".join(C(x, y, 3, INK) for x, y in ((cx, cy - R), (cx, cy + R), (px, py), (2 * cx - px, 2 * cy - py), (cx - R, cy), (cx + R, cy)))
    b += T(cx - 12, cy + 18, "O", 13, b=1)
    return S(460, 332, b, 380)


def izlar(a=40):
    random.seed(7); cx, cy = 200, 130; b = f'<rect x="1" y="1" width="398" height="258" fill="#20263a"/>'
    for k in range(20):
        r = 16 + k * 6.3; s = random.uniform(0, 360)
        x1, y1 = cx + r * cos(radians(s)), cy - r * sin(radians(s)); x2, y2 = cx + r * cos(radians(s + a)), cy - r * sin(radians(s + a))
        b += P(f"M{x1:.1f} {y1:.1f}A{r:.1f} {r:.1f} 0 0 0 {x2:.1f} {y2:.1f}", c="#fff", w=1.5)
    r = 120
    for q in (200, 200 + a): b += L(cx, cy, cx + r * cos(radians(q)), cy - r * sin(radians(q)), "#ffd166", .9, "4 3")
    x1, y1 = cx + r * cos(radians(200)), cy - r * sin(radians(200)); x2, y2 = cx + r * cos(radians(200 + a)), cy - r * sin(radians(200 + a))
    b += P(f"M{x1:.1f} {y1:.1f}A{r} {r} 0 0 0 {x2:.1f} {y2:.1f}", c="#ffd166", w=3) + C(cx, cy, 2.6, "#fff", "#fff") + T(cx + 8, cy - 6, "P", 13, "start", 1, "#fff")
    return S(400, 260, b, 300)


ORION = [("Betelgeyze", 5 + 55 / 60, 7.4, 6), ("Rigel", 5 + 14.5 / 60, -8.2, 6.4), ("Bellatriks", 5 + 25 / 60, 6.3, 4.6), ("Mintaka", 5 + 32 / 60, -.3, 4), ("Alnilam", 5 + 36 / 60, -1.2, 4.4), ("Alnitak", 5 + 41 / 60, -1.9, 4.2), ("Saif", 5 + 48 / 60, -9.7, 4)]


def orion(ans=0):
    fx = lambda a: 60 + (6.1667 - a) * 6 * 58 ; fy = lambda d: 24 + (12 - d) * 11.5
    b = ""
    for i in range(8):
        a = 6 + 1 / 6 - i / 6; m = round(a * 60)
        b += L(fx(a), 24, fx(a), fy(-12), "#b9c0cc", .9) + T(fx(a), fy(-12) + 17, f"{m//60}<tspan font-size='8' dy='-4'>h</tspan><tspan dy='4'>{m%60:02d}</tspan><tspan font-size='8' dy='-4'>m</tspan>", 11)
    for d in range(-12, 13, 4): b += L(60, fy(d), fx(5), fy(d), "#b9c0cc", 1.3 if d == 0 else .9) + T(54, fy(d) + 4, f"{'+' if d>0 else '−' if d<0 else ''}{abs(d)}°", 11, "end")
    for nm, a, d, r in ORION:
        b += C(fx(a), fy(d), r * .85, INK) + (T(fx(a) + (9 if nm != "Mintaka" else 9), fy(d) - 7, nm, 11.5, "start", i=1) if nm not in ("Alnilam", "Alnitak") else T(fx(a) - 5, fy(d) + 17, nm, 11.5, "end" if nm == "Alnitak" else "middle", i=1))
    if ans: b += T(fx(5 + 35 / 60), fy(-5.4) + 6, "✕", 18, b=1, c=AC)
    b += T(260, fy(-12) + 36, "to'g'ri chiqish α", 12.5) + T(16, 160, "og'ish δ", 12.5, rot=-90)
    return S(500, 345, b, 420)


def meridian(ans=0):
    cx, cy, R = 250, 190, 160
    b = P(f"M{cx-R} {cy}A{R} {R} 0 0 1 {cx+R} {cy}", "#fbfcfe") + L(cx - R - 28, cy, cx + R + 28, cy, INK, 1.8)
    for a in range(0, 181, 5):
        k = 9 if a % 10 == 0 else 5
        b += L(cx + R * cos(radians(a)), cy - R * sin(radians(a)), cx + (R - k) * cos(radians(a)), cy - (R - k) * sin(radians(a)), INK, .9)
        if a % 30 == 0: b += T(cx + (R + 15) * cos(radians(a)), cy - (R + 13) * sin(radians(a)) + 4, f"{a if a <= 90 else 180-a}°", 11)
    b += C(cx, cy, 3.5, INK) + T(cx, cy + 18, "kuzatuvchi", 12) + T(cx + R + 32, cy + 18, "S (janub)", 12.5, b=1) + T(cx - R - 32, cy + 18, "N (shimol)", 12.5, b=1)
    if ans:
        for a, s, c in ((140, "P", INK), (50, "ekvator", INK), (70, "yulduz", AC)):
            b += L(cx, cy, cx + (R - 12) * cos(radians(a)), cy - (R - 12) * sin(radians(a)), c, 1.6, ar=1) + T(cx + (R * .62) * cos(radians(a)) + (-14 if a != 50 else 16), cy - (R * .62) * sin(radians(a)), s, 12.5, "start" if a == 50 else "end", c=c)
    return S(500, 215, b, 420)


def oy_faza():
    cx, cy, R = 205, 150, 108; b = ""
    for i in range(6): b += L(470, 40 + i * 44, 425, 40 + i * 44, GR, 1.2, ar=1)
    b += T(448, 24, "Quyosh nuri", 12.5)
    def ball(x, y, r): return C(x, y, r, "#fff") + P(f"M{x} {y-r}A{r} {r} 0 0 0 {x} {y+r}Z", "#4a5164", w=.6) + C(x, y, r)
    b += C(cx, cy, R, c=GR, w=1, d="4 3") + ball(cx, cy, 22) + T(cx, cy + 40, "Yer", 12.5)
    for i in range(8):
        a = radians(45 * i); x, y = cx + R * cos(a), cy - R * sin(a)
        b += ball(x, y, 11) + N(cx + (R + 27) * cos(a), cy - (R + 27) * sin(a), i + 1)
    return S(500, 302, b, 390)


def bosh_doira(k=4, nm=()):
    return S(470, 118, "".join(C(65 + i * 113, 50, 38, "#fff") + T(65 + i * 113, 110, nm[i], 12.5) for i in range(k)), 400)


def tutilish(ans=0):
    b = C(70, 90, 56, "#fff4d0") + T(70, 95, "Quyosh", 13) + C(330, 90, 9, "#cfd4de") + T(330, 122, "Oy", 13) + C(455, 90, 30, "#e8edf6") + T(455, 140, "Yer", 13)
    if ans:
        b += P("M70 34L330 81L437 87M70 146L330 99L437 93", c=AC) + P("M70 34L330 99L428 121M70 146L330 81L428 59", c=GR, da="4 3")
        b += T(385, 40, "yarimsoya", 12, c=GR) + L(395, 160, 400, 96, AC, 1, ar=1) + T(392, 173, "soya", 12, c=AC)
    return S(500, 180, b, 430)


def vaziyat():
    cx, cy = 230, 165; b = C(cx, cy, 13, "#ffd873") + T(cx + 18, cy + 5, "Q", 13, "start", 1)
    for r in (52, 90, 140): b += C(cx, cy, r, c=GR, w=1)
    ex, ey = cx, cy + 90; b += C(ex, ey, 7, "#cfd9f2") + T(ex + 12, ey + 16, "Yer", 12.5, "start")
    g = 52 / 90; s = sqrt(1 - g * g)
    tx, ty = 52 * s, 52 * g
    pts = [(cx, cy + 52, 1, -16, 0), (cx, cy - 52, 2, 0, -17), (cx - tx, cy + ty, 3, -16, -8), (cx + tx, cy + ty, 4, 17, -8), (cx, cy + 140, 5, 20, 8), (cx, cy - 140, 6, 20, -4)]
    q = sqrt(140 ** 2 - 90 ** 2); pts += [(cx - q, cy + 90, 7, -17, 6), (cx + q, cy + 90, 8, 17, 6)]
    b += L(ex, ey, cx - tx * 1.0, cy + ty, GR, .9, "3 3") + L(ex, ey, cx + tx, cy + ty, GR, .9, "3 3") + L(cx - q, ey, cx + q, ey, GR, .9, "3 3")
    for x, y, k, dx, dy in pts: b += C(x, y, 5, INK) + N(x + dx, y + dy, k, 9)
    return S(460, 332, b, 340)


def parallaks(ans=0):
    b = C(80, 95, 52, "#e8edf6") + C(80, 95, 2.5, INK) + T(66, 100, "O", 13, b=1) + C(450, 43, 9, "#cfd4de") + L(80, 95, 80, 43, INK, 1.6) + L(80, 43, 450, 43, INK, 1.2) + L(80, 95, 450, 43, INK, 1.2)
    b += C(80, 43, 3, INK) + T(80, 32, "A", 13, b=1) + T(470, 48, "J", 13, b=1) + P("M80 53L90 53L90 43", w=1) + T(80, 166, "Yer", 13)
    if ans: b += T(102, 74, "R", 12.5, c=AC) + T(265, 88, "L", 14, c=AC, i=1) + T(365, 51, "p₀", 12.5, c=AC, b=0) + P("M340 43A110 110 0 0 0 341 58", c=AC)
    return S(500, 175, b, 420)


def ellips(sec=1):
    cx, cy, a, b_ = 240, 125, 185, 105; c = sqrt(a * a - b_ * b_); fx = cx - c
    b = E(cx, cy, a, b_, "#fbfcfe")
    pt = lambda t: (cx + a * cos(t), cy - b_ * sin(t))
    def sector(t0, area):
        t, A = t0, 0; p = [(fx, cy), pt(t)]
        while A < area:
            t2 = t + .01; x1, y1 = pt(t); x2, y2 = pt(t2)
            A += abs((x1 - fx) * (y2 - cy) - (x2 - fx) * (y1 - cy)) / 2; p.append((x2, y2)); t = t2
        return P(poly(p) + "Z", "#cbd3e6", w=1), t0, t
    if sec:
        ar = 3600; s1, t0, t1 = sector(pi - .62, ar); s2, u0, u1 = sector(-.1, ar)
        b += s1 + s2
        for t, nm, dx in ((t0, "A", -12), (t1, "B", -12), (u0, "C", 14), (u1, "D", 14)):
            x, y = pt(t); b += C(x, y, 3.6, INK) + T(x + dx, y + 5, nm, 14, b=1)
    b += C(fx, cy, 8, "#ffd873") + T(fx + 55, cy + 44, "Quyosh", 12.5)
    return S(480, 250, b, 360)


def yollar():
    """Tog' cho'qqisidan otilgan to'p yo'llari (energiya integrali bo'yicha haqiqiy konuslar)"""
    cx, cy, R = 215, 175, 70; r0 = 82; b = ""
    lab = {}
    for k, v in ((1, .72), (2, 1.0), (3, 1.17), (4, sqrt(2)), (5, 1.75)):
        x, y, vx, vy = 0., r0, v, 0.; mu = r0; pts = []  # v aylanma tezlik birligida
        for i in range(60000):
            r = sqrt(x * x + y * y); f = -mu * 1.0 / r ** 3
            vx += f * x * .02; vy += f * y * .02; x += vx * .02; y += vy * .02
            if i % 40 == 0: pts.append((cx + x, cy - y))
            if r < R or abs(x) > 262 or abs(y) > 172 or (k in (2, 3) and i > 400 and abs(x) < 1.2 and y > 0): break
        pts.append((cx + x, cy - y)); b += P(poly([(cx, cy - r0)] + pts), c=AC if k > 1 else INK, w=1.5); lab[k] = pts
    b += C(cx, cy, R, "#e8edf6") + T(cx, cy + 5, "Yer", 14) + P(f"M{cx-12} {cy-R+1}L{cx} {cy-r0}L{cx+12} {cy-R+1}", "#9aa3b5")
    b += L(cx, cy - r0, cx + 40, cy - r0, INK, 1.8, ar=1)
    pos = {1: lab[1][len(lab[1]) * 4 // 5], 2: (cx - r0, cy + 8), 3: lab[3][len(lab[3]) // 2], 4: lab[4][-12], 5: lab[5][-14]}
    for k, (x, y) in pos.items(): b += N(min(x, 470), min(y, 338), "ABDEF"[k - 1] if 0 else k, 9)
    return S(490, 350, b, 330)


def teleskop():
    b = T(8, 18, "I", 15, "start", 1) + T(8, 128, "II", 15, "start", 1)
    for y in (32, 82): b += L(20, y, 105, y, GR, 1, ar=1)
    b += E(112, 57, 8, 32, "#dbe6f7") + P("M112 32L345 57L395 66M112 82L345 57L395 48", c=AC, w=1.1) + E(398, 57, 5, 16, "#dbe6f7") + P("M100 20H405M100 94H405", w=1.6) + C(345, 57, 2.5, INK) + N(112, 104, 1, 9) + N(420, 82, 2, 9) + T(345, 78, "F", 13, b=1)
    y0 = 185
    for y in (y0 - 25, y0 + 25): b += L(20, y, 200, y, GR, 1, ar=1)
    b += P(f"M100 {y0-38}H415M100 {y0+38}H415", w=1.6) + P(f"M405 {y0-34}Q425 {y0} 405 {y0+34}", c=INK, w=4)
    b += L(180, y0 - 13, 204, y0 + 13, INK, 4) + P(f"M405 {y0-25}L200 {y0+7}M405 {y0+25}L186 {y0-7}", c=AC, w=1.1) + L(192, y0, 192, y0 + 46, AC, 1.1, ar=1) + E(192, y0 + 54, 15, 4.5, "#dbe6f7") + L(204, y0 - 25, 404, y0 - 25, GR, 1) + L(204, y0 + 25, 404, y0 + 25, GR, 1)
    b += N(440, y0, 3, 9) + N(224, y0 + 56, 4, 9) + N(168, y0 - 18, 5, 9)
    return S(470, 252, b, 380)


def plank():
    def B(l, T): return 1 / l ** 5 / (exp(14.388 / (l * T / 1000)) - 1)
    out = []; lab = []
    for nm, T_, h in (("A", 4000, .5), ("B", 5800, .8), ("D", 8300, 1.)):
        m = B(2.898 / (T_ / 1000), T_); cv = [(x / 100, h * B(x / 100, T_) / m) for x in range(12, 161, 2)]; out.append(cv); lab.append((2.898 / (T_ / 1000) + (.0), h + .04, nm))
    return graph((0, 1.6, .1), (0, 1.2, .2), "to'lqin uzunligi λ, mkm", "nurlanish (shartli birlik)", curve=out, lab=lab, minor=2, yf=lambda v: "")


def spektr():
    b = ""; ln = [(486.1, "Hβ"), (589.0, "Na"), (656.3, "Hα")]; fx = lambda l: 60 + (l - 470) * 2.05
    for i, (nm, z) in enumerate((("laboratoriya", 0), ("yulduz A", .012), ("yulduz B", -.008))):
        y = 14 + i * 50; b += f'<rect x="60" y="{y}" width="430" height="30" fill="#e4e8f0" stroke="{INK}"/>' + T(54, y + 20, nm, 12, "end")
        for l, s in ln: b += L(fx(l * (1 + z)), y, fx(l * (1 + z)), y + 30, INK, 2.4) + (T(fx(l), 10, s, 11) if i == 0 else "")
    for l in range(480, 681, 20): b += L(fx(l), 148, fx(l), 154, INK, 1) + T(fx(l), 168, l, 11)
    return f'<svg class=fig viewBox="-30 0 530 186" style="width:125mm" xmlns="http://www.w3.org/2000/svg">{b}{L(60,148,490,148)}{T(275,184,"λ, nm",12)}</svg>'


def quyosh():
    cx, cy = 210, 245; b = ""
    for r, f in ((205, "#f3f4f8"), (178, "#c9d1e3"), (170, "#fff"), (162, "#eceff5"), (120, "#d3d9e6"), (44, "#8f9ab8")):
        b += P(f"M{cx-r} {cy}A{r} {r} 0 0 1 {cx+r} {cy}Z", f, w=1.1)
    for i in range(9):
        a = radians(12 + i * 19.5); x, y = cx + 143 * cos(a), cy - 143 * sin(a); b += C(x, y, 15, c=GR, w=.9, d="3 2")
    b += P(f"M{cx-80} {cy-150}q-18 -44 22 -34q12 4 8 24", w=2)
    for x, y, k, tx, ty in ((cx, cy - 20, 1, cx, cy - 20), (cx, cy - 82, 2, cx, cy - 82), (cx + 101, cy - 101, 3, cx + 101, cy - 101)): b += N(tx, ty, k)
    for (x, y), (u, v), k in (((cx + 154, cy - 63), (450, 150), 4), ((cx + 148, cy - 91), (450, 105), 5), ((cx + 130, cy - 145), (450, 60), 6), ((cx - 78, cy - 172), (38, 40), 7)): b += L(u, v, x, y, INK, .9) + N(u, v, k)
    return S(470, 255, b, 380)


def tranzit():
    P0 = 3.0; pts = []; x = 0
    while x <= 8: 
        d = abs((x - 1 + P0 / 2) % P0 - P0 / 2); y = 1 if d > .13 else (.985 if d < .09 else .985 + .015 * (d - .09) / .04); pts.append((x, y * 100)); x += .01
    return graph((0, 8, 1), (98, 100.5, .5), "vaqt, sutka", "ravshanlik, %", curve=[pts], minor=5, h=220)


def kometa(ans=0):
    b = E(270, 120, 205, 88, "none", GR, 1.1); f = sqrt(205 ** 2 - 88 ** 2); sx, sy = 270 - f, 120
    b += C(sx, sy, 10, "#ffd873") + T(sx + 2, sy + 28, "Quyosh", 12)
    for t, k in ((130, 1), (180, 2), (230, 3), (350, 4)):
        x, y = 270 + 205 * cos(radians(t)), 120 - 88 * sin(radians(t)); b += C(x, y, 5, INK) 
        dx, dy = x - sx, y - sy; r = sqrt(dx * dx + dy * dy); ln = 42 if k < 4 else 12
        if ans: b += L(x, y, x + dx / r * ln, y + dy / r * ln, AC, 2.4)
        b += T(x + (12 if k != 2 else 0), y + (22 if k in (1, 4) else -12 if k == 3 else -16), k, 14, b=1)
    b += P("M330 36A205 88 0 0 0 290 32.5", ar=1)
    return S(490, 240, b, 380)


def yil_parallaks(ans=0):
    b = E(90, 125, 26, 75, "#fbfcfe", GR) + C(90, 125, 9, "#ffd873") + T(72, 129, "Q", 13, "end", 1) + C(90, 50, 5, "#cfd9f2") + C(90, 200, 5, "#cfd9f2") + T(90, 38, "Yer (yanvar)", 12) + T(90, 222, "Yer (iyul)", 12)
    b += C(300, 125, 6, INK) + T(300, 108, "S (yulduz)", 12.5) + L(90, 125, 300, 125, GR, 1, "4 3") + L(90, 50, 300, 125) + L(90, 200, 300, 125)
    random.seed(3)
    for i in range(16): b += T(470 + random.uniform(-9, 14), 20 + i * 13.6, "★", random.choice((8, 10, 12)), c=GR)
    b += T(425, 238, "uzoq yulduzlar", 12)
    if ans: b += L(300, 125, 462, 183, AC, 1, "4 3") + L(300, 125, 462, 67, AC, 1, "4 3") + P("M245 125A55 55 0 0 1 248 106.500", c=AC) + T(232, 120, "π", 15, c=AC, i=1) + T(104, 92, "1 a.b.", 12, "start", c=AC) + T(190, 143, "r", 14, c=AC, i=1)
    return S(500, 245, b, 400)


HR = [("A", 6000, 4.8), ("B", 3300, -5.5), ("D", 25000, 11), ("E", 28000, -4.5), ("F", 3100, 12.5), ("G", 4300, 0.2)]


def hr():
    from math import log10
    X = lambda t: 60 + (log10(40000) - log10(t)) / (log10(40000) - log10(2500)) * 400; Y = lambda m: 20 + (m + 8) / 24 * 260
    b = f'<rect x="60" y="20" width="400" height="260" fill="#fbfcfe" stroke="{INK}"/>'
    for t in (30000, 20000, 10000, 6000, 4000, 3000): b += L(X(t), 20, X(t), 280, LG, .9) + T(X(t), 296, f"{t:,}".replace(",", " "), 11)
    for m in range(-8, 17, 4): b += L(60, Y(m), 460, Y(m), LG, .9) + T(54, Y(m) + 4, f"{m}".replace("-", "−"), 11, "end")
    ms = [(35000, -5.5), (20000, -2.5), (10000, 1), (7500, 2.6), (6000, 4.6), (5000, 6.4), (4000, 8.8), (3200, 12), (2800, 15)]
    b += P(poly([(X(t), Y(m)) for t, m in ms]), c="#cfd6e6", w=20) .replace("<path", '<path stroke-linejoin="round"')
    b += P(poly([(X(t), Y(m)) for t, m in ms]), c=GR, w=.9, da="4 3")
    for k, t, m in HR: b += C(X(t), Y(m), 5, INK) + T(X(t) + 12, Y(m) - 5, k, 14, b=1)
    return S(480, 330, b + T(260, 320, "sirt harorati T, K", 12.5) + T(16, 150, "absolut kattalik M", 12.5, rot=-90), 400)


def tutiluvchi():
    pts = []; x = 0
    while x <= 8:
        p = x % 3; d1 = min(abs(p - .75), 9); d2 = abs(p - 2.25); y = 2.1
        if d1 < .2: y = 3.3 if d1 < .05 else 2.1 + 1.2 * (.2 - d1) / .15
        if d2 < .2: y = 2.3 if d2 < .05 else 2.1 + .2 * (.2 - d2) / .15
        pts.append((x, -y)); x += .01
    return graph((0, 8, 1), (-3.6, -1.8, .3), "vaqt, sutka", "yulduz kattaligi m", curve=[pts], minor=4, h=240, yf=lambda v: f"{abs(v):.1f}".replace(".", ","))


def sefeid():
    pts = []; x = 0; P0 = 5.4
    while x <= 14:
        p = (x % P0) / P0; y = 3.5 + .85 * (p / .72) ** .85 if p < .72 else 4.35 - .85 * ((p - .72) / .28) ** 1.3; pts.append((x, -y)); x += .05
    return graph((0, 14, 1), (-4.6, -3.2, .2), "vaqt, sutka", "yulduz kattaligi m", curve=[pts], minor=2, h=240, yf=lambda v: f"{abs(v):.1f}".replace(".", ","))


def evol(ans=0):
    b = ""
    def box(x, y, w, s, k=None):
        t = s if (s and (k is None or ans)) else ""
        return f'<rect x="{x}" y="{y}" width="{w}" height="38" rx="5" fill="{"#fff" if k else "#eef1f6"}" stroke="{INK}"/>' + (T(x + w / 2, y + 24, t, 12, c=AC if k else INK) if t else "") + (N(x + 1, y + 1, k, 9) if k else "")
    b += box(4, 90, 92, "gaz-chang bulut") + box(118, 90, 88, "protoyulduz", 1) + L(96, 109, 117, 109, ar=1)
    b += L(206, 100, 240, 38, ar=1) + L(206, 109, 240, 109, ar=1) + L(206, 118, 240, 180, ar=1)
    for y, m, a, c, k in ((19, "1 M☉", "qizil gigant", "oq mitti", 2), (90, "15 M☉", "o'tagigant", "neytron yulduz", 4), (161, "40 M☉", "o'tagigant", "qora o'ra", 6)):
        b += box(241, y, 62, m) + L(303, y + 19, 322, y + 19, ar=1) + box(323, y, 84, a, k) + L(407, y + 19, 430, y + 19, ar=1) + box(431, y, 102, c, k + 1)
    return S(540, 205, b, 520)


def galaktika():
    cx, cy = 240, 110; b = C(cx, cy, 98, "#fbfcfe", GR, 1, "4 3") + E(cx, cy, 200, 9, "#cfd6e6") + E(cx, cy, 44, 27, "#b4bed6")
    random.seed(5)
    for i in range(16):
        a = random.uniform(0, 6.28); r = random.uniform(40, 92); y = r * sin(a)
        if abs(y) > 26: b += C(cx + r * cos(a), cy + y, 3.4, "#4a5164", w=.5)
    b += C(cx + 109, cy, 4.5, "#ffb000")
    for (x, y), (u, v), k in (((cx, cy), (240, 14), 1), ((cx - 140, cy), (75, 60), 2), ((cx + 109, cy), (395, 62), 3), ((cx - 88, cy + 42), (75, 170), 4)): b += L(u, v, x, y, INK, .9) + N(u, v, k)
    b += L(cx - 200, 205, cx + 200, 205, ar=2) + T(cx + 60, 200, "?", 14, b=1) + N(cx + 85, 195, 5, 9)
    b += "".join(C(x, y, 3.4, "#4a5164", w=.5) for x, y in ((cx - 88, cy + 42),))
    return S(480, 218, b, 420)


def kamerton(ans=0):
    b = E(45, 105, 20, 20, "#dfe3ec") + E(110, 105, 25, 16, "#dfe3ec") + E(180, 105, 30, 9, "#dfe3ec") + E(250, 105, 32, 7, "#dfe3ec") + L(282, 100, 315, 70) + L(282, 110, 315, 140)
    def sp(x, y, op, bar):
        s = C(x, y, 7, "#b4bed6")
        if bar: s += L(x - 17, y, x + 17, y, INK, 4)
        for k in (0, pi):
            r0 = 17 if bar else 7
            s += P(poly([(x + (r0 + op * t) * cos(k + t * (1.0 if bar else 1.25)), y + (r0 + op * t) * sin(k + t * (1.0 if bar else 1.25))) for t in [i * .15 for i in range(20)]]), w=1.8)
        return s
    for i, o in enumerate((5, 7.5)): b += sp(355 + i * 82, 52, o, 0) + sp(355 + i * 82, 162, o - 1.2, 1)
    import random as r; r.seed(4)
    for i in range(26): b += C(515 + r.gauss(0, 13), 107 + r.gauss(0, 13), 1.9, INK, w=.3)
    for x, y, k, s in ((110, 145, 1, "elliptik (E)"), (250, 132, 2, "linzasimon (S0)"), (396, 100, 3, "spiral (S)"), (396, 214, 4, "to'siqli spiral (SB)"), (515, 158, 5, "noto'g'ri (Irr)")):
        b += N(x, y, k, 9) + (T(x, y + 22, s, 12, c=AC) if ans else "")
    return S(560, 245, b, 500)


NG = 27


def maydon():
    random.seed(21); b = f'<rect x="1" y="1" width="298" height="298" fill="#fff" stroke="{INK}"/>'; pt = []
    while len(pt) < NG:
        x, y = random.uniform(18, 282), random.uniform(18, 282)
        if all((x - u) ** 2 + (y - v) ** 2 > 32 ** 2 for u, v in pt): pt.append((x, y))
    for x, y in pt: b += E(x, y, random.uniform(4, 9), random.uniform(2.5, 5), "#4a5164", rot=random.uniform(0, 180), w=.5)
    return S(300, 300, b, 210)


def raketa_kuch(ans=0):
    b = P("M100 40Q82 62 82 90V175H118V90Q118 62 100 40Z", "#e8edf6") + P("M82 145L64 182H82M118 145L136 182H118") + P("M88 176H112L118 190H82Z", "#9aa3b5") + P("M86 192Q100 250 100 250Q100 250 114 192", "#fff4d0", GR)
    b += C(100, 110, 3.5, INK)
    if ans: b += L(100, 110, 100, 8, AC, 2.4, ar=1) + L(100, 110, 100, 165, AC, 2.4, ar=1) + L(150, 40, 150, 72, AC, 2, ar=1) + T(108, 18, "F (tortish kuchi)", 12.5, "start", c=AC) + T(108, 160, "mg", 13, "start", c=AC) + T(158, 60, "havo qarshiligi", 12.5, "start", c=AC)
    return S(260, 262, b, 190)


def bosqich():
    b = P("M20 60H215V110H20ZM215 66H325V104H215ZM325 68H375Q410 72 428 86Q410 100 375 104H325Z", "#fbfcfe") + P("M20 68L4 58V112L20 102", "#9aa3b5") + f'<rect x="35" y="66" width="165" height="38" fill="#cfd6e6" stroke="{INK}"/><rect x="230" y="71" width="78" height="28" fill="#cfd6e6" stroke="{INK}"/>'
    b += P("M215 72L205 66M215 98L205 104")
    for (x, y), (u, v), k in (((118, 85), (118, 26), 1), ((268, 85), (268, 26), 2), ((380, 86), (380, 26), 3), ((10, 95), (30, 140), 4), ((208, 107), (208, 140), 5)): b += L(u, v, x, y, INK, .9) + N(u, v, k)
    return S(440, 155, b, 400)


def orbita(ans=0):
    cx, cy, a, bb = 240, 115, 190, 92; c = sqrt(a * a - bb * bb); f = cx - c
    b = E(cx, cy, a, bb) + C(f, cy, 25, "#e8edf6") + T(f, cy + 5, "Yer", 12.5) + C(cx - a, cy, 4.5, INK) + C(cx + a, cy, 4.5, INK) + L(cx - a, cy, cx + a, cy, GR, .9, "4 3") + T(cx - a - 14, cy + 5, "A", 14, b=1) + T(cx + a + 14, cy + 5, "B", 14, b=1)
    if ans: b += L(cx - a, cy, cx - a, cy - 75, AC, 2, ar=1) + L(cx + a, cy, cx + a, cy + 18, AC, 2, ar=1) + T(cx - a + 8, cy - 80, "v — eng katta", 12, "start", c=AC) + T(cx + a - 6, cy + 34, "v — eng kichik", 12, "end", c=AC)
    return S(480, 232, b, 380)


def sferalar():
    b = C(90, 100, 14, "#e8edf6") + T(90, 128, "Yer", 12.5) + C(90, 100, 85, c=GR, d="5 3") + C(395, 100, 10, "#ecd9cf") + T(395, 126, "Mars", 12.5) + C(395, 100, 50, c=GR, d="5 3") + P("M90 86Q150 30 200 36T360 78L385 92", c=AC, w=1.8)
    for x, y, k in ((128, 46, 1), (265, 32, 2), (368, 70, 3)): b += N(x, y - 14, k, 9) + C(x, y + 8, 3, INK)
    b += C(250, 178, 11, "#ffd873") + T(270, 183, "Quyosh", 12.5, "start")
    return S(460, 195, b, 400)


def element(ans=0):
    cx, cy = 230, 125; b = P("M20 175L110 75H450L350 175Z", "#eef1f6", GR, 1) + T(385, 168, "ekvator tekisligi", 12, "start") + C(cx, cy, 30, "#cfd9f2") + T(cx, cy + 5, "Yer", 12.5) + L(cx, 95, cx, 20, INK, 1.4, ar=1)
    b += E(cx, cy, 145, 52, c=AC, w=1.8, rot=-38) + L(75, 125, 400, 125, GR, 1, "4 3") + P("M345 125A115 115 0 0 0 322 55", w=1.3)
    for x, y, k in ((365, 92, 1), (112, 200, 2), (330, 18, 3), (cx + 20, 24, 4)): b += N(x, y, k, 9)
    b += C(122, 125, 3.6, INK) + L(112, 191, 121, 130, INK, .9)
    return S(500, 245, b, 390)


def burish(ans=0):
    x, y = 60 + 200 * cos(radians(40)), 155 - 200 * sin(radians(40))
    b = L(60, 155, 260, 155, w=2, ar=1) + L(60, 155, x, y, w=2, ar=1) + T(165, 175, "v₀ (eski orbita)", 13) + T(118, 78, "v₀ (yangi orbita)", 13, "end") + P("M110 155A50 50 0 0 0 98 123") + T(122, 142, "α", 15, i=1)
    if ans: b += L(260, 155, x, y, AC, 2.4, ar=1) + T(250, 88, "Δv", 15, "start", c=AC, i=1)
    return S(320, 185, b, 260)


def oyga(ans=0):
    """Masshtabsiz: 1 — kutish orbitasi, 2 — o'tish yo'li, 3 — uchrashuv nuqtasi"""
    b = C(75, 110, 16, "#e8edf6") + T(75, 76, "Yer", 12.5) + C(75, 110, 26, c=GR, d="3 2")
    b += P("M49 110A195.5 92 0 0 0 440 110", c=AC, w=2) + P("M420 22A375 375 0 0 1 405 232", c=GR, da="5 3") + T(408, 18, "Oy orbitasi", 12, "end")
    b += C(440, 110, 8, "#fff", INK, 1.4, "3 2") + N(30, 110, 1, 9) + N(245, 186, 2, 9) + N(466, 110, 3, 9)
    if ans: b += C(405, 232, 8, "#cfd4de") + T(392, 237, "startda Oy ≈ 65° orqada (masshtabsiz)", 12, "end", c=AC) + P("M424 222Q442 190 446 140", c=AC, w=1.4, ar=1)
    return S(490, 246, b, 400)


def yer_tez():
    b = P("M20 60Q245 200 470 60", c=GR, da="5 3") + C(245, 130, 17, "#e8edf6") + T(245, 166, "Yer", 12.5) + C(245, 24, 11, "#ffd873") + T(266, 29, "Quyosh", 12.5, "start") + L(262, 130, 380, 130, w=2.4, ar=1) + T(316, 158, "V = 29,8 km/s", 12.5, "start")
    b += C(245, 130, 62, c=GR, d="3 3") + C(296, 95, 4, INK) + T(308, 90, "A", 14, b=1) + C(194, 95, 4, INK) + T(182, 90, "B", 14, b=1)
    return S(490, 200, b, 380)


def gomon(ans=0):
    cx, cy = 200, 165; b = C(cx, cy, 11, "#ffd873") + C(cx, cy, 85, c=GR) + C(cx, cy, 130, c=GR) + C(cx, cy + 85, 6, "#cfd9f2") + T(cx + 12, cy + 104, "Yer (start)", 12.5, "start") + C(cx, cy - 130, 5, "#ecd9cf") + T(cx + 12, cy - 137 + 3, "Mars (yetib kelish)", 12.5, "start") + T(cx + 17, cy + 5, "Q", 13, "start", 1)
    if ans:
        a = 107.5; c = 22.5; bb = sqrt(a * a - c * c)
        b += P(f"M{cx} {cy+85}A{bb:.1f} {a} 0 0 0 {cx} {cy-130}", c=AC, w=2.2)
        t = radians(-90 + 44); b += C(cx + 130 * cos(t), cy - 130 * sin(t), 5, AC) + T(cx + 130 * cos(t) + 10, cy - 130 * sin(t) + 14, "Mars (startda), ψ = 44°", 12, "start", c=AC) + L(cx, cy, cx + 130 * cos(t), cy - 130 * sin(t), AC, 1, "4 3")
    return S(430, 312, b, 330)


def nishon():
    b = C(330, 125, 38, "#ecd9cf") + T(330, 130, "Mars", 12.5) + L(20, 125, 292, 125, GR, 1, "4 3")
    b += P("M20 82Q230 80 298 103", c=INK, w=1.8, ar=1) + P("M20 38Q290 36 352 62Q410 90 420 210", c=INK, w=1.8, ar=1) + P("M20 60Q250 57 322 75Q379 92 378 130Q374 178 325 176Q282 172 281 125Q282 82 322 75", c=AC, w=1.8)
    b += N(60, 95, 1, 9) + N(110, 45, 2, 9) + N(160, 24, 3, 9) + L(34, 125, 34, 40, INK, 1, ar=2) + T(26, 112, "b", 14, i=1, b=1)
    return S(450, 222, b, 380)
