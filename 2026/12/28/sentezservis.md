# sentezservis — 2026-12-28

## Bağlam
Depo personeli için el terminali (WarehouseMobil) kullanıcıları açılacaktı. 9 kişilik liste geldi.

## Yapılanlar

### 1. Depo kullanıcıları (Meta_User, SentezCore2026)
- **Neden:** Terminal giriş listesi `SentezRepo.users()` ile Meta_User'dan gelir: IsDeleted=0, IsUserRole=0, InUse=1, Password dolu.
- **Kontrol:** Ahmet Adalar (Dep-2, RecId 12) ve Selin Akın (Etc-16, RecId 106) zaten vardı. Kullanıcı kararı: ikisi olduğu gibi kalsın.
- **Ne yapıldı:** 7 kullanıcı Dep-1 (RecId 11) satırı şablon alınarak INSERT...SELECT ile açıldı. RoleId=7, InUse=1, PwdChangeAfterUse=1, InsertedBy=1.
  Geçici şifre `1234`; karma = MD5(UTF-16LE(şifre)) büyük harf hex (WarehouseMobil `Crypto.sentezHash` ile aynı).
  - 112 Dep-7 Melek İŞLER, 113 Dep-8 Medine MELİKOĞLU, 114 Dep-9 Nazife SUNCAR, 115 Dep-10 Şevval KESKİN,
    116 Dep-11 Büşra YILDIZ, 117 Dep-12 Resul AYDIN, 118 Dep-13 Ümran UĞURLU
- **Not:** Meta_UserRight/Access/GroupItem/Roles'de Dep-1 için kayıt yok; yetki Meta_User.RoleId'den.
- **Doğrulama:** Terminal sorgusunun filtresiyle 7'si de listede çıktı.
- **Bağlantı:** 100.78.229.48 üzerinden sa girişi reddedildi (18456); VPN ile 192.168.1.3 çalıştı.

## Açık kalanlar
- Kullanıcılar ilk girişte 1234'ü değiştirmeli.
