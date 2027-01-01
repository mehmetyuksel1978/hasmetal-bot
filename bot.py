"""hasmetal günlük Instagram paylaşım botu.

  python bot.py hazirla   fotoğrafları Instagram'a uygun JPEG'e çevirir
  python bot.py kontrol   anahtarı ve sıradaki gönderiyi gösterir, paylaşmaz
  python bot.py sor       günün gönderisini GitHub'da hesap sahibinin onayına sunar
  python bot.py otomatik  saate göre sorar (08-19) veya paylaşır (19-24)
  python bot.py paylas    günün gönderisini, yalnızca bugün onaylandıysa yayınlar
"""
import csv, hashlib, json, os, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

KOK = Path(os.environ.get("BOT_KOK", Path(__file__).parent))
HESAP = os.environ.get("IG_HESAP", "hasmetalas")
TR = timezone(timedelta(hours=3))
ALANLAR = ["foto", "aciklama", "paylasildi"]
ONAY = {"onay", "onayla", "onaylıyorum", "onayliyorum", "onaylandı", "onaylandi", "evet"}
AYLAR = "ocak şubat mart nisan mayıs haziran temmuz ağustos eylül ekim kasım aralık".split()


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


def video_mu(foto):
    return Path(foto).suffix.lower() in (".mp4", ".mov")


def hazir_adi(foto):
    return Path(foto).stem + (".mp4" if video_mu(foto) else ".jpg")


def video_hazirla(yol, hedef):
    """Reels için H.264/AAC, en çok 1080x1920 MP4 ve kapak karesi üretir; konum gibi üst verileri siler."""
    def ffmpeg(*a):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(yol), *a], check=True)
    ffmpeg("-t", "90", "-map", "0:v:0", "-map", "0:a:0?", "-map_metadata", "-1",
           "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease:force_divisible_by=2,fps=30,format=yuv420p",
           "-c:v", "libx264", "-crf", "23", "-maxrate", "4M", "-bufsize", "8M",
           "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
           "-movflags", "+faststart", "-use_editlist", "0", str(hedef))
    ffmpeg("-ss", "1", "-frames:v", "1", "-vf", "scale=720:-2", "-map_metadata", "-1", str(hedef.with_suffix(".jpg")))


def hazirla():
    from PIL import Image, ImageOps
    (KOK / "hazir").mkdir(exist_ok=True)
    for yol in sorted((KOK / "fotograflar").iterdir()):
        hedef = KOK / "hazir" / hazir_adi(yol.name)
        if video_mu(yol.name) and not hedef.exists():
            video_hazirla(yol, hedef)
            print("Hazırlandı:", hedef.name)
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


def http(ad, yontem, url, gizli, veri=None, tur=None):
    basliklar = {"Authorization": "Bearer " + gizli}
    if tur:
        basliklar["Content-Type"] = tur
    r = urllib.request.Request(url, method=yontem, data=veri, headers=basliklar)
    try:
        with urllib.request.urlopen(r, timeout=60) as c:
            return json.load(c)
    except urllib.error.HTTPError as e:
        govde = e.read().decode(errors="replace")[:500]
        if ad == "Instagram" and '"code":190' in govde.replace(" ", ""):
            raise Hata("IG_TOKEN kabul edilmedi. " + anahtar_teshisi(gizli) + " Meta panelinde 'Generate token' ile "
                       "yeni anahtar oluşturup tamamını IG_TOKEN gizli alanına yapıştırın. " + govde)
        raise Hata(f"{ad} hatası ({e.code}): {govde}")
    except urllib.error.URLError as e:
        raise Hata(f"{ad} sunucusuna ulaşılamadı: {e.reason}")


def anahtar():
    a = os.environ.get("IG_TOKEN", "").strip().strip("\"'")
    if not a:
        raise Hata("IG_TOKEN gizli alanı boş.")
    return a


def eski_tur():
    """'Instagram login' anahtarı IG ile başlar; 'Unified login' anahtarı graph.facebook.com kullanır."""
    return anahtar().startswith("IG")


