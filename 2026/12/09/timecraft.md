# timecraft — 2026-12-09

## Bağlam
Kullanıcıdan 3 madde: (1) Senteze etüt gönderilince SMV 2 haneye yuvarlanıyor, yuvarlamadan aktarılmalı;
(2) tablet internetsizken etüt ve videolar kaybolmasın, offline arşiv + bağlantı gelince otomatik aktarım;
(3) tablet video ekranındaki silme/kapatma (×) için "Emin misiniz?" onayı.

## Yapılanlar

### 1. Sentez'e SMV yuvarlanmadan yazılıyor
- **Neden:** Sentez kolonu `Erp_InventoryWorkStudy.StandartTime1/StandartTimeActual` = `decimal(28,8)`, yerel `SmvMinutes` = `decimal(18,8)`;
  ama `EtutSentezSync.WriteSmvAsync` `ExecuteSqlAsync($"...{smvMinutes}...")` kullanıyordu. EF Core interpolasyonlu decimal'ı
  varsayılan `decimal(18,2)` tip eşlemesiyle parametreye çevirir → SQL Server 2 haneye yuvarlar (1,23456 → 1,23).
- **Ne yapıldı:** `EtutSentezSync.SmvParameter(name, value)` → `SqlParameter(SqlDbType.Decimal){Precision=28, Scale=8}`.
  UPDATE'te iki ayrı parametre (`@smv1`, `@smvActual`) — aynı SqlParameter örneği bir komuta iki kez eklenemez.
- **Dokunulan dosyalar:** `Etut/Services/EtutSentezSync.cs`, `tests/TimeCraft.Tests/EtutSentezSyncTests.cs` (yeni)
- **Komutlar:** `dotnet test tests/TimeCraft.Tests` → 62/62 (önce yeni test kırmızıydı: SmvParameter yok)
- **Not:** Gerçek SQL Server'a yazma testi yapılmadı; canlıda bir onayla Sentez'deki değerin 8 haneye kadar geldiği kontrol edilmeli.

### 2. Tablet video: veri kaybına karşı onay
- **Neden:** Kayıtlı videonun "Sil"inde onay zaten vardı. Onaysız kayıp noktaları: bekleyen listede "Çıkar", "Vazgeç"
  (kamerayla çekilen dosyayı diskten siliyordu) ve kamera uygulamasında × ile çıkınca dolu kayıt dosyasının sessizce silinmesi.
- **Ne yapıldı:** `VideoTab` içinde `VideoConfirm` durumu + tek `AlertDialog`. Dışarı dokunma/geri = "Hayır" (veri korunur).
  Kamera iptal döndü ama dosya > 0 byte ise "Çekilen video silinsin mi? / Hayır, videoyu tut" — Hayır'da video bekleyen listeye alınır.
- **Dokunulan dosyalar:** `android/app/src/main/java/com/timecraft/etutvision/ui/editor/MediaTabs.kt`
- **Komutlar:**
  ```bash
  cd android && JAVA_HOME="/c/Program Files/Android/openjdk/jdk-21.0.8" ./gradlew :app:testDebugUnitTest :app:assembleDebug
  ```
- **Sonuç:** derleme + birim testleri geçti; emülatörde elle denenmedi.
- **Commit:** `81fa312` — Etut: Sentez'e SMV yuvarlanmadan yazilsin..., tablette video kaybina karsi 'Emin misiniz?' onaylari

### 3. Tablet çevrimdışı arşiv + otomatik aktarım (Android "Etüt Vision")
- **Neden:** Tablet internetsizken alınan etüt ve videolar kayboluyordu (uygulama "yalnız çevrimiçi" tasarlanmıştı).
- **Kararlar (kullanıcı):** offline'da etüt + ölçüm + foto/video; iş akışı (SMV/onay) yalnız çevrimiçi; sunucuya GUID kolonu (mükerrer olmasın);
  çakışmada sunucudaki ezilmez, tablette kalır, kullanıcı karar verir. Kullanıcı önce "web sitesi" dedi; uygulamanın `android/` klasöründe
  olduğu gösterildi, "uygulamadan devam" kararı alındı.
- **Sunucu:** `EtutStudy.ClientId`, `EtutMedia.ClientId` (Guid?, filtreli tekil indeks `UX_UZM_ETUT_Study_ClientId`, `UX_UZM_ETUT_Media_ClientId(StudyId,ClientId)`).
  `CreateAsync`: aynı ClientId varsa mevcut etüt döner (silinmişse 400); eşzamanlı yarışta DbUpdateException → ilk kayıt döner.
  `AddMediaAsync(..., clientId)`: aynı dosya kimliği varsa sürüm kontrolü yapılmadan mevcut detay döner. API: `POST /studies/{id}/media?clientId=`.
  Şema `doc/sql/etut_schema.sql` (IF COL_LENGTH ... tekrar çalıştırılabilir).
