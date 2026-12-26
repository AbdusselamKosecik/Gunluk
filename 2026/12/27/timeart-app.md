# timeart-app — 2026-12-27

## Bağlam
Kullanıcı PDKS (giriş-çıkış) için webde ve kapıda ne gerektiğinin sade bir planını istedi. Bugün yalnız plan yapıldı, kod yazılmadı.

## Yapılanlar

### 1. PDKS planı
- **Neden:** Bugün okumalar yalnız Excel/CSV ile ya da `POST /api/punches` (`X-Device-Key`) ile geliyor; kapıda çalışan bir cihazımız yok.
- **Ne yapıldı:** Mevcut kod incelendi (`server/api/src/hr.rs`, `server/core/src/timesheet.rs`, `server/api/src/drivers.rs`, `mobile/`), hukuk ve donanım webden araştırıldı, plan yazıldı.
- **Dokunulan dosyalar:** `docs/pdks-plan.md`
- **Sonuç / doğrulama:** Plan depoda. Hukuk bilgileri çoğunlukla haber ve özetlerden; resmi metinleri avukat teyit etmeli.
- **Commit:** `a8a598b` — PDKS planı: telefonla QR + Bluetooth giriş, kart yedek, Mısır'da yüz

## Kararlar
- **Ana yöntem personelin kendi telefonu:** tablet değişen QR gösterir ve Bluetooth ile değişen kod yayınlar; ikisi de doğruysa giriş kabul edilir. QR fotoğrafı göndererek kandırmayı önler.
- **Kart yedek**, 13,56 MHz. Telefonunu kullanmak istemeyen kart okutur.
- **Türkiye'de yüz tanıma yok:** KVKK 2026/921 sayılı ilke kararı, rıza olsa bile mesai takibinde biyometriye izin vermiyor.
- **Yüz tanımada ilk ülke Mısır;** PDPC lisans/izni ve yazılı rıza gerekiyor, avukat onayına kadar kapalı kalacak.
- Şimdilik yalnız giriş-çıkış kaydı; kapı ve turnike açma yok.
- Önerilen deneme cihazı: Samsung Galaxy Tab Active5 Pro (fiyat ve stok doğrulanmadı).

## Açık kalanlar / sonraki adım
- Kullanıcı "başla" deyince 1. adım: sunucu ve web (`019_pdks.sql`, cihaz başına ayrı anahtar, ekranlar).
- Tablet ve 10 kart siparişi; Apple Developer ve Google Play Console hesapları (mobil uygulama mağazalarda yok).
- Mısırlı avukata: yüz için PDPC izni ve personel verisinin Türkiye'deki sunucuda tutulması.
