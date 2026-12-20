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
