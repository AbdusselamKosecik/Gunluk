# Saas_mobile — 2026-12-13

## Bağlam
App Store gönderimi sürüyor (önceki adımlar: 2026/12/12, madde 12-14).

## Yapılanlar

### 1. iOS paketi (00:38-00:43)
- **Ne yapıldı:** Mac kilidi açılınca `~/vuo-build/archive.sh` Terminal'de çalıştı, sonra `export.sh` (yerel IPA, kontrol için) ve `upload.sh` (`destination: upload`). Build 1.0.0 (1), App Store Connect'te sürüme bağlandı.
- **Doğrulama:** Apple Distribution imzası, `aps-environment: production`, yalnız iPhone, bundle içinde yalnız `https://app.vuo.app`. Yüklemede React, ReactNativeDependencies ve hermesvm için dSYM uyarısı var (hazır çerçeveler, engel değil).
- **Ders:** Ekran kilitliyken gönderilen `do script` komutları kuyrukta bekliyor ve kilit açılınca hepsi birden çalışıyor (4 çakışan derleme oldu; hepsi durdurulup tek arşiv alındı).

### 2. App Store Connect
- Gizlilik etiketi yayınlandı (sahibinin onayıyla). İnceleme şifresini sahibi girdi.

### 3. Örnek veri ve gerçek push akışı
- `app_test` oturumuyla test firmasına örnek veri girildi: stok tipi `IPL`, tür `PAMUK`, birim seti Ağırlık (KG), kart `IP-30-1`, depo `01`, 4 onaysız Mal Alım İrsaliyesi (`INV-2026-3001-000001..4`).
- Her fiş için `NotificationPushJob.SendAsync` başarıyla tamamlandı ve makbuz kontrolü planlandı. Telefonda göründüğünü sahibi teyit edecek.

