"""Umumiy shablonlar (qolip: 7-Fizika elektron darsligi, MIT)."""
import html as _h
esc = _h.escape
SITE = "Astronomiya 11"
V = "4"
MUALLIF = "Meliqo‘ziyev D.J."
NAV = [("index.html#mavzular", "Mavzular"), ("mashqlar.html", "Mashqlar"), ("laboratoriya.html", "3D laboratoriya"), ("masalalar.html", "Masalalar"), ("natijalarim.html", "Natijalarim"),
       ("oqituvchi.html", "O‘qituvchi uchun"), ("standartlar.html", "Xalqaro standartlar"), ("annotatsiya.html", "Darslik haqida")]
HEAD_JS = """<script>(function(){var d=document.documentElement;try{d.dataset.theme=localStorage.getItem('yaf-theme')||'light';}catch(e){d.dataset.theme='light';}if(window!==window.top)d.classList.add('ichki');})();</script><style>.ichki [data-print],.ichki [data-csv],.ichki [data-csvall]{display:none}</style>"""


def head(title, desc, search="", meta=""):
    s = f'<meta name="claude:search" content="{esc(search)}">\n' if search else ""
    return f"""<!doctype html>
<html lang="uz-Latn">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} — {SITE}</title>
{s}<meta name="description" content="{esc(desc)}">
<meta name="author" content="{MUALLIF}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:type" content="website"><meta property="og:locale" content="uz_UZ">
<link rel="icon" href="img/favicon.svg" type="image/svg+xml">
{meta}{HEAD_JS}
<script src="js/alifbo.js?v={V}"></script>
<link rel="stylesheet" href="vendor/fonts/fonts.css?v={V}">
<link rel="stylesheet" href="css/styles.css?v={V}">
<link rel="stylesheet" href="css/darslik.css?v={V}"><link rel="stylesheet" href="css/v3.css?v={V}">
<link rel="stylesheet" href="vendor/katex/katex.min.css">
<script defer src="vendor/katex/katex.min.js"></script>
<script defer src="vendor/katex/contrib/auto-render.min.js"></script>
</head>
<body>
<a class="skip-link" href="#main">Asosiy mazmunga o‘tish</a>
"""


MARK = '<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" aria-hidden="true"><circle cx="24" cy="24" r="8"/><ellipse cx="24" cy="24" rx="21" ry="7.5" transform="rotate(-24 24 24)"/><circle cx="41" cy="13.5" r="2.6" fill="currentColor" stroke="none"/></svg>'


def header(active=""):
    links = "".join('<a href="%s"%s>%s</a>' % (h, ' aria-current="page"' if h == active else "", t) for h, t in NAV)
    return HEADER.replace("@MARK@", MARK).replace("@LINKS@", links)


HEADER = """<header class="site-header"><div class="container navbar"><a class="brand" href="index.html"><span class="brand-mark">@MARK@</span><span class="brand-txt"><b>ASTRONOMIYA · 11-SINF</b><small>Kuzat, o‘lcha, tushuntir · interaktiv 3D darslik</small></span></a><div class="hdr-tools notranslate" translate="no"><button class="icon-btn theme-btn" type="button" aria-label="Kun va tun rejimini almaştiriş" title="Kun / tun rejimi"><svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg><svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4.5"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg></button></div><button class="menu-toggle" type="button" aria-label="Menyuni oçiş" aria-expanded="false">☰</button></div><div class="nav-row"><div class="container"><nav class="nav-links" aria-label="Asosiy navigatsiya">@LINKS@</nav></div></div></header>"""


def footer(three=False, mashq=False):
    m = (f'<script src="js/m3d.js?v={V}" defer></script>' if three else "") + (f'<script src="js/mashq.js?v={V}" defer></script>' if mashq else "")
    t = f'<script src="vendor/three/three.min.js" defer></script><script src="js/lab3d.js?v={V}" defer></script><script src="js/sahna.js?v={V}" defer></script>' if three else ""
    return f"""<footer class="footer"><div class="container">{SITE} — 11-sinf o‘quvchilari uchun interaktiv elektron darslik · © 2026 · Muallif: <a href="index.html#muallif">{MUALLIF}</a> · Dizayn va kod asosi: <a rel="noopener" target="_blank" href="https://github.com/Dadaxon82/7-Fizika">7-Fizika</a> · Litsenziya: <a rel="license noopener" href="https://creativecommons.org/licenses/by-nc-sa/4.0/" target="_blank">CC BY-NC-SA 4.0</a></div></footer>
{t}<script src="js/astro.js?v={V}" defer></script>{m}
<script src="js/app.js?v={V}" defer></script>
</body></html>
"""


LISTEN = '<button class="voice-btn" type="button" data-listen hidden>🔊 Tinglash</button>'


def hero(crumbs, badge, title, lead="", chips=(), listen=False):
    cr = " / ".join(f'<a href="{h}">{t}</a>' if h else f"<span>{t}</span>" for h, t in crumbs)
    ch = "".join(f'<span class="chip {cls}">{t}</span>' for cls, t in chips)
    return f"""<section class="page-hero"><div class="container"><nav class="crumbs" aria-label="Yo‘l">{cr}</nav><div class="eyebrow" style="margin-top:1rem">{badge}</div><h1>{title}</h1>{f'<p class="lead">{lead}</p>' if lead else ''}<div class="chips">{ch}</div>{LISTEN if listen else ""}</div></section>
"""


def sec(sid, num, title, body, cls=""):
    n = f'<span class="num">{num}</span>' if num else ""
    return f'<section class="doc-sec{(" " + cls) if cls else ""}" id="{sid}"><h2>{n}{title}</h2>{body}</section>\n'


def doc(toc, sections, pager=""):
    t = "".join(f'<li><a href="#{i}">{n}</a></li>' for i, n in toc)
    return f"""<div class="container doc-layout"><aside class="toc" aria-label="Sahifa mundarijasi"><h2>Mundarija</h2><ol>{t}</ol></aside><div class="doc">{''.join(sections)}{pager}</div></div>
"""


def quiz(items, qid):
    out = []
    for i, (qs, opts, a, ex) in enumerate(items):
        o = "".join(f'<label><input type="radio" name="{qid}-{i}" value="{j}"> <span>{"ABCD"[j]}) {t}</span></label>' for j, t in enumerate(opts))
        out.append(f'<div class="q" data-a="{a}"><p>{i+1}. {qs}</p>{o}<div class="fb">To‘g‘ri javob: <b>{"ABCD"[a]}</b>. {ex}</div></div>')
    return f'<div class="quiz">{"".join(out)}<div class="actions"><button class="primary" type="button" data-check>Tekshirish</button><button class="secondary" type="button" data-reset-quiz>Qayta boshlash</button></div><div class="quiz-result" aria-live="polite"></div></div>'


def ul(items, ordered=False):
    tag = "ol" if ordered else "ul"
    return f"<{tag}>" + "".join(f"<li>{i}</li>" for i in items) + f"</{tag}>"


def table(head_, rows):
    h = "".join(f"<th>{c}</th>" for c in head_)
    r = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in rows)
    return f'<div class="tw"><table class="t"><thead><tr>{h}</tr></thead><tbody>{r}</tbody></table></div>'


def card_link(href, badge, title, text):
    return f'<a class="card" href="{href}"><span class="badge">{badge}</span><h3>{title}</h3><p class="muted">{text}</p></a>'
