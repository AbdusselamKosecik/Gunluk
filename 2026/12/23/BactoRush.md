# BactoRush — 2026-12-23

## Bağlam
Hedef (sahibinin sözü): grafikler daha kullanışlı ve göze hoş, standart oyunlar gibi olsun; oynanış biraz daha
zorlansın; eksikler bulunup yapılsın. Güne, 19 Aralık oturumundan kalan **commit edilmemiş** oynanış işiyle
(makrofaj, damlayan antibiyotik, akıntı, jel duvar, rakip suş, altın/toksik besin) başlandı.
Tasarım: `docs/superpowers/specs/2026-12-23-oyun-cilasi-design.md`.

## Yapılanlar

### 1. Yarım kalan iş güvenceye alındı
- **Neden:** diskte duran iş kaybolmuş iştir; üstüne yazmadan önce geri dönülecek nokta gerekiyordu.
- **Ne yapıldı:** EditMode 192/192 yeşil görüldü, yazı tipi ve `Assets/Settings` gürültüsü geri alındı, commit + push.
- **Commit:** `0ae55bb`

### 2. Zorluk: ölçüp ayarlama
- **Neden:** ölçüm, oyunun kolay olduğunu gösterdi: sıradan oyuncu modeli %97/93/93 (Kolay/Normal/Zor) kazanıyor,
  yetkin bot sürenin yarısından fazlasını artırıyordu.
