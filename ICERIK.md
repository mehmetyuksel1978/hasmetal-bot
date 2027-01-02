# Haftalık içerik hazırlama

Amaç: `gonderiler.csv` içinde yayınlanmamış gönderi sayısını 9'a tamamlamak. 9 veya fazlası varsa yeni gönderi ekleme.

## Adımlar
1. `git pull --rebase` ile güncel hali al. `gonderiler.csv` dosyasının tamamını oku.
2. Daha önce işlenmemiş konular seç. Bilgileri https://hasmetal.com sayfalarından doğrula.
3. `gorsel/uret.js` içindeki `G` nesnesine yeni görselleri ekle (`08-...`, `09-...`). `node gorsel/uret.js` yalnızca eksik görselleri üretir.
4. Her görseli açıp gözle kontrol et: taşan, bölünen, üst üste binen yazı olmasın.
5. Açıklamaları `gonderiler.csv` **sonuna** ekle (`foto;aciklama;paylasildi`, son sütun boş). Var olan satırları ve görselleri değiştirme: bekleyen onayı geçersiz kılar.
6. `python bot.py hazirla` çalıştır, `bot.oku()` ve `bot.denetle()` ile yeni satırları doğrula.
7. `main` dalına gönder. Yeni görselleri ve yazıları hesap sahibine göster.

## İçerik dağılımı
- Yarısı hesap sahibinin OneDrive klasöründen (fotoğraf, video, belge), yarısı özgün tasarım. Sırada birer birer dönüşümlü diz.
- Klasörde yeterli yeni kaynak yoksa eksiği özgün tasarımla tamamla ve bunu hesap sahibine söyle. Bir kaynağı ikinci kez kullanma.
- Klasördeki belgeleri bilgi kaynağı olarak kullan. Fiyat, müşteri, teklif, sözleşme gibi gizli olabilecek bilgileri yazma.
- Çalışan yüzleri asla görünmesin (hesap sahibinin isteği). Doğal duracak şekilde gizle, sırayla dene: kadrajla dışarıda bırak; başlık, renk bandı veya logoyu yüzün üstüne denk getir; arka plandaysa alan derinliği gibi yumuşak bulanıklık ver. Yüzü başka yüzle değiştirme. Yaka kartı ve isim yazısını da gizle.
- Son görseli %100 boyutta açıp yüz kalmadığını kontrol et. Videoda bütün kareler için geçerlidir. Temiz gizlenemiyorsa o kareyi kullanma.
- Plaka, müşteri adı, ekran veya belge görünen kareleri kullanmadan önce hesap sahibine sor.
- Fotoğraftaki ürünü değiştirme. Işık, kadraj, logo ve yazı ekleme serbest.
- Orijinal dosyaları depoya koyma. Yalnızca kullanılacak, konum bilgisi silinmiş son hali ekle.
- Video: `foto` sütununa `.mp4` adı yaz. `hazirla` Reels'e uygun hali ve kapağı `hazir/` içine üretir (en çok 90 saniye). Müzik telifli olabilir, emin değilsen sesi kaldır. Ham videoyu işlemden sonra `fotograflar/` içinden sil.

- Klasörü okumak için `gorsel/klasor.py`. Bağlantısı haftalık görevin metnindedir, depoya yazma.

## Kurallar
- Hiçbir şey yayınlama, onay kaydına yazma, `sor` veya `paylas` çalıştırma. Onay yalnızca hesap sahibinindir.
- Sitede olmayan firma bilgisi yazma: kapasite, belge, müşteri, fiyat, teslim süresi, stok gibi. Emin olunmayan teknik bilgiyi kullanma.
- Çizimleri gerçek ürün veya tesis fotoğrafı gibi sunma.
- Tarihe bağlı içerik ekleme: onaylanmayan gönderi ertesi güne kayar.
- Depo herkese açıktır: gizli bilgi yazma.

## Üslup
- Sade Türkçe, kısa cümleler, muhatap imalatçı ve satın almacı. Abartı yok.
- Görsel 1080x1350; lacivert, sarı ve açık zemin sırayla. Logodaki gibi eğik uzatılmış kesitler. Altta logo, telefon ve site.
- Açıklama sonunda: 📞 +90 262 751 33 26, 🌐 hasmetal.com, 📍 Gebze, Kocaeli ve en çok 5 etiket.

## Sabit bilgiler (hasmetal.com)
Has Metal Sanayi ve Ticaret A.Ş., 1986'dan beri, Gebze/Kocaeli. MS58 pirinç çubuk (yuvarlak, altıköşe; otomat CW614N/CuZn39Pb3, pres malı CW617N/CuZn40Pb2), profil (kare, lama, menteşe, özel çizim; köşebent de var, hesap sahibi onayladı), biyet (yatay kontinü döküm). Türkiye geneline satış ve ihracat. info@hasmetal.com

## Kullanılan klasör fotoğrafları
DSC_8807, DSC_8945, DSC_8766, DSC_8937, DSC_8775, DSC_8758, P1030250, P1030252, P1030255 (2026-12-28). Yeni kullanılanları buraya ekle.
"Temizlenmiş" klasörlerindeki TIF'ler düz krem zeminlidir, yazılı gönderiye en uygun olanlardır. Makine ve atölye fotoğrafları (P10302xx, 2020 çekimi) için hesap sahibi izin verdi; güncel çekim gibi sunma, makine adını bilmeden yazma.

## Klasöre 2027-01-02'de eklenenler (önizlemeye göre notlar)

- Videolar: `20251120_171645` (çubuk hattı) ve `20251210_105619` (uzun sehpa) örnek karelerinde insan görünmüyor, Reels için ilk adaylar. `20250328_144709` karelerinde bir çalışanın başı, `20180514_171259` karelerinde çalışanlar görünüyor: kırpmadan kullanma. Kullanmadan önce videonun tamamını izle, sesini kapat.
- `fuar 2012`: çoğunda yüzler açıkça görünüyor. Yalnızca insansız ürün/stant kareleri uygun; 2012 tarihli olduğunu gizleme.
- `reklam1.jpg` eski telefon numarası taşıyor, kullanma.
- `TSE` belgesi: geçerliliği kullanıcıya sorulmadan paylaşma, belgeli olduğumuzu yazma.
- `ozelprofil` ölçülü kesit çizimleri müşteriye özel olabilir: kullanıcı onaylamadan paylaşma.
- `sertliksmall.jpg` ve `pressmall.jpg` içinde çalışan yüzü var: yüz gizleme kuralı geçerli.
