# Saas_mobile_depo — 2026-12-13

## Bağlam
Yeni uygulama **VuoApp Depo**: eski el terminali ve mağaza programlarının yerine (LiveBox, LiveCounting*, LiveShipment, LiveWarehouse*, PocketLive*, PocketShipment*, ReturnReceiptSC, TransferOutflow, PocketShop). Standart: `Saas_mobile` (Expo SDK 58, Expo Router, TS strict). Sözleşme: `Saas_erp/docs/design/2026-12-13-eski-mobil-uygulamalar-yeni-mobil.md` bölüm A.

## Yapılanlar
1. **İlk sürüm** (`39b067e`): okutma alanı (terminal okuyucu + kamera), mal kabul 3001, sevk 3052, iade 3003/3002, sayım (çevrimdışı SQLite kuyruğu), iki adımlı transfer, koli, stok sorgu, bekleyenler.
2. `ba72452` sunucunun gerçek yanıtlarıyla eşleme.
3. `d90b995` **hata:** para birimi yalnız `TRY` aranıyordu; `TL` kullanan firmada fiş açılamazdı. Artık varsayılan → TRY → TL (sunucuyla aynı).
4. `4aecc46` sunucu hata metinleri Türkçe: `scripts/error-texts.mjs` web kataloğundan üretir.

## Doğrulama
`npx tsc --noEmit`, `npm test` (44), `npx expo-doctor` (20/20), `npm run core:check`, Android export. Gerçek cihazda denenmedi.

## Açık kalanlar
EAS projesi ve mağaza kaydı, gerçek el terminalinde okuyucu denemesi, tartılı barkod düzeninin sahadan teyidi. `.env.example`/`.env.production` bilerek commit edilmedi; API adresi `eas.json`'da.
