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

## Açık kalanlar / sonraki adım
- Haziran SQL yedekleri (D: 198 GB, C: 96 GB) ve geri dönüşüm kutusu için kullanıcı kararı.
