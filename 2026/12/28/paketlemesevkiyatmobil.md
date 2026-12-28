# paketlemesevkiyatmobil — 2026-12-28

## Bağlam
Sayımda 2026061501096907770001 kolisi okutulunca kolide 4 ürün varken 14 adet göründüğü bildirildi (0.2.1).

## Yapılanlar

### 1. Koli adedi varyant toplamından okunuyor (0.2.2)
- **Neden:** Ekran `Erp_BoxItem.Quantity` toplamını gösteriyordu; sevk ve sayım prosedürleri fişe `Erp_BoxItemVariant.Quantity` yazıyor.
  İkisi farklıysa ekran fişi tutmaz.
- **Ne yapıldı:** `SentezJdbc.koliAdedi()` ortak ifadesi; `okut`, `kontrol` ve `sevkKolileri` bunu kullanıyor. Prosedürlere dokunulmadı.
- **Dokunulan dosyalar:** `veri/SentezJdbc.kt`, `SentezJdbcTest.kt`, `sql/01_mobil_kullanici.sql`, `README.md`, `app/build.gradle.kts`
- **Komutlar:**
  ```bash
  bash test-db/kur.sh
  export JAVA_HOME="/c/Program Files/Android/openjdk/jdk-21.0.13.1"
  PSM_TEST_DB=1 ./gradlew :app:testDebugUnitTest --rerun
  ./gradlew :app:lintDebug :app:assembleRelease
  ```
  `--rerun` şart: `PSM_TEST_DB` Gradle girdisi değil, önbellekten "atlandı" sonucu gelebiliyor.
  Docker Desktop yolu: `%LOCALAPPDATA%\Programs\DockerDesktop\Docker Desktop.exe`.
- **Sonuç / doğrulama:** Yeni test eski kodda düştü (4 yerine 14), düzeltmeyle 36 test geçti; canlı test atlandı. Emülatör ve cihazda denenmedi.
- **Commit:** `117df14`. APK: `X:\Gitlab\fredericTr\paketlemesevkiyatmobil-0.2.2-2026-12-28-117df14.apk`

## Kararlar
- Varyantı olmayan kalem normalde olmaz (kullanıcı); böyle kalem adede katılmaz.

## Açık kalanlar / sonraki adım
- Bu kolinin canlı kaydı görülmedi, 14'ün nedeni doğrulanmadı. Varyantsız/uyumsuz kalemleri bulan SQL kullanıcıya verildi.
- Kısıtlı kullanıcı canlıda açıldıysa, APK'dan önce: `GRANT SELECT ON dbo.Erp_BoxItemVariant TO [uzm_sevk_mobil]`.
