# hasmetal-bot

hasmetal Instagram hesabı için günlük paylaşım botu.

1. Fotoğrafları `fotograflar/` klasörüne yükleyin. Bu depo herkese açıktır: konum bilgisini önceden kaldırın.
2. `gonderiler.csv` dosyasına her gönderi için bir satır ekleyin: `foto;aciklama;paylasildi`.
   Birden çok satırlı açıklamayı çift tırnak içine alın. `paylasildi` sütununu bot doldurur.
3. Bot her sabah sıradaki gönderiyi **Issues** bölümünde onayınıza sunar. Yayınlanması için
   saat 19.00'dan önce `onay` yazın. Yalnızca depo sahibinin son yorumu geçerlidir; onay yoksa paylaşılmaz. Onay, gönderi yayınlanana kadar geçerlidir.
4. Elle çalıştırma: **Actions → Instagram paylaşımı → Run workflow**
   (`kontrol` sadece bakar, `sor` onay ister, `paylas` onaylandıysa yayınlar).

## Ayarlar

**Settings → Secrets and variables → Actions**

- Secrets → `IG_TOKEN`: Instagram erişim anahtarı. Başka hiçbir yere yazmayın.
- Variables → `ANAHTAR_TARIHI`: anahtarın oluşturulduğu gün, örneğin `2026-12-28`. 50 gün sonra bot uyarır.

Günlük çalışma, `.github/workflows/paylas.yml` içindeki `schedule` satırlarıyla açılıp kapanır.
