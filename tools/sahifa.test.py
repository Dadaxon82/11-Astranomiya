"""Sahifalar sinovi: python3 tools/sahifa.test.py
havolalar va fayllar, id takrori, tarjima to‘liqligi (RU/EN), ovoz ro‘yxati va fayllari, test kalitlari, 3D sahna nomlari, tashqi skript yo‘qligi."""
import glob, json, os, re, subprocess, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(R)
xato, soni = [], {}
bad = lambda *a: xato.append(" ".join(map(str, a)))
P = {f: open(f, encoding="utf-8").read() for f in sorted(set(glob.glob("*.html")) - {"404.html"})}
ids = {f: re.findall(r'\sid="([^"]+)"', h) for f, h in P.items()}
sahna = {f: set(re.findall(r"key: '(\w+)'", open(f"js/{f[:-5]}.js", encoding="utf-8").read())) for f in P if f.startswith("model-")}
n = 0
for f, h in P.items():
    for i in {i for i in ids[f] if ids[f].count(i) > 1}:
        bad(f, "id takrorlangan:", i)
    for u in re.findall(r'(?:href|src|data-src)="([^"]+)"', h):
        if re.match(r"https?:|mailto:|data:", u):
            continue
        n += 1
        y, _, a = u.partition("#")
        y = y.split("?")[0]
        if y and not os.path.exists(y):
            bad(f, "fayl yo‘q:", u)
        elif a and (y or f).startswith("model-"):
            if a not in sahna[y or f]:
                bad(f, "sahna yo‘q:", u)
        elif a and a not in ids.get(y or f, []):
            bad(f, "langar yo‘q:", u)
    if re.search(r'<script[^>]+src="https?:', h):
        bad(f, "tashqi skript")
soni["ichki havola"] = n
n = 0
for f, h in P.items():
    s = f[:-5]
    D = {l: json.load(open(f"i18n/{s}.{l}.json", encoding="utf-8")) for l in ("ru", "en")}
    k = set(re.findall(r'data-i="(\w+)"', h)) | {x.split(":")[1] for a in re.findall(r'data-ia="([^"]+)"', h) for x in a.split()}
    for l, d in D.items():
        n += len(k)
        for x in k - set(d):
            bad(f, l, "tarjima yo‘q:", x)
        for x in k & set(d):
            t = re.sub(r"\\\(.*?\\\)|<[^>]+>", "", d[x])
            if l == "en" and re.search("[а-яё]", t, re.I) or l == "ru" and re.search(r"[öğşç]|o‘|g‘", t):
                bad(f, l, "boshqa til aralashgan:", t[:80])
soni["matn (RU+EN)"] = n
# ovoz: har bir data-v kaliti uch tilda bor, vaqti fayl ichida
O = json.load(open("gen/ovoz.json", encoding="utf-8"))
n, sek, hajm = 0, {}, 0
for s, d in O.items():
    if s + ".html" in P:
        for x in set(re.findall(r'data-v="(\w+)"', P[s + ".html"])) - set(d):
            bad(s, "ovoz ro‘yxatida yo‘q:", x)
    for l in ("uz", "ru", "en"):
        p = f"audio/{s}/{l}/"
        if not os.path.exists(p + "manifest.json"):
            bad("manifest yo‘q:", p)
            continue
        m = json.load(open(p + "manifest.json"))
        uz = []
        for x in m["files"]:
            hajm += os.path.getsize(p + x)
            uz.append(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p + x], capture_output=True, text=True).stdout))
        for x in d:
            n += 1
            if x not in m["items"]:
                bad(p, "bo‘lak yo‘q:", x)
                continue
            i, a, b = m["items"][x]
            sek[l] = sek.get(l, 0) + b
            if b < .25 or a + b > uz[i] + .1:
                bad(p, x, "vaqt xato", a, b, uz[i])
            j = ("uz", "ru", "en").index(l)
soni["ovoz bo‘lagi"] = n
soni["ovoz, daqiqa"] = {l: round(v / 60, 1) for l, v in sek.items()}
soni["ovoz, MB"] = round(hajm / 1e6, 1)
for f, h in P.items():
    q = re.findall(r'<div class="q" data-a="(\d)">(.*?)<div class="fb">', h, re.S)
    if q:
        soni[f"{f}: test savoli"] = len(q)
    for a, b in q:
        if b.count("<label>") != 4 or int(a) > 3:
            bad(f, "test varianti xato")
    r = re.findall(r'<article class="mcard" id="([^"]+)"', h)
    if r:
        soni[f"{f}: topshiriq"] = len(r)
    M = json.load(open(f"data/{f[:-5].replace('mashq', 'masala')}.json", encoding="utf-8")) if r else {}
    if f.startswith("masala") and set(r) != {x for x in M if "-O" in x}:
        bad(f, "3D ma’lumoti to‘liq emas")
    if f.startswith("mashq") and not set(r) <= set(M):
        bad(f, "3D ma’lumoti to‘liq emas:", set(r) - set(M))
print(json.dumps(soni, ensure_ascii=False, indent=1))
print("\n".join(xato[:40]) or "xato yo‘q")
sys.exit(bool(xato))
