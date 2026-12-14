# Saas_mobile_garson — 2026-12-15

## Bağlam
Hedef: uygulamayı Apple ve Google'a yüklemek. Görselleri sahibi sonra verecek.

## Yapılanlar

### 1. Android mağaza paketi
- **Neden:** Play AAB ister; önceki APK eski simgeliydi.
- **Komut:** `npx eas-cli@latest build -p android --profile production --non-interactive` (build `eb2af8ec-2c08-4ba9-b9b7-72128425408d`)
- **Sonuç:** bitti, versionCode 1; pakette canlı adres var, DEV yok. Yerel kopya: `Downloads/vuoapp-play/`.

### 2. Kullanılmayan iOS izin metinleri
- **Neden:** expo-secure-store (Face ID) ve Saha'da expo-location (hareket) İngilizce varsayılan metin ekliyordu; uygulama bunları kullanmıyor.
- **Ne yapıldı:** `app.json` içinde `faceIDPermission: false` (Saha'da ayrıca `motionUsagePermission: false`).
- **Doğrulama:** typecheck, test, expo-doctor 20/20, core:check temiz.
- **Commit:** `eea550e`

### 3. App Store kaydı ve iOS
- Paket kimliği `app.vuo.garson` kaydedildi, App Store Connect kaydı açıldı.
- Mac'te imzasız deneme derlemesi başarılı. İmzalı arşiv ve yükleme: Saas_mobile `scripts/mac-ship3.sh`, Mac kilidi açılınca çalışır.

## Açık kalanlar
- Mac kilidi açılınca yükleme sonucu doğrulanacak.
- Play kaydı: iki beyanı sahibi işaretleyecek, sonra AAB yüklenecek.
- Örnek veri, mağaza metni, ekran görüntüsü, gizlilik sayfası.
