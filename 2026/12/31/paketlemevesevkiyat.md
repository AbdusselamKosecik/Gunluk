# paketlemevesevkiyat — 2026-12-31

## Bağlam
İstenen: 2026 sonuna kadar koliler; fiş tipi, iş emri, üretim zamanı, depo stoğu (yan yana), son çıkış ve 2027 fişinde okutulan adet.

## Yapılanlar

### 1. Koli stok raporu sorgusu
- **Neden:** Yıl sonu sayımında kolinin nerede olduğu ve okutulup okutulmadığı tek listede görülsün.
- **Ne yapıldı:** Tek SELECT; satır = koli x iş emri, depolar ve fiş tipleri kolon. Canlıda (SentezLive) yalnız SELECT çalıştırıldı.
- **Dokunulan dosyalar:** `sql/2026-12-31-koli-stok-raporu/koli_stok_raporu.sql`
- **Sonuç / doğrulama:** 83.856 satır, ~11 sn, tekrar eden satır 0, her satırda KoliAdet = Sevk_120 + ToplamStok. Toplam 1.403.055 = sevk 1.304.431 + stok 98.624. 2027 okutması 30.841 (fişlerde 30.856; fark 15 adet, kartı silinmiş 4 koli).
- **Commit:** `c9e451c`

## Kararlar
- Depo son transfer fişinden (17/200) alınır, yoksa `Erp_Box.UD_WarehouseId`: kart deposu 04-08 transferinde değişmiyor.
- Sevk bağı `Erp_Box.InventoryReceiptId` (120); fiş satırında BoxId yok. Fiş başlığının InsertedAt'i çıkış zamanı değil (6.430 kolide üretimden önce); ReceiptDate ve sevk kaleminin InsertedAt'i kullanılır.
- Tip 17/200 koli başına bir kez sayılır. Tip 10 koliye bağlı olmadığı için raporda yok.

## Açık kalanlar / sonraki adım
- 00003300 (Sevkiyat Depo, 1.440 koli, 30.533 adet) 26.12.2026 tarihli; 2027 fişi sayılıp sayılmayacağı kullanıcıya soruldu. Raporda ayrı kolon.
- 00003299'da okutulan 4 kolinin kartı silinmiş: 2026081401096931950002, 2026072401096921360004/5/6.

## Ek: Okutulmayan order listesi
- **Neden:** Kullanıcı okutulmayan stoğu iş emri bazında istedi.
- **Ne yapıldı:** `koli_stok_raporu.sql` çıktısında `ToplamStok > 0` ve `Okutulan2027 + OkutulanAralik2026 = 0` satırları iş emrine göre toplandı (geçici Python/openpyxl betiği). 00003300 okutulmuş sayıldı.
- **Sonuç:** 3.237 iş emri, 1.962 koli, 37.250 adet. Dosya: `X:\Gitlab\fredericTr\okutulmayan-orderler-2026-12-31.xlsx` (sayfalar: Order listesi, Koli detayı). Yalnız yerelde, git'te yok; sorgudan yeniden üretilebilir.
