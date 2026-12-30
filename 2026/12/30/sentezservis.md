# sentezservis — 2026-12-30

## Bağlam
Önceki günün düzeltmeleri canlıda; sunucu diskleri dolmak üzereydi.

## Yapılanlar

### 1. Sunucu (192.168.1.4) disk taraması ve temizlik
- **Neden:** D: %95, C: %91 doluydu; kullanıcı yapay zekâ modelleri ile eski sürüm klasörlerinin silinmesini istedi.
- **Bulgu:** D: 3.632 GB — sanal sunucular 1.707, Veeam 1.316 (tek tam yedek 02.11, sanal sunucularla aynı diskte), `SentezKlasörYedek` 204, `SQL BACKUP` 164 (Haziran), `TransferSentez` 34. C: 894 GB — `SQL_DB` 158, `SentezNew` 154, `SentezCore` 137.
- **Ne yapıldı:** `C:\Users\Administrator.MODASIMA\.cache\huggingface\hub` altındaki gemma-3-4b ve gpt-oss-20b (kullanan süreç/servis/görev yoktu); `C:\Program Files\SentezServis` altında 54 `eski-*`/`yeni-*`/paket klasörü. Geri dönüş için `eski-fe160fe`, `eski-f71ec6d` kaldı.
- **Atlanan:** `eski-a916c58` (`appsettings.json.onceki` içeriyor), `yedek-2026-12-14-77ea6af` (`.gitkeep`).
- **Sonuç:** C: boş alan 80,3 → 101,9 GB; servis çalışıyor (`3cdf046`).

### 2. Çift faturalanan 11993122811 kapatıldı
- **Kontrol:** VME2026000332134 CRS'te 08:26'da iptal, Sentez'de fatura 00592476 ve irsaliye 00592475 iptal, cari hareketi kalktı. İptal, sipariş fişi 00589757'yi yeniden açtı (atanmış: kullanıcı 113); toplansa yine fatura kesilecekti.
- **Ne yapıldı (kullanıcı istedi):** yalnız 00589757 (RecId 1273569): `IsCancelled = 1`, `IsClosed = 1`, `DeletedBy = NULL` (atama), kalem ve varyantları iptal. Yedek `scratchpad/html/yedek-siparis-00589757.json`.
- **Yerinde duran:** sipariş 00589762, fatura VME2026000332135.

### 3. 26.12 12:00'den bugüne genel kontrol (yalnız okuma)
- **Temiz:** 2.433 fatura; siparişle tutar, adet, cari farkı 0; hesaplanmış 2.364 faturanın cari hareketi tam ve tek; çift fatura/sipariş yok; aktarım sonrası iş hatası yok.
- **Bulgu:** 03'te MOD2026000143184-188, 190-209, 213 (26 numara) boş. 28.12'de kesilen 26 faturaya e-arşiv gönderilirken Sentez "son + 1" ile yeni numara vermiş (ör. 143129-143154); `EInvoiceNo` boşluğunun sonucu, `3cdf046` ile bir daha olmaz. Muhasebeye bildirilecek.
- **Bekleyen:** 6 iptal ve 13 iade siparişinin faturası duruyor; 04'te 00592297-299 fatura numarasız (elle, e-fatura).
- **Not:** `Erp_Invoice.CurrentAccountReceiptId`, `Erp_CurrentAccountReceiptItem.RecId`'yi gösterir (`CurrentAccountReceiptId` kolonunu değil).

### 4. `trendyol-fatura-gonder/calistir` 400 dönüyordu
- **Neden:** "Kaç gün geriye" en çok 6 (`TrendyolFaturaGonderici.AzamiGun = 7`); 7 ve üstü `_genel0` hatası veriyor, çalıştırma penceresi bu anahtarı göstermiyordu.
- **Ne yapıldı:** alan `Min`/`Max` aldı; pencere `_genel*` sebeplerini hata kutusunda gösterir.
- **Doğrulama:** .NET 1.111, web 138 test geçti.
- **Commit:** `65771ce`

### 5. Trendyol fatura gönderiminde ayrıntılı canlı kayıt
- **Neden:** iş 6 günlük taramada yalnız "çalışıyor" gösteriyordu.
- **Ne yapıldı:** günler ayrı adım (eskiden yeniye); şirket başına her 50 siparişte ilerleme, gün sonu özeti, elle bakılacak/hatalı fişler sebebiyle, gönderimde her 10 faturada sonuç. Aynı pakete iki fatura denetimi ±15 gün penceresiyle sürdüğü için gün gün taramak sonucu değiştirmez.
- **Doğrulama:** .NET 1.112 test geçti. JOB-138694 bitince kurulacak.
- **Commit:** `6b27442`

