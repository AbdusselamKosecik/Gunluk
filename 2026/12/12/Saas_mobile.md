# Saas_mobile — 2026-12-12

## Bağlam
Mobil v1 (commit 063c268) hiç gerçek cihazda çalışmamıştı. Hedef: iPhone'da çalıştırmak, splash ve logo eklemek, App Store paketi hazırlamak.

## Yapılanlar

### 1. Expo Go ile çalıştırma
- **Neden:** ilk kez telefonda görmek.
- **Ne yapıldı:** tarayıcıda boş ekran gelir (web hedefi yok, `react-native-web` kurulu değil). iOS Expo Go, CLI'da da aynı Expo hesabıyla (`tekbirsoft`) giriş ister.
- **Komutlar:**
  ```bash
  npx expo login --browser
  npx expo start --go --port 8081   # telefonda exp://<bilgisayar-ip>:8081
  ```

### 2. Mac'te yerel iOS derlemesi (EAS'sız)
- **Neden:** EAS kotası ve sırası olmadan build almak.
- **Ne yapıldı:** MacBook'a Tailscale + SSH anahtarıyla bağlanıldı; Node 24 kuruldu (SDK 58 en az 22.13 ister, varsayılan Node 20 korundu). Kaynak `git archive` ile `~/vuo-build/Saas_mobile` klasörüne kopyalandı.
- **Komutlar (Mac):**
  ```bash
  brew install node@24
  export PATH=/opt/homebrew/opt/node@24/bin:/opt/homebrew/bin:$PATH LANG=en_US.UTF-8
  npm ci && npx expo prebuild --platform ios --clean
  echo 'export NODE_BINARY=/opt/homebrew/opt/node@24/bin/node' > ios/.xcode.env.local
  open ios/VuoApp.xcworkspace
  ```
- **Tuzaklar:** `.xcodeproj` açılırsa yüzlerce `EXConstants.modulemap not found` hatası çıkar, `.xcworkspace` açılmalı. SSH'tan imzalama `errSecInternalComponent` verir; Run ve Archive Mac'in başında yapılır. `prebuild --clean` Run ayarını Debug'a döndürür; telefonda "No script URL provided" hatası çıkar (Metro yok). Her prebuild sonrası Product → Scheme → Edit Scheme → Run → Release seçilmeli.
- **Sonuç:** VuoApp 1.0.0 (1) iPhone 12'ye kuruldu.

### 3. Splash, logo ve mağaza ayarları
- **Neden:** Expo şablon görselleri duruyordu; App Store paketi DEV'e bağlanmamalı.
- **Ne yapıldı:** logo `Saas_erp/src/frontend/src/assets/icons/logo-fav.svg` + `logo-text.svg`'den `sharp` ile üretildi (zemin `#064745`, V `#ffae0a`, yazı beyaz). iOS splash V + VUO, Android splash yalnız V (daire maske). Simge saydamlıksız.
- **Dokunulan dosyalar:** `app.json`, `.env.production`, `src/app/login.tsx`, `assets/*`, `package.json`, `package-lock.json`, `README.md`
- **Doğrulama:** typecheck temiz, 13 test geçti, expo-doctor 20/20, simülatörde splash ve giriş ekranı görüldü, Release paketinde yalnız `https://app.vuo.app` var.
- **Commit:** `1617453` — feat: VUO logolu splash ve uygulama simgesi, magaza paketi canli sunucuya baglanir

### 4. Canlıda "Beklenmeyen hata" ile giriş sorunu
- **Neden:** DEV'de çalışan yönetici hesabının şifresi canlıda geçersiz (401 `auth.invalid_credentials`). Uygulama giriş 401'ini oturum yenilemeye yönlendirip asıl mesajı kaybediyordu.
- **Ne yapıldı:** `src/api/client.ts` yanıt yakalayıcısı `/api/v1/auth/login` ile başlayan uçlarda yenileme denemiyor; 2 test eklendi.
- **Dokunulan dosyalar:** `src/api/client.ts`, `src/api/client.test.ts`
- **Doğrulama:** testler düzeltmeden önce kırmızı, sonra yeşil (15/15); typecheck ve expo-doctor temiz. Telefonda henüz denenmedi.
- **Commit:** `7f69423` — fix: hatali sifrede 'beklenmeyen hata' yerine sunucunun mesaji gosterilir
- **Bulgu:** `app.vuo.app` TLS ara sertifikasını göndermiyor (`app-dev.vuo.app` gönderiyor). iOS kabul ediyor, Android'de bağlantı hatası beklenir. `*.vuo.app` sertifikası 27 Ocak 2027'de bitiyor.

