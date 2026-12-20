# paketleme — 2026-12-20

## Bağlam
Kullanıcı: "Paketleme için exe çıkarır mısın, güncelleme için" (masaüstü). Son dağıtım yaması 10.11.2026 (koli-qr-b); 29.11–10.12 işleri
(`65bde79`…`ebf8688`) henüz dağıtılmamıştı.

## Yapılanlar

### 1. Masaüstü tam paket
- **Kaynak:** main `ebf8688` (kod değişikliği yok, çalışma kopyası temiz).
- **Komutlar:**
  ```bash
  dotnet test Paketleme.Tests
  powershell -ExecutionPolicy Bypass -File dagitim/yayinla.ps1 -Hedef <dagitim>/paketleme-win-x64-yeni
  ```
- **Sonuç / doğrulama:** 217 test geçti, 60 DB testi atlandı (MODFEX_DB_TEST verilmedi). Zip bütünlüğü tamam (270 dosya).
  Yayınlanan exe açıldı, pencere "Modfex — Paketleme"; giriş ve baskı denenmedi.
- **Paket:** `dagitim/paketleme-win-x64-2026-12-20.zip` (85 MB; git'e girmez).
- **İçerik (10.11'den beri):** Koli QR çok renk/beden, order no, üst boşluk, model arası 2 boş sıra; yeni logo;
  tek tek okutma + ağırlık denetimi (UZM_Ayar TekTekOkuma, yoksa kapalı); kaydırılabilir okutma ekranı; Arapça RTL düzeltmeleri.

## Kararlar
- **Yama değil tam paket:** SDK güncellenmiş, çalışma zamanı 10.0.12 → 10.0.16; SHA256 karşılaştırmasında 270 dosyadan yalnız 22'si aynı.
  Yalnız Paketleme*.dll kopyalanırsa sürümler karışır.
- Yeni yayın `dagitim/paketleme-win-x64` (sonraki yamanın tabanı); eski yayın geri dönüş için `dagitim/paketleme-win-x64-2026-11-10`.
- Ayarlar `%LOCALAPPDATA%/Modfex/<kod>/ayarlar.json`'da; program klasörü değişince korunur. 10.11'den beri db/ betiği değişmedi.

## Açık kalanlar / sonraki adım
- Makinelere kurulum kullanıcıda. Gerçek Zebra'da Koli QR baskısı ve terazili tek tek okutma denenmeli.
- NuGet uyarısı: System.Security.Cryptography.Pkcs 9.0.11 bilinen açıklar (NU1902/NU1903, yüksek); güncellenmedi.

### 2. Koli QR: sıralama (13:05)
- **Neden (kullanıcı):** "etiket yazdırmada KoliQr'da sıralama ekler misin, koli numarasına göre".
- **Ne yapıldı:** "Sıralama" seçimi: Koli no (artan, varsayılan) / Koli no (azalan) / Yükleme (yeni önce, eski davranış).
  `KoliQrEtiketi.Sirala` + `enum KoliQrSiralama`; rakamlar sayı olarak (`CompareOptions.NumericOrdering`, EXP9 < EXP10). Bellekte
  sıralanır, seçimler korunur; baskı liste sırasıyla. Seçim `ayarlar.json` `KoliQrSiralama` (0/1/2). Metinler TR/EN/AR.
- **Dokunulan dosyalar:** `Paketleme/Ekranlar/{KoliQrView.axaml,KoliQrViewModel.cs,UygulamaMetinleri.cs,Veri/KoliQrEtiketi.cs}`,
  `Paketleme/Ortak/Veri/Ayarlar.cs`, `Paketleme.Tests/{KoliQrEtiketiTestleri,EkranGoruntusuTestleri}.cs`, `.gitignore`.
- **Sonuç / doğrulama:** 220 test geçti (3 yeni), 60 DB testi atlandı; ekran TR/AR resimde görüldü, exe açıldı. Yazıcıda/canlı listede denenmedi.
- **Commit:** `c14b34f`
- **Paketler (dagitim/):** `paketleme-yama-2026-12-20-koli-qr-siralama.zip` (1,9 MB; yalnız bu sabahki 2026-12-20 tam paketi üstüne),
  `paketleme-win-x64-2026-12-20-b-koli-qr-siralama.zip` (tam). Taban `paketleme-win-x64` bu sürüm.
- **Kılavuz:** Dokuman `501e538` — metin + resimler TR/EN/AR, tek dosyalık HTML'ler yenilendi.

### Açık (2)
- Liste hâlâ en son yüklenen 3000 koliyle sınırlı (TOP, InsertedAt); sıralama bu 3000 içinde.
- Model değişiminde 2 boş sıra kuralı sürüyor: numara sırasında modeller karışıksa boş etiket artar.
- Doküman sitesi yayınlanmadı: \\10.250.1.1\c$ erişilemedi. Önce Dokuman'daki commit'siz `site/resimler.csv` değişikliği (~1800 satır
  eksilme, bu iş öncesinden) incelenmeli, sonra `olustur.py` + `yayinla.ps1`.

### 3. Dokuman: Depo HTML'inde eksik Satın Alma bölümü
- Tek dosyalık Depo HTML'i yeniden üretilince karantina/tahsis anlatımı düştü: 08.12'de `06-satin-alma-masaustu.md`'ye taşınmış ama
  `kilavuz/html-olustur.py` GRUPLAR listesine eklenmemişti. Eklendi, HTML yenilendi. **Commit:** `df42545`
