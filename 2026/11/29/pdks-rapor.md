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

### 2. Geri alma: eski DB'ye dönüş (000180 → 000375)
- **Neden:** Kullanıcı sabahki değişikliğin geri alınmasını istedi; 000375 arada (10:54) `yara` (192.168.0.180) tarafından yeni personel "Ahmed muhamad mahmud muhamad barakat" (id 9562, Ironing) olarak eklenmişti, 1 geçişi vardı (11:56 Yuz1). Kullanıcı: "eski db ye don, dosyalardaki degisiklikleri de geri al".
- **Güvenlik yedeği:** önce mevcut hali `C:\Yedek\zkbiotime_kod_degisimi_20261125\zkbiotime_geri_donus_oncesi_20261129.bak`; Ahmed'in cihazdan gelen yüz fotoğrafı `biophoto_000375_ahmed_20261129.jpg` olarak aynı klasörde.
- **Kayıp analizi:** eski yedek (sunucu saati 10:35) sonrası yalnız 3 geçiş: 000108 ×2 (id 521879, 521880) + Ahmed ×1; admin log'da yalnız yara'nın Add işlemi.
- **Adımlar:**
  1. bio-server, bio-cache, bio-monitor, bio-proxy, bio-apache0, bio-upgrade durduruldu (bio-server durmadı; `single_user with rollback immediate` yine de restore'a izin verdi).
  2. `restore database zkbiotime from disk='...zkbiotime_000375_oncesi.bak' with replace`.
  3. Güvenlik yedeği `zkbiotime_gd` olarak geçici restore edildi → 000108'in 2 satırı `identity_insert` ile geri eklendi; `iclock_terminal.log_stamp/op_log_stamp` güncel değerlere çekildi. Böylece cihazlar eski kayıtları yeniden göndermez ve Ahmed'in 000375 geçişi muhamad'a yazılmaz. Ardından `zkbiotime_gd` silindi.
  4. Dosyalar: `biophoto\000180.jpg` (muhamad'ın asıl yüzü) → `biophoto\000375.jpg` (Ahmed'inkinin üstüne yazıldı); `000180.jpg` silindi.
  5. Servisler başlatıldı; bio-server ve bio-cache yeniden başlatıldı.
  6. Cihaz komutları (3042, 3043): DELETE USERINFO 000180, DELETE USERINFO 000375, UPDATE USERINFO 000375 (muhamad), BIODATA Type 9 `zk_bio_data_0000009924_00`, BIOPHOTO 000375.
- **Sonuç:** DB'de 9561 = 000375 muhamad; 9562 (Ahmed) yok; bugün 000108 3 geçiş, 000375 1 geçiş (08:23).
- **Yan etki:** Ahmed'in BioTime kaydı ve 11:56 geçişi silindi; gerekirse yara yeniden (başka kodla) eklemeli.

### 3. 000376 → 000180 (Mervat Rasheed Mohamed)
- **Neden:** Arkadaşın itirazı üzerine kontrol: 000376 = Mervat (id 3049, 2025-01-19'da asmaa 5055 ile ekledi; 25.11 ~18:00'de bizim tarafımızdan 5055→000376). 000375 o sabah 09:22'de yara tarafından muhamad'a verilmişti. Kullanıcı Mervat'ı 000180'e taşımayı istedi; yedek alınmadı (kullanıcı: "sabahki yedek" — en yakın: `zkbiotime_geri_donus_oncesi_20261129.bak`).
- **DB:** `kod_degistir.sql` `(N'000376', N'000180')` → kisi 1, 769 geçiş, 769 ep, COMMIT. Fotoğrafı yok.
- **Cihaz (3042, 3043):** DELETE USERINFO 000376; UPDATE USERINFO 000180 Name=Mervat Rasheed Mohamed; BIODATA Type 8 (avuç) Index 0–4 `zk_bio_data_0000003412_0x` → 14 komut, hepsi return 0, kuyruk boş.
- **Durum:** 000375 muhamad ramadan dayf hasan, 000180 Mervat Rasheed Mohamed, 000376 boş.
