# sentezservis — 2026-12-21

## Bağlam
Canlıda fiyat takibi "Tarayıcı açılamadı (msedge) … bulunamadı" hatası veriyordu: 192.168.1.4'te Edge yok.
Ayrıca e-fatura gece kontrolünde eed86f79-… faturası soruldu; sipariş↔irsaliye tutar farkı kontrolü istendi.

## Yapılanlar

### 1. eed86f79-4df2-41b4-a266-8775506d9d20 incelemesi (yalnız okuma)
- **Neden:** Kullanıcı tutarları farklı görüyordu, gece mailinde yoktu.
- **Ne yapıldı:** ERP `Erp_Invoice` (RecId 1353381, şirket 03, tip 121, fiş 00333816) ve CRS giden listesi (17.12, scratch konsol + `CrsIstemcisi.ListeleAsync`) sorgulandı.
- **Sonuç:** CRS 4.049,60 / KDV 368,15 = Sentez GrandTotal 4.049,60 / VatAmount 368,1455. Fark yok; mail doğru davranmış. Kullanıcıdan farkı gördüğü ekran istendi.

### 2. Chromium otomatik kurulum
- **Neden:** Sunucuda Edge/Chrome yok; kullanıcı Chromium + otomatik kurulum istedi.
- **Ne yapıldı:** `ChromiumKurucu` — Chrome for Testing `last-known-good-versions-with-downloads.json` → Stable win64 zip → `%ProgramData%\SentezServis\chromium\chrome-win64\chrome.exe`; geçici klasöre açıp taşır, SemaphoreSlim ile tek indirme. `TarayiciKanali: "chromium"`, `ChromiumOtomatikKur` (varsayılan true), Edge adaylarına Chromium yolu eklendi.
- **Dokunulan dosyalar:** `src/SentezServis.Core/FiyatTakibi/ChromiumKurucu.cs`, `TarayiciKaziyici.cs`, `FiyatTakipJob.cs`, `docs/fiyat-takibi.md`
- **Sonuç / doğrulama:** Yerelde gerçek indirme + CDP açılışı başarılı; .NET testleri 927/927.
- **Commit:** `a9d7a60` — Fiyat takibi: Edge/Chrome yoksa Chromium otomatik indirilip kurulur

## Kararlar
- Sipariş↔irsaliye kontrolü: **sipariş genel toplamı vs bağlı irsaliyeler toplamı**, **sipariş tarihi son 15 gün**, tolerans **0,01 TL**; gece maili + uygulama.

## Açık kalanlar / sonraki adım
- Sipariş↔irsaliye kontrolü yazılmadı: ERP (192.168.1.3) erişilemedi (VPN), şema doğrulanamadı. Bağ: `Erp_InventoryReceiptItem.OrderReceiptItemId` → `Erp_OrderReceiptItem`.
- Chromium değişikliği canlıya kurulmadı; sunucunun internete çıkabildiği doğrulanmadı.

