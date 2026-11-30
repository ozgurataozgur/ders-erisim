"""Ders Erişim'i tanıtan 5 afiş tarzı duvar kağıdını çizer (1920x1080).

Kullanım:  python araclar/uygulama_duvarlari.py
Çıktı:     src/duvar/uygulama-*.jpg, src/duvar/kucuk/..., fotograflar.json güncellenir.
"""
import json
import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKIS = os.path.join(KOK, "src", "duvar")
W, H = 1920, 1080
FONT = "C:/Windows/Fonts/"
DERSLER = json.load(open(os.path.join(KOK, "src", "dersler.json"), encoding="utf-8"))["dersler"]


def f(ad, boyut):
    return ImageFont.truetype(FONT + ad, boyut)


KALIN = lambda s: f("segoeuib.ttf", s)  # noqa: E731
YARI = lambda s: f("seguisb.ttf", s)  # noqa: E731
INCE = lambda s: f("segoeuil.ttf", s)  # noqa: E731
DUZ = lambda s: f("segoeui.ttf", s)  # noqa: E731


def renk(h, a=255):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def katman():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def taban(ust, alt):
    g = Image.linear_gradient("L").resize((W, H))
    return Image.composite(Image.new("RGB", (W, H), renk(alt)[:3]),
                           Image.new("RGB", (W, H), renk(ust)[:3]), g).convert("RGBA")


def isik(im, x, y, r, c, a):
    k = katman()
    ImageDraw.Draw(k).ellipse((x - r, y - r, x + r, y + r), fill=renk(c, a))
    return Image.alpha_composite(im, k.filter(ImageFilter.GaussianBlur(r * 0.55)))


def yaz(im, xy, metin, font, c="#ffffff", a=255, anchor="la"):
    k = katman()
    ImageDraw.Draw(k).text(xy, metin, font=font, fill=renk(c, a), anchor=anchor)
    return Image.alpha_composite(im, k)


def cam(im, kutu, r=28, a=26, golge=True):
    if golge:
        g = katman()
        x0, y0, x1, y1 = kutu
        ImageDraw.Draw(g).rounded_rectangle((x0, y0 + 18, x1, y1 + 18), r, fill=(0, 0, 0, 120))
        im = Image.alpha_composite(im, g.filter(ImageFilter.GaussianBlur(24)))
    k = katman()
    ImageDraw.Draw(k).rounded_rectangle(kutu, r, fill=(255, 255, 255, a),
                                        outline=(255, 255, 255, 46), width=2)
    return Image.alpha_composite(im, k)


