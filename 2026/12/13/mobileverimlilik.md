# mobileverimlilik — 2026-12-13

## Bağlam
12.12 teşhisi (bkz. 2026/12/12/mobileverimlilik.md): zayıf Wi-Fi'da RunSql istekleri kopuyor, UZM_BarcodeControl kaydı
sessizce kayboluyor. Kullanıcı önerilen iki güncellemeyi onayladı.

## Yapılanlar

### 1. Okuma isteklerinde otomatik tekrar
- `MssqlApi.fetchQuery` (yalnız SELECT): 3 deneme, süreler 5 / 5 / 10 sn, arada 300 ms / 600 ms.
- Yalnız bağlantı hatasında ve 408'de tekrar (`lib/core/network/connection_failure.dart`); 500 (SQL hatası) tekrarlanmaz.
- Yazan sorgular için ayrı `MssqlApi.execute`: tek deneme. `InsertTransection` değişmedi.

### 2. UZM_BarcodeControl kuyruğu
- `lib/features/production/service/barcode_control_queue.dart`: kayıt önce Hive kutusuna (`barcode_control_queue`), sonra
  sunucuya. Okutmadan hemen sonra + 10 sn'lik zamanlayıcıda `sendPendingBarcodes()`.
- Ağ hatasında tur durur; sunucu reddederse (500) o kayıt 5 dk bekler, arkadakiler devam eder. Kayıt hiç silinmez.
- Çift kayıt koruması: normal okutmada `NOT EXISTS (ProcessId, Barcode, IsRepair)`. Tamirde aynı barkod birden çok kez
  okutulabildiği için yalnız tekrar denemede ve ±15 sn içindeki satıra bakılır. Deneme sayısı gönderimden ÖNCE kaydedilir.
- `InsertDate` = sunucu saati − okutmanın yaşı (`@AgeSec`); tablet saati yanlış olsa da tarih doğru.
- `checkBarcode` önce kuyruğa bakar: gönderilmemiş barkod ikinci kez okutulamaz.
- Okutma artık bu INSERT'i beklemiyor (bir istek kadar hızlandı).

### Doğrulama
- Yeni testler: `test/istek_tekrar_test.dart` (6, gerçek yerel HTTP sunucusu), `test/barkod_kontrol_kuyrugu_test.dart` (11).
  Tüm paket 27 yeşil; tek kırmızı eski şablon `widget_test.dart` (önceden de kırmızı).
- Test bir hata yakaladı: aynı ms'de üretilen UUID v7 sıralı değil → Hive artan tamsayı anahtarı (`box.add`).
- Üretilen SQL canlı DB'de sınandı: SELECT kısmı 5 senaryoda beklenen satır sayısını verdi; tam INSERT var olmayan operasyon
  Id'siyle çalıştı (0 satır, hata yok). Veri yazılmadı.
- **Cihazda denenmedi** (bağlı tablet yoktu).
- **Commit:** `518166b` (GitLab main), sürüm 1.1.4+6
- **APK:** `X:\Gitlab\fredericTr\mobileverimlilik-1.1.4-2026-12-13-518166b.apk` (SHA256 `178e2296e6e28334…`)
  ```bash
  JAVA_HOME="C:\Program Files\Android\openjdk\jdk-21.0.8" C:/flutter/bin/flutter.bat build apk --release
  ```

## Açık kalanlar / sonraki adım
- **`Transections` (InsertTransection) için de tekrar gönderim YOK:** `_sendRowToServer` hata alırsa satır `is_send=0` kalıyor,
  kodda onu yeniden gönderen yer yok → verim kaydı merkeze gitmiyor. Sunucu Id ile upsert yaptığı için tekrar güvenli;
  ama tabletlerde birikmiş eski satırlar da gider ve geçmiş günlerin rakamı değişir → kullanıcı kararı bekliyor.
- Önce tek tablette (192.168.10.16) deneme, sonra yaygınlaştırma. Tabletlerin Wi-Fi kontrolü hâlâ gerekli.
- Uygulama kaldırılırsa kuyruk silinir; APK güncelleme olarak kurulmalı.
