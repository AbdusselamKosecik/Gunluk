# Saas_mobile_garson — 2026-12-13

## Bağlam
Yeni uygulama **VuoApp Garson**: PocketRest'in yerine. Standart `Saas_mobile`. Sözleşme bölüm C (ERP'de yeni restoran modülü).

## Yapılanlar
1. **İlk sürüm** (`9f8139c`): masalar, adisyon, sipariş, ödeme, taşıma/ayırma, mutfak fişleri.
2. `703bc42` sunucunun gerçek yanıtlarıyla eşleme. **Hata:** cevapsız ödemeden sonra gelen sürüm çakışması "kesin ret" sayılıyordu, çift ödeme olabilirdi. `isDefinitiveError(e, attemptedBefore)` ile belirsiz istek aynı kimlikle yeniden gönderiliyor.
3. `5e30299` kişi sayısını azaltmak yetki ve neden ister; iptal miktarı tam sayı.
4. `a4077f1` sunucu hata metinleri Türkçe.

## Doğrulama
tsc temiz, 34 test, expo-doctor 20/20, core:check aynı, Android export. Gerçek cihazda denenmedi.

## Açık kalanlar
Adisyon mali belge değildir (yazarkasa bağlantısı yok), stok/finans kaydı yapılmaz, set menü ve otel/müşteri kartı kapsam dışı. EAS ve mağaza kaydı yok.