### 6. Trendyol fatura gönderimi: zamanlama, işaret, mikro ihracat; kargo 80
- **Sonuç:** JOB-138694 (6 gün geriye): 2.233 fatura yüklendi, 11 hata (hepsi mikro ihracat), 15 elle bakılacak.
- **Zamanlama:** `*/15 * * * *`, gun 3, azami 0, deneme false (kullanıcı onayı). Elle çalıştırmada en çok 20 gün geriye (`cc32d44`).
- **İşaret:** canlıya `Erp_Invoice.UD_IsTrendyolSent bit NULL` (`docs/sql/fatura_trendyol_gonderildi_alani.sql`). Yüklenen ya da Trendyol'da faturası görülen işaretlenir; işaretli bir daha sorulmaz. Yeniden sormak için NULL yapılır.
- **Mikro ihracat:** `seller-invoice-file` mikroda `invoiceNumber` ve `invoiceDateTime` (Unix ms) ister (developers.trendyol.com). İstisna faturada gönderilir; istisna olmayan ama Trendyol'un istediği faturada 400 sonrası bir kez eklenerek denenir.
- **Kargo:** canlı `appsettings.json` `TrendyolMaliyet:Kargo` 66,70 → 80,00 (yedek `appsettings.json.yedek-20261230`); iade kargosu %10 olduğundan 6,67 → 8,00.
- **Tuzak:** iş kayıtlarındaki fiş no irsaliye numarasıdır, fatura fiş numarası değil.
- **Doğrulama:** .NET 1.113 test geçti.
- **Commit:** `dc0dc10`

### 7. Trendyol fatura işinin ilk otomatik turları
- `dc0dc10` 11:42'de kuruldu. 11:28 turu 89, 11:43 turu 31 fatura yükledi; mikro ihracattaki 11 fatura da gitti. İşaretleme sonrası tarama ~7 dakikadan ~2 saniyeye indi.
- **Hata:** 11:58 turu düştü: sorulan tek fatura CRS'te yokken CRS "Durum bilgisi alınacak fatura bulunamadı" hatası veriyor. `DurumVeKayitSorAsync` artık bunu boş sonuç sayar (`TaninanlarAsync` zaten öyleydi).
- **Elle bakılacak 7:** 6 iptal Trendyol siparişi, 1 iptal edilmiş çift fatura.
- **Doğrulama:** .NET 1.114 test. **Commit:** `87830b5`

### 8. Trendyol CEO raporu: kaynak analizi ve grafikli Excel
- **Neden:** Trendyol'dan gelen CEO raporunun verisi nereden alınır, grafikli hali yapılabilir mi.
- **Bulgu:** kaynak dosyanın verisi Trendyol'un iç Looker'ından elle yapıştırılmış. Ciro/sipariş/adet Sentez'den üretilebiliyor.
- **Tarif:** `Erp_OrderReceipt` (`SpecialCode='Trendyol'`, silinmemiş, iptal değil) + `Erp_OrderReceiptItem` (`ItemType=1`): ciro = `SUM(ItemTotal)` (KDV hariç), adet = `SUM(Quantity)`. Satıcı 327733 = 04 (2026: `SentezCore2026` CompanyId 7; 2025: `SentezCore` CompanyId 3), 4664 = 03 (`SentezCore2026` CompanyId 5, iki yıl).
- **Doğrulama:** Oca-Kas 2026 farkı ciro +%1,7, sipariş +%0,2, adet -%2,7; 2025 ciro +%1,1 (tüm ülkeler).
- **Sentez'den çıkmayanlar:** reklam, kupon, Plus payı, görüntülenme, Trendyol geneli fiyat dağılımı.
- **Çıktı:** masaüstünde `Pierre Cardin CEO Raporu - Grafikli.xlsx` (openpyxl, 7 sayfa, 19 grafik). Repoda kod değişikliği yok.

## Açık kalanlar / sonraki adım
- Haziran SQL yedekleri (D: 198 GB, C: 96 GB) ve geri dönüşüm kutusu için kullanıcı kararı.
