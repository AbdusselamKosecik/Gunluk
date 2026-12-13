# timecraft — 2026-12-13

## Bağlam
Talep: timecraft etütlerinde yalnız 1000'ler (dikim) gelsin; proje `timecraft_Washing` olarak kopyalansın, orada yalnız
5000'ler (yıkama) gelsin. Etüt tabloları ortak, projeler birbirinin kaydını silmesin. Başlangıçta katalog sabit 5000–5999'du.

## Yapılanlar

### 1. timecraft: seri kuralı
- **Neden:** iki proje aynı `UZM_ETUT_*` tablolarında çalışacak; kural iki kod tabanında aynı kalsın diye seri ayardan gelir.
- **Ne yapıldı:** `Etut/Domain/EtutScope.cs` (yeni), ayar `Etut:OperationSeries` (1000 | 5000).
  - İşlem listesi: dört haneli önek seride olmalı; yerel `UZM_ETUT_Operation` kodları da süzülür.
  - Etüt listesi ve YIKAMA ÇALIŞMA Excel'i süzülür. Kodsuz taslak iki projede de görünür, kodsuz arşiv yıkamanındır.
  - Başka serinin etüdünde düzenleme/iş akışı/medya silme/işaret/silme → `403 other_series`.
  - Yeni kayıt ve medya ekleme her seriye açık: tablet çevrimdışı arşivinde eski 5000'li kayıt olabilir.
  - YIKAMA ÇALIŞMA kartı ve uçları yalnız 5000 serisinde.
  - `AuthCookieName` ayarı: çerezler porta göre ayrılmadığı için ikinci site ayrı ad kullanır.
- **Dokunulan dosyalar:** `Etut/**`, `Controllers/Etut/EtutController.cs`, `Views/Etut/{Index,Details}.cshtml`, `Program.cs`, `appsettings.json`,
  `doc/ETUT_API.md`, `tests/TimeCraft.Tests/EtutScopeTests.cs`, `docs/superpowers/specs/2026-12-13-etut-seri-ayrimi-design.md`
- **Doğrulama:** `dotnet test tests/TimeCraft.Tests` → 101/101
- **Commit:** `1ed785d`

### 2. Tablet menüsü
- **Neden:** dikim serisinde 2.830 işlem var (yıkama ~434); menü bütün satırları birden çiziyordu.
- **Ne yapıldı:** `ui/common/Components.kt` `MenuItems`: 500'er satır + "Devamını göster (N satır daha)"; arama hepsinde çalışır.
- **Commit:** `cf914ec`

### 3. timecraft_Washing
- `git archive HEAD` (bin, obj, .vs, *.user hariç) → `X:\Gitlab\fredericTr\timecraft_Washing`, yeni geçmiş.
- Farklar: seri 5000; MediaRoot = `C:/inetpub/verimlilik/App_Data/etut-media` (timecraft ile ortak); çerez `.TimeCraftWashing.Auth`;
  yerel port 5178; menü "Yıkama Etütleri"; tablet `com.timecraft.etutwashing` / "Etüt Washing" / `:84`; `tools/Deploy-TimeCraftWashing.ps1`.
- **Doğrulama:** 101/101 test; tablet birim testleri geçti.
- **Commit:** `e901f8a` — https://gitlab.com/fredericTr/timecraft_Washing (özel)

### 4. Canlı veriyle salt okunur deneme (iki site yerelde)
- timecraft: 2.830 işlem (hepsi 1xxx), 2 etüt (kodsuz taslak). Washing: 434 işlem (hepsi 5xxx), 264 etüt.

### 5. APK
```bash
cd android && JAVA_HOME="/c/Program Files/Android/openjdk/jdk-21.0.8" ./gradlew :app:testDebugUnitTest :app:assembleDebug
```
- `X:\Gitlab\fredericTr\EtutVision-debug-20261213.apk`, `X:\Gitlab\fredericTr\EtutWashing-debug-20261213.apk`

