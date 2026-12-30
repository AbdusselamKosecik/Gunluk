# WarehouseMobil — 2026-12-30

## Yapılanlar

### 1. Zebra yazıcı durum kontrolü
- 9100'e `~HS`: 01 .30, 03 .32, 04 .33, 05 .34, 06 .36 hepsi ulaşılabilir, kâğıt/kapak/duraklatma hatası yok.

### 2. 06'nın baskı ayarları 01/03/05'e kopyalandı (SGD)
- Okuma: `! U1 getvar "<ad>"` (TCP 9100). Yazma: `! U1 setvar "<ad>" "<değer>"` + `^XA^JUS^XZ` (kaydet).
- Kopyalanan: media.printmode=tear off, media.speed=3.0, print.tone=100 (ZPL koyuluk 20), ezpl.power_up_action=no motion, ezpl.head_close_action=feed.
- Bilerek kopyalanmayan: ağ ayarları, zpl.left_position (03'te 23; uygulama 23 nokta kaydırmayı buna göre çözmüştü), zpl.label_length (kalibrasyonla ölçülür). 04'e dokunulmadı.
- Önceki değerler (geri dönmek için):
  - 01: rewind, 4.2, tone 0, power_up feed, head_close feed
  - 03: rewind, 3.0, tone 25, power_up no motion, head_close feed
  - 05: rewind, 3.0, tone 25, power_up length, head_close feed
- Doğrulama: tekrar okununca üçünde de 06 ile aynı.

### 3. 03 ve 04 de eşitlendi (kullanıcı: hepsi aynı kâğıt + şablon)
- 03: zpl.left_position 23→0 (şablon tüm etiketi tek resim ^FO0,0 basıyor; barkod zaten resim içinde, kaymaya gerek kalmadı).
- 04: left_position 23→0, printmode tear off, speed 3.0, tone -20→100, power_up feed→no motion, head_close calibrate→feed, label_length_max 39→15.
- Doğrulama: 5 yazıcının bu ayarları birebir aynı.
- Not: şablon her baskıda `^MD8^PR3` gönderiyor → efektif koyuluk 20+8=28 (maks 30). Fazla koyu çıkarsa yazıcı tone düşürülür ya da ^MD8 kaldırılır.

### 4. Açılışta kâğıt hizası
- Sorun: .30 yeniden başlayınca etiket boşluğu koparma çubuğunda değil ortada kaldı (power_up_action=no motion).
- Ne yapıldı: 5 yazıcıda `ezpl.power_up_action=feed` (açılışta bir sonraki boşluğa ilerler) + `^JUS`; .30'a `~JC` kalibrasyon.
- Etiket boyu ölçümü: 01 1309, 03 1317, 04 1320, 05 1335, 06 1316 nokta.
- Hâlâ kayıksa: `ezpl.tear_off` (şu an 0) ile koparma noktası ayarlanır.
