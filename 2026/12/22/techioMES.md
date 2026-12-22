# techioMES — 2026-12-22

## 96403: "sonuçlar düzelmedi" (rapor REPORT_F_OrderTracking, Excel 22.12 08:08)

### Kök neden 1 — dünkü düzeltme yanlış sunucudaydı
- 21.12'de okutmalar Fashion'da (10.10.10.200) taşınmıştı. Bugün Fashion'da 1371 satırın tamamı yedekteki ESKİ hale dönmüş.
- Bu satırlar 192.168.1.69'a doğrudan yazılıyor (`locId` NULL; TransferData işi yalnız 172.16.1.2 → 69, locId=1). Fashion bir kopya.
  Replikasyon (`Merkezz`) yalnız Cards'ı taşıyor, Transections'ı değil; Fashion'ı 69'dan dolduran ayrı bir mekanizma var (bulunamadı).
- **Ne yapıldı (69, canlı):** yedek `Transections_yedek_20261222_96403` (1381 satır); demet 17-20'nin silinmiş parent kartlarındaki okutmalar
  aynı sipariş+demetin aktif parent kartına (`SerialCardId`, `OrderVariantId`) taşındı: 1381 satır, COMMIT. sqlcmd `-I`.
  17→56649203 341, 18→9D6CE1FC 362, 19→C6CC5F02 348, 20→66177404 330.
- **Sonuç:** 69'da rapor: 2160-1, 2165-1, 2167-1, 2179-1 artık 484/0. Fashion 60 sn sonra hâlâ eski (kopyalama sıklığı bilinmiyor).
- **Geri alma:** `UPDATE t SET SerialCardId=y.SerialCardId, OrderVariantId=y.OrderVariantId FROM Transections t JOIN Transections_yedek_20261222_96403 y ON y.Id=t.Id` (69).

### Kök neden 2 — eski kart adediyle "kaçak" işaretlenmiş okutmalar (ONAY BEKLİYOR)
- Eski kartlar 29-30 adet, yeni demetler 60/59. `SetTransectionFromDevice`: aynı kart+işlemde işlenen adet ≥ kart adedi → IsIllegal=1.
  Demet 17-20'de kart başına ~2.300-2.600 adet kaçak (diğer demetlerde 50-250). Rapordaki ReelTotalQuantity kaçakları saymıyor → işlem başına 120 eksik.
- **Önerilen düzeltme:** demet 17-20, IsRepair=0 ve IsLostTime=0 okutmaları; kart+işlem içinde StartDate sırasıyla önceki toplam < yeni kart adedi ise IsIllegal 1→0.
  Önizleme: 17: 132 satır/2206 adet, 18: 146/2340, 19: 124/2099, 20: 124/2112. 0→1 yapılmayacak (20'de 3 satır öyle görünüyor, dokunulmaz).
- Personel verimliliğini değiştirir → kullanıcı onayı istendi.

### Düzeltme (11:30) — kullanıcı: Transections asıl yeri 10.10.10.200 (Fashion), barkod/kart tanımları 69
- Fashion'da aynı taşıma tekrar yapıldı: yedek `Transections_yedek_20261222_96403` (Fashion), 1372 satır COMMIT.
  69'daki taşıma da duruyor → iki kopya aynı; Fashion'ı eski hale döndüren kopyalama (yönü bilinmiyor) artık eski değer getiremez.
- Fashion raporu: 2160-1/2165-1/2167-1/2179-1/2188-2 484/0; 2161-2, 2181-4, 2188-1 hâlâ 364/120 → kök neden 2 (kaçak işaretleri), onay bekliyor.
- Kaçak düzeltmesi onaylanırsa Fashion'da (asıl) VE 69'da aynı uygulanmalı.

### Kaçak işaretleri düzeltildi (11:55) — kullanıcı onaylı, iki sunucuda
- Kural: demet 17-20 aktif parent kartlar, IsRepair=0 ve IsLostTime=0; kart+işlem içinde (StartDate, Id) sırası; önceki toplam < yeni kart adedi → IsIllegal 1→0. 0→1 yapılmadı.
- Yedek: `Transections_yedek_20261222_96403_kacak` (her iki sunucuda, yalnız değişen satırlar).
- Fashion (10.10.10.200): 522 satır; 69: 526 satır (69'da 10 fazla okutma var).
- REPORT_F_OrderTracking (Fashion): 2161-2 479/5, 2181-4, 2188-1, 2188-2, 2167-1 … 484/0. Kalan farklar diğer demetlerin okutulmamasından
  (örn. 2182-1R 7 demet, 2115-1 8 demet); demet 17-20 işlemlerde 238'e yakın/tam.
- **Geri alma:** `UPDATE t SET IsIllegal=y.IsIllegal FROM Transections t JOIN Transections_yedek_20261222_96403_kacak y ON y.Id=t.Id`.
