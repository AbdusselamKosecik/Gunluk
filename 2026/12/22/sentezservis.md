# sentezservis — 2026-12-22

## Bağlam
Canlıda `aef3d82` (kategori reklam takibi) vardı; kullanıcı bir kategori (sutyen) ve 6 ürün eklemişti. İstekler: ürün ekleme formu yeniden düzenlensin, "Penti reklama girdi" bildirimi, reklamlarda firma/ürün/fiyat, bütün değişimler Telegram grubuna ayrıntılı gitsin.

## Yapılanlar

### 1. Tek formda ürün + kategori + rakipler
- **Neden:** Adres adres ekleme ve toplu ekleme ayrı ayrıydı.
- **Ne yapıldı:** "Ürün ekle" formu: ürün adı (= grup), bizim adres, kategori adı + adresi; altında alt alta karşı adres + karşı kategori. Çoklu yapıştırma satırlara bölünür. `POST /api/fiyat-takibi/urun-seti` tek işlemde yazar; kategori adresi izlenmiyorsa reklam takibine de eklenir. Var olan gruba "Rakip ekle". Eski "Adres ekle" / "Rakipleri toplu ekle" kalktı.
- **Dosyalar:** `web/src/components/UrunSetiFormu.tsx`, `FiyatTakibiSayfasi.tsx`, `FiyatTakipUclari.cs` (`SetiDogrula`), `FiyatTakipDeposu.UrunSetiEkleAsync`

