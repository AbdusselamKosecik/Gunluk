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

### 2. Canlı sunucu ayarı (192.70.14.2, `mfgserver`)
- **Neden:** Çalışan API'nin `PublicBaseUrl` ayarı eski adresti; PDF'teki resim linkleri açılmıyordu.
- **Erişim:** Fortinet VPN (192.70.14.0/24 rotası gerekli) + SSH root (şifre burada yazılı değil). Kurulum: `/root/selvedge/docker-compose.yml` (selvedge-web, selvedge-api, selvedge-db).
- **Ne yapıldı:** `selvedge-api` environment'ına `Api__PublicBaseUrl: "http://kk.mfggiyim.com.tr"` eklendi, yalnız API yeniden oluşturuldu. İmaj ve veritabanı değişmedi.
  ```bash
  cd /root/selvedge && cp -p docker-compose.yml docker-compose.yml.yedek-20261229
  docker compose up -d --no-deps selvedge-api
  ```
- **Doğrulama:** Ayar konteynerde görünüyor; `http://kk.mfggiyim.com.tr/` 200, `/api/surveys` 401 (beklenen). Yeni PDF üretip linke tıklanmadı.
- **Geri dönüş:** Yedeği geri kopyala, aynı `up` komutu.
- **Not:** API konteyneri "unhealthy" görünür: sağlık kontrolü `wget` kullanıyor, imajda `wget` yok. API çalışıyor; düzeltilmedi.

## Kararlar
- HTTPS değil HTTP: sunucuda 443 kapalı. Manifest'te `usesCleartextTraffic=true` zaten vardı.
- APK (`selvedge-1.0.4.81.apk`, repo kökü) git'e eklenmedi: eski APK'lar çalışma kopyasından silinmiş durumda. Yukarıdaki komutla yeniden üretilir.

## Açık kalanlar / sonraki adım
- APK telefonlara dağıtılacak.
- Watcher kuruluysa o bilgisayarda `ApiBaseUrl` güncellenecek (sunucuda Watcher konteyneri yok).
- 443 açılıp sertifika kurulursa adres https'e çevrilmeli (şifreler şu an düz HTTP ile gidiyor).
