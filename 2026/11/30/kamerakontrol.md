# kamerakontrol — 2026-11-30

## Bağlam
Kullanıcı panel kullanıcı adını/parolasını sordu (kullanıcı adı `admin`, parola PBKDF2 özet — okunamaz). Ardından: "tüm uygulamaları Sentez kullanıcılarıyla ayarla". Karar (kullanıcı): kullanıcı, parola ve rol Sentez'den; Sentez rolü **01 Yonetici** → yönetici, diğerleri normal kullanıcı (izleyici); başka roller proje bazlı sonra.

## Yapılanlar

### 1. Giriş Sentez kullanıcılarıyla
- **Sentez yapısı (salt okunur):** `Meta_User` içinde `IsUserRole=1` satırlar rol: 1148 '01' Yonetici, 1149 '02' Kullanici, 1135 OnlySql. Kullanıcının rolü `Meta_User.RoleId` (+ boş `Meta_UserRoles`). 44 kullanıcı, hepsinde 32 hane MD5 parola; **01 rolünde kimse yok** (34 rolsüz, 10 OnlySql).
- **Ne yapıldı:** `Kimlik/SentezGirisi.cs` (MD5(UTF-16LE(trim)) büyük hex — onaymerkezi `SentezGirisi` ile aynı; `Degerlendir` saf fonksiyon, `DogrulaAsync` sorgusu RoleId veya Meta_UserRoles'ta '01' → yönetici). Ayar `KameraKontrol:SentezBaglantiCumlesi`. `/api/oturum/giris` Sentez'e bakar; `/kurulum` her zaman `Gerekli=false`; `/api/kullanici` uçları, Kullanıcılar sekmesi/diyaloğu, `KullaniciDeposu`, PBKDF2 `Parola` kaldırıldı (`Rol.cs`, `KullaniciKaydi.cs` kaldı). `dbo.Kullanici` tablosuna dokunulmadı (kullanılmıyor).
- **Doğrulama:** `SentezGirisiTests` (4) önce derleme hatasıyla kırmızı, sonra yeşil; suite 74/74. Sorgu canlı Sentez'de salt okunur denendi (44 kullanıcı, yönetici 0).
- **Commit:** `e95a395` (push: main). **Sunucuya kurulmadı.**

## Açık kalanlar
- Kurulumdan önce: Sentez'de en az bir kullanıcıya rol 01 verilmeli (yoksa kimse yönetici olamaz → yüz tanıma/kanal ayarı yapılamaz); sunucu `appsettings.Production.json`'a `SentezBaglantiCumlesi` eklenmeli (salt okunur login yeterli).

### 2. Geçiş listesi + canlı kurulum (12:10)
- `Meta_UserRoles` sorgudan çıkarıldı (boş; sunucu SQL login'i okuyamıyor → giriş hata verirdi). Geçiş için `KameraKontrol:YoneticiKodlari` (Sentez kodu listede ise yönetici). Test 75/75. Commit `53a1ebf`.
- **Sunucu:** `appsettings.Production.json` yedeklendi (`.yedek-<tarih>`), `SentezBaglantiCumlesi` = Selvedge'in bağlantısı + Database=SentezCore (sunucuda üretildi, ekrana yazılmadı; Meta_User okunduğu doğrulandı: 44), `YoneticiKodlari` = Selvedge `Sentez:AdminUserCodes` (Sentez, ADM-01..03).
- `yayinla.ps1` → robocopy `_guncelleme\kamerakontrol` → `servis-kur.ps1 -Hedef C:\Server\KameraKontrol -Port 8090` (200). Yanlış parolayla giriş → "Sentez kullanıcı kodu veya parolası hatalı." (Sentez'e ulaşıyor).

### 3. "6 karakter" uyarısı (12:25)
- **Neden:** Kullanıcı girişte 6 karakter uyarısı aldı. Kodda ve sunucunun verdiği giris.html'de minlength yoktu → tarayıcı önbelleğindeki eski sayfa.
- **Ne yapıldı:** Program.cs `UseStaticFiles` → .html/.js için `Cache-Control: no-cache`. Commit `752a23e`, canlıya kuruldu; başlık ve minlength yokluğu doğrulandı.
