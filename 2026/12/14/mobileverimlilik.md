# mobileverimlilik — 2026-12-14

## Bağlam
Sahadan yine "yavaş" şikâyeti. Soru: sebep ne, index gerekiyor mu? (Önceki: 12/12 teşhis, 12/13 sürüm 1.1.4.)

## Yapılanlar

### 1. Teşhis (kod ve DB değişikliği YOK, yalnız RunSql üzerinden SELECT + ping)
- **Sürüm:** bugün 09:31'e kadar eski sürümün UZM_BarcodeControl INSERT'i 1551 kez çalıştı, 1.1.4'ün INSERT'i (`@AgeSec` parametresi)
  bugün 0 kez. (13.12 18:45'teki birkaç `@AgeSec` çalışması bizim denememiz.) → **1.1.4 tabletlere kurulmamış.**
- **SQL süreleri** (`sys.dm_exec_query_stats`, bugünkü saha trafiği, ort. / max ms):
  mükerrer 36 / 312; standart zaman 12 / 382; InsertTransection INSERT 68 / 2844 (CPU 2); UZM INSERT 56 / 8901;
  iş emri 12 / 66; varyant (OrderCode+SizeCode+ColorCode) 119 / 363, 16.719 okuma; sipariş no 89 / 188.
- **Okutma başına istek:** bugün 1292 Transections satırı / 1533 adet. Satır değişiminin sebebi neredeyse hep `OrderVariantId`
  (beden/renk karışık geliyor). Yani okutmaların ~%84'ünde `checkNew` → `_sendRowToServer` beklenerek çalışıyor (10 sn timeout).
- **Tabletin yaşadığı gecikme:** satırın tablet saatli `StartDate`'i ile UZM `InsertDate` farkı (kişi bazında saat farkı düşülerek).
  Yalnız son iki isteği (InsertTransection + UZM INSERT) kapsar, ±1 sn, 30 sn üstü hariç → alt sınır.
  | Gün | n | medyan | >3 sn | >8 sn |
  |---|---|---|---|---|
  | 10.12 | 4834 | 0,5 | %1,8 | %0,9 |
  | 11.12 | 5807 | 0,5 | %1,1 | %0,6 |
  | 12.12 | 3520 | 0,5 | %3,2 | %1,7 |
  | 14.12 (09:35'e kadar) | 1350 | 0,6 | %1,4 | %0,1 |
- 281 yavaş kaydın yalnız 15'i 3+ kişinin aynı anda takıldığı 4 olayda → çoğunluk tek tek tabletlerde. 75'i sicil **3623**.
- Ping (VPN, 30 paket): 10.16 hiç cevap yok; 9.217, 9.171, 11.26 %3 kayıp, 400–750 ms tepe; 10.69 temiz. Sunucu %0 kayıp.

### 2. Sunucuda görülen ayrı sorun: TechtsioMerkez log dosyası
- Veri 3,4 GB, **log 127,8 GB ve %99 dolu**; FULL recovery, `log_reuse_wait = LOG_BACKUP`, büyüme adımı 64 MB, 2053 VLF.
- msdb'de kayıtlı son tam yedek **2026-06-04**, log yedeği kaydı yok. C: diskinde 245 GB boş.
- `WRITELOG` bekleme ort. 9 ms, max 6984 ms. Toplu takılmaların sebebi olabilir, kanıtlanmadı.

## Kararlar
- Ana yol için index gerekmiyor. Küçük kazanç: `OrderItemVariants(ColorId) INCLUDE(OrderItemId, SizeId)`; varyant sorgusu yalnız yeni
  beden/renkte çalışıyor (~130 / 1550 okutma, en çok ~0,1 sn).

## Açık kalanlar / sonraki adım
- 1.1.4 APK'yı kurmak (önce 3623'ün tableti): `X:\Gitlab\fredericTr\mobileverimlilik-1.1.4-2026-12-13-518166b.apk`, güncelleme olarak.
- Onay bekliyor: `InsertTransection`'ı da arka plan kuyruğuna almak. 1.1.4'te hâlâ okutmayı bekletiyor.
- Onay bekliyor: TechtsioMerkez tam yedek + düzenli log yedeği, sonra log küçültme. `distribution` DB var, replikasyona dikkat.
- 3623'ün tableti ve 10.16 için Wi-Fi / AP kontrolü.
