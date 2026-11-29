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

## Açık kalanlar / sonraki adım
- **Kat 1 olan kayıtlar:** Sentez'in kesilen kayıtlarında kat 1 (varsayılan). Bu kayıtlar listede "Sentez'de pastal no / kat eksik" görünüyor, pastal no girilmiş olsa bile. Kat ≥ 2 kuralı teyit edilmeli.
- **Paket güvenlik uyarısı:** `System.Security.Cryptography.Pkcs` 9.0.11 için NU1903 (yüksek) uyarısı var; paket güncellenebilir.
- **Beden satırı:** listede beden satırı hâlâ kısalıyor (ipucunda tamamı görünüyor).
- **25.11'den kalan:** TEST01 kaydı 195041'in FabricCode'u reçeteyle uyuşmuyor; kesilecek yuvarlaması da teyit edilmeli.
