# Saas_mobile_saha — 2026-12-14

## Bağlam
Sahibi üç yeni uygulamanın (Depo, Garson, Saha) App Store ve Google Play'e konmasını istedi.

## Yapılanlar
### 1. EAS projesi ve ilk APK
- **Ne yapıldı:** `npx eas-cli@latest init --non-interactive --force` ile `@tekbirsoft/vuoapp-saha` açıldı. Aracın app.json'a eklediği gereksiz `asyncRoutes` ve izin satırları alınmadı, yalnız `projectId` kaldı.
- **Komut:** `npx eas-cli@latest build -p android --profile apk --non-interactive --no-wait` (imza anahtarı Expo'da üretildi, sunucu canlı).
- **Doğrulama:** typecheck, testler, expo-doctor 20/20, core:check temiz. Sunucu uçları canlıda (girişsiz istek 401).
- **Derleme:** `62156f0d` bitti: <https://expo.dev/artifacts/eas/tE7iWz_WvS_TPfzxMfuhfaAGHAMAlqzRMCG3HZVlMDs.apk> (cihazda açılmadı)
- **Commit:** `b06760f` — chore: EAS proje kimligi

### 2. Uygulamaya özel simge
- **Neden:** dört uygulamada simge aynıydı, telefonda ve mağazada ayırt edilmiyordu.
- **Ne yapıldı:** V logosu aynı, zemin ve işaret farklı (#43297A, konum iğnesi); açılış ekranı rengi de değişti. Üretici: `Saas_mobile/scripts/app-icons.py` (`79c747a`).
- **Doğrulama:** önizlemeye bakıldı, expo-doctor 20/20.
- **Commit:** `623c888`

## Açık kalanlar
- Gerçek cihazda deneme (hiç yapılmadı), mağaza ekran görüntüleri, canlıda örnek verili inceleme hesabı.
- Gizlilik sayfası yalnız VuoApp Mobil'i anlatıyor; bu uygulamanın verileri eklenmeli.
- Yeni simge ilk APK'da yok; sonraki derlemede gelir.
- Örnek veri: sahibi onayladı, canlıda `app_test` web girişi bekleniyor.
- App Store / Play kaydı açılmadı, mağazaya bir şey gönderilmedi.
