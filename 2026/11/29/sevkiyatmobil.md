# sevkiyatmobil — 2026-11-29

## Bağlam
Kullanıcı: "sevkiyatı güncellermisin, mobili taktım" — USB ile bağlanan PM66'ya (adb seri 39916cf0) güncel sürüm kurulumu.

## Yapılanlar

### 1. PM66'ya güncel APK kurulumu
- **Ne yapıldı:** main `8b1898e` (origin ile aynı, çalışma ağacı temiz) release APK derlendi, `adb -s 39916cf0 install -r` ile üstüne kuruldu
  (Success), uygulama açıldı (süreç çalışıyor).
  ```bash
  dotnet publish SevkiyatMobil.Android -c Release -o <dir>
  adb -s 39916cf0 install -r <dir>/com.modfex.sevkiyatmobil-Signed.apk
  ```
- **Not:** adb PATH'te yok: `%LOCALAPPDATA%/Android/Sdk/platform-tools/adb.exe`. Bu cihaz 21.11'deki 1ed69882'den farklı bir PM66.
- **Kod değişikliği yok.**