def api():
    if os.environ.get("IG_API"):
        return os.environ["IG_API"]
    return "https://graph.instagram.com/v23.0" if eski_tur() else "https://graph.facebook.com/v27.0"


def anahtar_teshisi(a):
    """Anahtarın kendisini yazmadan biçimindeki sorunu söyler (kayıtlar herkese açık)."""
    if a.isdigit():
        return "Girilen değer yalnızca rakam: bu bir kimlik numarası, erişim anahtarı değil."
    if re.fullmatch(r"[0-9a-f]{32}", a):
        return "Girilen değer uygulama gizli anahtarına (App Secret) benziyor, erişim anahtarı değil."
    if not re.fullmatch(r"[A-Za-z0-9_-]+", a):
        return "Anahtarın içinde boşluk, nokta gibi olmaması gereken karakterler var."
    if not a.startswith(("EA", "IG")) or len(a) < 80:
        return "Yanlış değer girilmiş veya anahtar eksik kopyalanmış."
    return "Biçimi doğru görünüyor: eksik kopyalanmış, süresi dolmuş veya iptal edilmiş olabilir."


def hesap():
    """Botun paylaşım yapacağı Instagram hesabını bulur; başka hesaba asla paylaşmaz."""
    if eski_tur():
        m = istek("GET", "me", fields="user_id,username")
        liste = [{"id": m["user_id"], "username": m["username"]}]
    else:
        liste = istek("GET", "me/assigned_instagram_accounts", fields="id,username").get("data", [])
    for h in liste:
        if h["username"].lower() == HESAP.lower():
            return h["id"]
    raise Hata(f"Anahtar {HESAP} hesabına bağlı değil. Bağlı hesaplar: "
               + (", ".join(h["username"] for h in liste) or "yok"))


def istek(yontem, yol, **p):
    veri = urllib.parse.urlencode(p)
    if yontem == "GET":
        return http("Instagram", yontem, f"{api()}/{yol}?{veri}", anahtar())
    return http("Instagram", yontem, f"{api()}/{yol}", anahtar(), veri.encode())


def github(yontem, yol, **p):
    api = os.environ.get("GITHUB_API_URL", "https://api.github.com")
    url = f"{api}/repos/{os.environ['GITHUB_REPOSITORY']}/{yol}"
    return http("GitHub", yontem, url, os.environ["GITHUB_TOKEN"],
                json.dumps(p).encode() if p else None, "application/json")


def bugun():
    return datetime.now(TR).date().isoformat()


def ozet(s):
    """Onay yalnızca bu görsel ve bu metin için geçerlidir."""
    foto = (KOK / "hazir" / hazir_adi(s["foto"])).read_bytes()
    return hashlib.sha256(foto + s["aciklama"].encode()).hexdigest()[:32]


def onay_kayitlari(durum="open"):
    """Botun açtığı onay kayıtları, yeniden eskiye. Depo herkese açık: başkasının açtığı kayda güvenme."""
    return [k for k in github("GET", f"issues?state={durum}&per_page=100")
            if k["user"]["login"] == "github-actions[bot]" and "<!-- hasmetal " in (k.get("body") or "")]


def karar(kayitlar):
    """Hesap sahibinin yorum yaptığı en yeni kayıt geçerlidir. Onay, gönderi yayınlanana kadar düşmez."""
    for k in kayitlar:
        sonuc = onaylandi_mi(k["number"])
        if sonuc is not None:
            return sonuc
    return None


def onaylandi_mi(no):
    """Hesap sahibinin son yorumu geçerlidir; başkalarının yorumu sayılmaz."""
    sahip = os.environ["GITHUB_REPOSITORY"].split("/")[0].lower()
    son, sayfa = None, 1
    while True:
        yorumlar = github("GET", f"issues/{no}/comments?per_page=100&page={sayfa}")
        for y in yorumlar:
            if y["user"]["login"].lower() == sahip:
                son = y["body"] or ""
        if len(yorumlar) < 100:
            break
        sayfa += 1
    satirlar = [x.strip() for x in (son or "").splitlines() if x.strip()]
    if not satirlar:
        return None
    return satirlar[0].replace("I", "ı").lower().strip(" .!👍✅").replace("i̇", "i") in ONAY


