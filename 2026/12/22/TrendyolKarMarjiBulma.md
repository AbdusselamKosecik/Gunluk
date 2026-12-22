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

### 2. v1.7.0 — her seçeneğe brüt kâr (maliyet servisi)
- **Neden:** Her fiyat aralığı / Plus seçeneğinde kalan brüt kârı ekranda görmek.
- **Uç (kullanıcının tarifi, sunucu tarafı henüz yazılıyor):**
  `GET https://ms-p.uzmanadres.com/TrendyolMaliyet?barkod=&oran=&satisFiyati=` → `{success, brutKar (yüzde), maliyetDolar, kur,
  detay{urunMaliyetiTl, kargo, iadeKargo, pazaryeriTl, elleclemeReklamTl, panelUcreti, toplamMaliyet, satisFiyatiKdvsiz}}`;
  hata: `{success:false, message}`. brutKar = KDV'siz satış / toplam maliyet − 1.
- **Ne yapıldı:**
  - `src/maliyet.js` (saf, UMD): adres kurma, yanıt okuma (JSON değilse "Sunucu hazır değil", geçici), gösterim metni + döküm.
  - `src/arkaplan.js`: isteği service worker atar (CORS/CSP'ye takılmaz), en çok 4 eş zamanlı, 20 sn zaman aşımı, çerezsiz.
  - `src/partner.js`: satırın ilk barkodu + seçeneğin commission/price değeri; sonuç adrese göre bellekte; geçici hata 60 sn sonra yeniden.
  - `partner.css`: `.tkm-maliyet` yeşil/kırmızı/gri; `manifest.json`: host izni + maliyet.js.
- **Dokunulan dosyalar:** yukarıdakiler, `test/maliyet.test.js`, `README.md`
- **Sonuç / doğrulama:** npm test 19/19. Arka plan betiği node'da sahte chrome ile: 50 istek 4'erli tamam. Gerçek adres
  şu an uç yerine panelin HTML'ini 200 ile dönüyor → "Sunucu hazır değil". Tarayıcıda ve gerçek JSON'la denenmedi.
- **Commit:** `62d31c1` — Partner: her secenege maliyet servisinden brut kar (v1.7.0)
- **Açık:** uç yayınlanınca gerçek sayfada kontrol; uçta kimlik doğrulama yok, maliyetler herkese açık olur.

### 3. v1.7.1 — ekranda yalnız yüzde
- **Neden:** Kullanıcı: ekranda "%23.66" gibi görünsün, diğer hesaplar üstüne gelince gelsin.
- **Ne yapıldı:** `src/maliyet.js` `goster`: yazı "%23,66"; ipucuna (title) brüt kâr, satış fiyatı, komisyon eklendi. `partner.css`: 15px kalın.
- **Sonuç / doğrulama:** npm test 19/19; tarayıcıda denenmedi (uç yayında değil).
- **Commit:** `f6a3a56`

### 4. v1.8.0 — yeni uç yolu ve API anahtarı
- **Neden:** Uç `GET /api/trendyol-maliyet?barkod=&oran=&satisFiyati=` + `X-Api-Key` başlığı oldu; alan adı aynı (`https://ms-p.uzmanadres.com`).
- **Ne yapıldı:** `src/maliyet.js` yol, 401/403 → "API anahtarı geçersiz", uç yoksa (404) geçici hata; `src/arkaplan.js` başlığı ekler,
  `redirect:'error'`; Ayarlar sayfasında anahtar alanı → `chrome.storage.local` `maliyetApiAnahtari` (sync'e ve depoya gitmez);
  `src/partner.js` anahtar değişince hemen yeniden sorar.
- **Sonuç / doğrulama:** npm test 19/19; arka plan betiği node'da: anahtarsız istek atılmıyor, anahtarla başlık gidiyor. Canlı adres
  hâlâ 404 "Böyle bir uç yok"; tarayıcıda denenmedi.
- **Commit:** `320a39e`
- **Açık:** uç ms-p'ye yayınlanacak, anahtar Ayarlar'dan girilecek, sonra gerçek sayfada kontrol.

### 5. Maliyet ucu canlıda doğrulandı (kod değişmedi)
- **Sonuç / doğrulama:** `https://ms-p.uzmanadres.com/api/trendyol-maliyet` anahtarla 200 (6831 → brutKar 23.66); iç ağ
  `http://192.168.1.4:81` aynı sonuç, anahtarsız 401, olmayan barkod 404 + `{success:false,message}`. Uzantının arka plan betiği
  node'da gerçek uca karşı 6119'un 5 seçeneğiyle çalıştırıldı. Anahtar depoya/günlüğe yazılmadı.
- **Açık:** uzantı yenilenip anahtar Ayarlar'dan girilecek, gerçek sayfada kontrol. Barkod 8699170387923 panelde "6119 Premium Comfort
  Kaplı Emzirme Sütyeni", serviste "6119 Mikro Pedli Toparlayıcı Lohusa Bonding Sütyen" — maliyet eşleşmesi kontrol edilmeli.

### 6. v1.9.0 — test amaçlı kutular kaldırıldı
- **Neden:** Kullanıcı: `.tkm-radyo-json` gibi "çalışıyor mu" diye eklenenler kalksın. Kâr yüzdesi canlıda çalışıyor (v1.8.0, 50/50 seçenek).
- **Ne yapıldı:** `src/partner.js`: seçenek JSON kutusu, satır altı ürün JSON bloğu (özet + kopyala + ham) ve turuncu rozet silindi;
  `.tkm-maliyet` doğrudan seçenek kabının arkasına konur. `partner.css` kuralları `:has(.tkm-maliyet)`e çevrildi. Teşhis: konsolda `[Kâr Marjı]` (debug).
- **Sonuç / doğrulama:** npm test 19/19; gerçek sayfada kutular elle kaldırılıp yeni CSS enjekte edilerek yerleşim ölçüldü. v1.9.0 yüklenmiş olarak görülmedi.
- **Commit:** `a068819` (geri almak için önceki sürüm: `320a39e`)

### 7. v1.10.0 — girilen fiyatın kârı + tek hizada yüzdeler
- **Neden:** Kullanıcı fiyat kutusuna yazdığı tutarın kârını altında görmek istedi; yüzdeler farklı yüksekliklerdeydi.
- **Ne yapıldı:**
  - `[data-testid=inline-currency-input]`: komisyon tutarın düştüğü aralıktan (`aralikBul`: "ve altı" sınırlarından fiyata en yakın; hiçbiri
    değilse "ve üstü"). `[data-testid=ty-plus-inline-currency-input]`: tutar ≤ Plus fiyatı ise Plus komisyonu, değilse "Plus fiyatının üstünde".
  - Sonuç `.price-text` arkasına; yazım durduktan 600 ms sonra istek (`input` olayı dinlenir). Açılan beden satırında (`tr.barcode-row`)
    o bedenin barkodu (`satirBarkodu`: bilinen barkodlarla eşleştirir, metin "…923Beden" diye bitişik geliyor).
  - `partner.css`: `.price-box` min 120px, Plus üst kısmı 155px, etiket altı 17px → 5 yüzde ve 2 giriş kutusu aynı hizada.
- **Dokunulan dosyalar:** `src/partner.js`, `src/maliyet.js`, `src/partner-veri.js`, `partner.css`, `manifest.json`, `README.md`, `test/*.test.js`
- **Sonuç / doğrulama:** npm test 21/21. Gerçek sayfada CSS enjekte edilip 10 satırda hiza ölçüldü (fark 0px), aralık bulma gerçek kartlarla denendi.
  v1.10.0 yüklenmiş olarak ve elle fiyat yazılarak denenmedi.
- **Commit:** `dbed918`