### 4. Bildirimler ekranı hatası (00:59)
- **Belirti:** Sahibi: telefonda fişler geliyor, Bildirimler ekranı hata veriyor. Bildirime dokununca da fiş açılmıyordu (tek bildirim aynı uçtan filtreyle çekiliyor).
- **Kök neden:** `GetNotifications.cs` önce `NotificationResult`'a projeksiyon yapıp sonra Gridify uyguluyordu; `orderBy=createdAt desc` ve `filter=id=` SQL'e çevrilemiyor, 500. Web bu parametreleri göndermediği için fark edilmemiş.
- **Çözüm:** filtre ve sıralama entity üzerinde, projeksiyon en sonda (`GetCurrentAccounts` deseni). `GetNotificationsPostgresTests` (gerçek PostgreSQL): önce 3/4 kırmızı, sonra 4/4 yeşil. Uygulama paketi değişmiyor, yalnız sunucu.
- **Commit:** `Saas_erp` dev, "fix(notifications): bildirim listesi sıralama ve filtreyle 500 vermiyor". Canlıda: 1.0.2.547 (01:29, sahibinin onayıyla; migration yok, önce yedek alındı, API ~25 sn'de döndü). Simülatörde Bildirimler ekranı canlıya karşı hatasız açıldı.

### 5. iOS build 2 ve ekran görüntüleri
- Bildirimler başlığındaki kesilen yazı "Tümü okundu" oldu, `buildNumber` 2 (`Saas_mobile` `d04d13f`). `~/vuo-build/store.sh` = archive + export + upload. Build 2 yüklendi ve sürüme bağlandı.
- Görüntüler iPhone 17 Pro Max simülatöründen `simctl` ile (ekranlar `vuoapp://approvals`, `vuoapp://receipt/<id>` bağlantılarıyla açıldı). App Store Connect ana boyut olarak 1206x2622 istiyor; 1320x2868 görüntüler bu boyuta küçültüldü. Yüklenen 3 görüntü: onaylar, fiş, ana sayfa.

### 6. App Store incelemesine gönderim (08:52)
- **Karar (sahibi):** tüm dünya; AB beyanı sonraya, Çin kapalı ("A" seçeneği). Paket dili zaten `tr`, yeni paket gerekmedi.
- Ülkeler: 147 (175 eksi 27 AB eksi Çin). İlk kayıt "All" seçimini alıp çıkarmaları almadı (175 oldu); ikinci kayıtta 28 ülke çıkarıldı, sayfa yenilenip 147 doğrulandı.
- Mac ve Vision Pro kapatıldı (ilk sürüm yalnız iPhone).
- 1.0.0 (2) "Waiting for Review"; Apple 48 saate kadar sürebilir diyor, sonuç e-postayla gelir, onaydan sonra otomatik yayın.
- **Commit:** `e87b8ae` (`docs/magaza.md`)

### 7. Android / Google Play hazırlığı
- **Karar (sahibi):** dağıtım Google Play, **kişisel** geliştirici hesabı (D-U-N-S yok). APK'yı gerçek telefonda sahibi deneyecek.
- Eski `Followe` (2024) ve `Uzman Adres` (2025) Play hesapları hareketsizlikten kapalı; aynı Gmail'de kayıt sayfası oraya döndüğü için yeni bir Google hesabı gerekiyor. Ücret 25 USD.
- Kişisel hesapta üretim öncesi 12 kişi x kesintisiz 14 gün kapalı test şart.
- `app.json` versionCode 2 (`a3a6cc8`); `npx eas-cli build -p android --profile apk` başlatıldı.
- Play simgesi, kapak görseli ve kısa açıklama: `docs/magaza/`, `docs/magaza.md` (`889e970`). Görseller `assets/icon.png`'den Pillow ile üretildi.

### 8. Play Console kaydı
- Yeni hesap gerekmedi: `info@vuotech.com` üzerinde açık kişisel hesap **VuoTech** vardı. Uygulamayı ve üç beyanı sahibi onaylayıp oluşturdu. Google 12 kişi x 14 gün kapalı testi bu hesapta da istiyor.
- Formlar dolduruldu (ayrıntı `docs/magaza.md`, `7d80751`). Mağaza girişi taslak: metin, simge, kapak var; telefon görüntüsü yok.
- `eas build` APK (`e52fc025`) ve AAB (`cc74f50e`) versionCode 2 bitti; ikisinde de yalnız `https://app.vuo.app`, reklam kimliği izni yok. Telefonda henüz denenmedi.

### 9. Android simülatörü, klavye hatası, versionCode 3
- **Neden:** Play ekran görüntüleri için sahibi simülatör istedi. Bu bilgisayarda `Vuo_Telefon` AVD'si elle yazıldı (`~/.android/avd`, android-34 google_apis, 1080x1920 = Play'in istediği 9:16); mevcut AVD'lere dokunulmadı.
- **Bulunan hata:** Android'de klavye şifre alanını ve düğmeyi kapatıyordu. Sebep: uçtan uca çizimde pencere klavyeye göre küçülmüyor, `KeyboardAvoidingView` Android'de `behavior` almıyordu. `src/app/login.tsx`: iki platformda `padding` + `ScrollView`.
- `app.json`: `blockedPermissions` (SYSTEM_ALERT_WINDOW, READ/WRITE_EXTERNAL_STORAGE), versionCode 3. Commit `01c192b`.
- **Doğrulama:** typecheck, 23 test, expo-doctor temiz; APK 3 simülatörde klavye açıkken düğme görünüyor; üç izin pakette yok.
- Play: satıcı durumu ve IARC anketi sahibinin onayıyla kaydedildi. Yalnız ekran görüntüleri kaldı.

## Açık kalanlar
- Simülatörde `app_test` girişi (şifreyi sahibi yazar), ekran görüntüleri, Play mağaza girişini tamamlama.
- AAB 3'ü kapalı teste yükleme (sahibi sürükler), 12+ test kullanıcısı.
- Gerçek Android telefonda deneme; iPhone'da bildirime dokunma teyidi; Apple inceleme sonucu.
- App Store AB ülkeleri: satıcı (DSA) beyanı.

