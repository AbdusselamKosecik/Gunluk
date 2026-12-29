# muftelif — 2026-12-29

## Bağlam
Eski Selvedge'in adresi `https://mfg.nasilbu.com` idi ve mobil APK'da sabitti. Bu alan adı artık DNS'te çözülmüyor. Kullanıcı sistemin `http://kk.mfggiyim.com.tr/` ile çalışmasını istedi.

## Yapılanlar

### 1. Selvedge adresi kk.mfggiyim.com.tr oldu + mobil 1.0.4.81
- **Neden:** Eski ad çözülmüyor. Yeni adres eski Selvedge'i sunuyor (`/` 200, `/api/surveys` 401 = giriş gerekli, beklenen).
- **Ne yapıldı:** Mobil sabit adres ve varsayılan sunucu ayarı (HTTP/80), API `PublicBaseUrl` + koddaki varsayılan, Watcher `ApiBaseUrl` değişti. Mobil sürüm 1.0.4+77 → 1.0.4+81.
- **Dokunulan dosyalar:** `Selvedge/src/selvedge_mobil/lib/data/api/api_client.dart`, `lib/app/app_state.dart`, `lib/core/version.dart`, `pubspec.yaml`, `Selvedge.Api/appsettings.json`, `Selvedge.Application/QaReports/QaReportService.cs`, `Selvedge.Reports/Models/QaReportRenderData.cs`, `Selvedge.Watcher/` (appsettings, WatcherOptions, README)
- **Komutlar:**
  ```bash
  # jdk-21.0.8 kurulumu bozuk (lib/jvm.cfg yok); 21.0.13.1 kullan
  export JAVA_HOME="C:/Program Files/Android/openjdk/jdk-21.0.13.1"
  cd Selvedge/src/selvedge_mobil && /c/flutter/bin/flutter.bat build apk --release --no-pub
  ```
- **Sonuç / doğrulama:** APK içinde yeni adres var, nasilbu yok; versionCode 81; imza 1.0.4.77 ile aynı. API derlendi; .NET testleri 13/13 ve 36/36. Telefonda denenmedi.
- **Commit:** `74e8b51` (dal: feature/sentez-planing-gruplar)

## Kararlar
- HTTPS değil HTTP: sunucuda 443 kapalı. Manifest'te `usesCleartextTraffic=true` zaten vardı.
- APK (`selvedge-1.0.4.81.apk`, repo kökü) git'e eklenmedi: eski APK'lar çalışma kopyasından silinmiş durumda. Yukarıdaki komutla yeniden üretilir.

## Açık kalanlar / sonraki adım
- APK telefonlara dağıtılacak.
- Sunucudaki API'nin `Api:PublicBaseUrl` ayarı ve kurulu Watcher'ın `ApiBaseUrl` ayarı güncellenecek.
- 443 açılıp sertifika kurulursa adres https'e çevrilmeli (şifreler şu an düz HTTP ile gidiyor).
