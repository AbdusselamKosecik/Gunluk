# kesimhane — 2026-11-29

## Bağlam
- Kullanıcı: "kesimhane uygulamasını kontrol edebilir misin".
- Son durum `534ddba` (25.11): pastal türü (Fabric/Desen), renk bazlı giriş, kesilecek %fazla.

## Yapılanlar

### 1. Genel kontrol
- **Komutlar:**
  ```bash
  git fetch && git status          # main = origin/main, temiz
  dotnet build                     # 0 hata (yalnız NU1902/NU1903 Pkcs 9.0.11 uyarıları, CS0618 Bitmap.Save)
  MODFEX_DB_TEST=1 MODFEX_TEST_CIKTI=<klasör> dotnet test Kesimhane.Tests   # 47/47
  ```
- **Ekranlar (headless render):**
  - Kesim listesi düzgün: kumaş sütunu, beden satırı, pastal "Desen · 2", onay durumları ve Pastal gir / Düzenle / Pastal ekle butonları görünüyor.
  - Pastal girişinde tutarsızlık bulundu (madde 2).

### 2. Hata: kat başı boşken satırlar 0 gösteriyordu
- **Belirti:** TEST01 Desen·2 kaydında (Sentez'de kat 1, beden başı 10) başlıkta "Bu pastal: 70" yazıyordu, satırlarda ise "Bu pastal 0, Fark −25". Kayıt aslında Sentez adetlerini koruyor; doğru fark −15.
- **Neden:** `VaryantSatiri.KesilecekSayi` her zaman kat başı × kat hesaplıyordu. Başlık toplamı ve `Girdi()` ise "kat başı hiç girilmemişse Sentez adedi" kuralını uyguluyordu.
- **Ne yapıldı:**
  - `PastalGirisViewModel.SentezAdetiKorunur` eklendi (= `KatBasiBos && !yeni`).
  - Satır bu durumda `Varyant.Adet` gösteriyor.
  - `ToplamKesilecek` artık satır toplamı.
  - `ToplamDegisti` korunma durumu değişince bütün satırları yeniliyor: ilk kat başı girildiğinde diğer bedenler 0'a, son kat başı silindiğinde Sentez adedine dönüyor.
- **Test (önce kırmızı):** `Kat_basi_bosken_bu_pastal_sentezdeki_adeti_gosterir`. Sonuç 48/48; render'da satırlar 10 / −15 gösteriyor.
- **Dokunulan dosyalar:** `Kesimhane/Ekranlar/PastalGirisViewModel.cs`, `Kesimhane.Tests/SentezKesimTestleri.cs`
- **Commit:** `c092fd8` — Pastal girişi: kat başı boşken satırdaki 'bu pastal' ve fark Sentez'deki adeti gösterir (başlıkla tutarlı)

### 3. Tek katlı pastal geçerli (kat ≥ 1)
- **Neden:** Kullanıcı "gevşetelim" dedi. Sentez'in kesilen kayıtlarında kat 1 (varsayılan) olduğu için, pastal no girilmiş olsa da listede "Sentez'de pastal no / kat eksik" görünüyordu. Kural 22.11'de "kat > 1" olarak konmuştu.
- **Ne yapıldı:**
  - `SentezKesim.PastalHazir` artık `Kat >= 1`; `PastalDogrula` `kat < 1` ise hata veriyor.
  - Form, kat 1 olan kayıtta kat alanını dolduruyor ve kat başını Sentez adetlerinden açıyor.
  - `KatGecersiz` metni "Kat 1 ya da daha büyük" oldu (TR/EN/AR).
  - **Malkabul de aynı kurala çekildi** (bkz. aynı günün malkabul günlüğü). Malkabul'ün kumaş verme koşulu `NumberOfPlies > 1` idi. Yalnız Kesimhane gevşetilseydi kat 1 ile onaylanan pastalın kumaşı verilmezdi.
- **Testler (önce kırmızı):**
  - `Pastal_no_ve_kat_girilmisse_hazirdir`: kat 1 hazır, kat 0 değil.
  - `Pastal_girisi_dogrulanir` (kat 0 hatalı) ve `Pastal_girdisi_dogrulanir`.
  - `Kat_basi_bosken_...`: kat alanı 1, kat başı 10.
- **Render:** TEST01 Desen · 1 ve Desen · 2 satırları "Gönderilmedi" durumunda ve "Telegram'a gönder" butonuyla görünüyor.

### 4. Paket güvenliği: SqlClient 6.1.8, Pkcs 10.0.15
- **Neden:** NU1903 uyarısı.
  - `System.Security.Cryptography.Pkcs` 9.0.11, `Microsoft.Data.SqlClient` 6.1.4 üzerinden geçişli olarak geliyordu.
  - Açık: GHSA-846f-f764-76mx / CVE-2026-84008 (.NET DoS). Yamalı sürümler 9.0.21+ ve 10.0.13+.
- **Ne yapıldı (`Directory.Packages.props`):**
  - SqlClient 6.1.4 → 6.1.8 (aynı minör sürüm, son yama; 7.x/8.0 büyük sürüm atlaması olduğu için seçilmedi).
  - `CentralPackageTransitivePinningEnabled` açıldı, Pkcs 10.0.15'e sabitlendi.
- **Doğrulama:**
  - `dotnet list Kesimhane.Desktop package --include-transitive`: Pkcs 10.0.15, SqlClient 6.1.8.
  - Build'de NU190x uyarısı kalmadı.
  - `MODFEX_DB_TEST=1 dotnet test Kesimhane.Tests`: 49/49.
- **Commit:** `bf29101` — Tek katlı pastal geçerli (kat >= 1); SqlClient 6.1.8, Pkcs 10.0.15'e sabitlendi (CVE-2026-84008)

## Kararlar
- Kat ≥ 1 yeterli. Pastalın hazır sayılması için asıl koşul pastal no'nun dolu olması.
- Pkcs için büyük SqlClient güncellemesi yerine geçişli sabitleme seçildi; risk daha düşük.

## Açık kalanlar / sonraki adım
- **Malkabul güvenlik açığı:** Malkabul hâlâ SqlClient 6.1.4 / Pkcs 9.0.11 kullanıyor; aynı yama orada da yapılmalı (kullanıcıya soruldu).
- **Beden satırı:** listedeki beden satırı hâlâ kısalıyor; kullanıcı "şimdilik gerek yok" dedi.
- **25.11'den kalanlar:**
  - TEST01 kaydı 195041'in FabricCode'u reçeteyle uyuşmuyor.
  - Kesilecek yuvarlaması teyit edilmedi.
