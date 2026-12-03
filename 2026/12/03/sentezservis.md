# sentezservis — 2026-12-03

## Yapılanlar

### Sentez kullanıcısıyla giriş (mf-s.uzmanadres.com)
- **Neden:** Kullanıcı: "https://mf-s.uzmanadres.com/giris bunuda sentezle giris yapmamiz lazim."
- **Ne yapıldı:** `Core/Guvenlik/SentezGirisi.cs` — Meta_User'dan kullanıcı kodu + MD5(UTF-16LE(trim)) parola (KameraKontrol/FortiMac ile aynı), rol 01 = yönetici; Sentez'e yazmaz, ulaşılamazsa sessizce yerel girişe düşer. `KimlikServisi.GirisYapAsync`: önce Sentez; tutarsa yerel `dbo.kullanicilar`'da kayıt yoksa açılır (parola_hash = "sentez", hiçbir parolayla eşleşmez; rol 01→yonetici, diğer→izleyen), pasifse girilemez, sonra rol Kullanıcılar ekranından yönetilir. Tutmazsa eski yerel giriş (admin hesabı yedek). Giriş ekranına "(Sentez kullanıcı kodu / parolası)" ipucu.
- `deploy/uzaktan-yayimla.ps1 -KayitliKimlik`: Get-Credential yerine cmdkey ile kayıtlı kimlik (betik etkileşimsiz çalışınca şifre penceresi açılamıyordu).
- **Doğrulama:** 7 birim testi geçti; canlıya kuruldu (C:\Server\SentezServis, :81), geçersiz kullanıcı 401; canlı SentezCore'da sorgu çalışıyor (44 kullanıcı, 1 tanesi rol 01). Gerçek kullanıcıyla girişi kullanıcı deneyecek.
- **Not:** /api/surum saati sunucu saat dilimiyle 1 saat geri görünüyor; betik "TARIHLER TUTMUYOR" uyarısı verdi ama dosyalar kopyalandı.
- **Commit:** `8cf793b`
