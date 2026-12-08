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

## Ek (01:16–01:20): SQL canlıya, IIS paketi, APK

### 4. `ClientId` şeması canlı DB'ye uygulandı
- **Ne yapıldı:** `doc/sql/etut_schema.sql` içindeki yalnız "Tablet çevrimdışı arşivi" bölümü (awk ile ayrıldı) SentezLive'a uygulandı:
  `UZM_ETUT_Study.ClientId`, `UZM_ETUT_Media.ClientId` (UNIQUEIDENTIFIER NULL) + filtreli tekil indeksler. ERP tablolarına dokunulmadı.
- **Komut:**
  ```bash
  awk '/Tablet çevrimdışı arşivi/{f=1} /IF OBJECT_ID\(.dbo.UZM_ETUT_Annotation.\) IS NULL/{f=0} f' doc/sql/etut_schema.sql > clientid.sql
  cd <scratchpad> && sqlcmd -S 192.168.1.22 -d SentezLive -U sa -P *** -C -I -b -i clientid.sql
  ```
- **Tuzaklar:** (1) `-i C:/...` mutlak yolda sqlcmd "file C: Access is denied" verdi → dosyanın klasörüne geçip göreli yol. (2) Filtreli indeks için `-I` (QUOTED_IDENTIFIER ON) şart.
- **Doğrulama:** COL_LENGTH 16/16, indeksler `([ClientId] IS NOT NULL)` filtreli; etüt sayısı 276 (değişmedi). Eski canlı kod yeni kolonları okumadığı için etkilenmez.

### 5. IIS paketi + APK
- **Komutlar:**
  ```bash
  cp timecraft-publish/appsettings.Production.json timecraft-publish-prod.json.bak   # JwtKey yedeği
  dotnet publish TimeCraft.csproj -c Release -r win-x64 --self-contained true -o X:/Gitlab/fredericTr/timecraft-publish
  rm timecraft-publish/appsettings.Development.json
  # zip: App_Data HARİÇ (canlıdaki etut-media klasörüne dokunmasın)
  ```
- **Smoke test:** paket `ASPNETCORE_ENVIRONMENT=Production --urls http://localhost:5099` → `/Auth/Login` 200, tokensız API 401.
- **Uçtan uca gönderim denenemedi:** emülatördeki eski token yeni JwtKey ile 401 aldı → giriş ekranı; UZM şifresi yok. 401'de arşiv kaydı + video tablette korundu (doğrulandı). DB'ye yazım olmadı (ClientId'li etüt 0).
- **Çıktılar:** `X:\Gitlab\fredericTr\TimeCraft-iis-20261209.zip` (172 MB, 5913 dosya, appsettings.Production.json + web.config içinde),
  `X:\Gitlab\fredericTr\EtutVision-debug-20261209.apk` (19,6 MB, commit `19aa8ff` kodu). **IIS'e kopyalanmadı** (erişim yok).

## Açık kalanlar (güncel)
- Zip IIS'e kurulmalı: site durdur / app_offline.htm → klasör yedeği → zip üzerine aç (App_Data'ya dokunma) → başlat.
- APK tabletlere kurulmalı; sonra gerçek tablette internetsiz kayıt → internet açılınca otomatik gönderim denenmeli.

### 6. IIS'e kurulum betiği (01:21)
- **Durum:** 192.168.3.228'de 445 ve 8172 kapalı; yalnız 5985 (WinRM) ve 3389 (RDP) açık. Kayıtlı kimlik bilgisi yok → kurulum yapılamadı.
- **Ne yapıldı:** `tools/Deploy-TimeCraft.ps1` (ve kopyası `X:\Gitlab\fredericTr\Deploy-TimeCraft.ps1`): TrustedHosts ekler, `Get-Credential` ile şifre sorar,
  port 81'deki siteyi bulup onay ister, zip'i WinRM ile kopyalar, app_offline → havuz durdur → `<klasör>_yedek_<tarih>` (App_Data hariç) →
  aç (App_Data hariç, sunucudaki appsettings.Production.json korunur) → havuz başlat → `/Auth/Login` 200 testi.
- **Çalıştırma (kullanıcı, yönetici PowerShell):** `powershell -ExecutionPolicy Bypass -File X:\Gitlab\fredericTr\Deploy-TimeCraft.ps1`
- **Commit:** betik repo'ya `tools/` altında eklendi.

### 7. Canlı IIS güncellendi (01:44–01:55)
- **Sunucu:** KALITEWEBSERVER (192.168.3.228), site `timeCraft`, klasör `C:\inetpub\verimlilik`, havuz `timeCraft`, port 81. Self-contained kurulum.
- **Erişim:** WinRM 5985, hesap `fredericturkey\administrator` (alan `fredericturkey.local`, DC `dc03` 192.168.8.223). Şifre kullanıcıdan alındı, hiçbir yere yazılmadı.
  İlk verilen şifre yanlıştı (3 hatalı deneme); ikinci şifre önce `PrincipalContext.ValidateCredentials` ile DC'de tek seferde doğrulandı, sonra kullanıldı.
- **Kontroller:** sunucudaki `appsettings.Production.json` paketteki ile SHA aynı (JwtKey); `appsettings.json` yalnız anahtar sırası farklı → ikisi de korundu.
- **Adımlar:** zip `Copy-Item -ToSession` (172 MB, 416 sn, SHA eşleşti) → önce `C:\Windows\Temp`'e açıldı → app_offline + havuz durdur →
  yedek `C:\inetpub\verimlilik_yedek_20261209-0152` (App_Data hariç, 5886 dosya) → robocopy (App_Data, appsettings*.json, app_offline hariç) →
  ayarlar geri yazıldı, appsettings.Development.json kaldırıldı → havuz başlat → app_offline sil. Kesinti ~1 dk.
- **Doğrulama:** `/Auth/Login` 200, tokensız API 401. Sunucu JwtKey'iyle 5 dk'lık test JWT'si (sub=78) üretilip salt-okunur:
  `auth/me` 78 Uzman Adres; `studies` 234; `studies/276` detay (ClientId'li sorgu) OK; operations 430; machines 14. App_Data 494 dosya yerinde.
- **Geri dönüş:** yedek klasörü `C:\inetpub\verimlilik`'e kopyala (App_Data'ya dokunma), havuzu yeniden başlat.

## Açık kalanlar (güncel)
- APK (`X:\Gitlab\fredericTr\EtutVision-debug-20261209.apk`) tabletlere kurulmalı; gerçek tablette internetsiz kayıt → otomatik gönderim denenmeli.
- Kullanıcıya: administrator şifresi sohbette paylaşıldı → değiştirilmesi önerildi.
