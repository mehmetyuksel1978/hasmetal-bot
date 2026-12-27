"""hasmetal günlük Instagram paylaşım botu.

  python bot.py hazirla   fotoğrafları Instagram'a uygun JPEG'e çevirir
  python bot.py kontrol   anahtarı ve sıradaki gönderiyi gösterir, paylaşmaz
  python bot.py paylas    onaylı sıradaki gönderiyi yayınlar
"""
import csv, json, os, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

KOK = Path(os.environ.get("BOT_KOK", Path(__file__).parent))
API = os.environ.get("IG_API", "https://graph.instagram.com/v23.0")
TR = timezone(timedelta(hours=3))
ALANLAR = ["foto", "aciklama", "onay", "paylasildi"]


class Hata(Exception):
    pass


def oku():
    with open(KOK / "gonderiler.csv", encoding="utf-8-sig", newline="") as f:
        metin = f.read()
    # Türkçe Excel, CSV'yi noktalı virgülle kaydeder.
    ayrac = ";" if ";" in metin.split("\n", 1)[0] else ","
    satirlar = list(csv.DictReader(metin.splitlines(keepends=True), delimiter=ayrac))
    if satirlar and not set(ALANLAR) <= set(satirlar[0]):
        raise Hata("gonderiler.csv başlıkları şunlar olmalı: " + ", ".join(ALANLAR))
    return [{a: (s[a] or "").strip() for a in ALANLAR} for s in satirlar]


def yaz(satirlar):
    with open(KOK / "gonderiler.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, ALANLAR, delimiter=";")
        w.writeheader()
        w.writerows(satirlar)


def hazir_adi(foto):
    return Path(foto).stem + ".jpg"


def hazirla():
    from PIL import Image, ImageOps
    (KOK / "hazir").mkdir(exist_ok=True)
    for yol in sorted((KOK / "fotograflar").iterdir()):
        hedef = KOK / "hazir" / hazir_adi(yol.name)
        if yol.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp") or hedef.exists():
            continue
        im = ImageOps.exif_transpose(Image.open(yol)).convert("RGB")
        im.thumbnail((1440, 1800))
        w, h = im.size
        # Instagram 4:5 ile 1.91:1 arasını kabul eder; kırpmak yerine beyaz kenar ekle.
        tw, th = max(w, -(-h * 4 // 5)), max(h, -(-w * 100 // 190))
        tuval = Image.new("RGB", (tw, th), "white")
        tuval.paste(im, ((tw - w) // 2, (th - h) // 2))
        tuval.save(hedef, "JPEG", quality=90)
        print("Hazırlandı:", hedef.name)


def istek(yontem, yol, **p):
    anahtar = os.environ.get("IG_TOKEN", "").strip()
    if not anahtar:
        raise Hata("IG_TOKEN gizli alanı boş.")
    veri = urllib.parse.urlencode(p)
    url = f"{API}/{yol}"
    if yontem == "GET" and veri:
        url += "?" + veri
    r = urllib.request.Request(url, method=yontem, data=veri.encode() if yontem == "POST" else None,
                               headers={"Authorization": "Bearer " + anahtar})
    try:
        with urllib.request.urlopen(r, timeout=60) as c:
            return json.load(c)
    except urllib.error.HTTPError as e:
        raise Hata(f"Instagram hatası ({e.code}): {e.read().decode(errors='replace')[:500]}")
    except urllib.error.URLError as e:
        raise Hata(f"Instagram'a ulaşılamadı: {e.reason}")


def siradaki(satirlar):
    return next((s for s in satirlar if s["onay"].lower() == "evet" and not s["paylasildi"]), None)


def denetle(s):
    if not (KOK / "hazir" / hazir_adi(s["foto"])).exists():
        raise Hata(f"Fotoğraf bulunamadı: {s['foto']}")
    if len(s["aciklama"]) > 2200 or s["aciklama"].count("#") > 30:
        raise Hata("Açıklama 2200 karakteri veya 30 etiketi aşıyor.")


def kontrol():
    print("Bağlanan hesap:", istek("GET", "me", fields="user_id,username")["username"])
    s = siradaki(oku())
    if not s:
        print("Onaylı bekleyen gönderi yok.")
        return
    denetle(s)
    print(f"Sıradaki: {s['foto']}\n{s['aciklama']}")


def paylas():
    satirlar = oku()
    s = siradaki(satirlar)
    if not s:
        raise Hata("Onaylı bekleyen gönderi kalmadı.")
    denetle(s)
    bugun = datetime.now(TR).date().isoformat()
    kimlik = istek("GET", "me", fields="user_id,username")["user_id"]
    # Önceki çalışma yayınlayıp kaydedemediyse aynı gönderiyi tekrar atma.
    son = istek("GET", f"{kimlik}/media", fields="caption", limit=25).get("data", [])
    if s["aciklama"] and any((m.get("caption") or "").strip() == s["aciklama"] for m in son):
        s["paylasildi"] = bugun
        yaz(satirlar)
        print("Bu gönderi zaten yayında, işaretlendi:", s["foto"])
        return
    adres = os.environ["FOTO_ADRESI"].rstrip("/") + "/" + urllib.parse.quote(hazir_adi(s["foto"]))
    taslak = istek("POST", f"{kimlik}/media", image_url=adres, caption=s["aciklama"])["id"]
    for _ in range(30):
        durum = istek("GET", taslak, fields="status_code").get("status_code")
        if durum == "FINISHED":
            break
        if durum in ("ERROR", "EXPIRED"):
            raise Hata("Instagram fotoğrafı işleyemedi: " + s["foto"])
        time.sleep(float(os.environ.get("BEKLE", 5)))
    else:
        raise Hata("Instagram fotoğrafı zamanında işlemedi.")
    istek("POST", f"{kimlik}/media_publish", creation_id=taslak)
    s["paylasildi"] = bugun
    yaz(satirlar)
    kalan = sum(x["onay"].lower() == "evet" and not x["paylasildi"] for x in satirlar)
    print(f"Paylaşıldı: {s['foto']}. Kalan onaylı gönderi: {kalan}")


def anahtar_suresi():
    """Anahtar 50 günü geçtiyse hata ver; GitHub e-posta ile bildirir."""
    t = os.environ.get("ANAHTAR_TARIHI", "").strip()
    if t and (datetime.now(TR).date() - date.fromisoformat(t)).days >= 50:
        raise Hata("Erişim anahtarının süresi dolmak üzere (60 gün). Yenisini oluşturun.")


if __name__ == "__main__":
    komutlar = {"hazirla": hazirla, "kontrol": kontrol, "paylas": paylas, "anahtar": anahtar_suresi}
    if len(sys.argv) != 2 or sys.argv[1] not in komutlar:
        sys.exit(__doc__)
    try:
        komutlar[sys.argv[1]]()
    except Hata as e:
        sys.exit(f"HATA: {e}")
