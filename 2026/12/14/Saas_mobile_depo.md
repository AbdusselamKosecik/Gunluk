# Saas_mobile_depo — 2026-12-14

## Bağlam
Sahibi üç yeni uygulamanın (Depo, Garson, Saha) App Store ve Google Play'e konmasını istedi.

## Yapılanlar
### 1. EAS projesi ve ilk APK
- **Ne yapıldı:** `npx eas-cli@latest init --non-interactive --force` ile `@tekbirsoft/vuoapp-depo` açıldı. Aracın app.json'a eklediği gereksiz `asyncRoutes` ve izin satırları alınmadı, yalnız `projectId` kaldı.
- **Komut:** `npx eas-cli@latest build -p android --profile apk --non-interactive --no-wait` (imza anahtarı Expo'da üretildi, sunucu canlı).
- **Doğrulama:** typecheck, testler, expo-doctor 20/20, core:check temiz. Sunucu uçları canlıda (girişsiz istek 401).
- **Derleme:** `30c4b5df` bitti: <https://expo.dev/artifacts/eas/YTe0loV9tiZN3KpEC4psuRIAmmnu0DJdHD1G0uiCv_g.apk> (cihazda açılmadı)
- **Commit:** `9e3a7e4` — chore: EAS proje kimligi

### 2. Uygulamaya özel simge
- **Neden:** dört uygulamada simge aynıydı, telefonda ve mağazada ayırt edilmiyordu.
- **Ne yapıldı:** V logosu aynı, zemin ve işaret farklı (#0B3B66, koli); açılış ekranı rengi de değişti. Üretici: `Saas_mobile/scripts/app-icons.py` (`79c747a`).
- **Doğrulama:** önizlemeye bakıldı, expo-doctor 20/20.
- **Commit:** `032b2f8`

## Açık kalanlar
- Gerçek cihazda deneme (hiç yapılmadı), mağaza ekran görüntüleri, canlıda örnek verili inceleme hesabı.
- Gizlilik sayfası yalnız VuoApp Mobil'i anlatıyor; bu uygulamanın verileri eklenmeli.
- Yeni simge ilk APK'da yok; sonraki derlemede gelir.
- Örnek veri: sahibi onayladı, canlıda `app_test` web girişi bekleniyor.
- App Store / Play kaydı açılmadı, mağazaya bir şey gönderilmedi.
