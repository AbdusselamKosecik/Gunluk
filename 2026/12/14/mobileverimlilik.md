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

## Ek — "INSERT neden yavaş, indexleri azaltabilir miyiz?" (yalnız SELECT; DB değişmedi)
- **Düzeltme:** sabahki "ana yol için index gerekmiyor" eksikti; eksik index yok ama **fazla index var**.
- `Transections` 23 index (veri 305 MB, diğer 22'si ~1,6 GB), `TransectionItems` 5. InsertTransection INSERT'i: ort. 74 ms, CPU 2 ms,
  satır başına 11,7 fiziksel okuma, en iyi 0,9 ms, max 2844 ms. `PAGEIOLATCH` toplamı (~112 sn, raporlar dahil) INSERT'lerin
  toplam süresiyle (~103 sn) aynı mertebede → süre, index sayfalarını diskten okumakta geçiyor. Kilit beklemesi 0.
- SQL 13.12 09:24'te yeniden başladı, önbellek soğuk; ısındıkça süre bir miktar düşebilir.
- UZM INSERT'i farklı: 2 index var, süresi (ort. ~55 ms, CPU ~45) linked server sorgusu; index azaltmak etkilemez.
- **Script:** `sql/2026-12-14-transections-index-azaltma.sql` (commit `b787f45`), başka index'in kapsadığı 7 index'i DISABLE eder
  (6 Transections + 1 TransectionItems). Bu 6'sı Transections index disk beklemesinin ~%33'ü. **Çalıştırılmadı.**
- `DataService_04_Indexler` index'leri adıyla REBUILD ediyor: DISABLE edilenleri geri açar, DROP edilirse hata verir. Parçalanma %95–99,
  bir süredir çalışmamış görünüyor. Ayrıca `TransectionItems`'ı truncate ediyor.
- Bugün hiç okunmayan 12 index daha var, ama istatistik yalnız ~1,5 iş saatini kapsıyor (13.12 pazar). 1–2 hafta izlenmeden dokunulmaz.
- 3 sn üstü takılmaları INSERT tek başına açıklamıyor (max 2,8 sn); Wi-Fi ve 1.1.4 kurulumu hâlâ ilk iş.

### Uygulandı — 14.12 09:43 (kullanıcı onayıyla, mesai içinde, yedek alınmadan)
- `sql/2026-12-14-transections-index-azaltma.sql` RunSql üzerinden çalıştırıldı (yalnız `LOCK_TIMEOUT` 2000 yapıldı): 438 ms, 7 index DISABLE.
- Önceki durum: INSERT n=1428, ort. 72,8 ms, max 2844, satır başına 97 mantıksal / 11,6 fiziksel okuma.
- 09:45–10:00 çay molası olduğundan hemen ölçülemedi; mola sonrası izleniyor.
- Geri alma: script'in altındaki REBUILD komutları.
- **Sonuç (10:01–10:15, mola sonrası, n=168):** ort. 72,8 → 40,2 ms; max 688 ms (önce 2844); satır başına fiziksel okuma 11,6 → 5,8,
  mantıksal 97 → 80. Okutma akışı normal (208 okutma, 17 kişi). Günlük rapor 2 kez çalıştı, ort. 2,7 sn (önce 4,4; n küçük).
  Çekince: 14 dakikalık örnek; düşüşün bir kısmı önbelleğin ısınmasından olabilir. Doğrudan index etkisi = mantıksal okumadaki düşüş.
- Sonraki adım: 1–2 hafta sonra kullanım istatistiğine bakıp kalan 12 index'e karar vermek (SQL yeniden başlarsa istatistik sıfırlanır).

### 1.1.5 — verim kaydı da arka plan kuyruğunda (kullanıcı onayıyla)
- **Neden:** beden/renk değişince kapanan satırın `InsertTransection` isteği bekleniyordu. Test ile üretildi: cevap vermeyen sunucuda
  okutma 10,05 sn bekliyor, kopan kayıt kayboluyor (`is_send=0` satırı yeniden gönderen kod yoktu).
- **Ne yapıldı:** kuyruk mantığı `lib/core/queue/persistent_queue.dart` (Hive) olarak ortaklaştırıldı; `BarcodeControlQueue` onu kullanıyor,
  `production_service.dart` içindeki `_sendRowToServer` satırı `transection_queue` kutusuna yazıp beklemeden gönderiyor.
  10 sn'lik zamanlayıcı `sendPending()` ile iki kuyruğu da boşaltıyor.
- **Güvenlik:** sunucu aynı Id'de güncelliyor, `TransectionItems`'ı silip yeniden yazıyor → tekrar gönderim güvenli.
  Güncellemeden önce birikmiş `is_send=0` satırlar GÖNDERİLMEZ (geçmiş rakamlar değişmesin).
  `_loadTodayOperations` yalnız istekten önce gönderilmiş satırları siliyor (liste yoldayken giden satır ekrandan kaybolmasın).
- **Test:** `test/verim_kaydi_kuyrugu_test.dart` (5, gerçek yerel HTTP sunucusu). Paket: 32 yeşil, tek kırmızı eski `widget_test.dart`.
- **Commit:** `191c12e` (main), sürüm 1.1.5+7. **Cihazda denenmedi.**
- **APK:** `X:\Gitlab\fredericTr\mobileverimlilik-1.1.5-2026-12-14-191c12e.apk` (SHA256 `d79eea44d5ba3bc5…`), imzası 1.1.4 ile aynı.
- **Derleme notu:** `jdk-21.0.8` klasörü artık bozuk (JDK güncellenmiş); `JAVA_HOME=C:\Program Files\Android\openjdk\jdk-21.0.13.1`.
- 1.1.4 yerine doğrudan 1.1.5 kurulacak, önce 3623'ün tabletine.