def kapat(no, mesaj):
    github("POST", f"issues/{no}/comments", body=mesaj)
    github("PATCH", f"issues/{no}", state="closed")


def foto_adresi(s, kapak=False):
    ad = Path(s["foto"]).stem + ".jpg" if kapak else hazir_adi(s["foto"])
    return os.environ["FOTO_ADRESI"].rstrip("/") + "/" + urllib.parse.quote(ad)


def siradaki(satirlar):
    return next((s for s in satirlar if not s["paylasildi"]), None)


def denetle(s):
    if not (KOK / "hazir" / hazir_adi(s["foto"])).exists():
        raise Hata(f"Fotoğraf bulunamadı: {s['foto']}")
    if len(s["aciklama"]) > 2200 or s["aciklama"].count("#") > 30:
        raise Hata("Açıklama 2200 karakteri veya 30 etiketi aşıyor.")


def kontrol():
    kimlik = hesap()
    print("Bağlanan hesap:", HESAP)
    # Paylaşım iznini, hiçbir şey yayınlamadan sınar.
    istek("GET", f"{kimlik}/content_publishing_limit", fields="quota_usage")
    print("Paylaşım izni: var")
    s = siradaki(oku())
    if not s:
        print("Bekleyen gönderi yok.")
        return
    denetle(s)
    print(f"Sıradaki: {s['foto']}\n{s['aciklama']}")


def sor():
    if any(s["paylasildi"] == bugun() for s in oku()):
        print("Bugün zaten paylaşım yapıldı.")
        return
    s = siradaki(oku())
    if not s:
        raise Hata("Bekleyen gönderi kalmadı, gonderiler.csv dosyasına yenilerini ekleyin.")
    denetle(s)
    oz = ozet(s)
    acik = onay_kayitlari()
    if karar([k for k in acik if oz in k["body"]]):
        print("Sıradaki gönderi zaten onaylı, akşam yayınlanacak.")
        return
    if any(f"<!-- hasmetal {bugun()} {oz}" in k["body"] for k in onay_kayitlari("all")):
        print("Bugünün onayı zaten istendi.")
        return
    for k in acik:
        kapat(k["number"], "Bu kaydın yerine bugün yenisi açıldı.")
    sahip = os.environ["GITHUB_REPOSITORY"].split("/")[0]
    alinti = "\n".join("> " + x for x in s["aciklama"].splitlines())
    k = github("POST", "issues", title=f"Onayınız bekleniyor: {bugun()} paylaşımı", assignees=[sahip],
               body=f"@{sahip} bugün saat 19.00 civarında paylaşılacak gönderi:\n\n"
                    f"![Gönderi]({foto_adresi(s, kapak=True)})\n\n"
                    + (f"🎬 **Bu bir video.** [Videoyu indirip izleyin]({foto_adresi(s)})\n\n" if video_mu(s["foto"]) else "")
                    + f"{alinti}\n\n---\n"
                    "**Yayınlamak için** saat 19.00'dan önce bu kayda yalnızca `onay` yazın.\n"
                    "Yazmazsanız paylaşılmaz. Vazgeçerseniz `hayır` yazın, son yorumunuz geçerlidir.\n\n"
                    + f"<!-- hasmetal {bugun()} {oz} -->")
    print("Onay istendi:", k["html_url"])


