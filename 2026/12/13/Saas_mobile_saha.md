# Saas_mobile_saha — 2026-12-13

## Bağlam
Yeni uygulama **VuoApp Saha**: LiveRoute.App, PocketRoute, LilaTicariMobile ve Nitro'nun saha satış kısmı. Standart `Saas_mobile`. Sözleşme bölüm B.

## Yapılanlar
1. **İlk sürüm** (`e322523`): günün rutu, müşteriler, ziyaret başlat/bitir (yalnız ön planda konum), sipariş, araçtan satış/iade, tahsilat, günüm, araç stoğu. Fiyat, depo, kasa istemciden gönderilmez.
2. `78e8ea5` sunucunun gerçek yanıtlarıyla eşleme.
3. `f752865` sunucu hata metinleri Türkçe.

## Doğrulama
tsc temiz, 28 test, expo-doctor 20/20, core:check aynı, Android export. Gerçek cihazda denenmedi.

## Açık kalanlar
Bluetooth yazıcı, promosyon, çevrimdışı satış ve e-irsaliye kapsam dışı. EAS ve mağaza kaydı yok. `.env` dosyaları commit edilmedi.
