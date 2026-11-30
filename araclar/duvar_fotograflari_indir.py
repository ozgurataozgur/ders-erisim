"""Commons'tan duvar kağıdı fotoğraflarını indirir, 1920x1080'e getirir, küçük resim ve kaynakça üretir."""
import html
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

from PIL import Image, ImageFilter, ImageEnhance, ImageOps

UA = {"User-Agent": "DersErisimBuild/1.0 (school wallpaper pack)"}
CIKIS = sys.argv[1]
G, Y = 1920, 1080

SECIM = [
    # (dosya adı, kategori, görünen ad, Commons başlığı, düzen)
    ("turkiye-kapadokya", "turkiye", "Kapadokya", "Hot air balloons over valleys near Göreme, Cappadocia at dawn.JPG", "kapla"),
    ("turkiye-pamukkale", "turkiye", "Pamukkale", "Travertine terraces - Pamukkale, Denizli Province, Turkey - October 6, 2025.jpg", "kapla"),
    ("turkiye-istanbul", "turkiye", "İstanbul", "Modern Istanbul skyline at sunset.jpg", "kapla"),
    ("turkiye-uzungol", "turkiye", "Uzungöl", "Uzungöl, Trabzon 2014.jpg", "kapla"),
    ("turkiye-oludeniz", "turkiye", "Ölüdeniz", "Panorama to Ölüdeniz beach from an unusual angle of view 2.jpg", "kapla"),
    ("ataturk-frak", "ataturk", "Atatürk", "Atatürk in white tie.jpg", "portre"),
    ("ataturk-1930", "ataturk", "Atatürk, 1930'lar", "Atatürk1930syk.jpg", "portre"),
    ("ataturk-gazi", "ataturk", "Gazi Mustafa Kemal", "Ghazi Moustapha Kemal Pasha LCCN2014716853 (cropped).jpg", "portre"),
    ("ataturk-harf", "ataturk", "Harf Devrimi", "Mustafa Kemal harf devriminde.jpg", "portre"),
    ("ataturk-kemal-pasa", "ataturk", "Kemal Paşa", "Kemal Pacha (Mustafa Kemal Atatürk) - btv1b530466803.jpg", "portre"),
]


def api(params):
    params.update(format="json", action="query")
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    return json.loads(getir(url))


def getir(url):
    for bekle in (0, 10, 30, 60, 90):
        time.sleep(bekle)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
                return r.read()
        except urllib.error.HTTPError as h:
            if h.code != 429:
                raise
    raise SystemExit("429: " + url)


def temiz(metin):
    return html.unescape(re.sub(r"<[^>]+>", "", metin or "")).strip()


def kapla(im):
    return ImageOps.fit(im, (G, Y), Image.LANCZOS, centering=(0.5, 0.5))


def portre(im):
    arka = ImageOps.fit(im, (G, Y), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
    arka = ImageEnhance.Brightness(arka).enhance(0.35)
    on = ImageOps.contain(im, (G, Y), Image.LANCZOS)
    x = G - on.width - 140
    maske = Image.new("L", on.size, 255)
    kenar = min(220, on.width // 3)
    for i in range(kenar):  # kenarları yumuşak geçiş
        a = int(255 * i / kenar)
        for xx in (i, on.width - 1 - i):
            maske.paste(a, (xx, 0, xx + 1, on.height))
    arka.paste(on, (max(0, x), (Y - on.height) // 2), maske)
    return arka


os.makedirs(os.path.join(CIKIS, "kucuk"), exist_ok=True)
liste = []
for dosya, kat, ad, baslik, duzen in SECIM:
    hedef = os.path.join(CIKIS, dosya + ".jpg")
    bilgi = api({"titles": "File:" + baslik, "prop": "imageinfo",
                 "iiprop": "url|extmetadata", "iiurlwidth": 2560,
                 "iiextmetadatafilter": "LicenseShortName|Artist|LicenseUrl"})
    sayfa = next(iter(bilgi["query"]["pages"].values()))
    ii = sayfa["imageinfo"][0]
    meta = ii.get("extmetadata", {})
    if not os.path.exists(hedef):
        ham = getir(ii.get("thumburl") or ii["url"])
        im = Image.open(io.BytesIO(ham)).convert("RGB")
        son = kapla(im) if duzen == "kapla" else portre(im)
        son.save(hedef, "JPEG", quality=84, optimize=True, progressive=True)
        son.resize((320, 180), Image.LANCZOS).save(
            os.path.join(CIKIS, "kucuk", dosya + ".jpg"), "JPEG", quality=82)
    liste.append({
        "dosya": dosya + ".jpg", "kategori": kat, "ad": ad,
        "kaynak": ii["descriptionurl"],
        "yazar": temiz(meta.get("Artist", {}).get("value")) or "bilinmiyor",
        "lisans": temiz(meta.get("LicenseShortName", {}).get("value")),
    })
    print("ok", dosya, os.path.getsize(hedef) // 1024, "KB", liste[-1]["lisans"])

with open(os.path.join(CIKIS, "fotograflar.json"), "w", encoding="utf-8") as f:
    json.dump(liste, f, ensure_ascii=False, indent=1)
