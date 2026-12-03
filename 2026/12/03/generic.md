# generic — 2026-12-03

## PDKS (ZKBioTime, 10.250.1.1:8088) kişi dışa aktarmada 500
- **Belirti:** Kişileri export → HTTP 500. `C:\ZKBioTime1\logging\biotime_default.log`: "Exception inside application … Login failed for user 'sa'" (channels auth → yeni DB bağlantısı). SQL ERRORLOG: "Password did not match", CLIENT 127.0.0.1.
- **Kök neden:** sa şifresi 01.12 ~12:55'te değiştirildi, attsite.ini güncellendi, servisler 12:58'de yeniden başladı. Ama 20.11'den kalan **yetim** BioTime süreçleri (runserver 127.0.0.1:7497 PID 7752/18176 + 5 celery worker; ebeveyn iclockservice artık yok) çalışmaya devam etti. 7497'yi eski süreç tuttuğu için yeni runserver bağlanamadı; web istekleri eski şifreyi bilen süreçten geçti → yeni bağlantı gereken işlemler 500.
- **Düzeltme (09:01 sunucu / 10:01 yerel):** `srv02.cred` ile DCOM CIM: 20.11 tarihli 7 BioTime python sürecine Terminate; `sc stop/start bio-server`. 7497 artık 03.12 10:01 başlayan PID 22928'de; 8088 → 302, /login/ → 200; restart sonrası ERRORLOG'da yeni sa hatası yok.
- **Not:** Sunucu saati yerelden 1 saat geri. IKManager appsettings.Production.json'da SentezBaglantiCumlesi ve ServisPlanlamaAdres hâlâ 192.168.0.2 (değiştirilmedi).
# generic — 2026-12-03

## Yapılanlar

### 1. 192.168.1.11 (MDSMLOGO1, RDS, Server 2016): Z:\EDefter.exe paylaşımdan çalışmıyor, yerel kopya çalışıyor
- **Erişim:** WinRM 5985. TrustedHosts'a 192.168.1.11 eklendi (UAC ile). Kimlik `hyperv04.cred` (administrator). Paylaşıma erişim için `192.168.1.4\administrator` ile `net use` (double hop).
- **Z:** = `\192.168.1.4\SentezCore` (sunucuda `C:\SentezCore`).
- **Event log (Application, .NET Runtime):**
  - EDefter.exe: "Failure processing application bundle. Bundle header version compatibility check failed. Header version: 1760090322.-1914497042" (anlamsız header = bozuk okuma).
  - LIVE.exe: aynı paylaşımdan `BadImageFormatException` (LiveCore, System.Windows.Forms). 14:03'ten beri sürekli.
