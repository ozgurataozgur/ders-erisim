#!/usr/bin/env python3
"""Ders Erişim .deb paketini üretir. Windows'ta da çalışır (dpkg-deb gerekmez)."""
import gzip
import hashlib
import json
import io
import os
import re
import tarfile
import time

KOK = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(KOK, "src")
PAKET = "ders-erisim"

# Uzaktan güncelleme: GitHub'daki repo ("kullanici/ders-erisim"). Boşsa güncelleme kapalı.
# Her yeni sürümde: SURUM'u artır, bu betiği çalıştır, dist/ içindeki .deb ve surum.json'u
# GitHub'da "v<SURUM>" etiketli yeni bir Release'e yükle. Tahtalar kendini günceller.
GITHUB_REPO = "ozgurataozgur/ders-erisim"
SURUM = re.search(r'SURUM = "([^"]+)"',
                  open(os.path.join(SRC, "ders-erisim"), encoding="utf-8").read()).group(1)
SIMDI = int(time.time())

DOSYALAR = [  # (kaynak, hedef, izin)
    ("ders-erisim", "usr/bin/ders-erisim", 0o755),
    ("dersler.json", "usr/share/ders-erisim/dersler.json", 0o644),
    ("ders-erisim.desktop", "usr/share/applications/ders-erisim.desktop", 0o644),
    ("ders-erisim-autostart.desktop", "etc/xdg/autostart/ders-erisim.desktop", 0o644),
    ("ders-erisim.svg", "usr/share/icons/hicolor/scalable/apps/ders-erisim.svg", 0o644),
    ("ataturk.jpg", "usr/share/ders-erisim/ataturk.jpg", 0o644),
    ("guncelle", "usr/lib/ders-erisim/guncelle", 0o755),
    ("kaldir", "usr/lib/ders-erisim/kaldir", 0o755),
    ("tr.etap.derserisim.policy", "usr/share/polkit-1/actions/tr.etap.derserisim.policy", 0o644),
    (None, "etc/ders-erisim/guncelleme.json", 0o644),
]

# Duvar kağıtları (src/duvar/** → /usr/share/ders-erisim/duvar/**)
for _kok, _, _dosyalar in os.walk(os.path.join(SRC, "duvar")):
    for _ad in sorted(_dosyalar):
        _goreli = os.path.relpath(os.path.join(_kok, _ad), SRC).replace(os.sep, "/")
        DOSYALAR.append((_goreli, "usr/share/ders-erisim/" + _goreli, 0o644))


def guncelleme_ayari():
    adres = ("https://github.com/%s/releases/latest/download/surum.json" % GITHUB_REPO
             if GITHUB_REPO else "")
    return (json.dumps({"adres": adres}, indent=2) + "\n").encode()


POSTINST = """#!/bin/sh
set -e
if [ "$1" = "configure" ]; then
    command -v gtk-update-icon-cache >/dev/null 2>&1 && gtk-update-icon-cache -q -t -f /usr/share/icons/hicolor || true
    command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database -q /usr/share/applications || true
fi
exit 0
"""


def oku(ad):
    if ad is None:
        return guncelleme_ayari()
    with open(os.path.join(SRC, ad), "rb") as f:
        veri = f.read()
    return veri if ad.endswith(".jpg") else veri.replace(b"\r\n", b"\n")


def tar_gz(girdiler):
    ham = io.BytesIO()
    with tarfile.open(fileobj=ham, mode="w", format=tarfile.GNU_FORMAT) as t:
        for ad, veri, izin in girdiler:
            ti = tarfile.TarInfo(ad)
            ti.mtime, ti.uid, ti.gid, ti.uname, ti.gname, ti.mode = SIMDI, 0, 0, "root", "root", izin
            if veri is None:
                ti.type = tarfile.DIRTYPE
                t.addfile(ti)
            else:
                ti.size = len(veri)
                t.addfile(ti, io.BytesIO(veri))
    return gzip.compress(ham.getvalue(), 9, mtime=SIMDI)


def ar_uye(ad, veri):
    bas = "%-16s%-12d%-6d%-6d%-8s%-10d`\n" % (ad, SIMDI, 0, 0, "100644", len(veri))
    assert len(bas) == 60
    return bas.encode() + veri + (b"\n" if len(veri) % 2 else b"")


def main():
    veri_girdileri, klasorler, md5, boyut = [], set(), [], 0
    for kaynak, hedef, izin in DOSYALAR:
        parcalar = hedef.split("/")[:-1]
        for i in range(1, len(parcalar) + 1):
            klasorler.add("/".join(parcalar[:i]))
        icerik = oku(kaynak)
        veri_girdileri.append(("./" + hedef, icerik, izin))
        md5.append("%s  %s\n" % (hashlib.md5(icerik).hexdigest(), hedef))
        boyut += len(icerik)
    girdiler = [("./", None, 0o755)] + [("./" + k + "/", None, 0o755)
                                         for k in sorted(klasorler)] + veri_girdileri

    control = (
        "Package: %s\nVersion: %s\nSection: education\nPriority: optional\n"
        "Architecture: all\nDepends: python3, python3-gi, gir1.2-gtk-3.0, gir1.2-gdkpixbuf-2.0, "
        "librsvg2-common, pkexec | policykit-1\n"
        "Recommends: google-chrome-stable | chromium\nInstalled-Size: %d\n"
        "Maintainer: Ders Erisim <root@localhost>\n"
        "Description: Akıllı tahta ders erişim ekranı\n"
        " Pardus ETAP 23 akıllı tahtalarda açılışta tam ekran gelir; öğretmen\n"
        " dersini seçer, o derse ait uygulamalar ve Google tek dokunuşla açılır.\n"
        % (PAKET, SURUM, max(1, boyut // 1024 + 1)))
    kontrol = tar_gz([
        ("./", None, 0o755),
        ("./control", control.encode("utf-8"), 0o644),
        ("./md5sums", "".join(md5).encode(), 0o644),
        ("./postinst", POSTINST.encode(), 0o755),
        ("./conffiles", b"/etc/xdg/autostart/ders-erisim.desktop\n/etc/ders-erisim/guncelleme.json\n", 0o644),
    ])
    deb = (b"!<arch>\n" + ar_uye("debian-binary", b"2.0\n")
           + ar_uye("control.tar.gz", kontrol) + ar_uye("data.tar.gz", tar_gz(girdiler)))
    os.makedirs(os.path.join(KOK, "dist"), exist_ok=True)
    cikti = os.path.join(KOK, "dist", "%s_%s_all.deb" % (PAKET, SURUM))
    with open(cikti, "wb") as f:
        f.write(deb)
    print(cikti, len(deb), "bayt")
    deb_adi = os.path.basename(cikti)
    bilgi = {"surum": SURUM, "sha256": hashlib.sha256(deb).hexdigest(),
             "deb": ("https://github.com/%s/releases/download/v%s/%s" % (GITHUB_REPO, SURUM, deb_adi)
                     if GITHUB_REPO else "")}
    with open(os.path.join(KOK, "dist", "surum.json"), "w", encoding="utf-8") as f:
        json.dump(bilgi, f, indent=2)
    print("surum.json:", bilgi)


if __name__ == "__main__":
    main()