def logo(im, x, y, s):
    im = isik(im, x + s // 2, y + s // 2, int(s * 0.9), "#6366f1", 90)
    k = katman()
    d = ImageDraw.Draw(k)
    d.rounded_rectangle((x, y, x + s, y + s), int(s * 0.23), fill=renk("#4338ca"))
    d.rounded_rectangle((x, y + s // 2, x + s, y + s), int(s * 0.23), fill=renk("#0e7490", 150))
    q, bos, o = s * 0.28, s * 0.094, s * 0.17
    for i, c in enumerate(["#f87171", "#60a5fa", "#4ade80", "#fbbf24"]):
        cx, cy = x + o + (i % 2) * (q + bos), y + o + (i // 2) * (q + bos)
        d.rounded_rectangle((cx, cy, cx + q, cy + q), int(q * 0.25), fill=renk(c))
    return Image.alpha_composite(im, k)


def kum(im):
    n = Image.effect_noise((W, H), 22).convert("L")
    k = Image.merge("RGBA", (n, n, n, Image.new("L", (W, H), 9)))
    return Image.alpha_composite(im, k)


def ilerleme(im, x0, y, x1, oran):
    k = katman()
    d = ImageDraw.Draw(k)
    d.rounded_rectangle((x0, y, x1, y + 12), 6, fill=(255, 255, 255, 34))
    son = x0 + (x1 - x0) * oran
    for i in range(int(son - x0)):  # turuncudan kırmızıya
        t = i / max(1, son - x0)
        c = tuple(int(a + (b - a) * t) for a, b in zip((249, 115, 22), (239, 68, 68)))
        d.line((x0 + i, y + 1, x0 + i, y + 10), fill=c + (255,))
    return Image.alpha_composite(im, k)


# ---------------------------------------------------------------- afişler
def tanitim():
    im = taban("#0d0d14", "#050507")
    im = isik(im, 260, 140, 620, "#ef4444", 95)
    im = isik(im, 1720, 960, 680, "#3b82f6", 85)
    im = isik(im, 1450, 180, 380, "#0e7490", 70)
    im = yaz(im, (960, 300), "DERS ERİŞİM", KALIN(250), a=14, anchor="mm")
    im = logo(im, 150, 640, 170)
    im = yaz(im, (154, 600), "PARDUS ETAP AKILLI TAHTA", YARI(26), "#f87171")
    im = yaz(im, (360, 628), "Ders Erişim", KALIN(124))
    im = yaz(im, (366, 790), "Derse tek dokunuşla başlayın.", INCE(48), "#d4d4d8")
    return im


def program():
    im = taban("#0b1020", "#05060a")
    im = isik(im, 1650, 140, 560, "#f97316", 70)
    im = isik(im, 200, 980, 600, "#ef4444", 70)
    im = yaz(im, (1910, 40), "10:24", INCE(330), a=16, anchor="ra")
    im = yaz(im, (150, 560), "Ders programınız", KALIN(92))
    im = yaz(im, (150, 670), "her an ekranda.", KALIN(92), "#f87171")
    im = yaz(im, (154, 810), "Şu anki ders, kalan süre ve sıradaki ders tek bakışta.",
             INCE(36), "#d4d4d8")
    x0, y0, x1, y1 = 1150, 540, 1790, 830
    im = cam(im, (x0, y0, x1, y1))
    im = yaz(im, (x0 + 44, y0 + 40), "2. DERS  ·  10:00 – 10:40", YARI(26), "#f87171")
    im = yaz(im, (x0 + 44, y0 + 84), "Matematik", KALIN(66))
    im = ilerleme(im, x0 + 44, y0 + 186, x1 - 44, 0.6)
    im = yaz(im, (x0 + 44, y0 + 220), "Bitmesine 16 dk  ·  Sonraki: Fen Bilimleri",
             DUZ(28), "#a1a1aa")
    return im


def dersler():
    im = taban("#0a0a12", "#050507")
    im = isik(im, 1500, 540, 700, "#8b5cf6", 60)
    im = isik(im, 150, 150, 500, "#3b82f6", 60)
    k = katman()
    d = ImageDraw.Draw(k)
    boy, bos = 200, 28
    bx, by = 1060, 210
    for i, ders in enumerate(DERSLER[:9]):
        x = bx + (i % 3) * (boy + bos)
        y = by + (i // 3) * (boy + bos)
        c = renk(ders["renk"])
        d.rounded_rectangle((x, y, x + boy, y + boy), 40, fill=c[:3] + (235,))
        d.rounded_rectangle((x, y, x + boy, y + boy // 2), 40, fill=(255, 255, 255, 34))
        ad = ders["ad"].split()[0] if len(ders["ad"]) > 11 else ders["ad"]
        d.text((x + boy / 2, y + boy - 34), ad, font=KALIN(26), fill=(255, 255, 255, 255),
               anchor="mm")
        d.text((x + boy / 2, y + 82), ders["ad"][:1], font=KALIN(84),
               fill=(255, 255, 255, 220), anchor="mm")
    golge = k.filter(ImageFilter.GaussianBlur(40))
    im = Image.alpha_composite(im, golge)
    im = Image.alpha_composite(im, k.rotate(-7, resample=Image.BICUBIC, center=(1400, 540)))
    im = yaz(im, (150, 560), "9 ders,", KALIN(110))
    im = yaz(im, (150, 690), "tek ekran.", KALIN(110), "#a78bfa")
    im = yaz(im, (154, 840), "Dersine dokun, uygulaman açılsın.", INCE(38), "#d4d4d8")
    return im


def google():
    im = taban("#0b0b10", "#050507")
    for x, y, c in ((260, 200, "#4285F4"), (1700, 220, "#EA4335"),
                    (300, 950, "#FBBC05"), (1680, 930, "#34A853")):
        im = isik(im, x, y, 460, c, 70)
    im = yaz(im, (960, 250), "Uygulamalar ve Google,", KALIN(84), anchor="mm")
    im = yaz(im, (960, 350), "tek dokunuşta.", KALIN(84), "#93c5fd", anchor="mm")
    g = katman()
    ImageDraw.Draw(g).rounded_rectangle((420, 470, 1500, 600), 65, fill=(0, 0, 0, 150))
    im = Image.alpha_composite(im, g.filter(ImageFilter.GaussianBlur(30)))
    k = katman()
    d = ImageDraw.Draw(k)
    d.rounded_rectangle((420, 450, 1500, 580), 65, fill=(250, 250, 250, 245))
    x = 480
    for harf, c in zip("Google", ("#4285F4", "#EA4335", "#FBBC05", "#4285F4", "#34A853", "#EA4335")):
        d.text((x, 515), harf, font=KALIN(58), fill=renk(c), anchor="lm")
        x += d.textlength(harf, font=KALIN(58))
    d.text((x + 36, 515), "Google'da ara…", font=DUZ(40), fill=renk("#6b7280"), anchor="lm")
    d.ellipse((1395, 480, 1465, 550), fill=renk("#4285F4"))
    d.ellipse((1414, 497, 1440, 523), outline=(255, 255, 255, 255), width=5)
    d.line((1437, 520, 1450, 533), fill=(255, 255, 255, 255), width=6)
    im = Image.alpha_composite(im, k)
    im = yaz(im, (960, 680), "Google Chrome ile anında açılır.", INCE(38), "#d4d4d8", anchor="mm")
    return im


def ogretmen():
    im = taban("#1a0508", "#060406")
    im = isik(im, 1500, 450, 760, "#dc2626", 80)
    im = isik(im, 200, 1000, 500, "#f97316", 50)
    # ay-yıldız silüeti (sağda, soluk)
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    cx, cy, r = 1480, 470, 330
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    r2, ox = r * 0.8, r * 0.25
    d.ellipse((cx - r2 + ox, cy - r2, cx + r2 + ox, cy + r2), fill=0)
    sx, sy, sr = cx + r * 0.95, cy, r * 0.33
    d.polygon([(sx + sr * math.cos(math.radians(a)) * (1 if i % 2 == 0 else 0.38),
                sy + sr * math.sin(math.radians(a)) * (1 if i % 2 == 0 else 0.38))
               for i, a in enumerate(range(180, 540, 36))], fill=255)
    k = Image.new("RGBA", (W, H), (255, 255, 255, 0))
    k.putalpha(m.point(lambda v: v * 30 // 255))
    im = Image.alpha_composite(im, k)
    im = yaz(im, (150, 520), "Öğretmenler için", KALIN(96))
    im = yaz(im, (150, 635), "tasarlandı.", KALIN(96), "#fca5a5")
    im = yaz(im, (154, 770), "Pardus ETAP akıllı tahtalar için.", INCE(38), "#e4e4e7")
    x = 150
    for metin in ("Ders programı", "Kendini günceller", "Atatürk ekranı", "Duvar kağıtları"):
        gen = ImageDraw.Draw(katman()).textlength(metin, font=YARI(28)) + 56
        im = cam(im, (x, 850, x + gen, 912), r=31, a=30, golge=False)
        im = yaz(im, (x + gen / 2, 881), metin, YARI(28), anchor="mm")
        x += gen + 16
    return im


AFISLER = [
    ("uygulama-tanitim", "Ders Erişim", tanitim),
    ("uygulama-program", "Ders Programı", program),
    ("uygulama-dersler", "9 Ders, Tek Ekran", dersler),
    ("uygulama-google", "Tek Dokunuş", google),
    ("uygulama-ogretmen", "Öğretmenler İçin", ogretmen),
]

if __name__ == "__main__":
    os.makedirs(os.path.join(CIKIS, "kucuk"), exist_ok=True)
    yol = os.path.join(CIKIS, "fotograflar.json")
    liste = [x for x in json.load(open(yol, encoding="utf-8")) if x["kategori"] != "uygulama"]
    for dosya, ad, ciz in AFISLER:
        im = kum(ciz()).convert("RGB")
        im.save(os.path.join(CIKIS, dosya + ".jpg"), "JPEG", quality=88, optimize=True,
                progressive=True)
        im.resize((320, 180), Image.LANCZOS).save(
            os.path.join(CIKIS, "kucuk", dosya + ".jpg"), "JPEG", quality=85)
        liste.append({"dosya": dosya + ".jpg", "kategori": "uygulama", "ad": ad,
                      "kaynak": "", "yazar": "Ders Erişim", "lisans": "Ders Erişim"})
        print("ok", dosya)
    json.dump(liste, open(yol, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
