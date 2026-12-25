# paketlemesevkiyatmobil — 2026-12-25

## Bağlam
0.1.0 (Sevkiyat, Depo Sayım) dün paketlendi. Müşteri ek istek yaptı: ilk koli okutulunca sipariş onaylansın, siparişin kolileri belleğe
alınsın, sonraki okutmalarda ekranın tamamı renkle "bu siparişte / değil" desin, Bitir deyince temizlensin.

## Yapılanlar

### 1. Kontrol kararı ve Sentez okumaları
- **Neden:** Karar cihazda, ağ beklemeden verilsin; Sentez'e hiçbir şey yazılmasın.
- **Ne yapıldı:** `SiparisKontrol.okut(kod)` → `Renk.YESIL` (siparişte, ilk okutma), `KIRMIZI` (siparişte yok), `SARI` (daha önce okutuldu).
  İki okuma sorgusu: `koliSiparisleri(kod)`, `siparisKoliKodlari(siparisId)`. "Siparişte var" kuralı `UZM_Sevkiyat_BoxRead` ile aynı:
  `Erp_BoxItem.OrderReceiptItemId` → `Erp_OrderReceiptItem.OrderReceiptId`. Koli başlığındaki `OrderReceiptId` kullanılmaz.
- **Dosyalar:** `cekirdek/SiparisKontrol.kt`, `veri/SentezJdbc.kt`, testleri.
- **Commit:** `cf24759`

### 2. Ekran
- **Ne yapıldı:** Menüye üçüncü düğme **Kontrol**. Akış: ilk koli → sipariş aranır (kolide birden fazla sipariş varsa seçtirilir) →
  "Sipariş X, N koli. Kontrol başlasın mı?" → tam ekran renk (durum ve gezinme çubukları dahil) → Bitir onayı → temiz.
  Durum `Uygulama.kontrol` alanında: menüye dönülse de sürer.
  Pencere açıkken okutulan koli sayılmaz, hata sesi çalar. Sarının sesi çift bip.
- Klavye gibi yazan okuyucu ve 400 ms çift okutma süzgeci `OkutmaActivity`'den ortak `OkuyucuEkrani` tabanına taşındı.
- **Dosyalar:** `ekran/{KontrolActivity,OkuyucuEkrani,OkutmaActivity,MenuActivity}.kt`, `res/layout/ekran_kontrol.xml`, `okuyucu/Okuyucu.kt`.
- **Commit:** `75a3e33` (0.2.0, versionCode 2)

### 3. Test
- **Komutlar:**
  ```bash
  bash test-db/kur.sh
  export JAVA_HOME="/c/Program Files/Android/openjdk/jdk-21.0.13.1"
  PSM_TEST_DB=1 ./gradlew --configuration-cache :app:testDebugUnitTest :app:lintDebug :app:assembleDebug :app:assembleRelease
  ```
- 28 test geçti, canlı sunucu testi atlandı. Kurallar bilerek bozulunca yeni testler düştü.
- Android 14 emülatör, release APK: yeşil, kırmızı, sarı, siparişsiz ilk koli, iki siparişli koli, pencere açıkken okutma, aynı okutmanın iki
  yoldan gelmesi, klavye gibi okuyucu, menüden dönüş, ağ kapalıyken okutma, Bitir / Vazgeç, 7.000 kolilik sipariş.
  Kontrol öncesi ve sonrası tablo özetleri (`checksum_agg`) aynı: yazma yok. Sevkiyat okutması taşımadan sonra da çalışıyor.
- Karşılaşılanlar: `jdk-21.0.8` kurulumu bozuk (`jvm.cfg` açılmıyor), `21.0.13.1` kullanılıyor. Test konteyneri düzgün kapanmayınca
  `SentezLive` kaydı kaybolup dosyası kalmıştı; `create database ... for attach` ile bağlanınca `kur.sh` yeniden çalıştı.

### 4. Paket
- `X:\Gitlab\fredericTr\paketlemesevkiyatmobil-0.2.0-2026-12-25-75a3e33.apk` (2,5 MB). İmza 0.1.0 ile aynı, üzerine kurulur.

## Kararlar
- Aynı APK, adı "Kontrol", Sentez'e kayıt yok, ikinci okutma sarı (kullanıcı).
- Liste yalnız bellekte (kullanıcı, 2. yol): uygulama kapanırsa kontrol baştan başlar.
- Sevk edilmiş koli de siparişteyse yeşil; depo seçilmez; siparişe sonradan eklenen koli kırmızı çıkar.

## Açık kalanlar / sonraki adım
- Gerçek el terminalinde deneme (sesler dahil) ve canlı veride Kontrol denemesi yapılmadı.
- Müşterinin Kontrol'ü işin hangi anında kullanacağı söylenmedi; eksik koli listesi istenirse eklenir.
- Dünden kalan: kısıtlı SQL kullanıcısı canlıda, kalıcı imza anahtarı.
