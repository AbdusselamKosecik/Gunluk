# IKManager — 2026-12-27

## Bağlam
İK avansları silemediğini bildirdi; kullanıcı "açıklama girip iptale çekebilir mi?" diye sordu.

## Yapılanlar

### 1. Avans / borç nedeni yazılarak iptal edilir
- **Neden (kök neden, canlı veritabanında salt okunur sorguyla doğrulandı):**
  - İptal ("Kapat") düğmesi yalnız `kalan > 0` iken çiziliyordu. 24.12 14:57'de Aralık **taslak** bordrosu hesaplanınca aktif 219 avansın hepsi kesilmiş sayıldı (kalan 0).
  - Sonuç: düğme hiçbirinde yok, varsayılan "Yalnız açık olanlar" listesi boş.
  - İkinci hata: listede arama / sıralama yapılınca satırlar yeniden çiziliyor, düğmenin tıklama işleyicisi kayboluyordu.
  - Eski iptal ucu neden istemiyor, taslak bordroyu da yeniden hesaplamıyordu.
- **Ne yapıldı:**
  - Göç 021: `dbo.Borc` tablosuna `IptalEden`, `IptalZamani`, `IptalNedeni`.
  - `BorcIsi.ListeAsync`: açık = iptal edilmemiş ve **kilitli** bordrolarda tamamı kesilmemiş. Yanıtta `Acik` ve `TaslakKesilen` var.
  - `BorcIsi.IptalAsync`: neden en az 3 karakter; Denetim'e kişiye bağlı yazılır; taslakta kesildiği dönemlerin bordrosu yalnız o kişi için yeniden hesaplanır. Hesap başarısız olursa iptal geçerli kalır, uyarı döner.
  - Tamamı kilitli bordroda kesilmişse reddedilir ("önce kilidi açın").
  - Ekran: "İptal et" düğmesi → neden penceresi; taslak kesintide "taslak" rozeti; iptal edilen satırda eden ve neden. Tıklama `#bl` kabına bağlandı.
  - Kişi kartında Bordrolar sekmesi her açılışta yeniden okunuyor.
- **Dokunulan dosyalar:** `db/tablolar/021_borc_iptal.sql`, `src/IKManager/Is/BorcIsi.cs`, `Api/HareketUclari.cs`, `Program.cs`, `wwwroot/js/hareket.js`, `wwwroot/js/personel.js`, `tests/IKManager.Tests/BorcIptalTests.cs`, `README.md`
- **Komutlar:**
  ```bash
  dotnet test tests/IKManager.Tests
  IK_LOCALDB=1 dotnet test tests/IKManager.Tests --filter "FullyQualifiedName~Localdb"   # boş LocalDB'de uçtan uca
  ```
- **Sonuç / doğrulama:** 160 test geçti; LocalDB senaryosu geçti (sonradan yalnız JS değişti). Uygulama LocalDB'ye bağlanıp tarayıcıda denendi: arama + sıralama → iptal → bordro düzeldi; nedensiz iptal reddedildi. Canlı veritabanına yazılmadı.
- **Commit:** `aa115a5`

### 2. Canlıya yükleme (kullanıcı onayıyla)
- **Sorun:** `10.250.1.1` ofis ağı dışından erişilemiyor. Aynı sunucuya (MODFEXSRV) Tailscale adresi `100.119.104.122` ile ulaşıldı; WinRM için TrustedHosts'ta olmadığından betik paylaşım + sc.exe yolunu kullandı.
- **Komutlar (ofis dışından yükleme):**
  ```powershell
  New-PSDrive -Name IKS -PSProvider FileSystem -Root '\\100.119.104.122\c$' -Credential (Import-Clixml "$env:USERPROFILE\srv02.cred")
  powershell -ExecutionPolicy Bypass -File deploy\guncelle.ps1 -Sunucu 100.119.104.122 -PublishYok   # paket hazırsa
  ```
- **Sonuç:** TAMAM. Önceki sürüm `C:\Server\_yedek\IKManager-20261227-0235`. Site 200, yeni ekran kodu yayında, göç 021 uygulandı (3 sütun), aktif 219 avansın 219'u iptal edilebilir. Canlıda deneme iptali yapılmadı.

## Kararlar
- Avans silinmez, nedeniyle iptal edilir (iz kalsın).
- `appsettings.Development.json` canlı veritabanına bağlı. Yerelde deneme için bağlantılar ortam değişkeniyle (`IKManager__BaglantiCumlesi` vb.) LocalDB'ye çevrildi.

## Açık kalanlar / sonraki adım
- Sicil 000065'e 24.12'de iki kez 2.000 avans girilmiş (Id 137 ve 138); mükerrerse İK iptal etmeli.
- Avans listesindeki arama sicil numarasını aramıyor, yalnız adı arıyor.
- Yerel LocalDB'de `IKTest_UI` deneme veritabanı kaldı; silinebilir.