### 2. Firma (mağaza) reklamları ve firma/ürün/fiyat ayrıntısı
- **Keşif:** Trendyol listesinin üstündeki/aralarındaki "Sponsorlu" kutular `[data-testid="seller-store-widget"]` (JSON'da yalnız `widgets.single[].feedingSource=STORE_ADS`, içerik istemcide dolar). `kadin-sutyen-x-g1-c63` 14:00'te ilk kutu Penti, 14:10'da Magic Form; bir dakika içindeki 5 ayrı açılışta sabit → gerçek yayın değişimi.
- **Ne yapıldı:** `KategoriReklami` artık `Yer` (magaza/urun), `SaticiAdi`, `Fiyat`, `Urunler` taşır. Mağaza reklamının anahtarı firma. Trendyol ürün kartında yalnız `merchantId` var → firma adı mağaza sayfası başlığından bir kez okunup `fiyat_takip_saticilari`'nda saklanır. Fiyat `price.sanitizedPrice.finalPrice`. Kart şablonu değişmiş: ad/marka `title` altında. İlk okuma "izleme başladı, şu an reklamda" listesi yollar. Eski biçimli okumalar kıyasa girmez.
- **Düzeltilen hata:** Ürün bazlı "Reklam / sıra" sütunu Trendyol'da hep "yok" veriyordu (sponsorlu kartın ekranda işareti yok); artık gömülü listeden okunuyor. Aynı kategori adresi çalışma başına bir kez açılıyor.
- **Dosyalar:** `KategoriReklamlari.cs`, `KategoriReklamDeposu.cs`, `TarayiciKaziyici.cs`, `FiyatTakipJob.cs`, migrasyon `027_kategori_reklam_ayrintilari.sql`, `docs/fiyat-takibi.md`
- **Doğrulama:** Gerçek Trendyol ve Hepsiburada sayfaları okundu; .NET 948, UI 118 test geçti.
- **Commit:** `c1b6045`

### 3. Canlıya kurulum + Telegram
- **Ne yapıldı:** `yayinla.ps1` → 18 dosya, menü önceki paketle aynı → `sc stop` → kopya (VPN'de ~7 dk, bu sürede servis kapalıydı) → `cmp` ile doğrulama → canlı `appsettings.json`'a `Telegram` (Etkin, BotAnahtari) ve `FiyatTakibi.TelegramSohbetleri` eklendi → `sc start`. Bot `@modasima_bot`, grup "Modasima eticaret" (`-5152772881`); anahtar yalnız sunucuda, depoda yok.
- **Doğrulama:** `/api/surum` `c1b6045`; `urun-seti` girişsiz 401; migrasyon 027 uygulandı.
- **Not:** Sonraki kurulumlarda önce yeni ada kopyalayıp servisi yalnız ad değiştirirken durdurmak kesintiyi saniyelere indirir.

### Fiyat değişimlerinde eski değer üstü çizili (öğleden sonra)
- **Neden:** Kullanıcı bildirimde eski ve yeni fiyatı yan yana, yalnız farklıysa ve eskisi üstü çizili görmek istedi.
- **Ne yapıldı:** Telegram'da eski fiyat, biten kampanya ve eski satıcı üstü çizili; "Şimdi:" satırında satış/sepet/birim için yalnız değişenin eskisi yazılır, kalkan sepet fiyatı "(artık yok)" olur. Ekranda "Bugün / Bu hafta değişenler" ayrıntısı da aynı.
- **Karar:** HTML yerine metinde `~~…~~` işareti; `TelegramGonderici.Bicimle` işareti silip Telegram `entities` (strikethrough, UTF-16 konumu) üretir. Kampanya adındaki `&`, `<` mesajı bozmasın diye. Veritabanı ve değişim kuralları aynı (tetikleyici yine birim fiyat).
- **Dokunulan dosyalar:** `src/SentezServis.Core/Bildirim/TelegramGonderici.cs`, `src/SentezServis.Core/FiyatTakibi/FiyatTakipJob.cs`, `web/src/pages/FiyatTakibiSayfasi.tsx`, testler, `docs/fiyat-takibi.md`.
- **Doğrulama:** .NET 950/950, web 118/118, tsc temiz.
- **Kurulum:** Paket servis çalışırken `yeni-8163260` klasörüne `robocopy /E /COMPRESS /MT:8` ile kopyalandı (~3 dk), `diff -rq` ile doğrulandı; sonra servis durdurulup dosyalar taşındı. Önceki sürüm sunucuda `eski-c1b6045` klasöründe.
- **Commit:** `8163260`
- **Önceki kurulumun ilk turu (14:25):** 7/7 sayfa okundu, sunucu Telegram mesajını kendisi gönderdi; gruba ayrıca örnek bildirim atıldı.
- **Açık:** Üstü çizili yazı gerçek bir Telegram bildiriminde henüz görülmedi; ilk fiyat/kampanya değişiminde bakılacak.

### Trendyol maliyet / brüt kâr API'si (17:40)
- **Neden:** Başka bir proje barkod ve pazaryeri oranını gönderip brüt kârı alacak. Önce ModaSimaModule'e yazılmıştı; kullanıcı buraya istedi, taşındı.
- **Ne yapıldı:** `GET /api/trendyol-maliyet?barkod=&oran=17.5[&satisFiyati=]`. Toplam = dolar×kur + kargo + kargo×%10 + satış×oran/1,2 + (satış/1,1)×%11 + panel 9; brüt kâr = (satış/1,1)/toplam − 1 (yüzde).
- **Kararlar:** Dolar alış = 01 şirketi MLYT (kullanıcı onayı). Kur = pazartesi USD Genel Satış; satış fiyatı verilmezse son Trendyol siparişi (ikisi varsayım, kullanıcıya bildirildi). Sabitler `appsettings.json` `TrendyolMaliyet`; `IOptionsMonitor` ile yeniden başlatmadan geçerli. Dış çağrı `X-Api-Key` ister; ayarda anahtar yoksa yalnız oturum açan kullanıcı.
- **Dosyalar:** `src/SentezServis.Core/TrendyolMaliyet/*`, `src/SentezServis.Host/Api/TrendyolMaliyetUclari.cs`, `Ayarlar.cs`, `Program.cs`, `tests/.../TrendyolMaliyetTestleri.cs`, `docs/trendyol-maliyet.md`
- **Doğrulama:** .NET 967/967. Uç tek başına yerelde ayağa kaldırılıp canlı ERP'ye (salt okuma) HTTP ile çağrıldı: 6831 → %23,66; 2657 → −%20,73; 400/401/404 doğru.
- **Tuzak:** Testleri `--artifacts-path` ile koşturma; kaynak tarayan testler depoyu bulamayıp düşüyor.
- **Commit:** `cfdfa42`
- **Açık:** Canlıya (192.168.1.4) kurulmadı; canlı `appsettings.json`'a `ApiAnahtari` eklenecek.
- **Kurulum (17:45, kullanıcı isteğiyle):** `yayinla.ps1 -Hedef <geçici>` → servis çalışırken `yeni-cfdfa42` klasörüne `robocopy /E /COMPRESS /MT:8` (~2 dk) → 18 dosyanın SHA256'sı WinRM (`Invoke-Command`) ile sunucuda karşılaştırıldı → dosya geçişi sunucu tarafında betikle, açılmazsa otomatik geri dönüşlü. Kesinti 6 sn. Önceki sürüm ve ayar dosyası sunucuda `eski-8163260`.
- **Ayar:** Canlı `appsettings.json`'a `TrendyolMaliyet` bölümü eklendi; `ApiAnahtari` rastgele üretildi, yalnız sunucuda (depoda ve günlükte yok).
- **Doğrulama:** `/api/surum` = `cfdfa42`; canlı uç 6831 → %23,66, 2657 → −%20,73; bilinmeyen barkod 404, anahtarsız 401.
- **Karar:** Çağıran proje KDV dahil satış fiyatını `satisFiyati` ile gönderecek. Verilmezse son Trendyol siparişi kullanılır, `satisFiyatiKaynagi` bunu söyler.
