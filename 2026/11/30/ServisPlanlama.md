# ServisPlanlama — 2026-11-30

## Bağlam
Kullanıcı: "tüm uygulamaları Sentez kullanıcılarıyla ayarla". Karar: kullanıcı/parola/rol Sentez'den; rol **01 Yonetici** → yönetici, diğerleri → günlük giriş (`giris`).

## Yapılanlar

### 1. Giriş Sentez kullanıcılarıyla
- **Ne yapıldı:** KameraKontrol ile aynı `Kimlik/SentezGirisi.cs` (rol `Giris`), ayar `ServisPlanlama:SentezBaglantiCumlesi`, `/api/oturum/giris` Sentez'e bakar, `/kurulum` → `Gerekli=false`, `/api/kullanici` ve `KullaniciDeposu`/`KullaniciGirdisi`/PBKDF2 `Parola` kaldırıldı; Ayarlar'daki Kullanıcılar tablosu/diyaloğu yerine "kullanıcılar Sentez'den" notu (TR/EN/AR). Giriş sayfası "Sentez kullanıcı kodu / parolası". Mesajlar.cs çevirileri güncellendi; eski parola testi silindi. README güncel.
- **Doğrulama:** `SentezGirisiTests` kırmızı → yeşil; suite 37/37.
- **Commit:** `11ce2ca` (yanlışlıkla yalnız `Parola.cs → Rol.cs` adı) + `7b3180c` (asıl değişiklik). Push: main. **Sunucuya kurulmadı.**

## Açık kalanlar
- Sentez'de rol 01 ataması ve sunucu ayarına `SentezBaglantiCumlesi` eklenmesi, sonra yayın (yayinla.ps1).
