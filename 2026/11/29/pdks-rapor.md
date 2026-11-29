# pdks-rapor — 2026-11-29

## Bağlam
Kullanıcı: "PDSK de 000375 i 000180 olarak degistirebilirmisin". ZKBio Time (192.168.0.2, DB zkbiotime).

## Yapılanlar

### 1. Kişi kodu 000375 → 000180
- **Neden:** Kullanıcı isteği (personel numarası düzeltmesi).
- **Ön kontrol:** 000180 hiçbir personelde yok. 000375 = id 9561 "muhamad ramadan dayf hasan", 5 geçiş kaydı (25–29.11), `photo` alanı boş, yalnız `auth_files\biophoto\000375.jpg` var, biodata id 9924 Type 9 (görünür ışık yüz, MajorVer 39 / MinorVer 3).
- **Yedek:** `C:\Yedek\zkbiotime_kod_degisimi_20261125\zkbiotime_000375_oncesi.bak` (backup ... with compression).
- **DB:** `pdks-rapor/kod-degisimi/kod_degistir.sql` şablonu; `{{VALUES}}`=`(N'000375', N'000180')`, `{{SADECE}}`='', `{{UYGULA}}`=1; sunucuda `sqlcmd -S . -E -d zkbiotime -I -b -i` → kisi 1, iclock_transaction 5, ep_eptransaction 5, COMMIT.
- **Fotoğraf:** `biophoto\000375.jpg` → `biophoto\000180.jpg` kopyalandı.
- **Cihaz komutları:** `iclock_terminalcommand(content, commit_time, terminal_id)` → terminal 3042 ve 3043 için (alanlar TAB ile ayrılmış):
  - `DATA DELETE USERINFO PIN=000375`
  - `DATA UPDATE USERINFO PIN=000180 Name=muhamad ramadan dayf hasan Pri=0 Passwd= Card= TZ=0000000000000000 Grp=1 Verify=-1`
  - `DATA UPDATE BIODATA Pin=000180 No=0 Index=0 Valid=1 Duress=0 Type=9 MajorVer=39 MinorVer=3 Tmp=zk_bio_data_0000009924_00`
  - `DATA UPDATE BIOPHOTO PIN=000180 Type=9 Format=1 Url=iclock/doc/biophoto/000180.jpg`
- **Sonuç / doğrulama:** 8 komutun hepsi `iclock_terminalcommandlog`'da return_value 0, kuyruk boş.
- **Commit:** kod değişmedi (yalnız günlük).

## Kararlar
- Type 9 (yüz) için komut biçimi, loglardaki 000118 örneğinden alındı; Type 8 (avuç) olan önceki değişimlerden farklı.

## Açık kalanlar / sonraki adım
- Kişinin cihazda 000180 ile yüz okutup geçebildiği sahada kontrol edilmeli.
- Den'de (DENDATA) aynı kişinin sicili ayrıca değiştirilecekse bu ayrı iş.
