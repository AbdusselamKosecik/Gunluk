# generic — 2026-12-22

## pierrecardinlingerie.com.tr denetimi (yalnız inceleme, sitede değişiklik yapılmadı)

### Bağlam
Yeni indirim çarkı ve "2 Al 1 Öde" kampanyası eklendi; canlı site dışarıdan kontrol edildi.

### Yapılanlar ve sonuç
- **2 Al 1 Öde:** `/cart/add.js` + `/cart.js` ile ayrı sepetlerde denendi. Kampanyadaki 42 üründen 31'i tek tek doğru (ucuz olan 0 TL). 11 kampanya ürünü ve 4 kampanya dışı ürün Shopify 429 sınırı nedeniyle doğrulanamadı.
- **Çark:** `/apps/pc-cark/config` 200; pop-up kapandıktan ~2 sn sonra açılıyor. Çevirme ve WhatsApp kuponu denenmedi (gerçek numara gerekir).
- **Hata:** Ana sayfada 3 `pc-framed-slider`'dan 2. ve 3.'nün okları çalışmıyor. Neden: `connectedCallback` çocuk öğeler oluşmadan çalışıyor, `this.track` null.
- **Düzeltme (uygulanmadı):** `connectedCallback` başına, `readyState === 'loading'` ise `DOMContentLoaded` sonrasına erteleme.
- **KVKK metni:** WhatsApp ve çark geçmiyor.
- **Diğer:** instafeed API hatası; 55 üründe eski fiyat <= satış fiyatı (tema gizliyor); ana sayfa HTML ~1,3 MB.

### Açık kalanlar
- Slider düzeltmesi (tema erişimi gerekli), KVKK metni, çark kuponunun 2 Al 1 Öde ile birleşip birleşmediği.