def paylas():
    satirlar = oku()
    if any(s["paylasildi"] == bugun() for s in satirlar):
        print("Bugün zaten paylaşım yapıldı.")
        return
    s = siradaki(satirlar)
    if not s:
        raise Hata("Bekleyen gönderi kalmadı.")
    denetle(s)
    kayitlar = [k for k in onay_kayitlari() if ozet(s) in k["body"]]
    if not kayitlar:
        print("Bu gönderi için açık onay kaydı yok, paylaşılmadı.")
        return
    onayli = karar(kayitlar)
    if onayli:
        yayinla(satirlar, s)
    for k in kayitlar:
        kapat(k["number"], "Instagram'da yayınlandı ✅" if onayli else
              "Onay gelmediği için bugün paylaşılmadı. Gönderi yarın yeniden sorulacak.")
    if not onayli:
        print("Onay yok, paylaşılmadı.")


def yayinla(satirlar, s):
    kimlik = hesap()
    # Önceki çalışma yayınlayıp kaydedemediyse aynı gönderiyi tekrar atma.
    son = istek("GET", f"{kimlik}/media", fields="caption", limit=25).get("data", [])
    if s["aciklama"] and any((m.get("caption") or "").strip() == s["aciklama"] for m in son):
        s["paylasildi"] = bugun()
        yaz(satirlar)
        print("Bu gönderi zaten yayında, işaretlendi:", s["foto"])
        return
    video = video_mu(s["foto"])
    medya = ({"media_type": "REELS", "video_url": foto_adresi(s), "share_to_feed": "true", "thumb_offset": 1000}
             if video else {"image_url": foto_adresi(s)})
    taslak = istek("POST", f"{kimlik}/media", caption=s["aciklama"], **medya)["id"]
    for _ in range(120 if video else 30):
        durum = istek("GET", taslak, fields="status_code").get("status_code")
        if durum == "FINISHED":
            break
        if durum in ("ERROR", "EXPIRED"):
            raise Hata("Instagram görseli veya videoyu işleyemedi: " + s["foto"])
        time.sleep(float(os.environ.get("BEKLE", 5)))
    else:
        raise Hata("Instagram görseli veya videoyu zamanında işlemedi.")
    istek("POST", f"{kimlik}/media_publish", creation_id=taslak)
    s["paylasildi"] = bugun()
    yaz(satirlar)
    kalan = sum(not x["paylasildi"] for x in satirlar)
    print(f"Paylaşıldı: {s['foto']}. Kalan gönderi: {kalan}")


def otomatik():
    """GitHub zamanlanmış çalışmaları saatlerce geciktirebilir; işi cron değil gerçek saat belirler."""
    saat = int(os.environ.get("SAAT") or datetime.now(TR).hour)
    if saat >= 19:
        paylas()
    elif saat >= 8:
        sor()
    else:
        print("Gecikmiş çalışma, bu saatte işlem yapılmaz.")


def tarih_oku(t):
    """2026-12-28, 28.12.2026 ve 28 aralık 2026 biçimlerini kabul eder."""
    t = t.replace("İ", "i").replace("I", "ı").lower()
    for i, ay in enumerate(AYLAR, 1):
        t = t.replace(ay, str(i))
    n = [int(x) for x in re.findall(r"\d+", t)]
    try:
        return date(*(n if n[0] > 31 else n[::-1]))
    except (ValueError, TypeError, IndexError):
        raise Hata("ANAHTAR_TARIHI anlaşılamadı, 2026-12-28 biçiminde yazın.")


def anahtar_suresi():
    """Anahtar 50 günü geçtiyse hata ver; GitHub e-posta ile bildirir."""
    t = os.environ.get("ANAHTAR_TARIHI", "").strip()
    if t and (datetime.now(TR).date() - tarih_oku(t)).days >= 50:
        raise Hata("Erişim anahtarının süresi dolmak üzere olabilir (60 gün). Yenisini oluşturun.")


if __name__ == "__main__":
    komutlar = {"hazirla": hazirla, "kontrol": kontrol, "sor": sor, "otomatik": otomatik, "paylas": paylas, "anahtar": anahtar_suresi}
    if len(sys.argv) != 2 or sys.argv[1] not in komutlar:
        sys.exit(__doc__)
    try:
        komutlar[sys.argv[1]]()
    except Hata as e:
        sys.exit(f"HATA: {e}")