### 3. Sipariş ↔ irsaliye tutar kontrolü (VPN açıldıktan sonra)
- **Neden:** Sipariş doğru ama irsaliyeye indirim gelmiyor; gece maili ve uygulamada görülmesi istendi.
- **Şema (canlı doğrulandı):** `Erp_InventoryReceiptItem.OrderReceiptItemId` → `Erp_OrderReceiptItem.OrderReceiptId` → `Erp_OrderReceipt`. Kalem `NetItemTotal + VatAmount` toplamı başlık `GrandTotal` ile tutuyor (15.477 siparişte 0 fark; irsaliyede 16.216'nın 20'si). Siparişe bağlı irsaliye tipleri 121 (ve az 120).
- **Ne yapıldı:** `SiparisIrsaliyeKontrolu` (sipariş tarihi aralığı, yalnız irsaliyeli siparişler, ±0,01, kısmi sevk = adet farkı; indirim = DiscountsTotal + DistributedDiscount). Gece işi `fatura-mutabakat` aynı şirket ve aralıkta çalıştırıp maile "4. Sipariş tutarı ile irsaliye toplamı farklı olanlar" bölümünü ekliyor; hata olursa konuya "sipariş/irsaliye kontrolü EKSİK". `GET /api/siparis-irsaliye`, ekran `/siparis-irsaliye` (Operasyon menüsü).
- **Dokunulan dosyalar:** `src/SentezServis.Core/Fatura/SiparisIrsaliyeKontrolu.cs`, `FaturaMutabakatMaili.cs`, `FaturaMutabakatJob.cs`, `src/SentezServis.Host/Api/SiparisIrsaliyeUclari.cs`, `Program.cs`, `tests/.../SiparisIrsaliyeKontroluTestleri.cs`, `web/src/api/siparisIrsaliye.ts`, `web/src/pages/SiparisIrsaliyeSayfasi(.test).tsx`, `App.tsx`, `Layout.tsx`
- **Sonuç / doğrulama:** Canlı ERP'de gerçek kodla: 03 → 1.628 sipariş, 447 fark, 0 kısmi, 6,5 sn (örn. 00337106: sipariş 4.294,74, irsaliye 7.598,80, sipariş indirimi 3.003,69, irsaliye indirimi 0). 01 → 3 fark, 04 → 0. .NET 931, UI 115 yeşil.
- **Commit:** `9068512` — Siparis/irsaliye tutar kontrolu: gece mailinde 4. bolum + uygulama ekrani

## Açık kalanlar (güncel)
- 9068512 ve a9d7a60 canlıya (192.168.1.4) kurulmadı; ekran tarayıcıda gerçek veriyle denenmedi.
- 03'teki 447 indirimsiz irsaliyenin kök nedeni (hangi süreç irsaliyeyi indirimsiz kesiyor) araştırılmadı.