- **Tablet:**
  - `data/OfflineStore.kt`: `filesDir/offline/<key>/item.json` + dosya kopyaları; atomik yazım (tmp+rename), StateFlow; referans önbelleği `filesDir/offline_cache/*.json`.
  - `data/OfflineSync.kt`: sırayla create/update → her dosya (önce `study()` ile güncel sürüm) → hepsi gidince kaydı sil. Ağ hatası: dur; 401: dur; 409: CONFLICT; diğer: ERROR.
    Editörde açık kayıt kilitli (gönderilmez). Yalnız kaydı alan kullanıcının oturumunda gönderilir. `keepServer` / `overwriteServer(force)` / `retry`.
  - `data/OfflineSyncWorker.kt`: WorkManager, `NetworkType.CONNECTED`, EXPONENTIAL 30 sn, `APPEND_OR_REPLACE` (çalışan video aktarımı kesilmesin). Splash ve girişte planlanır.
  - Editör: kaydetmede `isNetwork` → arşiv; arşiv kaydı açıkken Kaydet hep arşive; medya yüklemede ağ koparsa kalan dosyalar `copyToArchive` ile kopyalanır.
    Foto/Video sekmeleri arşiv kaydında da açık; "Tablette bekleyen" listesi + onaylı "Kaldır".
  - Liste: "Tablette bekleyenler" kartı (durum, hata, Şimdi gönder, çakışma kararları onaylı, hata kaydını onaylı silme).
  - Açılışta/girişte `warmReferenceCache()` (makine/işlem/yıkama) — emülatörde ilk internetsiz açılışta listelerin boş geldiği görülünce eklendi.
- **Dokunulan dosyalar:** `Etut/Api/EtutApiController.cs`, `Etut/Api/EtutDtos.cs`, `Etut/Data/EtutContext.cs`, `Etut/Data/EtutEntities.cs`,
  `Etut/Services/EtutStudyService.cs`, `tests/TimeCraft.Tests/EtutStudyServiceTests.cs`, `doc/ETUT_API.md`, `doc/sql/etut_schema.sql`, `android/README.md`,
  `android/app/build.gradle.kts` (+`androidx.work:work-runtime-ktx:2.10.1`), `android/app/src/main/java/com/timecraft/etutvision/{MainActivity.kt, data/*, ui/editor/*, ui/list/StudyListScreen.kt, ui/login/LoginScreen.kt}`,
  `android/app/src/test/.../data/OfflineSyncTest.kt`
- **Komutlar:**
  ```bash
  dotnet test tests/TimeCraft.Tests                      # 65/65
  cd android && JAVA_HOME="/c/Program Files/Android/openjdk/jdk-21.0.8" ./gradlew :app:testDebugUnitTest :app:assembleDebug   # 34/34 (OfflineSyncTest 8)
  emulator -avd Etut_Tablet_34; adb shell cmd connectivity airplane-mode enable
  adb shell run-as com.timecraft.etutvision ls -l files/offline/<key>   # arşiv kontrolü
  ```
- **Emülatör doğrulaması (uçak modu):** Yeni etüt Kaydet → "Tablet arşivi (gönderilmedi)" + uyarı; force-stop ve `install -r` sonrası kayıt ve video duruyor;
  Video sekmesinde kamera → emülatör kamerası kapanışta çöktü (RESULT_CANCELED) → "Çekilen video silinsin mi?" çıktı → "Hayır, videoyu tut" → Etüde ekle →
  `files/offline/<key>/m_*.mp4` (584 KB) yazıldı, kamera geçici dosyası silindi.
  Bir ara videonun kaybolduğu görüldü; logcat'te 01:07:19 "Kaldır" ve 01:07:21 "Evet, sil" gerçek (fareyle) dokunuşları bulundu → hata değil, onay akışı çalışmış.
- **Gönderim (online) uçtan uca denenmedi:** canlı DB'de ClientId kolonu yok; yeni sunucu kodu kolon olmadan etüt sorgularında hata verir.
- **Commit:** `19aa8ff` — Etut tablet: cevrimdisi arsiv ve otomatik aktarim (etut + foto/video)

## Kararlar
- Onay pencerelerinde güvenli varsayılan "Hayır".
- Çakışmada sunucu kazanır, karar kullanıcıda; "Sunucudaki kalsın" seçilse de bekleyen dosyalar gönderilir.
- Tablet dosya kopyası yalnız sunucu kabul edince silinir.

## Açık kalanlar / sonraki adım
- **Yayın sırası önemli:** önce `doc/sql/etut_schema.sql` canlı DB'ye (admin onayı), sonra IIS paketi, sonra APK. Ters sırada etüt ekranları "Invalid column ClientId" verir.
- DB kolonu geldikten sonra yerel backend + emülatörle uçtan uca gönderim testi (offline kaydet → interneti aç → otomatik gidiş, mükerrer yok).
- Sentez SMV 8 hane: canlıda bir onayla kontrol.
- Release keystore yok; debug APK.
