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
- Canlıya uygulama: madde 3.
- **Commit:** `4f97358` (mobil), `9bc216d` (paketlemevesevkiyat)

### 3. Canlıya uygulama (15:08-15:12, kullanıcı onayıyla)
- **Kontrol:** Canlı prosedür 24.12 kopyasıyla aynıydı; kilit yoktu.
- **Yedek:** `yedek_canli_UZM_Sevkiyat_Sayim_BoxRead.sql`; canlıda `dbo.Yedek_20261228_3299_Kalem` (1365) ve `_Varyant` (3033).
- **Prosedür:** `01` uygulandı (15:09:26). Geri alınan deneme okutmasında yer doğru yazıldı.
- **00003299 (RecId 1028127, depo 04-08):** 1361 kolinin yeri 19 partide, 3 sn'de yazıldı. Yer dışında değişen satır 0, adet 19.849 aynı.
  Koli kartında yeri olmayan 4 koli boş: 2026062201096908260007, 2026062201096903860001, 2026062201096903860002, 2026081101096929400001.
- **Stok etkisi:** Sentez fiş 16'yı stoğa ekler. Depo 26 stoğu sayımla zaten 39.634'tü; yer stoğu 19.787 → 39.581 oldu. Mükerrerlik sayımın kapanışında çözülmeli.
- **14 adetlik koli:** Kalem de varyant da 14; uygulama doğru okuyor, 0.2.2 bunu değiştirmez. Kayıt fiziksel içerikle uyuşmuyor.
- **Varyantsız kalem:** 0. Kalem/varyant adedi farklı: 1 koli.
- **Geri alma:** `03_3299_yerleri_geri_al.sql`, prosedür için `01_..._geri_al.sql` (`paketlemevesevkiyat/sql/2026-12-28-sayim-depo-yeri/`).

## Kararlar
- Varyantı olmayan kalem normalde olmaz (kullanıcı); böyle kalem adede katılmaz.

## Açık kalanlar / sonraki adım
- Kısıtlı kullanıcı canlıda açıldıysa, APK'dan önce: `GRANT SELECT ON dbo.Erp_BoxItemVariant TO [uzm_sevk_mobil]`.
- Sayım fişinin eski stokla nasıl kapatılacağı kullanıcıya soruldu; o zamana kadar depo 04-08 stoğu çift.
- `sa` şifresi sohbette paylaşıldı, değiştirilmeli.
- `dbo.Yedek_20261228_3299_*` tabloları iş bitince silinebilir.