- **Ne yapıldı:**
  - Süre artık elle yazılmıyor: üreteç düzeni yetkin bota oynatır, bitirme süresi **par** olur;
    `süre = min(timeLimit, ceil(max(timeBase + pay × par, 1,1 × par)))`. Pay ilk 30 seviyede daralır.
  - **Fajlar:** kenardan gelip hücreye yüzen virüsler; dokununca patlar (çağrı harcamaz), değerse can alır.
  - Yeni bot `Bots.PlayCasual` (geç çağırır, en büyük yığına nişan alır, 4 fajdan 3'ünü patlatır): asıl zorluk ölçüsü.
  - `GetDifficulty`: 8. seviyeden sonra sonu 3 ve 8 olanlar da Normal.
- **Dokunulan dosyalar:** `Assets/Game/Gameplay/Sim/{Tuning,LevelSpec,ColonySim,LevelGenerator,Bots}.cs`,
  `Assets/Game/Resources/gameplay.json`, `Assets/Tests/EditMode/Sim/*`
- **Sonuç:** sıradan bot %93/78/59; yetkin bot 1–400 ve 500/1000/2565'te hepsini kazanıyor, kalan süre %39/30/22.

### 3. Eksik parçalar
- **Gerçek yıldızlar:** eskiden her galibiyet 3 yıldız gösteriyordu; artık par'a göre 1–3, kayda yazılır, yeni yıldız
  30 ATP. Süre çubuğunda işaretli, süresi geçen söner.
- **Seviye haritası** (`LevelMapPopup`): 10'arlı sayfa, eski seviyeyi yeniden oynama, 15 yıldızda bir **yıldız sandığı**.
- **Günlük ödül** (`DailyPopup`): 7 günlük artan ödül; kendiliğinden açılmaz, Ana Sayfa'da `!` ile haber verir.
- **Güçlendiriciler:** Kalkan 6 s, Dondur 5 s, Mitoz 3 hücre; başlangıçta 3'er, bitince ATP (250/250/400).
- **Tanıtım kartları** (yeni tehlike ilk çıktığında, seviye başına en çok 2), ilk seviyede işaret eden el, kayıpta ipucu.
- **Ses:** `AudioFactory` 26 efekt + 2 müzik döngüsünü koddan üretir; `AudioHub`/`Sfx` çalar. Android titreşimi
  `Haptics`. Ayarlar'daki üç düğme ilk kez gerçekten çalışıyor.
- **Dokunulan dosyalar:** `Assets/Game/Core/{GameSession,GameSession.Progress,PlayerState,GameConfig,LevelServices}.cs`,
  `Assets/Game/UI/{Audio,Map,Popups,Home}`, `Assets/Game/Editor/{AudioFactory.cs,Builders/*}`,
  `Resources/config.json`, `Resources/i18n/{tr,en}.json`

### 4. Görseller
- Işık/gölgeli hücreler, üç ayrı küçük besin + yıldız biçimli büyük besin, doygun agar ve cam kenar, yüzlü makrofaj,
  her 10 seviyede bir yeni **dünya** (Nane, Kan, Bal, Okyanus, Neon), konfeti, `+1`, kombo, hafif sarsıntı, geçiş karartması.
- Üst bilgi yeniden kuruldu: hedef çubuğu + yıldızlı süre çubuğu; boş duran alt bölgeye çağrı ve güçlendirici rıhtımı.
- **Dokunulan dosyalar:** `SpriteFactory.cs`, `GameplaySceneBuilder.cs`, `DishView.cs`, `GameplayHud.cs`, `Theme.cs`
- **Commit (2–4):** `ca2835d`

### 5. Hız ve bulunan hatalar
- Seviye üretimi bot oynattığı için ort. 29 ms, en kötü 176 ms (masaüstü) sürüyor ve iki kez yapılıyordu.
  `GameplayBootstrap.Prepare` sıradaki seviyeyi Ana Sayfa'dayken arka planda bir kez üretir.
- `App.OnDestroy`, `I` boşsa erken çıkıp statik `GameplayLauncher` olaylarına abone kalıyordu (eski sızıntı); düzeltildi.
- `RecordStars` eksik seviyeleri `\0` ile dolduruyordu; kazanılmış ama kaydı olmayan seviye artık 1 yıldız sayılır.
- **Commit:** `fb5812f`

### 6. Doğrulama
- **Komutlar:**
  ```bash
  unity close "X:/GitHub/Abdusselam/BactoRush"
  unity run  "X:/GitHub/Abdusselam/BactoRush" -- -executeMethod BactoRush.Editor.UiBuilder.RegenerateAll  # sprite+ses+UI
  unity test "X:/GitHub/Abdusselam/BactoRush" --mode EditMode   # 246/246
  unity test "X:/GitHub/Abdusselam/BactoRush" --mode PlayMode   # 112/112
  unity command script eval --project-path "X:/GitHub/Abdusselam/BactoRush" 'BactoRush.Editor.ScreenshotTour.CaptureAll();'
  unity build "X:/GitHub/Abdusselam/BactoRush" --target StandaloneWindows64 --output-path Builds/Windows/BactoRush.exe
  git checkout -- "Assets/Game/Art/Fonts" Assets/Settings       # test/yapı gürültüsü
  ```
- 234 ekran görüntüsü (tr/en/stres, 1080×1920 ve 1080×2400); örnekleri gözle incelendi, konsol hatası 0.
- Windows yapısı ekransız kipte 14 s çalıştırıldı: istisna yok. Oyuncu kaydı önce yedeklendi, sonra geri yüklendi.

## Kararlar
- Sorulmadan alındı (hedef komutu böyle istiyordu): faj, güçlendirici, yıldız, harita, günlük ödül kapsamı ve sayıları.
- Dış varlık yok ilkesi korundu: görsel de ses de koddan.
- Tekrar oynama yalnız yeni yıldız kadar öder; seviye, virüs ve etkinlik ilerletmez. Kaybedilirse yine can gider.
- Mevcut ekran görüntüleri yeniden numaralanmadı, yeni duraklar (28–39) sona eklendi.

## Açık kalanlar / sonraki adım
- **Sesler dinlenmedi:** yalnız sayısal denetlendi (tepe, kırpılma, döngü yeri). Kulakla dinlenip gerekirse
  `AudioFactory.Draw` / `Loudness` ayarlanmalı.
- **Zorluk bot modeline göre:** gerçek oyuncuyla denenmeli. Ağır gelirse `gameplay.json`'da önce `timeSlack`, sonra faj sayısı.
- Hareket ve his durağan karelerden ve testlerden değerlendirildi; elle oynanmalı.
- Titreşim ve başarım gerçek Android cihazda denenmedi; Android yapısı alınmadı.
- `Builds/Windows/BactoRush.rar` 19 Aralık'tan kalma eski paket; yenilenmedi.
- Unity'nin derleme aracı bir kez `AccessViolationException` ile çöktü (kodla ilgisiz, yeniden açınca geçti). Sıklaşırsa
  bellek/disk sağlığına bakılmalı.
- Unity CLI 1.0.1 → 1.4.0 güncellemesi var, kurulmadı.

---

## Aynı gün, ikinci tur: fajlar virüs gibi yayılıyor

### 7. Fajlar hızlandı ve bulaşıcı oldu
- **Neden:** Oyunun sahibi istedi: "fajları biraz daha hızlandıralım, değdiğinde hücre 2 saniye sonra patlasın, 3 tane
  daha çıksın, virüs gibi". Önceki kuralda faj değdiği hücrenin yalnız yarı canını alıp kayboluyordu.
- **Kural (`ColonySim.StepPhages` / `Burst`):** faj en yakın **sağlam** hücreye yüzer (hız 0,085 → 0,11). Değince hücre
  enfekte olur: 2 s boyunca yüzer ama yemez ve bölünmez, sonra patlar, içinden 3 faj çıkar. Yeni doğanlar 1,5 s yalnız dışa
  uçar (dokunma payı), sonra onlar da bulaştırır. Kalkan güçlendiricisi enfeksiyonu iyileştirir, Dondur sayacı durdurur.
  Son hücre de patlarsa seviye kaybedilir. Hücre Duvarı geliştirmesi artık fajı zayıflatmaz (bölge ve makrofajı zayıflatır).
- **Yeni ayarlar (`gameplay.json`):** `phageBurstSeconds` 2, `phageBurstCount` 3, `phageBornSeconds` 1.5
  (`phageDamage` kaldırıldı).
- **Denge:** aynı faj sayısıyla sıradan bot %75/57/37'ye düştü. Geri kazanmak için faj sayısı azaltıldı (en çok 3/4/4;
  önce 6/8/10), arası açıldı (8/7/6,5 s), ilk geliş 12/11/10 s, `timeSlack` 1,45/1,30/1,22. Sonuç: **%90/75/59**.
  Testlerin izin aralıkları değiştirilmedi.
