"""Ovoz fayllari: python3 gen/ovoz.py [til …]
gen/ovoz.json dagi har bir matn → nutq matni (nutq.py) → edge-tts → bitta sahifa uchun MP3 sprayt(lar) va manifest.
Ro‘yxatdagi bo‘lak uchun ovoz bo‘lmasa dastur xato bilan to‘xtaydi. Kesh: $OVOZ_KESH yoki /tmp/astro-ovoz (matn o‘zgarmasa qayta yozilmaydi)."""
import asyncio, hashlib, html, json, os, re, subprocess, sys
import certifi
if os.path.exists(os.path.expanduser("~/.ccr/ca-bundle.crt")):
    certifi.where = lambda: os.path.expanduser("~/.ccr/ca-bundle.crt")
import edge_tts
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nutq import ovoz_matni

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KESH = os.environ.get("OVOZ_KESH", "/tmp/astro-ovoz")
OVOZ = {"uz": "uz-UZ-SardorNeural", "ru": "ru-RU-DmitryNeural", "en": "en-GB-RyanNeural"}
PIPER_RU = os.environ.get("PIPER_RU", "")  # ru_RU-dmitri-medium.onnx yo‘li (CC0): ruscha ovoz shu mashinada, internetsiz yoziladi
if PIPER_RU:
    OVOZ["ru"] = "piper:ru_RU-dmitri-medium"
TEZ, HZ, ORA, MAX = "-6%", 24000, .35, 420  # tezlik, chastota, bo‘laklar orasi (s), bitta fayl uzunligi (s)


def kalit(l, m):
    return os.path.join(KESH, hashlib.sha1(f"{OVOZ[l]}|{TEZ}|{m}".encode()).hexdigest()[:20] + ".pcm")


DESTA = int(os.environ.get("OVOZ_DESTA", 3500))  # sekin xizmatda kichikroq desta: OVOZ_DESTA=1500
harf = lambda s: "".join(c for c in s.lower() if c.isalnum())


def desta(l, mm):
    """matnlarni bitta so‘rovga sig‘adigan destalarga bo‘lish (xizmat chegarasi 4096 bayt)"""
    d, n = [], 0
    for m in mm:
        k = len(m.encode()) + 12
        if d and n + k > DESTA:
            yield d
            d, n = [], 0
        d.append(m)
        n += k
    if d:
        yield d


async def tts(sem, l, mm):
    """Desta bitta so‘rovda o‘qiladi va so‘z chegaralari bo‘yicha kesiladi. Aytilgan so‘zlar matn bilan harfma-harf solishtiriladi."""
    matn = "\n\n".join(m if m[-1] in ".!?…" else m.rstrip(" ,;:") + "." for m in mm)
    xato = None
    async with sem:
        for i in range(12):
            a, w = b"", []
            try:
                async def oqi():
                    nonlocal a
                    async for c in edge_tts.Communicate(matn, OVOZ[l], rate=TEZ, boundary="WordBoundary").stream():
                        if c["type"] == "audio":
                            a += c["data"]
                        else:
                            w.append((c["offset"] / 1e7, c["duration"] / 1e7, harf(html.unescape(c["text"]))))
                await asyncio.wait_for(oqi(), 110)
                break
            except Exception as e:
                xato = e
                await asyncio.sleep(1)
        else:
            raise RuntimeError(f"ovoz yozilmadi: {l} {mm[0][:60]}: {xato!r}")
    r = await asyncio.to_thread(subprocess.run, ["ffmpeg", "-v", "error", "-i", "-", "-ac", "1", "-ar", str(HZ), "-f", "s16le", "-"], input=a, capture_output=True, check=True)
    x = np.frombuffer(r.stdout, np.int16)
    j, chok = 0, []
    for m in mm:
        k, t, j0 = harf(m), "", j
        while len(t) < len(k) and j < len(w):
            t += w[j][2]
            j += 1
        if t != k:
            i = next((i for i, (p, q) in enumerate(zip(k, t)) if p != q), min(len(k), len(t)))
            k, t = k[max(0, i - 40):], t[max(0, i - 40):]
            raise RuntimeError(f"aytilgan so‘zlar matnga mos emas: {l}\n  matn: {k[:200]}\n  ovoz: {t[:200]}")
        chok.append((w[j0][0], w[j - 1][0] + w[j - 1][1]))
    for n, m in enumerate(mm):
        b = max(0, chok[n][0] - .12)
        e = min(chok[n][1] + .45, chok[n + 1][0] - .1 if n + 1 < len(mm) else 1e9)
        x[int(b * HZ): int(e * HZ)].tofile(kalit(l, m))


