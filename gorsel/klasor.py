"""Paylaşılan OneDrive klasörünü okur. Bağlantıyı depoya yazmayın, depo herkese açıktır.

  python gorsel/klasor.py BAGLANTI               dosyaları listeler (boyut, tarih, yol)
  python gorsel/klasor.py BAGLANTI DOSYA HEDEF   bir dosyayı indirir
"""
import json, os, subprocess, sys, tempfile, urllib.parse


def main(link, *indir):
    u = urllib.parse.urlsplit(link)
    kok = urllib.parse.parse_qs(u.query)["id"][0]
    site = f"{u.scheme}://{u.netloc}" + "/".join(kok.split("/")[:3])
    with tempfile.TemporaryDirectory() as g:
        cerez = os.path.join(g, "c")

        def al(url, *ek):
            r = subprocess.run(["curl", "-sSL", "--fail", "-m", "600", "-A", "Mozilla/5.0 Chrome/140", "-c", cerez,
                                "-b", cerez, "-H", "Accept: application/json;odata=nometadata", url, *ek], capture_output=True)
            if r.returncode:
                sys.exit("HATA: klasör açılamadı, bağlantının süresi dolmuş olabilir. " + r.stderr.decode()[:300])
            return r.stdout

        def yol(tur, p):
            p = urllib.parse.quote("'" + p.replace("'", "''") + "'", safe="")
            return f"{site}/_api/web/Get{tur}ByServerRelativePath(decodedurl={p})"

        def gez(p):
            for f in json.loads(al(yol("Folder", p) + "/Files?$select=Name,Length,ServerRelativeUrl,TimeLastModified&$top=2000"))["value"]:
                print(f["Length"], f["TimeLastModified"][:10], f["ServerRelativeUrl"][len(kok) + 1:], sep="\t")
            for d in json.loads(al(yol("Folder", p) + "/Folders?$select=ServerRelativeUrl"))["value"]:
                gez(d["ServerRelativeUrl"])

        al(link, "-o", os.devnull)
        if indir:
            al(yol("File", f"{kok}/{indir[0]}") + "/$value", "-o", indir[1])
        else:
            gez(kok)


if __name__ == "__main__":
    main(*sys.argv[1:]) if len(sys.argv) in (2, 4) else sys.exit(__doc__)
