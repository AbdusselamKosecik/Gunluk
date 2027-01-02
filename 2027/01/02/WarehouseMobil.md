# WarehouseMobil — 2027-01-02

## Bağlam
SentezCore2026 kapatıldı (kalıcı). Terminaller kilitlendi: kullanıcı listesi gelmiyor, ayarlara girilemiyor, yeni veritabanı seçilemiyordu.

## Yapılanlar

### 1. 0.7.8: giriş ekranından AYARLAR
- **Kök neden:** `SettingsActivity` yalnız menüden açılıyordu; menü için kayıtlı veritabanından giriş gerekiyordu. Veritabanı kapanınca yenisini seçmenin yolu yoktu.
- **Ne yapıldı:** Giriş ekranına her zaman çalışan AYARLAR düğmesi. Ayarlardan dönünce bağlantı değiştiyse ya da liste boşsa kullanıcılar yeniden yüklenir. Bağlantı noktası artık gerçek durumu gösterir (yeşil/kırmızı).
- **Viuma fiş başlığı:** şirket RecId'si 7 yerine şirket kodu `04` ile bulunuyor. RecId'ler 2027'de farklı (01=1, 03=2, 04=3).
- **Varsayılan veritabanı:** `local.properties` `wm.db.name=SentezLive2027` (git dışı). Ayarlarda daha önce kaydedilmiş 2026 değeri varsa o geçerli kalır, cihazda SEÇ ile değiştirilir.
- **Dosyalar:** `ui/LoginActivity.kt`, `data/db/SlipRepo.kt`, `activity_login.xml`, `strings.xml`, `app/build.gradle.kts`
- **Komut:** `./gradlew :app:testDebugUnitTest :app:assembleDebug :app:assembleRelease -x lintVitalRelease -x lintVitalAnalyzeRelease`
- **Doğrulama:** birim testleri 7/7. Emülatör (Terminal_API23): 2026 kapalıyken AYARLAR açılıyor, SEÇ listesinde SentezLive2027 var, kaydedince depo kullanıcıları geliyor. Parolayla giriş ve fiş baskısı denenmedi.
- **Commit:** `29bb24f`

### 2. SentezLive2027'ye terminal kurulumu (kullanıcı onayıyla, canlı)
- **Neden:** `wm_terminal` kullanıcısı ve `sp_WM_*` prosedürleri 2027'de yoktu; SEÇ listesi boş geliyordu.
- **Ne yapıldı:** `CREATE USER wm_terminal FOR LOGIN wm_terminal`, sonra sırayla `docs/mssql/05, 06, 07, 08, 09, 10` (05, 06'dan önce olmalı; 06 ona yetki veriyor).
- **Komut:** `sqlcmd -C -I -b -f 65001 -S <sunucu> -U <yönetici> -d SentezLive2027 -i docs/mssql/<dosya>.sql` (`-I` şart: QUOTED_IDENTIFIER açık olmalı)
- **Sonuç:** 10 prosedür, 36 izin. `wm_terminal` ile: 20 kullanıcı, atanmış açık siparişler (112: 12, 113: 8, 114: 31, 115: 200), depo listesi 01/03/04, stok sorgu çalışıyor.
- **Denenmedi:** 2027'de gerçek fatura, sayım ve toptan irsaliye. Fatura prosedürü yalnız olmayan siparişle çağrıldı (beklenen 51001 hatası). 2027'de hiç fatura yok; numara MOD2027/VME2027…000000001'den başlar.

### 3. Dağıtım
- `dagitim/WarehouseMobil-0.7.8.apk` (versionCode 26, imza aynı) FreeMDM'e yüklendi, 6 cihaza gönderildi. 07:47: T6 kuruldu, T2 cihazda onay bekliyor, T1/T3/T4/T5 çevrimdışı.

## Açık kalanlar / sonraki adım
- İlk 2027 faturasını terminalden kesip Sentez'de kontrol et.
- 2027'de sipariş kalemlerinde raf (UD_RAF1) boş, toplama listesinde raf hep 00 görünür. Stok da sayıma kadar 0.
- `wm_terminal` login'inin varsayılan veritabanı hâlâ SentezCore2026; uygulama veritabanını açıkça verdiği için çalışıyor.

### 4. 0.7.9 (08:18)
- **Neden:** Kullanıcı acil yeni sürüm istedi. 0.7.8'e göre kod değişikliği yok, yalnız sürüm numarası (versionCode 27).
- **Durum:** 0.7.8 altı cihazda da kuruluydu; 08:15'te Dep-8/9/10 SentezLive2027'de fatura kesiyordu (son VME2027000000045, MOD2027000000006). "İlk 2027 fatura numarası" sorusu kapandı, faturaların Sentez'deki kontrolü açık.
- **Paket:** `dagitim/WarehouseMobil-0.7.9.apk`, imza aynı, birim testleri geçti. FreeMDM'e yüklendi, 6 cihaza gönderildi.
- **Commit:** `fe9a43e`

### 5. 01 pazaryeri siparişlerinde e-fatura engeli (08:50, canlı SentezLive2027)
- **Belirti:** terminalde `00000004` için "Müşteri e-fatura mükellefi; faturayı ofis kesmeli" (51005). `00000003` de aynı engele takılıyordu.
- **Neden:** cariler (RecId 258, 259) CRS/GİB sorgusunda `efatura` çıkmış, `IsEInvoice=1` yazılmış.
- **Karar (kullanıcı):** 01'deki bu siparişler e-arşiv kesilecek; yalnız pazaryeri.
- **Ne yapıldı:** iki caride `IsEInvoice=2, EInvoiceScenario=0, EInvoiceAlias=NULL`.
- **Geri dönüş:** `UPDATE dbo.Erp_CurrentAccount SET IsEInvoice=1, EInvoiceScenario=1, EInvoiceAlias='urn:mail:118733defaultpk@luca.com.tr' WHERE RecId IN (258,259)`
