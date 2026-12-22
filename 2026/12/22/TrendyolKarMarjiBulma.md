# TrendyolKarMarjiBulma — 2026-12-22

## Bağlam
Trendyol `partner.trendyol.com/pricing/rate-card` ekranını değiştirdi: Ürün ve Plus komisyon tarifeleri
tek tabloda. Uzantı v1.5.0 satırları eşliyordu (10/10) ama kutular bozuktu. Hedef: yeni ekrana uyum.

## Yapılanlar

### 1. v1.6.0 — birleşik rate-card ekranı
- **Neden (gerçek sayfada Chrome ile incelendi):**
  - Kart (`.rate-card-tariff-card`) dikey flex, `.rate-card-tariffs-ranges` flex-basis 180px, `.price-box`
    flex-basis 0% → kutunun `flex:0 0 100%` değeri yüksekliğe uygulanıp fiyatın üstüne biniyordu.
  - Model kodu artık `div.product-info-code` > "Model Kodu:" + `span`; eski span regex'i null veriyordu.
  - Plus sütunu `.ty-plus-price-range-column`, seçimi `.ty-plus-price-range-column-square` (radio-button değil).
  - API kaleminde yeni: `tyPlusPrices{plusPrice, plusCommission, active}` (ty-plus'ta dizi, burada nesne),
    `commissionWithTyPlus`, `totalEarning`.
  - Rozet metni her taramada yeniden yazılıyor, MutationObserver'ı tetikleyip sonsuz tarama yapıyordu.
- **Ne yapıldı:**
  - `partner.js`: `modelKoduOku` (yeni alan, yoksa eski span), `SECENEK` seçicisi Plus karesini de kapsar
    (kutuda `"tarife":"plus"`), satır çapası `.product-info-code`, rozet yalnız metin değişince yazılır.
  - `partner-veri.js`: rate-card özetine `plusFiyat, plusKomisyon, plusAktif, hakEdis`.
  - `partner.css` (yeni, manifest `css`): `:has(.tkm-radyo-json)` ile kart ve üst kapları height:auto,
    `.price-box`/ranges `flex:0 0 auto`, kutu `flex:none` 10px.
- **Dokunulan dosyalar:** `partner.css`, `src/partner.js`, `src/partner-veri.js`, `manifest.json`, `README.md`,
  `test/partner-veri.test.js`, `test/ornek/rate-card-plus.json` (gerçek yanıttan kısaltıldı)
- **Komutlar:** `npm test`
- **Sonuç / doğrulama:** npm test 16/16. Gerçek sayfada CSS ve seçiciler elle enjekte edildi: 10 ürün × 5 seçenek =
  50 kutu, ölçümle 0 çakışma. Uzantının v1.6.0 hali yüklenmiş olarak denenmedi (uzantı yenilenmeli).
- **Commit:** `37ffe3f` — Partner: birlesik rate-card ekrani, Plus sutunu, kutu yerlesimi (v1.6.0)

## Kararlar
- Yerleşim kuralları JS satır içi stil yerine `partner.css`te; ty-plus sayfa desteği aynen duruyor.

## Açık kalanlar / sonraki adım
- chrome://extensions'ta uzantıyı yenileyip gerçek sayfada kontrol (rozet döngüsü dahil).
- `urunKutusuYaz` imzası JSON uzunluğu + contentId: fiyat aynı uzunlukta değişirse özet kutusu eski kalabilir.
