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

### 2. Sayım satırlarında depo yeri
- **Neden:** 00003299 sayım fişinin satırlarında depo yeri boş. `UZM_Sevkiyat_Sayim_BoxRead` yalnız `InWarehouseId` yazıyordu, `InWarehouseLocationId` hiç yazılmıyordu.
- **Karar (kullanıcı):** Yer, koli üstündeki yerdir (`Erp_Box.WarehouseLocationId`).
- **Ne yapıldı:** Prosedür bu yeri kaleme ve varyanta yazar; yer sayılan depoya ait değilse boş bırakır. Eski fiş için doldurma betiği (`@Uygula=0` listeler, `1` yazar).
- **Dokunulan dosyalar:** `paketlemevesevkiyat/sql/2026-12-28-sayim-depo-yeri/` (01, 01_geri_al, 02, README); burada `test-db/01_sema.sql`, `02_prosedurler.sql`, `SentezJdbcTest.kt`. APK değişmedi.
- **Sonuç / doğrulama:** Yeni test eski prosedürde düştü, yenisinde 37 test geçti. Doldurma betiği test veritabanında denendi (Sentez tetikleyicileri orada yok).
- **Canlıya uygulanmadı:** bu makineden 192.168.1.22'ye giriş yok (Windows oturumu reddedildi).
- **Commit:** `4f97358` (mobil), `9bc216d` (paketlemevesevkiyat)

## Kararlar
- Varyantı olmayan kalem normalde olmaz (kullanıcı); böyle kalem adede katılmaz.

## Açık kalanlar / sonraki adım
- Bu kolinin canlı kaydı görülmedi, 14'ün nedeni doğrulanmadı. Varyantsız/uyumsuz kalemleri bulan SQL kullanıcıya verildi.
- Kısıtlı kullanıcı canlıda açıldıysa, APK'dan önce: `GRANT SELECT ON dbo.Erp_BoxItemVariant TO [uzm_sevk_mobil]`.
- Canlıda sırayla: `01_UZM_Sevkiyat_Sayim_BoxRead.sql`, sonra `02_fis_depo_yeri_doldur.sql` (önce listele, sonra uygula).
