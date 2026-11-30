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

### 2. Geçiş listesi + canlı kurulum (12:10)
- KameraKontrol ile aynı: `Meta_UserRoles` çıkarıldı, `ServisPlanlama:YoneticiKodlari`. Test 38/38. Commit `291d7c7`.
- **Sunucu:** config yedeği + aynı iki ayar. Sunucuda servis NSSM (`C:\Server\ServisPlanlama`, servis `ServisPlanlama`). `servis-kur.ps1` PS 5.1'de ayrıştırılamadı (BOM'suz UTF-8) → elle: yedek `C:\Server\_yedek\ServisPlanlama-20261130-1110`, Stop-Service, robocopy (`appsettings.Production.json` hariç), Start-Service. `/api/oturum/kurulum` false, yanlış parola → Sentez mesajı.
- `servis-kur.ps1`'e BOM eklendi: commit `b3879a7`.

### 3. "6 karakter" uyarısı (12:25)
- **Neden:** Kullanıcı girişte 6 karakter uyarısı aldı. Kodda ve sunucunun verdiği giris.html'de minlength yoktu → tarayıcı önbelleğindeki eski sayfa.
- **Ne yapıldı:** Program.cs `UseStaticFiles` → .html/.js için `Cache-Control: no-cache`. Commit `907c3a1`, canlıya kuruldu; başlık ve minlength yokluğu doğrulandı.