### Android girişi: canlı TLS zinciri tamamlandı (12:48)
- **Belirti:** Android 14 simülatöründe girişte "Sunucuya ulaşılamadı". Ağ, DNS ve 443 sağlamdı.
- **Neden:** canlı zincir Sectigo Root R46'da bitiyordu; Android 14 (Eylül 2023 yaması) kök listesinde R46 yok. Cihazın kök listesiyle `openssl verify`: error 20.
- **Ne yapıldı (kullanıcı onayıyla, .59 `~/prod`):** `certs/vuo_app.fullchain.crt` = yaprak + DV R36 + R46 (USERTrust imzalı). Kaynak: `http://crt.sectigo.com/SectigoPublicServerAuthenticationRootR46.p7c`, içinden issuer'ı USERTrust RSA olan. Ardından `traefik-local-tls.yml` yerinde yeniden yazıldı; Traefik yeniden başlamadan aldı.
- **Yedek / geri dönüş:** `certs/vuo_app.fullchain.crt.bak-20261213` geri kopyalanır, yml yeniden yazılır.
- **Doğrulama:** app ve api.vuo.app üçlü zincir veriyor; `/`, `/auth/login`, `/gizlilik` 200; Android kök listesiyle doğrulama 0 (ok); simülatörde giriş açıldı, 4 bekleyen fiş göründü.
- **Dikkat:** sertifika 2027-01-27'de bitiyor, yenilemede üç sertifika birlikte konur.

### Play: ekran görüntüleri ve kapalı test
- Simülatörden 1080x1920 iki görüntü (Onaylar, Stok fişi) alındı, mağaza girişine eklendi, taslak kaydedildi. Hiçbir fiş onaylanmadı.
- Kapalı test (Alpha) ülkesi: Türkiye. Google'a bir şey gönderilmedi.
- **Commit:** `14c1038`
- **Açık:** yapay zekâ öğe beyanı (kullanıcı), AAB 3'ün yüklenmesi (kullanıcı), ~15 Gmail adresi, incelemeye gönderme onayı.

### Play: kapalı test sürümü hazır (15:02)
- Kullanıcı AAB 3'ü yükledi. Sürüm sayfasındaki 2 hata (kontrol paneli adımları, tam açıklama) mağaza girişinin taslakta kalmasındandı; "Öğeleri etiketleme" seçilip giriş kaydedilince ikisi de gitti.
- Türkçe sürüm notu eklendi, sürüm kaydedildi. Yayın özetinde 13 değişiklik bekliyor, **Google'a gönderilmedi**.
- **Commit:** `2e56f05`
- **Açık:** test kullanıcıları (~15 Gmail), incelemeye gönderme onayı.

### Play: 12 kişi şartı, D-U-N-S ve dahili test (19:30)
- **Neden:** sahibi 12 kişiyle kapalı test yapmak istemiyor. Şart yalnız 13.11.2023 sonrası kişisel hesaplarda; kuruluş hesabında D-U-N-S zorunlu.
- **D-U-N-S:** Türkiye'de tek yetkili CRIF (<https://www.crif.com.tr/duns-numarasi/>, dunstalep@crif.com). Ön başvuru formunu sahibi gönderdi. Ücretsiz seçenek ~30 iş günü; hızlı seçenek ücretli (Şikayetvar'da 8.760-30.000 TL, resmi fiyat değil).
- **Dahili test:** Play Console > Dahili test'te sürüm 3 (1.0.0) kitaplıktaki AAB'den taslak olarak hazırlandı, yayınlanmadı. Tek uyarı: test kullanıcısı yok.
- Kapalı testin 13 değişikliği gönderilmedi.
- **Commit:** `15cdfa7`
- **Açık:** dahili test Gmail adresleri ve yayın onayı; CRIF yanıtı; Google'a soru (şahıs şirketi kuruluş hesabı açabilir mi, taşınan uygulamada şart kalkar mı); eski hesap için geri açma talebi (hareketsizlikten kapalı).

### Apple: Guideline 2.1 ek bilgi istedi (21:58)
- **Ne istendi:** gerçek telefonda ekran kaydı ve 7 soruya yanıt (yeni uygulama). Hata bildirilmedi. 3.2 (yalnız belirli firmalar için uygulama) genel hatırlatma listesinde geçiyor; metinde uygulamanın tek firmaya özel olmadığı yazıldı.
- **Ne yapıldı:** yanıt metni koddan ve gizlilik sayfasından doğrulanarak `docs/app-review-yanit.md` içine yazıldı. Apple'a henüz gönderilmedi.
- **Commit:** `3967df4`
- **Açık:** sahibi iPhone'da ekran kaydı alacak; sonra yanıt + Notes alanı.
