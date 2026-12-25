# sentezservis — 2026-12-25

## Bağlam
İstek: gelen siparişler (Trendyol, Hepsiburada, N11, Pazarama, Shopify) Sentez'e aktarılsın; kargo numarası olmayanlara
ekrandan PTT Kargo numarası üretilsin (ayrı işlem); e-ticaret ekranları tek menü grubunda dursun.
Örnek: `X:\GitHub\Sentez-Core\ECommerceTransferModule`. Aktarım altyapısı eylülden beri vardı ama ekranı yoktu.

## Yapılanlar

### 1. Hepsiburada siparişleri artık geliyor
- **Neden:** Canlı ERP'ye her gün HB siparişi düşerken bizde aylardır 0'dı. `orders/merchantid` yalnız paketlenmemiş kalemleri verir.
- **Ne yapıldı:** Numaralar açık paketler + `shipped`/`delivered`/`undelivered`/`cancelled` listelerinden, içerik `orders/.../ordernumber/{no}`'dan. Paketlenmemiş sipariş alınmaz (sonradan ikinci kayıt doğmasın). İptalde paket no silindiği için iptal `IptalleriYansitAsync` ile paket satırına yansıtılır.

### 2. N11 sağlayıcısı
- `N11Saglayici.cs`: `api.n11.com/rest/delivery/v1/shipmentPackages`, `appkey`/`appsecret`. ERP'deki anahtarla uç 200 döndü, son 30 günde sipariş yok; alan eşlemesi gerçek siparişle doğrulanmadı.

### 3. Pazaryeri siparişleri ekranı
- "1. Pazaryerinden çek" + "2. Sentez'e aktar" (`pazaryeri-aktarim` işi), Sentez sütunu (fiş no / neden aktarılamadı), hedef veritabanı yazısı.

### 4. PTT kargo numarası (`docs/ptt-kargo.md`)
- Ekran `/kargo`, `src/SentezServis.Core/Kargo/`, göç 028. Hesap Sentez parametrelerinden (grup 3057) okunur.
- **Karar:** Hedef canlı ERP değilken PTT'ye gönderim kapalı. Sentez sıradaki numarayı siparişlerdeki en büyük + 1 alıyor; test kopyasına yazılan numara canlıda tekrar verilirdi.
- Yanıtsız denemede aynı numara tekrar kullanılır.

### 5. "E-ticaret" menü grubu
- Siparişler, kargo, planlama, Trendyol fatura, fiyat takibi, raporlar, müşteri sesi, karşıt kodlar, hesaplar.

## Doğrulama
- .NET 976/976, web 120/120, tsc temiz.
- Gerçek veriyle zincir: 04/Hepsiburada 23–25.12 → 37 paket çekildi, 18 cari + 16 fiş `SentezCore2026Test`'e yazıldı. Canlıdaki fişlerle tarih, takip no, paket no, kalem sayısı 16/16 aynı; tutarda en çok 0,01 TL fark. 1 sipariş eksik barkod (04/8699170309338), 1 sipariş iptal.
- PTT'ye gerçek gönderi AÇILMADI.
- **Commit:** `8ef4a2c`

## Açık kalanlar
- Canlı ERP'ye geçiş kararı: eski entegrasyon hâlâ canlıya yazıyor; önce o durdurulmalı, sonra `EntegrasyonBaglantiCumlesi` değişmeli. PTT de o zaman açılır.
- N11 hesabı ekrandan girilecek.

### 6. Bugünün siparişleri test ERP'ye aktarıldı (kullanıcı isteği)
- **Hedef:** `SentezCore2026Test`. Canlıya yazılmadı. Geçici konsol aracıyla (`cek` + `aktar`, şirketler paralel) çalıştırıldı.
- **Sonuç:** 551 fiş — 01: 7, 03: 64 (Shopify 52, Trendyol 8, Boyner 4), 04: 480 (Trendyol 469, HB 7, Boyner 4). Mükerrer yok; canlıda karşılığı olan 306 fişten 305'inin tutarı aynı.
- **Aktarılamayan 108:** 21 iptal; 79 eksik barkod (78 farklı barkodun 77'si canlıda var, test kopyası eski); 8 adet 03/Hepsiburada ödeme carisi (`120.01.013` 03'te yok, canlı `120.01.001` kullanıyor).
- **Bulunan ve düzeltilen hata:** Shopify indirimi fişe yansımıyordu (`discount_allocations`); 27 fiş güncellendi. Commit `64ffbca`.
- **Açık:** 01 şirketinin canlıda Hepsiburada siparişleri var (aralıkta 43) ama bizde 01/Hepsiburada hesabı tanımlı değil. Shopify adreslerinde ilçe sıkça boş.
