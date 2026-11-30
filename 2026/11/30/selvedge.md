# selvedge — 2026-11-30

## Bağlam
Kullanıcı: "tüm uygulamaları Sentez kullanıcılarıyla ayarla". Karar: kullanıcı/parola/rol Sentez'den; rol **01 Yonetici** → yönetici, diğerleri normal kullanıcı.

## Yapılanlar

### 1. Sentez rolü → Admin
- **Durum:** Selvedge girişi zaten Sentez `Meta_User` (kod + MD5 UTF-16LE parola, kayıt Sentez RecId ile) üzerindeydi; eksik olan rol.
- **Ne yapıldı:** Her girişte Sentez rol kodları okunur (`Meta_User.RoleId` + aktif `Meta_UserRoles`); `Sentez:AdminRoleCodes` (varsayılan `["01"]`) içindeyse Admin verilir, değilse Admin geri alınır. Diğer Selvedge rolleri (Mezuraci, Supplier, Reporter, User, QualityControl) korunur; rolsüze QualityControl (eskisi gibi). Geçiş için `Sentez:AdminUserCodes` listesi korunur (Sentez'de 01'de kimse yok).
  Dosyalar: `Infrastructure/Sentez/SentezUserDirectory.cs`, `Application/Auth/AuthService.cs`, `Application/Common/SentezRoles.cs` (yeni), `SentezOptions.cs`, `ISentezUserDirectory.cs`, `db/kurulum/9001_yetki.sql` (Meta_UserRoles GRANT), `deploy/KURULUM.md`, `deploy/appsettings.Production.ornek.json`, yeni `tests/Selvedge.Tests` (slnx'e eklendi).
- **Tabletler:** aynı `/api/auth/login`; istemci/APK değişmedi.
- **Doğrulama:** 19/19 test. Rol sorgusu canlıda denenmedi (yerelde SQL girişi yok).
- **Commit:** `1db4cc8` (push: main). **Sunucuya kurulmadı.**

## Açık kalanlar / kullanıcı kararı
- Ekrandan elle verilen Admin artık girişte silinir (01 veya AdminUserCodes yoksa).
- AdminUserCodes listesi 01 atamaları sonrası boşaltılsın mı; normal kullanıcıya "User" rolü de eklensin mi; Meta_UserRoles CompanyId süzmesi.
- Deploy: yayinla.ps1 → sunucuda sql-1-yetki.cmd (DBA) → servis-kur.ps1.

### 2. Canlı kurulum (12:13)
- `yayinla.ps1` → robocopy `_guncelleme\selvedge` (appsettings hariç) → yedek `C:\Server\_yedek\Selvedge-Modfex-Servis-20261130-1113` → Stop `SentezSelvedge` → robocopy (appsettings*.json hariç) → Start; `/` 200, yanlış parola 401.
- `sql-1-yetki.cmd` (Meta_UserRoles GRANT) çalıştırılmadı (DBA gerekir); giriş çalışıyor, yalnız Meta_UserRoles dikkate alınmaz (tablo boş).

### 3. Tablete mobil kurulum (14:05)
- Tablet SM-X110 (`R83XB0S3C7Y`) USB ile bağlı. Kuruluydu: 1.0.6 (22.11). Depodaki mobil kod da 1.0.6+7 (`5491a8d`'den beri değişmedi).
- `deploy/build-apk.ps1` → `publish/modfex-qc-1.0.6.7.apk`, `adb -s R83XB0S3C7Y install -r` (Success, veriler korunur), uygulama açıldı. Splash üreticinin değiştirdiği `web/index.html` geri alındı.
