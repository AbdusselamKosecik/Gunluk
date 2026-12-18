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

---

# Görev 4 — İçerik (config.json ve dil dosyaları)

## Bağlam
Görev 3 sonunda config ve i18n yalnız `unit.*` ve tek örnek kayıtlarla duruyordu. Ekran görevleri, sabit kimlikleri (`bundle_mega`, `outbreak`, `mutation_offer`, `speed`...) ve anahtarları bu dosyalardan okuyacak. Hedef: içeriği yazmak ve bunu testle kilitlemek.

## Yapılanlar

### 4. İçerik ve içerik testleri
- **Neden:** Ekranlar sabit kimliklere güvenir; yanlış id veya eksik anahtar çalışma zamanında değil, testte patlamalı.
- **Ne yapıldı:** Önce `ContentTests.cs` yazıldı (19 test, gerçek dosyaları `ConfigTests` gibi `File.ReadAllText` ile yükler). Kırmızı çalıştı: 13 içerik testi başarısız, 6'sı boş içerikte geçti. Sonra:
  - `config.json`: `heartRegenMinutes` 15 → 30 (diğer sayısal alanlar aynı). 6 ATP paketi (1000…100000 ATP, 29.99…599.99 TRY), 4 paket (`bundle_special/big/mega/legend`, yalnız `bundle_mega` popüler, fiyat ve kazanç artan), `offer_mutation` (kind offer), `remove_ads` (kind removeAds). Etkinlikler: `outbreak` (milestone, 96/0, 6 basamak), `mitosis` (milestone, 12/12, 4 basamak), `mutation_offer` (offer, 10/2, productId `offer_mutation`). Upgrade'ler: `speed`, `size`, `split`, `shield`; maxLevel 10, costGrowth 1.6–1.7, virusCost 1–3. Takma ad havuzları: 50 sıfat, 50 isim, ASCII, benzersiz (Jumpy, Tiny…; Phage, Spore…).
  - `tr.json` / `en.json`: her `product.*.title`, `event.*.title`, `upgrade.*.title/desc` anahtarı; `unit.*` korundu. Tema: "Besin Damlası"/"Nutrient Drop", "Salgın"/"Outbreak", "Kamçı"/"Flagella" vb. Türkçe harfler kontrol edildi.
- **Dokunulan dosyalar:** `Assets/Game/Resources/config.json`, `Assets/Game/Resources/i18n/tr.json`, `Assets/Game/Resources/i18n/en.json`, `Assets/Tests/EditMode/ContentTests.cs` (+ `.meta`)
- **Komutlar:**
  ```bash
  unity test X:/GitHub/Abdusselam/BactoRush --mode EditMode        # kırmızı: 13 başarısız
  python -c "import json,sys; json.load(open(sys.argv[1],encoding='utf-8'))" <dosya>
  unity test X:/GitHub/Abdusselam/BactoRush --mode EditMode        # yeşil: 79/79
  unity test X:/GitHub/Abdusselam/BactoRush --mode PlayMode -o test-results-play.xml   # 0 test, hatasız
  git add <dokunulan yollar> && git commit && git push origin main
  ```
- **Sonuç / doğrulama:** EditMode 79/79 geçti (önceki testler dahil); PlayMode 0 test, çıkış 0. JSON dosyaları geçerli, BOM yok.
- **Commit:** `1444c8c` — Icerik: config.json ve tr/en dil dosyalari (urunler, etkinlikler, upgrade'ler, takma adlar)

## Kararlar
- Ürün id'leri fiyat/ATP değerini taşımıyor: `atp_1000` … `atp_100000`. Başlıklarda rakam yok (rakamlar yalnız config'te).
- `mutation_offer` etkinliğinin `steps` alanı boş dizi (teklif etkinliğinde basamak yok).
- Testlerden 6'sı içerik boşken de geçebiliyor (ör. `BundlesHaveAtpVirusAndUnlimitedHearts`); bu yüzden kırmızı adımı "13 başarısız" ile kaydedildi.

## Açık kalanlar / sonraki adım
- Ekran görevleri (kabuk ekranlar) bu id'leri ve anahtarları kullanacak.
- Git uyarısı: çalışma kopyasında LF→CRLF uyarısı çıkıyor (`.gitattributes` / autocrlf); içeriğe etkisi yok, ayrıca incelenebilir.

### 3b. Görev 3 düzeltme turu 1
- **Neden:** "Dönem bitince toplanmamış ödüller yanar" = etkin pencere bitince; bekleme döneminde rozet gizli, hiçbir şey toplanamaz.
- **Ne yapıldı:** `GameSession.ClaimStep` pencere etkin değilse false; `GetClaimableCount` 0. Önce 2 test yazıldı (RED 79/81), sonra düzeltme (GREEN 81/81).
- **Dosyalar:** `Assets/Game/Core/GameSession.cs`, `Assets/Tests/EditMode/EventTests.cs`
- **Commit:** `14d7752`