## Kararlar
- Apple ekibi: bireysel üyelik `Z66MP49554` (`app.json` → `ios.appleTeamId`), üyelik Mart 2027'de bitiyor.
- Release paketleri canlıya (`.env.production`), geliştirme DEV'e bağlanır.

## Açık kalanlar / sonraki adım
- Mac'te Xcode: Product → Archive → Distribute App (henüz yapılmadı).
- App Store Connect: uygulama kaydı, gizlilik politikası adresi, destek adresi, ekran görüntüleri (iPad dahil, `supportsTablet: true`), inceleme için demo hesap.

## Ertelenenler (kullanıcı: "sonra ayarlarız", 19:23)
- **Canlı SSL zinciri (yapılmadı):** `app.vuo.app` ve `api.vuo.app` (.59) yalnız yaprak sertifikayı gönderiyor; `app-dev`, `www`, `cdn`, `vuo.app` tam zincir gönderiyor. Yeni sertifika gerekmiyor. Android yayınından önce düzeltilmeli.
  - Tarif: yaprak `.crt` + `http://crt.sectigo.com/SectigoPublicServerAuthenticationCADVR36.crt` (DER → PEM) birleştirilir, sunucuda `.crt` yerine bu dosya gösterilir, `.key` aynı kalır. DEV'deki aynı düzeltme: `2026/10/25/Saas_erp.md` madde 14. Birleşik dosya yerelde üretildi, `openssl verify` OK (geçici klasörde, kalıcı değil).
  - `*.vuo.app` 27 Ocak 2027'de bitiyor; Ocak başında yenilenmeli.
- **`a@a.com` e-posta onayı (yapılmadı):** panelde `/admin` → firma → üye satırı → "E-posta Onay Durumu" → Onaylı (süper admin gerekir). Hangi sunucuda olduğu doğrulanmadı.
- **Karar:** mobil uygulama `app.vuo.app`'e bağlı kalıyor.
- **App Store:** Mac'te Product → Archive → Distribute App kullanıcıda. Arşivden önce iki karar bekliyor: yalnız iPhone mu (`supportsTablet: false`), satıcı adı kişisel mi.

## 6. Push bildirimi (kullanıcı: "Push'u yap", 19:30)
- **Neden:** uygulama kapalıyken telefona haber düşmüyordu. Kurulun 27 Kasım'daki bekleyen kararı "evet" olarak kapandı; Skeptic itirazı kullanıcı kararıyla geçildi.
- **Sunucu (Saas_erp `ca749138f`, ayrı çalışma kopyası `X:/GitHub/vuo-app/wt/wtpush`):**
  - `notifications.DeviceToken` tablosu (kullanıcıya bağlı, token tekil), migration `Sprint013_PushDeviceToken`;
  - `POST /api/v1/notifications/devices` ve `/devices/unregister` (`[TenantFree]`, bürünmede yasak);
  - `NotificationPushJob` (Hangfire → Expo Push): içeriksiz yük, 15 dk sonra makbuz kontrolü, ölü cihaz silme, 30 gündür görülmeyen cihaza göndermeme;
  - push yalnız onay bekleyen fiş + genel/abonelik/ödeme/kullanım türlerinde (`NotificationCategoryDefinition.Push`);
  - `UserSessionsRevokedEvent`: şifre değişimi/sıfırlama, pasifleştirme ve token reuse'da cihazlar silinir.
- **Mobil (`f1265cc`):** `src/notifications/push-device.ts`, `use-push-notifications.ts`, `push-data.ts`, `push-status-card.tsx`; Android bildirim simgesi; çıkışta cihaz silme; Hesap ekranında izin durumu.
- **Expo:** `npx eas-cli init` ile `@tekbirsoft/vuoapp-mobile` projesi açıldı (projectId `b4c52214-d24a-40bb-ba65-2fa64fe91855`).
- **Doğrulama:** ERP `tools/verify.sh backend` rc=0 (9860 test); mobil typecheck temiz, 23 test, expo-doctor 20/20, iOS paketi derlendi. **Gerçek telefona push henüz gönderilmedi** (Apple/Firebase anahtarları yok).
- **Mac:** yeni kaynak `~/vuo-build/Saas_mobile`'a aktarıldı; yeni native modül yok, prebuild gerekmedi.
- **Kurulum adımları:** `Saas_mobile/docs/push-kurulum.md`.
- **Açık:** kullanıcı APNs anahtarı + Firebase; canlıya (.59) yayın, çünkü mobil canlıya bağlı.