- **Dosya sağlam:** EDefter.exe 232.678.745 B, sha256 `B967F23D…BC6E78`. Hem sunucuda hem 1.11'den taze okumada aynı.
- **Kök neden:** Bugün 10:54–11:42 arası Sentez güncellemesi paylaşımdaki exe/dll'leri (LIVE.exe, LiveService, PrintingManager, EDefter.exe 11:10, Vogue, V*Module…) **çalışırken** değiştirmiş. 1.11'de eski sürümle açık kalan süreçler (ör. LIVE.exe PID 7416 nil.kara, 09:48'den beri) yönlendiricinin (SMB client) önbelleğinde eski image section'ı tutuyor. Aynı makinede yeni başlatılan süreçler yeni boyut + eski sayfaların karışımını okuyor → bozuk header / BadImageFormat. Yerel kopya ayrı dosya olduğu için temiz.
- **Çözüm:** 1.11'de paylaşımdan çalışan tüm Sentez süreçleri (LIVE.exe, EDefter.exe vb.) kapanmalı; sonra yeniden açılınca düzelir. En kesini: tüm kullanıcılar çıkış + gerekirse sunucu yeniden başlatma.
- **Öneri:** Sentez güncellemesi mesai dışında ve kullanıcılar çıkmışken yapılmalı.
- **Uygulama (15:05–15:10):**
  - 1.4 kullanıcı tarafından 14:54'te yeniden başlatıldı. 1.11 başlamamıştı (açılış 08:57); EDefter 15:04–15:06'da yine bundle hatası verdi.
  - Kullanıcı isteğiyle 1.11'de paylaşımdan çalışan LIVE.exe (7416 nil.kara, 6096 yagmur.demir) ve EDefter.exe (10124) kapatıldı.
  - Ardından `Restart-Computer 192.168.1.11 -Force`. 1.11 açılış 15:10:01.
  - Açılıştan sonra (15:20 itibarıyla) .NET/Application Error kaydı yok. Kullanıcı tarafında EDefter'in Z:'den açılması doğrulanacak.

## Servis Planlama ve Selvedge: Sentez ile giriş yapılamıyor (16:50)
- **Sebep:** Sunucu IP değişikliğinden (192.168.0.2 → 10.250.1.1) sonra ayar dosyalarında eski IP kalmış. Selvedge log: SqlException `Error Number:53` (sunucu bulunamadı). ServisPlanlama `SentezBaglantiCumlesi` Data Source=192.168.0.2.
- **Düzeltme:** `C:\Server` altında 5 dosya, önce `.yedek-<tarih>` alındı. SQL bağlantıları `Server/Data Source=192.168.0.2` → `localhost` (SQL aynı makinede, IKManager gibi); URL'ler `http://192.168.0.2:` → `http://10.250.1.1:`.
  - ServisPlanlama/appsettings.Production.json (Sentez bağlantısı)
  - Selvedge-Modfex-Servis/appsettings.json + appsettings.Production.json (Selvedge DB, PublicBaseUrl)
  - SentezServis/appsettings.json (TabanAdres)
  - IKManager/appsettings.json (ServisPlanlamaAdres)
- Servisler yeniden başlatıldı: SentezSelvedge, SentezServis, ServisPlanlama, IKManager.
- **Doğrulama:** Geçersiz kullanıcıyla giriş: ServisPlanlama → 400 "Sentez kullanıcı kodu veya parolası hatalı", Selvedge → 401 "Invalid credentials" (DB'ye ulaşılıyor). Restart sonrası Selvedge logunda Error 53 yok.
- **Kalan:** FortiSyslog appsettings (app/ ve Servis/) hâlâ tcp:192.168.0.2 (CHANGE_ME kullanıcılı şablon gibi duruyor, dokunulmadı). nginx `mfr` → 192.168.0.62.

## PDKS cihaz saatleri kontrolü (15:58 Mısır)
- **Neden:** Kullanıcı cihaz saatlerinin doğru olup olmadığını sordu (beklenen 15:56 Mısır = 16:56 TR).
- **Cihaz listesi:** 10.250.1.1'de `sqlcmd -E -d zkbiotime` → `iclock_terminal`: Yuz1 SYZ8241400430 **10.250.1.30**, Yuz2 SYZ8241400429 **10.250.0.29**; ikisi state=1, last_activity birkaç saniye önce. (Aktif BioTime DB'si `zkbiotime`; `zkbiotime1` de var.)
- **Saat okuma:** Sunucuda PowerShell ile ham ZK protokolü (UDP ve TCP 4370): CMD_CONNECT 1000 → CMD_GET_TIME 201 → CMD_EXIT 1001. Paket başlığı `<HHHH cmd,checksum,session,reply>`; checksum pyzk gibi reply_id ile hesaplanıp reply_id+1 yazılır (ilk deneme reply=0 ile yapıldı, cihaz TCP'de hiç yanıt vermedi). TCP'de önek `50 50 82 7d` + uint32 uzunluk. Zaman çözümü: sn=v%60, dk, saat%24, gün%31+1, ay%12+1, yıl+2000.
- Connect 2005 (UNAUTH, comm key var gibi) döndü ama GET_TIME 2000 ile cevap verdi.
- **Sonuç:** Sunucu (Egypt Standard Time) 15:58:48; Yuz1 15:58:48, Yuz2 15:58:48–49 → fark 0 sn. Değişiklik yapılmadı.

## Kış saati sonrası PDKS kayıtlarında 1 saat kayma (inceleme, değişiklik yok)
- **Neden:** Kullanıcı kış saati geçişinden sonraki giriş/çıkış saatlerinin farklı olup olmadığını sordu.
- **Yöntem:** `zkbiotime.dbo.iclock_transaction` içinde `DATEDIFF(minute,punch_time,upload_time)` (punch_time = cihaz saati, upload_time = sunucunun kaydı aldığı an), cihaz × gün bazında gruplandı (20.10 → bugün).
- **Bulgu:**
  - 20.10–29.10: fark 0 dk, ilk okutma 07:0x–07:1x.
  - **30.10 – 01.12 sabah:** cihazlar **+1 saat ileri** (punch_time = upload_time + 60 dk). İlk okutmalar 08:0x–08:1x görünüyor. Mısır 29.10 gece yaz saatinden çıktı, cihazlar geri almadı.
  - Son kaymış kayıt: 01.12 08:35 (Yuz2) / 08:50 (Yuz1) sunucu saati; ilk düzelmiş kayıt 01.12 16:18 / 16:26. Yani cihaz saatleri 01.12 öğlen düzelmiş (taşıma günü).
  - 02.12 ve 03.12: fark 0, ilk okutma yine 07:0x.
  - Etkilenen: 14.327 kayıt / 370 kişi (net ±60 dk eşleşen). 31.10, 03–05.11, 23.11 ve 01.12'de ayrıca ~630 gecikmeli yüklenen kayıt var (fark 1–14 saat; cihazdan geç senkron), bunlar da aynı dönemde cihaz saatiyle yazıldığından +1 saat kaymış kabul edilmeli.
- **Öneri (onay bekliyor):** 30.10 00:00 – 01.12 ~09:50 (cihaz saati) arasındaki punch_time'lardan 1 saat düşmek + BioTime'da ilgili dönemi yeniden hesaplatmak (att_payload* tabloları). Den'e aktarım düzeltilmiş veriden yapılmalı.

## Kış saati kaymasının düzeltilmesi (punch_time −1 saat)
- **Neden:** Kullanıcı onayı: "30.10 – 01.12 sabah saatleri düzeltebilir misin yedek alıp".
- **Kesim aralığı (cihaz saati):** `punch_time >= '2026-10-30' AND punch_time < '2026-12-01 12:05'`.
  - 01.12'de son anlık +60 dk kayıt 09:50 (cihaz); 11:01/11:37/12:01 kayıtları 12:52'de toplu yüklendi (cihazlar yeni sunucuya bağlanıp saat aldı). Bunlar da eski saatle yazılmış sayıldı.
  - Cihaz saatiyle 12:01–16:18 arası kayıt yok. 16:18'den itibaren fark 0.
  - Aralıkta 2 cihaz dışında kaynak yok.
- **Yedek:**
  - `C:\Yedek\zkbiotime_kissaati_oncesi_20261203.bak` (COPY_ONLY, sıkıştırılmış, 467 MB).
  - Etkilenen satırlar ayrıca `zkbiotime.dbo.yedek_iclock_transaction_20261203` tablosuna kopyalandı (14.961 satır).
- **Ön kontrol:** UNIQUE (company_code, emp_code, punch_time) için çakışma = 0.
- **Komut (Windows auth, `sqlcmd -I` gerekli):**
  - Tablodaki filtered index yüzünden `QUOTED_IDENTIFIER` kapalıyken 1934 hatası alındı.
  ```sql
  SET QUOTED_IDENTIFIER ON; SET XACT_ABORT ON; BEGIN TRAN;
  UPDATE t SET t.punch_time=DATEADD(hour,-1,t.punch_time)
  FROM iclock_transaction t JOIN dbo.yedek_iclock_transaction_20261203 y ON y.id=t.id AND y.punch_time=t.punch_time;
  COMMIT;
  ```
- **Sonuç:**
  - 14.961 satır güncellendi; yedekle karşılaştırmada uyuşmayan 0.
  - Kasım günlerinde ilk okutma tekrar 07:0x–07:2x, mesai sonu 16:5x (kış saati öncesiyle aynı düzen).
  - upload_time değiştirilmedi (gerçek sunucu saati).
- **Hesaplama:** `att_payloadbase` / `att_payloadpunch` boş, BioTime'da yeniden hesaplanacak bir şey yok. `pdks-rapor` (pdks_gunluk, kod_raporu) doğrudan `iclock_transaction` okuyor → raporlar ve Den aktarımı artık düzeltilmiş saatleri alır.
- **Geri alma:**
  ```sql
  UPDATE t SET t.punch_time=y.punch_time FROM iclock_transaction t JOIN dbo.yedek_iclock_transaction_20261203 y ON y.id=t.id;
  ```

## Den giriş/çıkış dosyalarının tamamen sıfırlanması (16:15 sunucu)
- **Neden:** Kullanıcı Den'deki tüm giriş/çıkışların sıfırlanmasını istedi.
  - Uyarı yapıldı: ELTXX'te bugün 15:43'te girilmiş, saatleri doğru 13.999 Kasım girişi (351 kişi) vardı.
  - Kullanıcı "yine de sıfırla" dedi.
- **Durum öncesi (`C:\Dendata\Den\Per\Egp\12r\f01\2026`):**
  - ELTXX 1159 kayıt (281.637 B); GEN[0]=1160.
  - MODXX'te 352 ay bloğunda dolu ilk/son işaretçi (351 Kasım, 1 Aralık).
- **Sıfırlama tanımı:**
  - `ELTXX.MAS` → 0 bayt.
  - `GENXX.MAS` int32[0] → 1 (sonraki boş ELT kaydı); diğer 3 int32 (1,1,1) aynen bırakıldı.
  - `MODXX.MAS` → 354 kişi × 12 ay için blok+113..+120 (ilk/son ELT işaretçisi) → 0. Toplam 1.157 bayt değişti; başka alana dokunulmadı.
- **Uygulama:**
  - Dosyalar lokalde (scratchpad `den_sifir\in` → `out`) Python ile üretildi, `\100.119.104.122\C$\Windows\Temp\den_sifir`'e kopyalandı.
  - Sunucuda DCOM ile çalışan betik sırasıyla:
    1. Tüm `*XX.*` dosyalarını `C:\Yedek\Den_sifirlama_20261203_161547\` klasörüne yedekledi (12 dosya).
    2. ELT/MOD/GEN'in yedekteki SHA256'sını lokal analiz kopyasıyla karşılaştırdı (arada yazılmamış).
    3. Açık SMB handle'ı kontrol etti (yoktu).
    4. Dosyaları değiştirdi.
- **Doğrulama:** Sunucudaki yeni hash'ler lokal çıktıyla aynı (ELT e3b0c442…, MOD 0c3b1bba…, GEN 1b897ddd…).
- **Not:**
  - Den o sırada 10.250.10.80 (Yara.Ashraf) ve 10.250.10.59'da açıktı; bu oturumlar Den'i kapatıp yeniden açmalı.
  - `den_elt.py yaz` sıfırlanmış dosyada "zincir yok" diyerek durur. Yeni aktarım için ya Den'de kişi başı bir giriş yapılmalı ya da araç zinciri sıfırdan kuracak şekilde geliştirilmeli.
- **Geri alma:** Yedek klasöründeki ELTXX/MODXX/GENXX'i geri kopyalamak.

## PDKS eksik giriş/çıkış raporu (17:20)
- **Girdi:** `X:\Yazilim\Transaction_20261203161306_export.xlsx` (BioTime Transaction export; sütunlar Employee ID, First Name, Department, Date dd-mm-yyyy, Time, Punch State Check In/Out; 1516 okutma, 330 kişi, 01–03.12).
- **Kural:** kişi + gün bazında Check In ve Check Out ikisi de yoksa eksik. Giriş = ilk In, çıkış = son Out. Python/openpyxl tek seferlik betik (betik saklanmadı).
- **Çıktı:** `X:\Yazilim\Eksik_Giris_Cikis_20261203.xlsx`. Sayfalar: "Eksik (01-02.12)", "Bugün 03.12" (export 16:13'te, vardiya bitmemiş → çıkış yokları normal), "Özet".
- **Sonuç:** 01.12: 16 çıkış yok, 4 giriş yok; 02.12: 8 çıkış yok, 15 giriş yok; 03.12: 284 çıkış yok (beklenen), 0 giriş yok.
- **Tamamlama (17:25, yalnız Excel; PDKS'ye yazılmadı):** kullanıcı seçimi vardiya saati, yani eksik giriş 07:30, eksik çıkış 16:45. Kapsam 01–02.12: 24 çıkış + 19 giriş = 43 okutma. 03.12 dahil edilmedi (vardiya bitmemişti).
  - Rapordaki boş saatler sarı ile dolduruldu; yeni "Tamamlanan" sütunu eklendi.
  - `X:\Yazilim\Transaction_20261203161306_tamamlanmis.xlsx`: orijinal biçim, 1559 satır, eklenenler sarı ve Data Sources = "Tamamlandı".
- **Kasım export'u (17:35):** `Transaction_20261203162726_export.xlsx` (01–30.11, 14.497 okutma, 368 kişi; başlık 1. satırda, "Transaction" satırı yok).
  - Tekrar kullanılabilir betik `X:\Yazilim\eksik_tamamla.py <dosya> [--haric dd-mm-yyyy …]` (başlık satırını kendi bulur).
  - Sonuç: 422 eksik tamamlandı (341 çıkış, 81 giriş).
  - Çıktılar: `Eksik_Giris_Cikis_20261203162726.xlsx`, `Transaction_20261203162726_tamamlanmis.xlsx`.
  - 19.11'de 64 çıkış eksik: o gün 14:33'te BioTime kurulumu ZKBioTime → ZKBioTime1'e geçmiş (check_service logları), okutmalar kaybolmuş olabilir.
  - Cumartesi günleri (07, 21, 28.11) de 16:45 ile tamamlandı.
