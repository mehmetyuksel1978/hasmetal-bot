# hasmetal-bot

hasmetal Instagram hesabı için günlük paylaşım botu.

1. Fotoğrafları `fotograflar/` klasörüne yükleyin. Bu depo herkese açıktır: konum bilgisini önceden kaldırın.
2. `gonderiler.csv` dosyasına her gönderi için bir satır ekleyin: `foto;aciklama;onay;paylasildi`.
   Birden çok satırlı açıklamayı çift tırnak içine alın. Paylaşılmasını istediklerinizde `onay` sütununa `evet` yazın.
   `paylasildi` sütununu bot doldurur.
3. **Actions → Instagram paylaşımı → Run workflow** ile `kontrol` (sadece bakar) veya `paylas` (yayınlar) çalıştırın.

## Ayarlar

**Settings → Secrets and variables → Actions**

- Secrets → `IG_TOKEN`: Instagram erişim anahtarı. Başka hiçbir yere yazmayın.
- Variables → `ANAHTAR_TARIHI`: anahtarın oluşturulduğu gün, örneğin `2026-12-28`. 50 gün sonra bot uyarır.

Günlük paylaşım kapalıdır. Açmak için `.github/workflows/paylas.yml` içindeki `schedule` satırlarının `#` işaretini kaldırın.
