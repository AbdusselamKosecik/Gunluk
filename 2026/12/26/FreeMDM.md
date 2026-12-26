# FreeMDM — 2026-12-26

## Bağlam
Sıfırdan public proje: Play Store'suz Android cihazlara (4.4–14) kendi sunucumuzdan APK dağıtımı.
Repo: https://github.com/AbdusselamKosecik/FreeMDM (MIT). Yerel: `X:\GitHub\Abdusselam\FreeMDM`.

## Yapılanlar

### 1. Sunucu (`server/`, Rust)
- **Neden:** HFS + `version.json` yerine sürüm geçmişi, cihaz takibi ve "cihaza gönder" gerekiyordu.
- **Ne yapıldı:** axum + rusqlite (bundled) + gömülü web paneli, tek exe. APK'nın paket adı, sürümü ve imzası
  `apk-info` ile okunur. Farklı anahtarla imzalı, imzasız veya bölünmüş APK reddedilir.
  `freemdm service install|uninstall`, `set-password`, `healthcheck` komutları; Dockerfile + compose.
- **API:** `/api/admin/*` (çerez + `X-FreeMDM` başlığı), `/api/device/*` (cihaz anahtarı), `/enroll`, `/agent.apk`.
- **Doğrulama:** `cargo test` 8/8; Docker imajı çalıştırıldı (healthcheck, giriş, temiz kapanış).

### 2. Agent (`agent/`, Java, minSdk 19, targetSdk 34, 64 KB)
- **Ne yapıldı:** QR (kamera, ZXing 3.3.3) veya barkod okuyucuyla kayıt, long-poll servis, kaldığı yerden devam eden
  indirme + SHA-256, PackageInstaller (4.4'te ACTION_VIEW), Device Owner ile sessiz kurulum, kendini güncelleme.
- **Doğrulama (emülatör):** 4.4.2, 6.0 (Device Owner) ve 14'te kayıt, kurulum, güncelleme, agent güncellemesi.
  Ayrıca 14'te reddetme/tekrar deneme ve kameradan QR, 4.4'te barkod girişi, 6.0'da yeniden başlatma sonrası kurulum.

### 3. Yayın
- **Komutlar:**
  ```bash
  cd server && cargo test && cargo build --release
  cd agent && ./gradlew assembleRelease lintRelease   # FREEMDM_KEYSTORE_PROPERTIES gerekli
  gh release create v0.1.0 dist/freemdm.exe dist/freemdm-agent.apk dist/SHA256SUMS.txt
  ```
- **Commit:** `9bace77` — FreeMDM: self-hosted APK distribution for Android 4.4 - 14. Sürüm: v0.1.0

### 4. Canlı kurulum (192.168.1.4, MDSMHYPERV)
- **Neden:** Kullanıcı istedi. Makine aynı zamanda etki alanı denetleyicisi; servis SYSTEM yerine `LocalService` ile çalışacak
  şekilde değiştirildi (v0.1.1).
- **Ne yapıldı:** WinRM + `hyperv04.cred`. `C:\Program Files\FreeMDM\freemdm.exe`, port **8097** (8080 dolu), veri
  `C:\ProgramData\FreeMDM`, servis adı `FreeMDM` (otomatik başlar). Agent APK'sı panele yüklendi. nginx'e dokunulmadı.
- **Komutlar:**
  ```powershell
  freemdm.exe service install --port 8097 --public-url http://192.168.1.4:8097
  ```
- **Doğrulama:** Ağdan panel 200, `/agent.apk` özeti aynı, servis yeniden başlatıldı, diğer servisler çalışıyor.
- **Geri dönüş:** `freemdm.exe service uninstall`, sonra iki klasörü sil.
- **Commit:** `5a93564` — Run the Windows service as LocalService instead of SYSTEM. Sürüm: v0.1.1

### 5. ManageEngine MDM Plus kaldırma (192.168.1.4)
- **Neden:** Kullanıcı istedi; kayıtlı cihaz uyarısından sonra "Hemen kaldır" (yedeksiz) seçti.
- **Ne yapıldı:** `uems_service` durduruldu, üreticinin `setup.exe` kaldırıcısı RDP oturumunda zamanlanmış görevle çalıştırıldı
  (WinRM'de pencere açamayıp takılıyor). Zorunlu neden alanına "No longer needed" yazıldı. Kalan klasör silindi.
- **Sonuç:** Sunucu, veritabanı ve portları (8020, 8383) gitti. `UEMS_Agent` ajanı duruyor: kaldırmak için OTP istiyor. OTP fark
  edilmeden `msiexec /x` denendi, takıldı; durdurulunca devam etmeye başladı, `dcagentregister -u dc` adımında kesildi ve MSI geri aldı (1603). Ajan dosyaları ve servisleri yerinde.
- **Ajan (kullanıcı onayıyla, OTP'siz, elle):** Kalan dosyaları tutan `UEMSDispatcher` ve `NativeUIHandler` kapatıldı; 3 servis
  (`sc delete`), 4 zamanlanmış görev, `C:\Program Files (x86)\ManageEngine`, kaldırma kaydı ve `WOW6432Node\AdventNet`,
  `WOW6432Node\ManageEngine` anahtarları silindi. Diğer servisler çalışıyor, yeniden başlatma yapılmadı.
- **Açık:** Terminal-5'teki iş profili cihazdan elle silinecek.

### 6. PM67 (Android 11): "Session relinquished" — agent 0.1.1
- **Neden:** Depo Terminali 0.6.0 PM66'ya (Android 6) kuruldu, PM67'de iki kez `INSTALL_FAILED_INTERNAL_ERROR: Session relinquished`
  ile düştü. Mesaj oturumun iki kez onaylandığını gösteriyor; emülatörde üretilemedi, tetikleyen kesin bilinmiyor.
- **Ne yapıldı:** Android 7–11'de Device Owner yoksa oturum yerine Android'in yükleme ekranı (`ApkProvider`, content://).
  Diğer sürümlerde aynı hata gelirse o ekrana düşer.
- **Doğrulama:** Android 11 emülatör: kurulum, vazgeç, çift dokunuş, güncelleme; 4.4: kurulum. PM67'de henüz denenmedi.
- **Canlı:** 0.1.1 agent panele yüklendi. PM67'de tarayıcıdan `/agent.apk` ile elle güncellenmeli.
- **Commit:** `ceb6c07`, sürüm v0.1.2

## Kararlar
- İşleri yalnızca sunucu hatırlar; agent yeniden başlayınca açık işleri ister ve kurulu versionCode ile karşılaştırır.
  Böylece kendini güncellerken ölse de iş kaybolmaz.
- QR'ın içeriği `http://sunucu/enroll?t=...`: kamera indirme sayfasını açar, agent aynı kodla kayıt olur.
- Yeni sürüm kendiliğinden dağılmaz, sadece "Cihaza gönder" ile gider.
- İmza anahtarı repoda DEĞİL: `C:\Users\abdus\.freemdm\` (jks + keystore.properties). Kaybolursa kurulu agent'lar
  güncellenemez; yedeklenmeli.

## Açık kalanlar / sonraki adım
- Sıfırlanmış cihazda QR ile Device Owner kurulumu (Android 7+) denenmedi.
- Gerçek el terminalinde deneme.
- İmza anahtarının yedeği.
- 192.168.1.4: ilk panel şifresi değiştirilmeli; `C:\ProgramData\FreeMDM` yedek planına alınmalı.
