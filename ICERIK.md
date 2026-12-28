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
Has Metal Sanayi ve Ticaret A.Ş., 1986'dan beri, Gebze/Kocaeli. MS58 pirinç çubuk (yuvarlak, altıköşe; otomat CW614N/CuZn39Pb3, pres malı CW617N/CuZn40Pb2), profil (kare, lama, menteşe, özel çizim), biyet (yatay kontinü döküm). Türkiye geneline satış ve ihracat. info@hasmetal.com
