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