### 6. Canlı kurulum: timecraft_Washing → http://192.168.3.228:84
- **Neden:** kullanıcı farklı portta yayın istedi. timecraft (81) sitesine dokunulmadı, hâlâ 11.12 sürümü (5000'ler) çalışıyor.
- **Paket:** `dotnet publish TimeCraft.csproj -c Release -r win-x64 --self-contained true -o X:/Gitlab/fredericTr/timecraft_Washing-publish`
  → `X:\Gitlab\fredericTr\TimeCraftWashing-iis-20261213.zip` (172 MB)
- **Erişim:** WinRM, `muftelif\UserNamePassword.txt` kimliği.
- **Adımlar:** zip → `C:\Deploy`; `C:\inetpub\verimlilik_washing`'e açıldı; rastgele JwtKey ile `appsettings.Production.json`;
  `New-WebAppPool` + `New-Website timeCraftWashing -Port 84` (No Managed Code); güvenlik duvarı gelen kuralı "84".
- **Doğrulama:** 81 ve 84 giriş 200, tokensız API 401; 84'te 434 işlem (hepsi 5xxx), 264 etüt, eski fotoğraf (#562) açıldı;
  medya klasöründe Everyone=FullControl (yazma izni var, yükleme ayrıca denenmedi).
- **Geri dönüş:** site + havuz `timeCraftWashing` kaldırılır, klasör silinir, "84" kuralı silinir. DB değişikliği yok.
- **Commit:** `aafa974` (README)

### 7. Canlı güncelleme: timecraft (81) → 1000 serisi (`cf914ec`)
- **Neden:** kullanıcı "beklemeden devam et" dedi; yıkama tabletlerinin geçmesi beklenmedi.
- **Ne yapıldı:** `dotnet publish` → `X:\Gitlab\fredericTr\timecraft-publish-20261213`; SHA256 karşılaştırmasında yalnız `TimeCraft.dll/.exe/.pdb` farklıydı
  (+ `appsettings.json`: sunucudaki korundu, seri varsayılanı kodda 1000). app_offline → havuz durdur → 3 dosya → başlat.
- **Doğrulama:** 81: giriş 200, 2.830 işlem (hepsi 1xxx), 2 kodsuz taslak. 84: 434 işlem (5xxx), 264 etüt.
- **Geri dönüş:** `C:\Deploy\TimeCraft-yedek-20261213-2147` içindeki dosyalar `C:\inetpub\verimlilik`'e kopyalanır, havuz `timeCraft` yeniden başlatılır.

### 8. "Etüt Sistemi – Yazılım Geliştirme İstekleri" (6 madde) — kod hazır, CANLIYA KURULMADI
- **Kullanıcı kararları:** onaylanan süre yalnız dikimde operasyon kartına (`Erp_Process.StandartTime` = `StandartTimeActual` =
  `StandartTimeInitial` 1. parça + `StandartTimeDistribution` 2. parça); yıkama rotaya yazmaya devam eder; demet payı işlem başına bir kez.
- **Neden kart:** dikim rotalarının 118.076/189.453 satırında StandartTime1 ≠ Actual; eski onay ikisini de ezerdi.
- **Yapılanlar:** dikimde kimyasal/üretim status yok, Beden (Erp_InventoryVariant) / SPI / kesme sistemi var; Tur düğmesi (iki uygulama);
  sağ + sol panel (panel başına 10 ölçüm) ve tek panel × çarpan; video adı; fotoğraf ölçü toplamı.
  Tasarım: `docs/superpowers/specs/2026-12-13-dikim-sure-istekleri-design.md`.
- **Bulunan ve düzeltilen eski hatalar:**
  - Web Operasyon Düzenle kaydetmiyordu (500: `FindAsync(long)`, anahtar int). GSD satırı silme/toplam da aynıydı.
    Operasyon **silme** aynı nedenle çalışmıyor; bilerek açılmadı.
  - Web'de başarı/hata mesajları yalnız ana sayfada çıkıyordu; `_AlertModal` `_Layout`'a taşındı.
  - `SentezLiveContext.OnConfiguring` canlı bağlantıyı sabit kullanıyordu: yerel ayar yok sayılıp canlıya bağlanılıyordu.
    Artık yalnız ayar yoksa. `Database.ps1 --force` yeniden üretirse bu koruma silinir, tekrar eklenmeli.
- **Olay:** yerel deneme sırasında bu sabit bağlantı yüzünden canlı `Meta_User` listesi (kullanıcı kodu + parola özeti) okunup oturum çıktısına düştü.
  Yazma olmadı (kart/rota/etüt değişikliği 0 doğrulandı). Çok sayıda kullanıcının parola özeti aynı = ortak parola.
- **Doğrulama:** iki projede 119/119; tablet testleri; LocalDB'de (eski şemadan yükseltme, betik iki kez) API + web + emülatör uçtan uca. Deneme DB'si silindi.
- **Commit:** timecraft `ced2b4a`, timecraft_Washing `8ea611e`
- **APK:** `X:\Gitlab\fredericTr\EtutVision-debug-20261213-v1.1.apk`, `EtutWashing-debug-20261213-v1.1.apk`
- **Kurulum sırası:** 1) `doc/sql/etut_schema.sql` (yalnız kolon ekler) 2) iki site 3) APK'lar.

## Kararlar
- Ayrı proje kopyası (kullanıcı isteği). Ortak koddaki düzeltmeler iki depoya da işlenecek.

## Açık kalanlar / sonraki adım
- Tabletler: yıkamaya Etüt Washing APK'sı (84), dikime yeni Etüt Vision APK'sı (81). Eski uygulamada bekleyen, sunucuda zaten var olan 5000'li etüdün düzenlemesi 81'de `other_series` ile reddedilir; kayıt tablette kalır, sunucu adresi 84 yapılıp yeniden gönderilir.
- APK'lar cihazda/emülatörde denenmedi.
