# ModaSimaModule — 2026-12-22

## Bağlam
03'te Terminal 5/6 siparişteki indirimi irsaliyeye taşımıyor (bkz. `2026/12/21/sentezservis.md`). Farkların listelenip
faturanın siparişe eşitlenmesi istendi. Önce sentezservis düşünüldü; kullanıcı kararıyla **tamamı Sentez modülünde** yapıldı.

## Yapılanlar

### 1. Sipariş / Fatura Fark Kontrolü ekranı
- **Neden:** Fatura indirimsiz kesildiği için siparişten yüksek kalıyor.
- **Ne yapıldı:** ModaSima Module → Kontroller → "Sipariş / Fatura Fark Kontrolü". Giriş yapılan şirket + sipariş tarihi aralığı,
  yalnız farklılar (±0,01). Sağ tuş "Seçilileri Eşitle": `InvoiceBO.Get` → `Erp_InventoryReceiptItem`'a `ItemType=100` alt indirim
  satırı (önce satır eklenir, en son `DiscountAmount` yazılır; hesaplayıcı bu değişiklikle dağıtır) → toplam siparişle tutuyorsa
  `PostData` → `Erp_Invoice.GrandTotal` yeniden okunup doğrulanır. İndirim (KDV hariç) = `fark × (GrandTotal − VatAmount) / GrandTotal`.
- **Eşitlenmeyenler:** faturasız, e-belgesi oluşturulmuş (durum ≠ 0 veya ETTN dolu), kısmi sevk, bölünmüş, çok siparişli, siparişsiz
  kalemli, sipariş yüksek, muhasebe fişli, dövizli, Trendyol (`trg_Erp_InventoryReceiptItem_TrendyolValidation` siparişsiz satırı reddeder).
- **Dokunulan dosyalar:** `Services/SiparisFaturaFarkKurallari.cs`, `Services/SiparisFaturaFarkServisi.cs`,
  `PresentationModels/SiparisFaturaFarkPM.cs`, `Views/SiparisFaturaFark.xaml`, `ModuleMenu.xml`, `ModaSimaModule.cs`,
  `Controllers/EArsivController.cs` (durum adı metodu internal), `Tests/`, `docs/superpowers/`
- **Komutlar:** `dotnet build ModaSimaModule.csproj`, `dotnet test Tests`
- **Sonuç / doğrulama:** Derleme temiz, 26 birim testi geçti. Sorgu canlıda salt okunur (07.12–22.12): 03 → 119 eşitlenebilir
  (−73.197,65 TL, hepsi Shopify), 444 gönderilmiş (−162.251,32 TL); 01 → 2 gönderilmiş. ~3 sn.
  **Ekran Sentez'de açılmadı, InvoiceBO kaydı hiç denenmedi.**
- **Commit:** `c36fbdc` — Siparis/fatura fark kontrolu ekrani

## Kararlar
- E-belgesi oluşturulmuş fatura eşitlenmez. Alt indirim seçildi: Sentez'in kendi fişleri de böyle (03'te 15.11'den beri 656 satır).
- Onaylı faturada Sentez'in kendi yetki denetimi atlanmaz (119'un hepsi onaylı).

## Açık kalanlar / sonraki adım
- SentezCore2026Test'te kayıt denemesi: şirket 01, Ocak 2026, sipariş 00000714 (398,00 → 294,87), 00000766, 00000739.
- Gönderilmiş faturalar için iptal ve iade işlemleri eklenecek.

### 2. Release derlemesi ve bekleyen değişikliklerin commit'i
- **Neden:** Kullanıcı kurulum için DLL ve diskte bekleyen işin de depoya gitmesini istedi.
- **Ne yapıldı:** `dotnet build ModaSimaModule.csproj -c Release` → `X:\GitHub\Sentez-Core\output\Release\net6.0-windows\ModaSimaModule.dll`.
  Bekleyenler iki commit'e ayrıldı.