## 7. Push anahtarları ve Mac'te iOS derlemesi (20:01)
- **Anahtarlar:** kullanıcı APNs `.p8` (Key ID `85BZP4X9FZ`) ve Firebase dosyalarını (proje `vuoapp-20fe2`) masaüstündeki `Keys` klasörüne koydu. `npx eas-cli credentials -p ios|android` ile Expo'ya yüklendi: Push Key ve FCM V1 `app.vuo.mobile`'a atandı. Gizli dosyalar repoda değil. Apple tarafında anahtarın geçerliliği denetlenmedi (Apple girişi yapılmadı), ilk gerçek push'ta görülecek.
- **Repo (`43604ea`):** `google-services.json`, `android.googleServicesFile`, `eas.json` (eas-cli bunsuz çalışmıyor).
- **Mac:** `~/vuo-build/Saas_mobile` güncel. `ios/.xcode.env.local` içinde `ACTION != install` ise `EXPO_PUBLIC_API_URL=https://app-dev.vuo.app`: **▶ Run → DEV, Archive → canlı**. İkisi de imzasız derlenip paketteki adresten doğrulandı. `prebuild --clean` bu dosyayı siler, yeniden yazılmalı; Run şeması da Release'e alınmalı.
- **DEV yayını ilk denemede durdu:** yeni hata kodu `Admin.ImpersonationBlocked` web hata kataloğunda yoktu (yalnız backend kapısı çalıştırılmıştı). `node scripts/extract-api-errors.mjs --write` + tr/en çeviri ile düzeltildi; `verify.sh frontend` rc=0 (4019 test). Ders: backend'e hata kodu eklenince frontend kapısı da çalıştırılmalı.

## 8. Telefona uzaktan kurulum (20:29)
- SSH'tan `xcodebuild` imzalayamıyor, ama Mac'te açık olan Xcode `osascript` ile sürülünce imzalıyor: `VuoApp.xcworkspace` → `active run destination` = iPhone → `run`.
- **Sonuç:** push'lu sürüm (DEV'e bağlı, `aps-environment: development`) iPhone 12'ye kuruldu ve çalıştığı görüldü. Push henüz denenmedi; DEV yayını (`104f86e59`) sürüyor.

## 9. Karar: yalnız canlı (kullanıcı, 20:30: "app.vuo dan gidelim", "devi kullanma")
- Mac'teki `ios/.xcode.env.local` artık yalnız `NODE_BINARY` içeriyor; Run ve Archive ikisi de `https://app.vuo.app` (bölüm 7'deki Run → DEV ayarı kaldırıldı). Yeni derlemenin paketinde yalnız canlı adresi var; Xcode'dan telefona gönderildi, ama telefon kilitli olduğundan açıldığı doğrulanamadı.
- **Push'un önündeki engel canlı sürüm:** `origin/prod` 20 Ekim (`12e673be8`), dev'den 539+ commit ve 148 migration geride. Stok fişi onay bildirimi (`OnInventoryReceiptEvents`) orada hiç yok, yani yalnız push commit'ini taşımak onay bildirimini getirmez; tam yayın gerekir. Canlıya yayın için tanımlı pipeline/runbook yok. Kullanıcı onayı bekleniyor.

## 10. Push canlıya çıktı + canlı SSL düzeldi (20:51, kullanıcı: "yapsana sen")
- **Düzeltme:** bölüm 9'daki "539 commit, 148 migration" artık geçerli değildi; başka bir oturum 20:40'ta canlıyı 1.0.2.542'ye çıkarmış (bkz. `Saas_erp.md` madde 6). Fark yalnız push commit'leri (`ca749138f`, `104f86e59`) ve tek migration'dı.
- **Yedek:** servis sunucusu `~/prod-backups/vuo-20261212-pre-1.0.2.544.dump`, `vuoapp_hangfire-20261212-pre-1.0.2.544.dump` (içerik listesi okundu; geri yükleme denenmedi).
- **Ön deneme:** `DeviceToken` upsert'i `vuo_dev` üzerinde BEGIN…ROLLBACK ile çalıştı; 544 DEV'de migration dahil açıldı.
- **SSL (.59 `~/prod`):** `certs/vuo_app.fullchain.crt` = mevcut yaprak + Sectigo DV R36; `traefik-local-tls.yml` certFile buna çevrildi (yedek `traefik-local-tls.yml.bak-20261212`). Traefik yeniden başlatmadan aldı. app ve api.vuo.app doğrulama 0 (ok).
- **Yayın:** `docker buildx imagetools create` ile `-dev:1.0.2.544` → `tekbirsoft/vuoapp-{api,spa}:1.0.2.544` + `latest`; `curl http://217.131.14.59:56806/abdusselam.kosecik/1.0.2.544`.
- **Sonuç:** pull_rc 0, up_rc 0, ~30 sn kesinti; 258 migration, kullanıcı 8 aynı; `POST notifications/devices` 404 → 401; ana sayfa 200. Canlıda oturum açılarak deneme yapılmadı.
- **Geri dönüş:** eski imaj `1.0.2.542`'yi `latest` yapıp webhook'u çağırmak yeter (yeni tablo eski sürümü bozmaz).
- **Açık:** telefonun ilk kaydı ve ilk gerçek push (telefon kilitliydi).