### 4. Canlıya kurulum (192.168.1.4)
- **Neden:** Kullanıcı "kur" dedi; canlıda 2eee060 vardı, aradaki tek fark a9d7a60 + 9068512.
- **Ne yapıldı:** `deploy/yayinla.ps1` (PS 5.1'de `2>&1` ile çağırınca Vite uyarısı hata sayılıyor → Bash'ten `powershell -File` ile, yönlendirmeyi dışarıda yaparak çalıştırıldı). 17.12 paketiyle karşılaştırıldı: aynı 18 dosya, menü yolları aynı + `/siparis-irsaliye`. Paket `SentezServis-2026-12-21-siparis-irsaliye-chromium.zip`.
- `uzaktan-yayimla.ps1` Get-Credential penceresi istediği için adımlar elle: oturumun \\192.168.1.4\C$ erişimi vardı (17.12'de yoktu). appsettings yedek → `sc stop` → 18 dosya kopyala (appsettings hariç) → `sc start` → yedek silindi.
- **Sonuç / doğrulama:** `/api/surum` → derleme `9068512`, arayüz 2026-12-21 01:06. `/api/siparis-irsaliye` girişsiz 401 (uç yayında). appsettings değişmedi.
- **Açık:** Chromium sunucuya henüz inmedi (`C:\ProgramData\SentezServis\chromium` yok); fiyat takibi işinin sonraki turunda iner. Sunucunun internete çıkabildiği doğrulanmadı. İlk gece mailinin 4. bölümü 22.12 00:00'da gelecek.

### 5. Excel'e aktar + kullanıcı sütunları (canlıya kuruldu)
- **Neden:** Kullanıcı ekrana Excel çıktısı ve "kim yaptı" bilgisini istedi.
- **Ne yapıldı:** `SiparisIrsaliyeExcel` (Özet + Farklar sayfası, numaralar metin, filtre + donuk başlık), `GET /api/siparis-irsaliye/excel` (sorgu yeniden çalışır), ekranda "Excel’e aktar". Kullanıcılar: `Erp_OrderReceipt.InsertedBy`, `Erp_InventoryReceipt.InsertedBy/UpdatedBy` → `Meta_User.UserName` (birden çok irsaliyede DISTINCT, virgülle); ekran + Excel (3 sütun) + mail (oluşturanlar).
- **Sonuç / doğrulama:** Canlı 03 için Excel 447 satır, toplam fark −165.680,35. Kullanıcı dağılımı: sipariş Selin AKIN / Sentez; irsaliye **Terminal 6 (244), Terminal 5 (202)** → indirimsiz irsaliyeler el terminalinden kesiliyor; güncelleyen çoğunlukla Ahmet ADALAR / Selin AKIN. Sorgu 6,6 sn. .NET 932, UI 116.
- **Kurulum:** fbc5b55 ve ardından 610182e canlıda (`/api/surum` doğrulandı, appsettings hash aynı). Chromium sunucuya indi (`C:\ProgramData\SentezServis\chromium\chrome-win64\chrome.exe` var).
- **Commit:** `fbc5b55` Excel, `610182e` kullanıcı sütunları
- **Açık:** Terminal 5/6 irsaliye sürecinin indirimi neden taşımadığı (el terminali akışı) araştırılmadı.

### 6. İndirimsiz irsaliye sorununun geçmişi (yalnız okuma, canlı 192.168.1.3)
- **Neden:** Kullanıcı sorunun ne zamandan beri olduğunu sordu.
- **Veritabanları:** SentezCore2026 (2026), SentezCore (2025; Viumod yok, Viuma=02), SentezNewIst (06.2023–12.2024, 03 var). Ölçüt: sipariş DiscountsTotal>0, irsaliye kalem indirimi 0, tutar farkı >0,01.
- **Sonuç:**
  - 2026 / 03: Terminal 5 ve 6 indirimli siparişin ~%100'ünde indirimi taşımıyor (T6 1.981/1.982, T5 2.380/2.383); Terminal 1-2 taşıyor. Ocak–Şubat 783, Ekim 845, Kasım 1.844, Aralık 788 irsaliye; 16.10.2026'dan beri indirimli sipariş patladığı için büyüdü. 2026 toplam ≈4.360 irsaliye, ≈−590 bin TL.
  - 2025 / SentezCore 02: 1 yılda ~300 bin irsaliyeli siparişte **hiç indirimli sipariş yok** (DiscountsTotal hep 0) → ölçülemedi.
  - 2023–2024 / SentezNewIst 03: sorun **20.07.2023'ten beri** var. Terminal 6 indirimli 227'nin 123'ünde, Terminal 1 24'ün 12'sinde düşürmüş; Terminal 4 3.347'nin yalnız 1'inde. Toplam ~142 irsaliye, ≈−58 bin TL.
- **Kararlar:** Kod değişikliği yok.

### 7. Tüm veritabanları + indirimi geçmeyen e-ticaret siparişleri Excel'i (yalnız okuma)
- **Neden:** Kullanıcı ay ay Excel istedi; sonra kapsamı daralttı: yalnız indirim aktarılmamışlar, yalnız e-ticaret (SpecialCode dolu), "Sil Deneme" hariç, veritabanları arası tekrar sayım yok, %5 web indirimi mi daha fazlası mı ayrımı; sorgular paralel.
- **Ne yapıldı:** Scratch C# (ClosedXML + Dapper, `Task.WhenAll` ile 4 canlı DB paralel, ~10 sn). Ölçüt: `DiscountsTotal>0`, irsaliye kalem indirimi 0, irsaliye tutarı siparişten >0,01 yüksek (kısmi sevk / düşük irsaliye alınmaz). Oran = DiscountsTotal ÷ Σ ItemTotal (KDV hariç); %4,5–5,5 = "%5 (web)". Tekilleştirme: şirket + COALESCE(ECMOrderNo, MarketPlaceOrderNo, DocumentNo), en yeni DB önce (SentezCore2026 > SentezCore > SentezNewIst > SentezNew).
- **Önemli bulgu:** 03'ün 2025 verisi SentezCore'da değil SentezCore2026'da (önceki "2025 ölçülemedi" yanlıştı, düzeltildi). İlk sorun 05.05.2021 (01, Terminal 3). SentezNew/SentezNewIst 2021–2023 kopya.
- **Sonuç:** 8.521 tekil sipariş (1.051 kopya elendi). %5: 4.284 adet / 224.876 TL; %5'ten fazla: 4.221 adet / 1.301.579 TL; %5'ten az: 16. Neredeyse tümü `web` (03: 6.776) ve `Shopify` (01: 996, 03: 744); Trendyol/Hepsiburada siparişlerinde yok. Yıllar: 2022 271/0, 2023 685/139, 2024 3/35, 2025 3/3.030, 2026 3.322/1.017.
- **Dosyalar:** `C:\Users\abdus\Desktop\indirimi-gecmeyen-eticaret-siparisleri.xlsx` (Aylık, Yıllık, Kanal, İrsaliyeyi kesen, Detay, Açıklama); önceki `indirimsiz-irsaliye-aylik-tum-veritabanlari.xlsx`.
- **Uyarı:** 01'deki büyük web/Shopify siparişlerinde (ör. 20650362) fark indirimden büyük → irsaliyede siparişte olmayan kalem de var; "kaçan indirim" orada üst sınırdır.

### 8. Kategori reklam takibi + rakipleri toplu ekleme (canlıya kuruldu)
- **Neden:** Kullanıcı kategori verip "kimin reklamı var, değişince haber" ve birden fazla rakibi kolay eklemeyi istedi. Kararlar: ürün+satıcı kaydı, Trendyol+HB ilk sayfa, sıra değişimi bildirilmez.
- **Keşif (canlı sayfalar):** Trendyol `window["__single-search-result__PROPS"].data.products`, reklam `cardType:"ADS"` + `advert` (36 kartın 8'i). HB ızgarada reklam yok (`isPromoted` hep false); reklam `SponBrand__root` sponsorlu marka şeridi (`merchantAreaHeadTitle` + ürünler). `elbiseler-c-12087178` reklamsız sayfaya yönleniyor; `/ara?q=` reklamlı. Trendyol son reklam yerleri her açılışta dönüyor.
- **Ne yapıldı:** `KategoriReklamlari.cs` (ayrıştırıcı + karşılaştırma: girdi = son 4 okumada yok; çıktı = 2 okuma önce var, son iki okumada yok), `KategoriReklamDeposu.cs`, migrasyon `026_fiyat_takip_kategori_reklamlari.sql`, `TarayiciKaziyici.KategoriReklamlariAsync/ListeHtmlAsync`, `FiyatTakipJob` (aynı 30 dk iş, Telegram `KategoriMesajiOlustur`), API `/api/fiyat-takibi/kategoriler`, `/kategori-degisimleri`, UI `KategoriReklamlari.tsx` + "Rakipleri toplu ekle" (her satıra bir adres), `docs/fiyat-takibi.md`.
- **Doğrulama:** Gerçek sayfalarla Chromium: TY 8 reklam, HB 9 (U.S. Polo Assn., KarşıVitrin). LocalDB uçtan uca 3 tur, dönen yere rağmen 0 sahte değişim; değişim yazma/okuma, hata sayacı, silme denendi, DB silindi. .NET 941, UI 118.
- **Kurulum:** `aef3d82` canlıda, `/api/surum` doğrulandı, appsettings aynı, canlı SentezServices'te 3 tablo oluştu.
- **Açık:** Trendyol "Sponsorlu mağaza" alanı (istemcide doluyor) izlenmiyor. Canlıda henüz kategori eklenmedi. Telegram sohbeti ayarı hâlâ boşsa bildirim gitmez.