- **Commit:** `cc66853` — CRS'ten arka planda e-fatura alma (`EFautraController`), şirket bazlı Insert, `ReceiptCalculator` ucu,
  `IncomingEInvoiceGetControlService`, `ICSharpCode.SharpZipLib` kaynakları.
  `0e65537` — `ECommerceTransfer` (37 dosya) kaldırıldı, csproj'a `InvoiceModule` referansı; geri almak için `git checkout c36fbdc -- ECommerceTransfer`.
- **Sonuç / doğrulama:** Temiz kopyadan derleme 0 hata, 26/26 test. DLL kurulmadı, denenmedi.
- **Dikkat:** `EInvoiceInsert.cs:103` gelen faturanın `DocumentNo`'suna `"-1"` ekliyor; deneme kalıntısı olabilir, kullanıcıya soruldu.

### 3. Gelen e-faturada belge numarasındaki "-1" kaldırıldı
- **Neden:** `EInvoiceInsert.cs:103` `DocumentNo`'ya `"-1"` ekliyordu; kullanıcı kaldırılmasını istedi.
- **Ne yapıldı:** Satır `it.ID.Value` haline döndürüldü, Release DLL yeniden derlendi (22.12.2026 12:42, `output\Release\net6.0-windows`).
- **Sonuç / doğrulama:** 0 hata, 26/26 test. DLL kurulmadı.
- **Commit:** `a6fe673`

## Trendyol maliyet / brüt kâr API'si (17:30)

- **Neden:** Başka bir proje barkod ve pazaryeri oranını gönderip brüt kârı alacak. Hesap kaynağı: `trendyol hesaplama tablosu.xlsx`.
- **Ne yapıldı:** `GET :3132/TrendyolMaliyet?barkod=...&oran=17.5[&satisFiyati=...]`. Formül: toplam = dolar×kur + kargo + kargo×%10 + satış×oran/1,2 + (satış/1,1)×%11 + panel 9; brüt kâr = (satış/1,1)/toplam − 1 (yüzde döner).
- **Kararlar:** Dolar alış = 01 şirketi `Erp_InventoryPriceList` PriceType=1, PriceCode=MLYT, USD (kullanıcı onayı). Kur = pazartesi günkü `Meta_ForexRate` RateId=2 (Genel Satış; varsayım). Satış fiyatı verilmezse son Trendyol siparişinin birim fiyatı (varsayım). Sabitler DLL yanındaki `trendyol_maliyet.json`'da, her istekte okunur; Parametreler ekranı kullanılmadı çünkü istemci bilgisayarına yazıyor.
- **Dokunulan dosyalar:** `Controllers/TrendyolMaliyetController.cs`, `Services/TrendyolMaliyetKurallari.cs`, `Tests/TrendyolMaliyetKurallariTests.cs`, `docs/trendyol-maliyet-api.md`, `ModaSimaModule.cs` (ModuleDirectory internal)
- **Doğrulama:** Excel örneği birebir (%9,77); 44/44 test; Release derleme 0 hata; koddaki sorgu canlıda 3 barkodla çalıştı (6831 → %23,66; 2657 → −%20,73; 6110 → −%16,05). HTTP ucu LiveServer içinde henüz çağrılmadı.
- **Commit:** `6c1da21`, `a073bf6`

### Açık kalanlar
- DLL'in LiveServer'a kurulup ucun denenmesi.
- İptal/iade + yeni oluştur: tasarım sunuldu, "CRS'te de iptal edilsin mi" kararı bekliyor.
- `ModaSimaModule.csproj`'da commit'lenmemiş değişiklik (SiparisFaturaFark.xaml Page→Resource): bu haliyle DLL'e derlenmiş baml değil ham xaml giriyor; kullanıcıya soruldu.

### Trendyol maliyet ucu kaldırıldı (17:40)
- Kullanıcı isteğiyle sentezservis'e taşındı (`cfdfa42`); burada yalnız iptal/iade işleri kalacak. Revert: `47d453b`, `685c186`. Release DLL yeniden derlendi (17:37, 0 hata, 26/26 test); 17:33 DLL'i kullanılmamalı.