### 5. Görsel temel ve kabuk (Görev 5)
- **Neden:** Tüm ekranların üzerine kurulacağı görsel dil (sprite'lar, tema, ortak bileşenler) ve gezinme kabuğu.
- **Ne yapıldı:** SDF ile kodla çizilen 32 sprite (`SpriteFactory`), petri kabı paleti (`Theme`: teal→mor zemin, lime/cyan/amber/coral yüzey + koyu alt dudak, mürekkep kontur), `App` (test için `ConfigureForTests`/`ResetForTests`), kayan 4 sayfa + kaydırma (`ShellController`), üst bar (avatar, can DOLU/geri sayım/∞, ATP, virüs, çark), alt menü (seçili sekme yükselir, adı görünür), popup yöneticisi (karartma + ölçekli giriş), 9 bakteri avatarı (3 şekil × 9 renk, nefes/kirpik/göz kırpma). `UiBuilder` sahneyi ve 4 yer tutucu ekranı koddan kurar; `ScreenshotTour` tr/en 1080×1920 çeker. Şablon artıkları silindi.
- **Dosyalar:** `Assets/Game/Editor/{SpriteFactory,UiBuilder,ScreenshotTour}.cs`, `Assets/Game/UI/**`, `Assets/Game/Scenes/Main.unity`, `Assets/Game/Prefabs/Screens/*`, `Assets/Tests/{EditMode/UiRulesTests,PlayMode/ShellSmokeTests}.cs`, `Screenshots/{tr,en}/1080x1920/*`
- **Komutlar:**
  ```bash
  unity run X:/GitHub/Abdusselam/BactoRush -- -executeMethod BactoRush.Editor.UiBuilder.RegenerateAll
  unity command script eval --project-path X:/GitHub/Abdusselam/BactoRush --caller plugin --skill unity-cli 'BactoRush.Editor.ScreenshotTour.CaptureAll()'
  unity test X:/GitHub/Abdusselam/BactoRush --mode EditMode   # 84/84
  unity test X:/GitHub/Abdusselam/BactoRush --mode PlayMode   # 4/4
  ```
- **Sonuç:** 3 görünüm turu (arka plan şeridi, taşan çark, ince kirpikler düzeltildi). Ayrıntı: `.superpowers/sdd/2026-12-18-kabuk-ekranlar/task-5-report.md`.
- **Commit:** `2eb732f`

### 5b. Görev 5 inceleme düzeltmeleri
- **Neden:** Görev 5 incelemesi beş kusur buldu (avatar her Changed'de yeniden kuruluyordu, geri sayım özyinelemesi, pencereler SafeArea dışında, tur durakları siliniyordu, lockAfterClick testi yoktu).
- **Ne yapıldı:** `BacteriaView.SetAvatar` aynı id'de erken döner; `CountdownLabel.SetTarget` onExpired'i hiç çağırmaz (süresi geçmişse sonraki Update'te bir kez); `PopupLayer` SafeArea altında, karartma 3000 px taşar; tur durakları bir kez `RegisterStops()`'tan kurulur; `UiBuilder.AddToBuildSettings` diğer sahneleri korur; `PopupManager.Show` bileşen eksikse açık hata verir.
- **Dokunulan dosyalar:** `Assets/Game/UI/Common/{BacteriaView,CountdownLabel}.cs`, `Assets/Game/UI/PopupManager.cs`, `Assets/Game/Editor/{UiBuilder,ScreenshotTour}.cs`, `Assets/Tests/PlayMode/ShellFixTests.cs`, `Assets/Tests/EditMode/UiRulesTests.cs`
- **Sonuç:** RED: avatar ve geri sayım testleri kırmızı; GREEN: EditMode 85/85, PlayMode 8/8.
- **Commit:** `ae87599` — Gorev 5 inceleme duzeltmeleri

### 6. Ana Sayfa ve seviye akışı (Görev 6)
- **Neden:** Oyunun yüzü olan Ana Sayfa ve başlat → oyun → sonuç akışı.
- **Ne yapıldı:** Petri kabı (cam kenar, agar, yüzen besinler, parıltı, seviyeyle büyüyen bakteri), etkinlik rozetleri (aktif pencereler + reklamsız, geri sayım, bildirim sayısı, süre bitince gizlenir), zorluğa göre renkli büyük başlat butonu; LevelStartPopup (can yoksa Oyna kapalı + geri sayım + Mağaza), ResultPopup; Gameplay sahnesi additive yüklenir, kabuk tuvali gizlenir. `LevelFlow` (statik) BeginLevel/FinishLevel'ı tek kez çağırır; oynanış yalnız `GameplayLauncher.Current/Finish` görür. Rozet tıklamaları `HomeScreen.RouteBadge` → `BadgeClicked(kind, def)`.
- **Dokunulan dosyalar:** `Assets/Game/UI/{Home,Popups,Gameplay}/*.cs`, `Assets/Game/Editor/Builders/*.cs`, `SpriteFactory.cs` (13 yeni sprite), `Theme.cs`, `App.cs`, tr/en json, `Gameplay.unity`, prefab'lar, `Assets/Tests/PlayMode/HomeFlowTests.cs`, `.gitignore`
- **Komutlar:**
  ```bash
  unity run X:/GitHub/Abdusselam/BactoRush -- -executeMethod BactoRush.Editor.UiBuilder.RegenerateAll
  unity command script eval --project-path X:/GitHub/Abdusselam/BactoRush --caller plugin --skill unity-cli 'BactoRush.Editor.ScreenshotTour.CaptureAll()'
  unity test X:/GitHub/Abdusselam/BactoRush --mode EditMode
  unity test X:/GitHub/Abdusselam/BactoRush --mode PlayMode -o test-results-play.xml
  ```
- **Sonuç / doğrulama:** RED 8/8 (UI kurulmadan), GREEN EditMode 86/86, PlayMode 16/16. Ekran görüntüleri 01–09 (tr+en), iki bakış turu (cam kenar, kart boşlukları, rozet genişliği düzeltildi).
- **Dikkat:** `.gitignore`'daki `Build*/` `Editor/Builders` klasörünü yutuyordu; köke sabitlendi.
- **Commit:** `a1b0af6` — Ana Sayfa ve seviye akisi

### 7. Mağaza ve satın alma pencereleri (Görev 7) + Görev 6 inceleme düzeltmeleri
- **Neden:** Mağaza sekmesi yer tutucuydu; sahte satın alma akışı (onay → bakiye), süreli teklif ve reklamsız gerekiyordu. İnceleme: çift dokunuşta aynı pencere üst üste açılıyordu.
- **Ne yapıldı:** `StoreScreen` (test modu şeridi, kayan liste: 4 paket kartı + 6 ATP satırı, config sırası), `BundleCard`/`AtpPackRow`/`RewardChip` (ATP, virüs, sınırsız can süresi kutusu; `Bind(RewardKind, amount)`, `BindAll`), `NestedScrollRect` (dikey kaydır, yatay sürükleme sekme geçişine gider), `PurchaseConfirmPopup.Bind(product, onDone)`, `OfferPopup.Bind(EventDef)` (geri sayım, süre bitince kendini kapatır), `RemoveAdsPopup`, `ToastView` ("Hesabına eklendi"). `HomeScreen.RouteBadge` teklif ve reklamsız rozetlerini bağlar. Yeni sprite'lar: `coins_0..5` (paketle büyüyen bozuk para yığını), `icon_heart_inf`, `icon_check`. Düzeltmeler: `PopupManager.Show<T>` aynı tür açıksa onu döndürür; `LevelFlow.OnFinished` önce `CloseAll`; `GameplayLauncher.Launch` sahne yüklenemezse false döner, `GameSession.AbandonLevel` ile seviye cezasız bırakılır.
- **Dokunulan dosyalar:** `Assets/Game/UI/{Store,Popups,Common}/*.cs`, `Assets/Game/Editor/Builders/{Store,PurchaseConfirm,Offer,RemoveAds}*Builder.cs`, `RewardChipBuilder.cs`, `ToastBuilder.cs`, `SpriteFactory.cs`, `ScreenshotTour.cs` (5 yeni durak, TourClock), `PopupManager.cs`, `LevelFlow.cs`, `GameplayLauncher.cs`, `GameSession.cs`, tr/en json, `Assets/Tests/PlayMode/{StoreTests,HomeFlowTests}.cs`
- **Komutlar:** Görev 6 ile aynı (`RegenerateAll`, `CaptureAll`, `unity test` EditMode/PlayMode).
- **Sonuç / doğrulama:** EditMode ve PlayMode hatasız; 9 mağaza testi + 2 yeni Home testi (RED görüldü: değişiklikler geri alınınca ikisi de düştü). Ekran görüntüleri 10–14 (tr+en); bakış turunda ATP tutarı/bozuk para çakışması, reklamsız satır boşlukları ve sonsuz-kalp simgesi düzeltildi.
- **Kararlar:** Teklif ve reklamsız da onay penceresinden geçer (tek satın alma yolu). "Eklendi" geri bildirimi sahne düzeyinde toast.
- **Commit:** `85ae8ed` — Gorev 6 inceleme duzeltmeleri; `76da2fd` — Magaza

### 8. Sıralama ve Lab (Görev 8)
- **Neden:** Son iki sekme yer tutucuydu. Sıralamada 1000+ satırlık listenin bellek/akıcılık sorunu çözülmeliydi (geri dönüşümlü liste); Lab'da config'teki 4 geliştirme oynanabilir olmalıydı.
- **Ne yapıldı:**
  - `RecyclingList` (`Bind(count, bindRow)`, `Rebind()`, `ScrollToIndex`, `RowObjectCount`, `VisibleRows`): içerik yüksekliği tam liste kadar, satır nesnesi = görünür satır + tampon (en çok 20); satır i hep `i % havuz` yuvasında, kaydırınca sadece giren satır yeniden bağlanır. `SegmentedControl` (`Selected`, `Changed`, `Select(index, notify, instant)`; kayan cyan tutamaç).
  - `LeaderboardScreen`: Arkadaşlar/Oyuncular, Oyuncular altında Dünya/Türkiye; `LeaderboardRow` (madalya 1–3, avatar `BacteriaView` animasyonsuz, ad, "Seviye" başlığı altında seviye); oyuncunun lime satırı listenin altında sabit (Arkadaşlar'da gizli, tek satır zaten listede); Arkadaşlar'da davet düğmesi = "Yakında" toast'ı. Sekme açılınca ve `Session.Changed`'de yenilenir.
  - `LabScreen` + `UpgradeCard`: başlık + virüs bakiyesi, 4 kart (simge, ad, açıklama, `maxLevel` kadar nokta, ATP+virüs maliyetli düğme; yetmezse gri/devre dışı, son seviyede "MAKS"), başarılı yükseltmede nokta "pop" animasyonu.
  - Sprite'lar (`SpriteFactory`): `medal_1..3`, `icon_up_speed/size/split/shield`, `dot_on/off`. Genel yedek simge `icon_star`. `WidgetKit.TitleBanner` ve `WidgetKit.Segmented` eklendi. `UiBuilder`'daki yer tutucu ekran kodu silindi (artık dört sekme de gerçek).
  - 12 yeni anahtar (tr+en): `leaderboard.*`, `common.comingSoon`, `lab.*`.
- **Dokunulan dosyalar:** `Assets/Game/UI/{Leaderboard,Lab}/*.cs`, `Assets/Game/Editor/Builders/{LeaderboardScreen,LabScreen}Builder.cs`, `WidgetKit.cs`, `SpriteFactory.cs`, `UiBuilder.cs`, `ScreenshotTour.cs`, `i18n/{tr,en}.json`, `Assets/Tests/PlayMode/{LeaderboardTests,LabTests}.cs`
- **Komutlar:**
  ```bash
  unity run X:/GitHub/Abdusselam/BactoRush -- -executeMethod BactoRush.Editor.UiBuilder.RegenerateAll
  unity test X:/GitHub/Abdusselam/BactoRush --mode PlayMode -o test-results-play.xml
  unity test X:/GitHub/Abdusselam/BactoRush --mode EditMode
  unity open ...; unity command script eval ... 'BactoRush.Editor.ScreenshotTour.CaptureAll()'
  ```
- **Sonuç / doğrulama:** EditMode 86/86, PlayMode 38/38 (11 yeni). Turda 4 yeni durak (15–18) + 03/04 artık gerçek ekranlar; 1080x2400'de de taşma yok (geçici çekim, commit edilmedi). Bakış turunda: `Select(instant)` bildirim atmıyordu (Arkadaşlar durağı Dünya listesini gösteriyordu) → düzeltildi; "1000+" kenara yapışıyordu; liste alt kenarı sabit satıra çok yakındı; Lab maliyet satırında ATP simgesi rakama biniyordu; başlık altı boşluk.
- **Kararlar:** Satır avatarları animasyonsuz (geri dönüşümde yeniden kurulum ucuz kalsın); `FakeLeaderboardService` önbelleği gerekmedi (satır başına tek `GetEntry`, ~1000 adımlık tarama). Tour'da `ResetTourEconomy` ile her dil turu yeni oyuncu ekonomisinden başlar.
- **Commit:** `9796cb3` — Siralama ve Lab

## Görev 9 — Ayarlar, Dil, Profil, Etkinlik pencereleri

### Bağlam
Kabuğun son üç penceresi eksikti: üst çubuktaki avatar/çark düğmeleri ve Ana Sayfa etkinlik rozeti henüz bir şey açmıyordu.

### Yapılanlar
- **Ne:** `SettingsPopup` (ses/müzik/titreşim anahtarları `Session.SetSettings`, Destek -> "Yakında" toast, Dil satırı -> `LanguagePopup`, Bilgi paneli `Application.productName`/`version`), `LanguagePopup`+`LanguageRow` (her dil kendi adıyla, `App.I.SetLanguage`), `ProfilePopup` (TMP giriş alanı 16 sınır, 3x3 avatar, Kaydet yalnız geçerli ad 3-16 ve değişiklik varsa), `MilestoneEventPopup`+`MilestoneStepRow` (ilerleme çubuğu, `RewardChip`, Topla/kilit/tik, süre bitince kapanır).
- **Neden:** kabuk ekranlarını tamamlamak; dil değişince açık her şey anında güncellensin.
- **Dosyalar:** `Assets/Game/UI/Popups/*`, `Assets/Game/Editor/Builders/{Settings,Language,Profile,MilestoneEvent}PopupBuilder.cs`, `WidgetKit.ProgressBarWidget`, `SpriteFactory` (8 simge + `frame`), `TopBar.cs`, `HomeScreen.cs`, `CountdownLabel.cs` (LanguageChanged'de yeniden yazar), `tr/en.json` (18 anahtar), `ScreenshotTour.cs` (4 durak), `Assets/Tests/PlayMode/PopupTests.cs`.
- **Komutlar:**
  ```bash
  unity run . -- -executeMethod BactoRush.Editor.UiBuilder.RegenerateAll
  unity test . --mode EditMode ; unity test . --mode PlayMode
  unity command script eval ... 'BactoRush.Editor.ScreenshotTour.CaptureAll()'
  ```
- **Sonuç:** EditMode 86/86, PlayMode 48/48. Görsel turlar: ilerleme çubuğu rayı koyulaştırıldı, dil penceresi 640->540.
- **Commit:** `2c93a27`

### Kararlar
- Turda durum doğrudan bellek içi oturumda hazırlandı (seviye ilerlemesi ekran görüntülerini bozmasın diye); `ResetTourEconomy` etkinlik/ayar/ad-avatar sıfırlar.
- `TMP_InputField.text` kodla atanınca 16 sınırını uygulamıyor; 17+ karakter için Kaydet kapalı.

### Açık kalanlar
- Gerçek cihazda klavyeyle yazma denenmedi.

## Görev 10 — Stres turu, iki dil × iki oran, son cila

### Bağlam
Son görev: her ekranın iki dilde, 1080×1920 ve 1080×2400'de, uç değerlerle (ad `WWWWWWWWWWWWWWWW`, ATP 9 999 999, seviye 2565, virüs 999) taşmadığını kanıtlamak ve cilalamak; README.

### Yapılanlar
- **Ne:** Tur durakları `Assets/Game/UI/Dev/ShellTour.cs`'e taşındı (yalnız Editor; PlayMode testleri Editor derlemesini göremediği için). Her dil geçişi ilk geçişin oyuncu anlık görüntüsünden başlar; `Stress` bayrağı her duraktan önce/sonra uç değerleri basar. 1080×2400'de `SafeArea.Simulated` ile çentik (110 px) ve ev çubuğu (60 px) taklit edilir. `ScreenshotTour.CaptureAll()` → tr/en × 2 oran + `Screenshots/stress/<WxH>` (132 PNG, ~3 dk). `StressTests` (4 test, her biri 22 durak): görünür her `TMP_Text` için `isTextOverflowing == false` ve metin Canvas içinde.
- **Neden:** taşma/kesilme/çentik kanıtı; tr ve en aynı durumu göstersin.
- **RED:** ilk koşuda yanlış pozitifler (yan sayfalar ekran dışında; mağaza kartı viewport dışında) → test görünürlük ve tüm kırpıcı ataları hesaba katacak şekilde düzeltildi. Gerçek taşma çıkmadı (auto-size); sorunlar gözle bulundu.
- **Düzeltmeler:** üst çubuk ATP alanı genişledi (9 999 999 okunur); Ayarlar Dil satırında etiket/değer çakışması; profil ad alanı 16 W sığdırır (52→40 pt); sonsuz can simgesi büyüdü (`InfinityBold`); mağaza/lab/sıralama durakları varsayılan durumda açılır. Reklamsız metinleri ve `upgrade.size.desc` yeniden yazıldı, `store.confirm.price` silindi, satın alma başarısızsa `store.failed` bildirimi; `RewardChip.OnDestroy`; builder yer tutucu metinleri "—"; `GameSession.MinNameLength/MaxNameLength`.
- **Mantık hatası:** `outbreak` bekleme süresi 0 olduğu için pencere biter bitmez yeni döngü aktif oluyordu; süresi bitmiş Topla tıklaması pencereyi kapatmıyordu. Popup açıldığı döngüyü hatırlar, döngü değişince kapanır (test: `Milestone_ClaimAfterWindowEnd_GrantsNothing_AndCloses`).
- **Dosyalar:** `Assets/Game/UI/Dev/ShellTour.cs`, `Assets/Tests/PlayMode/StressTests.cs`, `ScreenshotTour.cs`, `UiBuilder.cs`, `SpriteFactory.cs`, `Builders/*.cs`, `SafeArea.cs`, `App.cs`, `MilestoneEventPopup.cs`, `ProfilePopup.cs`, `PurchaseConfirmPopup.cs`, `RewardChip.cs`, `GameSession.cs`, `tr/en.json`, `README.md`, tüm ekran görüntüleri.
- **Komutlar:**
  ```bash
  unity run X:/GitHub/Abdusselam/BactoRush -- -executeMethod BactoRush.Editor.UiBuilder.RegenerateAll
  unity test X:/GitHub/Abdusselam/BactoRush --mode PlayMode --filter StressTests
  unity command script eval --project-path X:/GitHub/Abdusselam/BactoRush 'BactoRush.Editor.ScreenshotTour.CaptureAll()'
  unity test X:/GitHub/Abdusselam/BactoRush --mode EditMode ; ... --mode PlayMode
  ```
- **Sonuç:** EditMode 86/86, PlayMode 54/54 (3 tam koşudan birinde eski `Settings_Language_...` testi zamanlama yüzünden bir kez düştü).
- **Commit:** `b8446d8` — Stres turu ve son cila

### Açık kalanlar
- 1080×2400'de pencereler 1920 boyutunda kalıyor (boşluklu); Lab kart açıklamaları ve sıralamadaki uzun ad küçük punto.
- Animasyonlar cihazda gözle denenmedi; `Settings_Language_...` testi sabit bekleme yerine "kapanana dek bekle" olmalı.

## Son inceleme düzeltme turu (F1–F6, T1–T3, M1–M4)

### Bağlam
`b8446d8` üzerinde bütün dal incelemesi ve Görev 10 incelemesinden tek bir bulgu listesi çıktı
(`.superpowers/sdd/2026-12-18-kabuk-ekranlar/final-fix-findings.md`). Hepsi tek geçişte düzeltildi.
Tam rapor: `.superpowers/sdd/2026-12-18-kabuk-ekranlar/final-fix-report.md`.

### Yapılanlar
- **F1 yarım seviye = kayıp:** `PlayerState.levelInProgress`; `BeginLevel` işaretleyip hemen kaydeder, `FinishLevel`/`AbandonLevel` temizler; işaretli kayıtla açılan `GameSession` kayıp kuralını (`ApplyLoss`: sınırsız can yoksa bir can) uygular, işareti silip kaydeder. **Neden:** uygulamayı kapatmak cezasız kaçıştı.
- **F5 bozuk kayıt:** `FromJsonOrNull` her istisnada null; `Sanitise(maxHearts)` null öğeleri atar, sayıları sınırlar (seviye ≥1, ATP/virüs ≥0, can 0..max, avatar 0..8, zamanlar ≥0).
- **F3 / F2 dil:** varsayılan ad `profile.defaultName` + 4 rakam (`NewPlayer(config, prefix)`, `GameSession(..., prefix)`); her dil dosyası `lang.self` ve `lang.system` taşır, `lang.tr/lang.en` silindi; `ILocalizer.TFor(dil, anahtar)` (adı `T(dil, anahtar)` değil: `T(key, tekArg)` çağrılarını yutardı); `LanguagePicker`: kayıtlı → `lang.system` eşleşmesi → en → ilk. App önce dili, sonra oturumu kurar. README "Yeni dil ekleme" = tek dosya.
- **F6 derlemeler:** `Assets/Game/GameplayApi` (`BactoRush.Gameplay.Api`, yalnız Core) içinde `GameplayLauncher` (`Entered`/`Left` olayları; App dinler); `Assets/Game/Gameplay` (`BactoRush.Gameplay`) içinde yer tutucu. Dosyalar `.meta` ile `git mv`. `LevelRequest.Upgrades` kopya. Sahne kurucu `BactoRush.Editor`'da kaldı (döngü olmasın diye).
- **F4 geri tuşu:** `App.Update` → `Keyboard.current.escapeKey` → `App.HandleBack()`: en üstteki pencere, yoksa Ana Sayfa, Ana Sayfa'da ve oyunda hiçbir şey.
- **M1–M4, T3:** biçim hatasında ham metin; süresi biten teklif onay penceresini de kapatır ve `Buy` yeniden denetler; 60 fps + vSync 0; üst çubukta "—"; `SafeArea.Simulated` yalnız Editor'de, `ConfigureForTests/ResetForTests` `UNITY_EDITOR || UNITY_INCLUDE_TESTS` içinde.
- **T2:** `Tests/PlayMode/Wait.cs` (`Wait.Until(koşul, açıklama, 10 s)`); sabit beklemeler kaldırıldı.
- **T1:** stres denetimi: durak başına ≥3 metin, öz-testler (taşma, ekran dışı, küçük yazı, uzun ad), park sekmeleri `ShellController.IsOnParkedPage` ile atlanır, maske yalnız kaydırma listesinde mazeret, input taşması, ≥20 px, 2400'de SafeArea. Gerçek yerleşim sorunu çıkmadı; tur yeniden çekildi.
- **Dokunulan dosyalar:** `Assets/Game/Core/{PlayerState,GameSession,Localization,Services}.cs`, `Assets/Game/UI/{App,Popup,PopupManager,ShellController}.cs`, `UI/Common/{LocalizedText,SafeArea}.cs`, `UI/Popups/{LanguageRow,SettingsPopup,OfferPopup,PurchaseConfirmPopup}.cs`, `GameplayApi/*`, `Gameplay/*`, asmdef'ler, `Editor/UiBuilder.cs`, `Builders/{Language,Settings}PopupBuilder.cs`, `i18n/*.json`, testler, yeniden üretilen prefab/sahneler, `Screenshots/**`, `README.md`.
- **Komutlar:**
  ```bash
  unity run X:/GitHub/Abdusselam/BactoRush -- -executeMethod BactoRush.Editor.UiBuilder.BuildUI
  unity test X:/GitHub/Abdusselam/BactoRush --mode EditMode
  unity test X:/GitHub/Abdusselam/BactoRush --mode PlayMode -o test-results-play.xml
  unity open ... ; unity command script eval ... 'BactoRush.Editor.ScreenshotTour.CaptureAll()' ; unity close ...
  ```
- **Sonuç:** EditMode 103/103; PlayMode üç ardışık koşu 63/63, 63/63, 63/63 (ilk dizide bir koşu Unity açılışta çöktüğü için dizi yeniden koşuldu).
- **Commit:** `967d394` — kod düzeltmeleri; `c359ae3` — stres testi ve ekran görüntüleri.

### Kararlar
- `TFor` adı; sahne kurucu Editor derlemesinde; F1 işaretini kaydetmek `Changed` olayı tetiklemez.

### Açık kalanlar
- Kapsamlı yeniden inceleme (tek tur) bekleniyor. Unity bir kez test başlangıcında (render pipeline InitializeOnLoad) çöktü; testlerle ilgisiz.

## Genel özet — işin başı, yöntem ve kararlar (kontrolcü oturumu)

### Bağlam
- **İstek:** "standart mobil oyun ekranları": mağaza, ana sayfa, süreli etkinlikler ("şu kadar kaldı"),
  seviye gösterimi ve başlatma, sıralama. Örnekler `X:\GitHub\Abdusselam\New folder` içindeki 14 ekran
  görüntüsü (başka bir oyuna ait); birebir değil, aynı işlevde ve göze hoş olması istendi.
- Elde oyun yoktu; fikir: bakteri oyunu (besine yerleştir, virüsle geliştir, büyüt, çoğalt, seviye geç).
- Sonradan eklenen istekler: Unity ile yapılması, İngilizce bir oyun adı, çoklu dil, işin ajanlara
  dağıtılması ("opus, sonnet, haiku kim ne yaparsa; sen sadece kontrol et").

### Yöntem (yeniden yapmak için)
1. Örnek ekranlar incelendi, işlevler çıkarıldı (alt menü, üst bar, rozetler, başlat butonu, paketler,
   sıralama, pencereler).
2. Tasarım yazıldı: `BactoRush/docs/superpowers/specs/2026-12-18-kabuk-ekranlar-design.md`.
   Bağımsız bir ajan "bununla plan yapılabilir mi" diye okudu; açıkları (rozet-pencere eşlemesi, oynanış
   sözleşmesi, geliştirme malzemesi, etkinlik takvimi, reklam) tasarıma işlendi.
3. Plan yazıldı: `BactoRush/docs/superpowers/plans/2026-12-18-kabuk-ekranlar.md` — 10 görev, her birinde
   dosyalar, arayüz imzaları ve test adları.
4. Her görev ayrı bir ajana verildi; bitince başka bir ajan inceledi; bulgular düzelttirildi. Kontrolcü
   her görsel görevden sonra ekran görüntülerine baktı. En sonda tüm kod tabanı Opus'a inceletildi, tek
   bir düzeltme turu yapıldı ve o da yeniden incelendi.

| # | Görev | Model | Commit |
|---|---|---|---|
| 1 | Proje kurulumu ve depo | Sonnet | `301321a` |
| 2 | Çekirdek temel: dil, biçimler, config, kayıt | Sonnet | `03676cd` |
| 3 | Çekirdek kurallar: GameSession, sahte servisler | Sonnet | `8f99926`, `14d7752` |
| 4 | İçerik: config.json ve dil dosyaları | Haiku | `1444c8c` |
| 5 | Görsel temel ve kabuk | Opus | `2eb732f`, `ae87599` |
| 6 | Ana Sayfa, başlat, oynanış yer tutucu, sonuç | Opus | `a1b0af6`, `85ae8ed` |
| 7 | Mağaza, satın alma onayı, teklif, reklamsız | Sonnet | `76da2fd` |
| 8 | Sıralama ve Lab | Sonnet | `9796cb3` |
| 9 | Ayarlar (dil), Profil, Etkinlik penceresi | Sonnet | `2c93a27` |
| 10 | Stres turu, iki dil × iki oran, cila | Opus | `b8446d8` |
| — | Son inceleme düzeltmeleri | Opus | `967d394`, `c359ae3` |
| — | Görsel kurallar notu | kontrolcü | `6d47c91` |

İncelemeler Sonnet (görev incelemeleri), Haiku (küçük düzeltme incelemesi) ve Opus (genel inceleme) ile yapıldı.

### Kararlar
- **Motor:** Unity 6000.6.7f1, 2D URP, dikey. Önerim önce web prototipiydi; kullanıcı Unity'yi seçti.
- **Arayüz:** uGUI + TextMeshPro (Unity rehberi yeni mobil oyun için bunu öneriyor).
- **Ad:** "Bacto Rush" (çalışma adı; yalnızca `productName` içinde durur). Mağazaya çıkmadan marka
  çakışması ayrıca kontrol edilmeli.
- **Veri:** sayılar `Assets/Game/Resources/config.json`, metinler `Resources/i18n/tr.json` ve `en.json`.
  Yeni dil = tek dosya (`lang.self`, `lang.system` anahtarları dahil).
- **Görseller:** dış dosya yok; her şey `SpriteFactory` ile koddan üretiliyor. Yazı tipleri Paytone One
  (başlık; Lilita One'da ğ, ş, İ eksikti) ve Poppins Bold (gövde), OFL.
- **Para birimi ATP, ikinci kaynak virüs** (Lab'da harcanır). Zorluk: 10'un katı Zor, 5'in katı Normal.
- **Etkinlikler** sabit bir başlangıca göre tekrar eden dönemlerde; etkin süre bitince toplanmamış ödül yanar.
- **Reklam yok**; "Reklamsız" yalnızca bir bayrak saklar. Satın alma sahtedir ve ekranda "test modu" yazar.
- **Oynanış sınırı:** `BactoRush.Gameplay.Api` derlemesindeki `GameplayLauncher`; gerçek oyun yalnızca
  `Gameplay.unity` içeriğini değiştirir ve `Finish(kazandı)` çağırır.
- **Son incelemeden gelen kural kararları:** başlanıp bitirilmeyen seviye sonraki açılışta kayıp sayılır;
  Android geri tuşu pencereyi kapatır, pencere yoksa Ana Sayfa'ya döner, Ana Sayfa'da bir şey yapmaz;
  varsayılan oyuncu adı dil dosyasından ("Oyuncu1234").
- **Süreç kararları:** yeni ve boş depo olduğu için doğrudan `main`; inceleme N ile uygulama N+1 aynı
  anda yürütüldü, düzeltmeler iki ajan aynı anda yazmasın diye sıraya kondu.

### Sonuç / doğrulama
- Depo: <https://github.com/AbdusselamKosecik/BactoRush> (özel), `main` = `6d47c91`.
- Kontrolcünün kendi koşusu (2026-12-18): EditMode 103/103, PlayMode 63/63.
- Ekran görüntüleri: `BactoRush/Screenshots/{tr,en}/{1080x1920,1080x2400}/` (22'şer durak) ve
  `Screenshots/stress/` (16 harflik ad, 9 999 999 ATP, seviye 2565).
- Genel inceleme: kritik bulgu yok; 13 bulgunun 13'ü giderildi.

### Açık kalanlar / sonraki adım
- Gerçek oynanış (bakteri yerleştirme, besin, çoğalma) — `Gameplay.unity`.
- Gerçek satın alma, reklam, sunucu sıralaması (arayüzler hazır: `IStoreService`, `ILeaderboardService`).
- Ses ve müzik (düğmeler yalnızca durumu saklıyor).
- Cihazda deneme: Android build alınmadı; ad alanına gerçek klavyeyle yazma ve animasyonlar yalnızca
  Editör'de/testte görüldü.
- 1080×2400'de pencereler 1920 boyutunda kaldığı için biraz boşluklu.
- Unity Editör bir kez proje açılışında çöktü (render-pipeline başlangıcı; proje kodundan değil).
- Küçük bırakılanlar: geri alınan saatte sınırsız can süresi uzayabilir; `store` ve `store-top` tur
  durakları aynı görüntüyü üretiyor.

## Oynanis Gorev 1: benzetim cekirdegi (commit 0223ac9)
- **Neden:** gercek oyunun kurallari motor bagimsiz, belirlenimci C# olarak; gorunum gorevi bu API'ye dayanacak.
- **Ne yapildi:** `Assets/Game/Gameplay/Sim/` (Vec2+xorshift, Tuning dogrulama, LevelGenerator, ColonySim, Bots), `Resources/gameplay.json`, `Assets/Tests/EditMode/Sim/` (52 test, denge testleri dahil).
- **Ayar dongusu:** scratchpad'de .NET 8 konsol harness Sim dosyalarini derleyip botlari 1-150 x 3 zorlukta kosturdu; 11 tur (bolge yerlesimi kume kenarina, kume sayisi hedefle artar, rally 9 sn, surplus 3.0/2.0/1.9, sure 60/40/44).
- **Sonuc:** EditMode 155/155 (Sim klasoru 14.9 sn), PlayMode 63/63. Yetkin bot 450/450; kotu bot Normal 41, Zor 65 galibiyet / 150; ilk 5 seviyede 4/5.
- **Rapor:** `.superpowers/sdd/2026-12-18-oynanis/task-1-report.md`
- **Acik:** seviyeler bot icin ~20 sn; Kolay hedefi 5'ten basliyor.

## Gorev 2 — Oyun sahnesi (gorunum, girdi, ust bilgi, duraklat, kabuk baglantisi)
- **Neden:** yer tutucu Kazan/Kaybet sahnesi yerine gercek, oynanabilir koloni oyunu.
- **Ne yapildi:** `Assets/Game/Gameplay/{GameplayBootstrap,GameplayController,DishView,EntityPool,GameplayHud,PausePanel}.cs`; `GameplaySceneBuilder` yeniden yazildi (kendi tuvali, SafeArea, ic ice Entities tuvali); `LevelRequest.AvatarId`; `GameplayLauncher.PreviewProvider` + test/tur icin `Driver` (IGameplayDriver); seviye penceresi `goal.cells` + `goal.time`; 10 yeni sprite (cell_body, cell_eyes, food_small/big, zone_fill/edge, icon_pill, rally_ring, icon_rally, icon_pause); yeni `play.*` anahtarlari, eski `goal.kolay|normal|zor` ve `gameplay.*` silindi; tur duraklari 23-play-placement, 24-play-growing, 25-play-pause; `GameplayTests.cs` (15 test); README oynanis bolumu.
- **Kararlar:** adim dongusu karede en cok 5 adim, artan sure atilir; hucreler adimlar arasi lerp; havuz + ic ice tuval, kare basina 0 bayt (testle olculdu); Editor'da gercek odak kaybi yok sayilir (SimulateFocusLost ile test); tur seviyeyi `GameplayLauncher.Driver` ile surer (UI derlemesi Gameplay'i goremez).
- **Komutlar:** `unity run ... -executeMethod BactoRush.Editor.UiBuilder.RegenerateAll`; `unity test --mode EditMode` / `--mode PlayMode`; Editor'da `ScreenshotTour.CaptureAll()` (iki gorunum turu: hucre/besin boyutu, bolgeler besinin ustune, seviye yazisi/hak kutusu cakismasi).
- **Sonuc:** EditMode 155/155, PlayMode 78/78 (stres turlari yeni duraklarla gecti).
- **Commit:** `1f2f6b5` — Oyun sahnesi: petri kabi gorunumu, dokunma, ust bilgi, duraklat ve kabuk baglantisi
- **Rapor:** `.superpowers/sdd/2026-12-18-oynanis/task-2-report.md`
- **Acik:** oyun hissi (yeme/bolunme/kutlama efektleri) Gorev 3; 24-play-growing goruntusunde rally halkasi bolgeye denk (duzeltme sonrasi cekilmedi).

## Görev 3 — Oyun hissi, okunurluk ve denge (commit `7485b75`)

### Bağlam
Oyun oynanabilir ama "diyagram gibi": hücreler ~40 px, besinler nokta, seviye 17–20 s'de bitiyor, bölünme hücreyi iyileştiriyordu.

### Yapılanlar
- **Neden:** Sahibinin ilk oynayışından önce seviye bir bakışta okunmalı, tatmin edici ve 25–40 s sürmeli.
- **Ne yapıldı:**
  - Benzetim: bölünme iyileştirmez (çocuk ebeveynin Hp'sini alır); `digestSeconds` (ısırık arası sindirim); hücreler antibiyotik içindeki besine kendiliğinden yönelmez; `Hurt` olayı, `InZone`/`Wandering` bayrakları; olaylar adım bittikten sonra iletilir; LevelGenerator double ile taşma korumalı; `timePerTarget`, `minNutrients`, `divideOffset`, `separationPush` json'a taşındı (doğrulamalı, Infinity reddedilir).
  - Ayar (gameplay.json): cellRadius 0.115 (99 px), eat 0.15, sense 0.28, digest 3.0, maxCells 40; tablo raporda. Hızlı deneme için Sim kaynaklarını derleyen ayrı .NET harness kullanıldı; Unity sonuçları birebir aynı çıktı.
  - Görünüm: `DishView` hücreleri kabuğun `bact_*` sprite'larıyla çizer, boyutlar ayardan türetilir; `DishFx` havuzlu efektler (bırakma, yeme, bölünme, ölüm, çağrı, hasar, kutlama, kararma); HUD sayaç vurgusu, son 10 s, çağrı hakkı simgeleri seviyeden üretilir; ipuçları (bırakma her seviye, çağrı yalnızca ilk gerektiğinde).
  - Görev 2 inceleme düzeltmeleri: kurulum hatasında `GameplayLauncher.Abort()` → `LevelFlow.OnAborted` (cezasız), duraklatmada geri sıçrama yok, test kodu `GameplayController.Testing.cs`, çift dokunma koruması (0.35 s), bitiş yolları testleri.
  - Tur: `play-zor`, `play-celebrate` durakları; tüm ekran görüntüleri yenilendi.
- **Dokunulan dosyalar:** `Assets/Game/Gameplay/**`, `GameplayApi/GameplayLauncher.cs`, `UI/Gameplay/LevelFlow.cs`, `UI/Dev/ShellTour.cs`, `Editor/Builders/GameplaySceneBuilder.cs`, `Scenes/Gameplay.unity`, `Resources/gameplay.json`, `i18n/*.json`, `Assets/Tests/**`, `Screenshots/**`
- **Komutlar:**
  ```bash
  unity run X:/GitHub/Abdusselam/BactoRush -- -executeMethod BactoRush.Editor.UiBuilder.BuildUI
  unity command script eval 'BactoRush.Editor.ScreenshotTour.CaptureAll()'
  unity test X:/GitHub/Abdusselam/BactoRush --mode EditMode
  unity test X:/GitHub/Abdusselam/BactoRush --mode PlayMode -o test-results-play.xml   # 3 kez
  ```
- **Sonuç / doğrulama:** EditMode 172/172; PlayMode 95/95 üç kez üst üste. Yetkin bot ortalama süre Kolay 25.4 / Normal 28.4 / Zor 30.1 s; zayıf bot Kolay 76–150 50/75.
- **Commit:** `7485b75` — Oyun hissi ve denge: okunur hucreler, efektler, ipuclari, yeniden ayar

### Kararlar
- Büyük hücrelerle süreyi insan ölçeğine getiren ana kural sindirim süresi; antibiyotik algısı bölgeleri "sessiz tuzak" olmaktan çıkardı.
- Yetkin bot, koloninin üçte biri bölgedeyken de çağırır (yetkin insan davranışı).

### Açık kalanlar / sonraki adım
- Kolay ortalama süre (25.4) ve Kolay 76–150 zayıf bot (50/52) sınırlara yakın.
- Hareket yalnızca koddan ve durağan karelerden değerlendirildi; sahibinin oynaması gerekiyor.
- Rapor: `.superpowers/sdd/2026-12-18-oynanis/task-3-report.md` (git'te yok, .gitignore).

## Görev 3 — İnceleme düzeltmeleri (fix round 1)
- **Neden:** İnceleme iki önemli bulgu verdi: bozuk gameplay.json oyuncuyu seviye başlangıç penceresinde kilitliyordu; ColonySim olay teslimi iç içe Step / hata / Quit-Rally durumlarında olayları tekrar ya da sırasız veriyordu.
- **Ne yapıldı:** LevelStartPopup düğmeleri önce bağlar, önizleme hatasında hedef satırını gizler (Oyna → cezasız Abort). Step teslim boyunca kilitli, kuyruk finally'de temizlenir, işleyiciden gelen olaylar sıranın sonuna eklenir. `eatRadius > cellRadius` doğrulaması; DishFx yeniden kullanımda sıfırlanır; ipucu testi sıkılaştırıldı, bölge tetikleyici testi eklendi. Test kancası `FailLoadForTests` artık kalıcı (önizleme + seviye).
- **Dokunulan dosyalar:** `Assets/Game/Gameplay/{Sim/ColonySim.cs,Sim/Tuning.cs,DishFx.cs,DishView.cs,GameplayBootstrap.cs}`, `Assets/Game/UI/Popups/LevelStartPopup.cs`, testler.
- **Sonuç:** Yeni testler önce kırmızı (EditMode 5 hata, PlayMode 1 hata); düzeltme sonrası EditMode 177/177, PlayMode 97/97.
- **Commit:** bkz. BactoRush `main` son commit (Gorev 3 inceleme duzeltmeleri).

## Son inceleme düzeltmeleri (I1–I3, M1–M6) — tek dalga

### Bağlam
Bütün dal incelemesi (`.superpowers/sdd/2026-12-18-oynanis/final-review.md`) önemli 3, küçük 8 bulgu verdi. Bu tur yalnız I1, I2, I3 ve M1–M6 kapatıldı. M7 (float kayması), M8 (boş alt üçte bir) ve yeniden dengeleme bu turun dışında. `gameplay.json`'a dokunulmadı.

### 1. I1: umutsuz seviye hemen "besin tükendi" ile biter
- **Neden:** Yemek hedefe yetmediğinde oyuncu saatin dolmasını bekliyordu. Spec "besin tükenip hedef ulaşılamaz olursa" diyor.
- **Ne yapıldı:** `ColonySim` §7'ye şu koşul eklendi: `_remaining.Count == 0 || MostCellsReachable() < TargetCells` ise `Starved`.
  - Sınır: `canlı + floor((Σ kalan besin değeri + Σ(kütle − startMass)) / (bölünme eşiği − startMass))`.
  - Neden doğru: yemek bu toplamı değiştirmez. Her bölünme en az `eşik − startMass` harcar. Ölüm ve tavan yalnız azaltır. Eşik, split geliştirmesinden sonraki eşiktir.
  - Tavan sınıra katılmadı. Yuvarlama payı 1e-4. Tahsis yok.
- **Testler:**
  - Önce kırmızıydı: tek hücre, hedef 5, küçük besin → ilk adımda Starved; split 100 ile sınır düşer.
  - Tam sınırdaki seviye kaybedilmez ve kazanılır.
  - Eski fikstürlere "kiler" besini eklendi: uzak `Far` 100 değerinde; PlayMode'da `GameplayTestKit.WithPantry`.
- **Kanıt:** Geçici bir ölçüm testi botların 1–150'deki seviye seviye W/L dizisini, kayıp sebeplerini ve sürelerini yazdı. Önce ve sonra dosyaları bayt bayt aynı çıktı:
  - yetkin bot her zorlukta 150/150, 500/1000/2565 hepsi;
  - zayıf bot 97 / 54 / 73, Kolay 76–150'de 50/75, ilk beşte 4/5.
  - Bu ayarla kural hiçbir bot koşusunda tetiklenmiyor.

### 2. M1–M4: görünüm ve denetleyici
- **M1:** Bitiş anının gövdesi `StartEnd` metoduna taşındı. `Update` içinde: `Ended && _endLeft < 0 && !_finished && !_quitting` ise `StartEnd` çağrılır. Böylece Won olayı bir işleyicide düşse bile seviye biter.
- **M2:** `DishView.RallyGrace` (0,25 s) eklendi: aynı anda inen ikinci parmak ikinci çağrı hakkını harcamaz.
- **M3:** Hücre `Digest/digestSeconds` oranıyla çiğner (ağız ölçeği ve ±%5 gövde); tahsis yok.
- **M4:** Core'a `ClockFormat` (m:ss) eklendi. HUD `Split`, başlat penceresi `Format` kullanır. `goal.time` tr'de "Süre {0}", en'de "Time {0}".
- **Testler:**
  - `Gameplay_TwoFingersAtOnce_DuringGrowth_SpendOneCharge`
  - `Gameplay_WonEventSwallowedByThrowingHandler_StillFinishesOnce`
  - `Gameplay_DigestingCell_Chews_ThenStops`
  - Üçü de düzeltmeler `sed` ile geçici olarak kapatılınca kırmızıydı: 3 ≠ 2, zaman aşımı, 0.0.
  - Ayrıca `FormatsTests.Clock` ve güncellenmiş başlat penceresi testi.

### 3. M5, I3/M6, I2: kanıt ve belgeler
- **M5:** `Balance_CompetentBot_WinsEveryLevel_151to400_AtTheShellsDifficulty` eklendi: 250/250 kazanıldı.
- **M6:** `BalanceTests` mesajları artık ölçülen değeri, izin verilen aralığı ve çevrilecek ayarı söylüyor. Yönler task-3 raporundan alındı ve kodla doğrulandı (ör. `timeLimit` kazanılan seviyenin süresini değiştirmez).
- **XML belgeleri:** `Tuning.cs` içindeki her alana eklendi.
- **I3:** `docs/gelistirme-notlari.md` → "Oynanış ayarları (gameplay.json)" bölümü:
  - her alan için tablo;
  - ölçümler ve ince paylar (Kolay 25,4/25 s; zayıf bot Kolay 50/52; ilk beş 4/4; Zor kayıp 77/75);
  - ayar değiştirme tarifi;
  - "kazanılabilir = test kanıtı" cümlesi.
  - README'den buraya bağlantı verildi.
- **I2:** Spec'e "Kurallar (yapıldığı gibi)" bölümü eklendi: adım sırası, yeni kurallar ve alanları, umutsuz seviye, olay teslimi, botlar, ölçütler, boyutlar. Eski 4 cümlenin üstü çizildi ve yeni bölüme yönlendirildi.

### Dokunulan dosyalar
`Assets/Game/Gameplay/{Sim/ColonySim.cs,Sim/Tuning.cs,DishView.cs,EntityPool.cs,GameplayController.cs,GameplayHud.cs}`, `Assets/Game/Core/Formats.cs`, `Assets/Game/UI/Popups/LevelStartPopup.cs`, `Assets/Game/Resources/i18n/{tr,en}.json`, `Assets/Tests/EditMode/{FormatsTests.cs,Sim/BalanceTests.cs,Sim/ColonySimTests.cs}`, `Assets/Tests/PlayMode/{GameplayTests.cs,GameplayFeelTests.cs}`, `README.md`, `docs/gelistirme-notlari.md`, `docs/superpowers/specs/2026-12-18-oynanis-design.md`, `Screenshots/**`.

### Komutlar
```bash
unity close "X:/GitHub/Abdusselam/BactoRush"
unity test "X:/GitHub/Abdusselam/BactoRush" --mode EditMode -o test-results-edit.xml
unity test "X:/GitHub/Abdusselam/BactoRush" --mode PlayMode -o test-results-play.xml   # iki kez üst üste
unity open X:/GitHub/Abdusselam/BactoRush
unity command script eval --project-path X:/GitHub/Abdusselam/BactoRush 'BactoRush.Editor.ScreenshotTour.CaptureAll()'
git checkout -- "Assets/Game/Art/Fonts"
```

### Sonuç
- EditMode 182/182.
- PlayMode 100/100, iki kez üst üste.
- Ekran görüntüleri yenilendi (162 dosya, yeni dosya yok). Başlat penceresi "Süre 0:43" / "Time 0:43" gösteriyor.
- Rapor: `.superpowers/sdd/2026-12-18-oynanis/final-fix-report.md` (bu klasör git dışında).

### Commit
- `4ee8df8`: Son inceleme duzeltmeleri (kod ve testler)
- `9cb03d1`: Belgeler ve ekran görüntüleri

### Kararlar
- Umutsuz seviye sınırı iyimser tutuldu ve tavan sınıra katılmadı.
- Won'u düşürmek için işleyici sırasını değiştirmek yerine, aynı adımın `Divided` olayında hata fırlatıldı.
- `ClockFormat` Core'a kondu, çünkü kabuk (başlat penceresi) Gameplay derlemesine başvuramaz.

### Açık kalanlar
- Çiğneme animasyonunu hareket halinde sahibi görmeli.
- Zor'da zayıf botun kayıp payı ince (77, sınır 75).
- M7 ve M8 bu turda ele alınmadı.
