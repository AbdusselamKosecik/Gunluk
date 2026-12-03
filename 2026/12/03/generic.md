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