## 11. İlk gerçek push (21:44)
- iPhone canlıda kaydoldu (ios, 1.0.0). Expo'ya doğrudan gönderilen deneme bildiriminin bileti ve teslim makbuzu `ok`: Expo'daki APNs anahtarı geçerli, Apple bildirimi kabul etti. Ekranda göründüğünü kullanıcı teyit edecek.
- **Açık:** uygulamanın kendi akışı (onaysız stok fişi → onay yetkilisine push → dokununca fiş) canlıda denenmedi. App Store paketi (Archive), iPhone-only ve satıcı adı kararları bekliyor.

## 12. Mağaza hazırlığı (21:50)
- **Karar:** ilk sürüm yalnız iPhone (`supportsTablet: false`, Mac'teki projede `TARGETED_DEVICE_FAMILY = 1`). Sahibi "Apple'da yayınlayalım" dedi; iPad sorusuna ayrıca cevap vermedi, önerilen seçildi.
- **APK:** EAS `apk` profili, build `3d482441-3d16-4f31-9cd5-f66c93bf8919`; imza anahtarı Expo'da üretildi. Pakette yalnız `https://app.vuo.app`, Firebase ayarı ve `app.vuo.mobile` doğrulandı. Telefonda denenmedi. Kopya: masaüstü `VuoApp-1.0.0.apk`. SHA-256 `f4d02f8a828b6e76f7e624529a314b94c063b3c6d8a6864192aef13731fe5b90`.
- **iOS arşivi alınamadı:** Mac ekranı kilitli; `~/vuo-build/archive.sh` Terminal'de çalıştırılacak (SSH'tan imza olmuyor). Mac'te Apple Distribution sertifikası var.
- **İnceleme hesabı:** `app_test@vuo.app`, canlıda açıldı (şifre kaydedilmedi).
- **Metinler:** `Saas_mobile/docs/magaza.md`; gizlilik politikası taslak, yayınlanmadı.
- **Açık:** App Store Connect girişi, uygulama kaydı, gizlilik sayfası, ekran görüntüleri, gönderim; APK'nın nereden dağıtılacağı.

## 13. App Store Connect kaydı ve gizlilik sayfası (23:13)
- **Neden:** Sahibi "yayınla hacim" dedi.
- **App Store Connect:** VuoApp kaydı açıldı (Apple ID `6846532154`, SKU `vuoapp-mobile`, `app.vuo.mobile`, sürüm 1.0.0). Metinler, destek adresi, inceleme notu ve iletişim, Business kategorisi, 4+ yaş, ücretsiz, yalnız Türkiye ve gizlilik etiketi (6 veri türü, izleme yok) girildi. Etiketin **Publish** düğmesine basılmadı: önce sayfa canlıya çıkacak.
- **Gizlilik sayfası:** `Saas_erp` `6b0d2c5a6` — `/gizlilik`, derlemede üretilen statik HTML (`mobile-privacy-static.ts`, `vite.config.js`). Taslakta olmayan giriş IP'si eklendi (`RefreshToken.CreatedByIp`). Web derlemesi başarılı, 4022 test geçti; `src/features/landing` ESLint kapsamı dışında. DEV derlemesi 49021530552.
- **Karar:** yalnız Türkiye, çünkü arayüz Türkçe; AB satıcı beyanı ve Çin belgeleri gerekmiyor.
- **Açık:** sayfanın canlıya alınması; Mac kilidi → arşiv ve yükleme; inceleme hesabının şifresi (sahibi girer); ekran görüntüleri; son onayla gönderim.

## 14. Gizlilik sayfası canlıda (23:56)
- **Ne yapıldı:** `prod` dalı `6b0d2c5a6`'ya ilerletildi; yalnız `vuoapp-spa` 1.0.2.546 canlıya alındı (`imagetools create` ile DEV imajından). API 1.0.2.545'te kaldı, yeniden başlamadı; migration yok.
- **Sonuç:** pull_rc 0, up_rc 0; `/`, `/tanitim`, `/gizlilik`, `/auth/login` 200; cihaz ucu 401.
- **Geri dönüş:** `vuoapp-spa:1.0.2.545`'i `latest` yapıp webhook'u çağırmak.