- **Bot modeli değişti:** sıradan bot artık bir fajı vurunca sonrakine 0,4 s'de geçiyor (önce en çok saniyede bir dokunuş;
  üç fajın birden çıktığı durumda gerçekçi değildi). Eski kural aynı yeni botla: %94/80/59, yani ölçek bozulmadı.
- **İlk faj seviyeye göre:** iyi oyuncu 8. seviyeyi 9,5 s'de bitirirken faj 10. saniyede geliyordu, hiç görünmüyordu.
  Üretici ilk fajı en geç par'ın %60'ında getiriyor (`LevelGenerator.FirstPhageByPar`), hepsini aynı oranla öne çekiyor.
- **Görünüm:** enfekte hücre pembeleşir, şişer, titrer, içinde yavru fajlar büyür, sarı halka kalan süreyi gösterir;
  patlayınca saçılma ve yeni `CellBurst` sesi. Faj tanıtım kartı ve Kalkan açıklaması yeni kuralı anlatır.
- **Dokunulan dosyalar:** `Assets/Game/Gameplay/Sim/{ColonySim,LevelGenerator,Bots,Tuning}.cs`,
  `Assets/Game/Gameplay/{DishView,EntityPool,GameplaySounds,IntroPanel,GameplayController}.cs`,
  `Assets/Game/Editor/AudioFactory.cs`, `Assets/Game/UI/{Audio/AudioHub,Dev/ShellTour}.cs`,
  `Assets/Game/Resources/{gameplay.json,i18n/tr.json,i18n/en.json,Audio/sfx_cellburst.wav}`, testler, README, belgeler
- **Yolda bulunan hatalar:** (1) sağlam hücre kalmayınca döngü `return` ile kesiliyor, yeni doğan fajlar havada asılı
  kalıyordu → `continue`, testi yazıldı; (2) yavru fajların dönüşü oyun süresi uzadıkça hızlanıyordu → enfeksiyonun kendi
  saatine bağlandı.

### 8. EditMode testleri 333 s → 16 s
- **Neden:** aynı seviyeler her testte baştan üretiliyordu (üretim bot oynatır), paket zaman aşımına uğradı.
- **Ne yapıldı:** `SimTestSupport.cs` içindeki `RealLevels`, 1–400 seviyeyi üç zorlukta bir kez ve bütün çekirdeklerde
  üretip testlere paylaştırır. Kontroller ve sınırlar aynı.
- **Yöntem notu:** `Sim` klasörü motordan bağımsız olduğu için aynı kaynaklar küçük bir `dotnet` konsol projesine eklenip
  denge ayarları Unity açmadan 2 saniyede ölçüldü (geçici klasörde, depoda değil).

### 9. Doğrulama (ikinci tur)
- EditMode **257/257**, PlayMode **113/113**. Yetkin bot 1–400 ve 500/1000/2565'i yine kazanıyor.
- tr/en, iki boyutta 164 görüntü alındı; değişen üç durak (28, 40, 41) depoya kondu. Stres seti yarıda bırakıldı: iki Unity
  aynı anda çalışınca bellek 1,3 GB'a indi. Taşmaları `StressTests` zaten denetliyor.
- Windows yapısı yenilendi, ekransız 12 s çalıştırıldı: istisna yok. Oyuncu kaydı yedeklenip aynen geri yüklendi.
- **Commit (7–9):** `4284079`

### Açık kalanlar (ikinci tur)
- Yeni patlama sesi dinlenmedi, zincirleme bulaşma elle oynanmadı; zorluk yine bot modeline göre.
- Ağır gelirse sırayla: `phageBornSeconds` artır, `phagesMax` azalt, `timeSlack` artır.