def piper(l, mm):
    """zaxira sintez: har matn alohida yoziladi, 24 kHz ga o‘tkaziladi"""
    import onnxruntime  # noqa: F401
    from piper import PiperVoice, SynthesisConfig
    v = PiperVoice.load(PIPER_RU)
    for m in mm:
        c = list(v.synthesize(m if m[-1] in ".!?…" else m.rstrip(" ,;:") + ".", SynthesisConfig(length_scale=1.08)))
        jim = np.zeros(int(.28 * c[0].sample_rate), np.int16)
        x = np.concatenate([y for b in c for y in (b.audio_int16_array, jim)])
        r = subprocess.run(["ffmpeg", "-v", "error", "-f", "s16le", "-ar", str(c[0].sample_rate), "-ac", "1", "-i", "-", "-ar", str(HZ), "-f", "s16le", "-"], input=x.tobytes(), capture_output=True, check=True)
        with open(kalit(l, m), "wb") as fh:
            fh.write(r.stdout)


def pcm(f):
    a = np.fromfile(f, np.int16).astype(np.float32) / 32768
    b = np.flatnonzero(np.abs(a) > .006)
    a = a[max(0, b[0] - 960): b[-1] + 2400]
    k = min(10 ** (-19.5 / 20) / np.sqrt(np.mean(a[np.abs(a) > .01] ** 2)), .92 / np.abs(a).max())
    return a * k


def yig(sahifa, l, bolak):
    d = os.path.join(ROOT, "audio", sahifa, l)
    os.makedirs(d, exist_ok=True)
    belgi, mf = hashlib.sha1(json.dumps([OVOZ[l], TEZ, bolak]).encode()).hexdigest()[:12], os.path.join(d, "manifest.json")
    if os.path.exists(mf):
        with open(mf) as fh:
            m = json.load(fh)
        if m.get("h") == belgi and all(os.path.exists(os.path.join(d, f)) for f in m["files"]):
            return sum(v[2] for v in m["items"].values())  # matn o‘zgarmagan
    for f in os.listdir(d):
        os.unlink(os.path.join(d, f))
    fayl, item, buf, t = [], {}, [], 0.0

    def yoz():
        nonlocal buf, t
        a = (np.concatenate(buf) * 32767).astype(np.int16).tobytes()
        nom = f"{len(fayl) + 1:02d}.mp3"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(HZ), "-ac", "1", "-i", "-", "-c:a", "libmp3lame", "-b:a", "24k", "-map_metadata", "-1", os.path.join(d, nom)], input=a, check=True)
        fayl.append(nom)
        buf, t = [], 0.0
    jim = np.zeros(int(ORA * HZ), np.float32)
    for k, m in bolak.items():
        a = pcm(kalit(l, m))
        if t and t + len(a) / HZ > MAX:
            yoz()
        item[k] = [len(fayl), round(t, 3), round(len(a) / HZ, 3)]
        buf += [a, jim]
        t += (len(a) + len(jim)) / HZ
    yoz()
    with open(os.path.join(d, "manifest.json"), "w") as fh:
        json.dump({"h": belgi, "files": fayl, "items": item}, fh, separators=(",", ":"))
    return sum(v[2] for v in item.values())


async def main(tillar):
    os.makedirs(KESH, exist_ok=True)
    with open(os.path.join(ROOT, "gen", "ovoz.json"), encoding="utf-8") as fh:
        R = {s: v for s, v in json.load(fh).items() if re.search(os.environ.get("OVOZ_SAHIFA", ""), s)}  # masalan OVOZ_SAHIFA='-[34]-\\d+$'
    M = {(s, l): {k: ovoz_matni(t[("uz", "ru", "en").index(l)], l) for k, t in v.items()} for s, v in R.items() for l in tillar}
    if qoldi := [(s, l, k, t) for (s, l), v in M.items() for k, t in v.items() if re.search("[²³⁰¹⁴-⁹⁻₀-₉√·×=≈±°′″]", t)]:
        sys.exit("o‘qilmaydigan belgi qoldi:\n" + "\n".join(map(str, qoldi)))
    sem = asyncio.Semaphore(int(os.environ.get("OVOZ_BIRGA", 3)))
    ish = []
    for l in tillar:
        yoq = [m for m in dict.fromkeys(m for (s, x), v in M.items() if x == l for m in v.values()) if not os.path.exists(kalit(l, m))]
        if l == "ru" and PIPER_RU:
            piper(l, yoq)
            continue
        ish += [tts(sem, l, d) for d in desta(l, yoq)]
    print("so‘rovlar:", len(ish), flush=True)
    xato = [r for r in await asyncio.gather(*ish, return_exceptions=True) if r]
    if xato:
        sys.exit("\n".join(map(str, xato)))
    for (s, l), v in M.items():
        print(s, l, len(v), f"{yig(s, l, v) / 60:.1f} min", flush=True)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1:] or list(OVOZ)))
