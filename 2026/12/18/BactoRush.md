# BactoRush — 2026-12-18

## Bağlam
Boş repo (yalnızca docs + .gitignore). Hedef: kabuk ekranlar planının Görev 1'i, Unity projesi kurulumu.

## Yapılanlar

### 1. Unity projesi ve depo
- **Neden:** Sonraki 9 görev derlenen, testli bir proje üzerinde yürür.
- **Ne yapıldı:** 2D URP şablonu (`--template 2d`) geçici kardeş klasörde (`BactoRushTmp`) üretildi, içeriği repo köküne taşındı. productName `Bacto Rush`, companyName `Kosecik`, yalnızca Portrait, paket `com.kosecik.bactorush` (script eval ile). Newtonsoft-json 3.2.2 `package add` ile; TMP Essentials `TMP_PackageResourceImporter.ImportResources(true,false,false)` yansıma çağrısıyla. Beş asmdef (Core, UI, Editor, Tests.EditMode, Tests.PlayMode).
- **Yazı tipi:** Lilita One'da ğ Ğ ş Ş İ yok (test kırmızı oldu) → Paytone One (başlık) + Poppins Bold (gövde); `FontAssetBuilder.cs` ile dinamik TMP atlası, kaynak TTF atlasa referanslı (build'e girer).
- **Dokunulan dosyalar:** `Assets/Game/Art/Fonts/*`, `Assets/Game/Editor/FontAssetBuilder.cs`, `Assets/Tests/EditMode/SetupTests.cs`, asmdef'ler, `.gitignore`, `README.md`
- **Komutlar:**
  ```bash
  unity projects create BactoRushTmp --path "X:/GitHub/Abdusselam" --editor-version 6000.6.7f1 --template 2d --no-cloud --non-interactive
  unity command package add --name com.unity.nuget.newtonsoft-json --confirm true --wait true --project-path <proje>
  unity run <proje> -- -executeMethod BactoRush.Editor.FontAssetBuilder.Build
  unity test <proje> --mode EditMode   # Editor kapalı olmalı (unity close)
  gh repo create BactoRush --private --source . --push
  ```
- **Sonuç / doğrulama:** EditMode 2/2 geçti, PlayMode 0 test ile tamamlandı, git temiz, private repo oluştu.
- **Commit:** `301321a` — Unity projesi kurulumu: 2D URP, asmdef'ler, TMP dinamik yazi tipleri, SetupTests

## Kararlar
- Başlık yazı tipi Paytone One (Türkçe glifler tam, statik, OFL).
- `unity test` açık Editor'u reddeder; test öncesi `unity close`.

## Açık kalanlar / sonraki adım
- Şablon artıkları (Welcome, iet-framework, SampleScene) duruyor; Görev 2'den devam.

---

# Görev 2 — Çekirdek temel (dil, biçimler, config, kayıt)

## Yapılanlar

### 2. Core katmanı
- **Neden:** Görev 3 oyun kuralları bu imzaların üstüne kurulacak.
- **Ne yapıldı:** `ILocalizer/JsonLocalizer/LanguagePicker`, `CountdownFormat/DurationFormat/NumberFormat` (U+00A0 ayraç, 10 000 ve üstü), `GameConfig` (varsayılan değer yok; geçersiz JSON veya null dizi → `ArgumentException`), `PlayerState` (Newtonsoft, bozuk → null), `IClock/ISaveStore/PlayerPrefsSaveStore` (anahtar `bactorush.save.v1`). Core asmdef'e `overrideReferences` + `Newtonsoft.Json.dll` eklendi. En küçük `config.json`, `i18n/tr.json`, `en.json` (yalnız unit.* anahtarları).
- **Dokunulan dosyalar:** `Assets/Game/Core/*.cs`, `Assets/Game/Resources/**`, `Assets/Tests/EditMode/{Localization,Formats,Config,PlayerState}Tests.cs`
- **Komutlar:** `unity close <proje>` ; `unity test <proje> --mode EditMode`
- **Sonuç / doğrulama:** EditMode 20/20 geçti; PlayMode 0 test. Test-önce sırası uygulanmadı (kod ve test birlikte yazıldı).
- **Commit:** `03676cd` — Cekirdek temel: dil, bicimler, config, oyuncu kaydi ve testleri

## Açık kalanlar / sonraki adım
- Görev 3: oyun kuralları; config ve i18n içeriği sonraki görevlerde dolacak.

---

# Görev 3 — Çekirdek kurallar (GameSession, etkinlik takvimi, sahte servisler)

## Yapılanlar

### 3. Oyun kuralları
- **Neden:** UI görevleri bu API'yi birebir çağıracak; sayılar yalnız config'ten okunur.
- **Ne yapıldı:** Önce 31 test yazıldı (derleme hatasıyla RED), sonra `EventSchedule` (2026-01-01Z'den dönemler, dönem = süre+bekleme, ilk süre etkin), `GameSession` (can yenilenmesi, seviye, etkinlik, ekonomi, profil, ayar; her değişiklik `Changed` + kayıt), `FakeStoreService`, `FakeLeaderboardService`, `LeaderboardFormat`. Kararlar: `GetHearts()` sessiz normalleştirir (Changed/kayıt yok); saat geri giderse sayaç en fazla bir aralığa kırpılır; sahte oyuncular seviye >= 500, en üst 2500–2700, avatar 0..8; Country ayrı 300 kişilik liste; BeginLevel can harcamaz, yalnız `FinishLevel(false)`; oyuncu eşitlikte sahtelerin arkasına girer; kapanmış (bekleme) dönemde de aynı dönem numarası olduğundan toplanmamış basamak alınabilir.
- **Dokunulan dosyalar:** `Assets/Game/Core/{EventSchedule,GameSession,Services}.cs`, `Assets/Tests/EditMode/{Hearts,Level,Event,Economy,Leaderboard}Tests.cs`, `TestSupport.cs` (FakeClock, MemorySaveStore, TestConfig)
- **Komutlar:** `unity close ...; unity test X:/GitHub/Abdusselam/BactoRush --mode EditMode` (ve PlayMode)
- **Sonuç / doğrulama:** EditMode 60/60 geçti, PlayMode hatasız.
- **Commit:** `8f99926` — Cekirdek kurallar: GameSession, etkinlik takvimi, sahte magaza ve lider tablosu servisleri

## Açık kalanlar / sonraki adım
- UI görevleri bu API'yi kullanacak.
