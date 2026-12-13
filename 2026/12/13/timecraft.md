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

## Kararlar
- Ayrı proje kopyası (kullanıcı isteği). Ortak koddaki düzeltmeler iki depoya da işlenecek.

## Açık kalanlar / sonraki adım
- Canlı kurulum yapılmadı. Sıra: önce Washing sitesi (84 önerildi; ayrı JwtKey, ortak medya klasörüne Modify izni) ve tabletleri, sonra timecraft.
- APK'lar cihazda/emülatörde denenmedi.
