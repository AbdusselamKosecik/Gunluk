# Sentez-Core — 2026-12-07

## Bağlam
`X:\GitHub\Sentez-Core\ECommerceTransferModule`, aynı sabah (08:36) JetBrains dotPeek ile
`C:\Users\abdus\OneDrive\Masaüstü\ECommerceTransferModule.dll` (MVID `132F54FE-A6B5-4C06-954A-8F1CD2C824F9`)
dosyasından "Export to Project" ile çıkarılmıştı. Proje hiç derlenmiyordu. Hedef: derlenir hale getirmek.
Örnek alınacak modül (kullanıcı talimatı): `FredericModule`.

> Not: `Sentez-Core` ve `ECommerceTransferModule` bir git deposu **değil**. Commit/push yapılamadı.

## Yapılanlar

### 1. csproj: SDK varsayılanlarıyla çakışmalar
- **Neden:** Decompiler csproj'u 1315 `.cs` + tüm `.xaml` dosyalarını tek tek listeliyor. SDK da bunları otomatik eklediği için
  NETSDK1022 (Duplicate Compile / Page) hatası veriyordu. Ayrıca dosyanın sonundaki
  `<Import Project="$(MSBuildToolsPath)\Microsoft.CSharp.targets" />` hedefi `.NETFramework v4.0`'a çekiyordu.
- **Ne yapıldı:** PropertyGroup'a `EnableDefaultCompileItems=false`, `EnableDefaultPageItems=false`,
  `LangVersion=12.0`, boş `RootNamespace` eklendi. `Microsoft.CSharp.targets` import'u silindi.
  `AssemblyOriginatorKeyFile` → `..\Dlls\Versions\Live.snk`.
  `DapperLite\Database`1.cs` girdisi `DapperLite\Database.cs` olarak düzeltildi (diskteki ad bu).
- **Dokunulan dosyalar:** `ECommerceTransferModule/ECommerceTransferModule.csproj`

### 2. csproj: referanslar (FredericModule şablonu)
- **Neden:** csproj'da yalnızca framework referansları vardı (`System.*`, `PresentationCore`...) ve bunlar
  SDK ile çakışıyordu. LiveCore, DevExpress, Newtonsoft gibi DLL'ler hiç yoktu.
- **Ne yapıldı:** Framework referans ItemGroup'u silindi, yerine `FredericModule.csproj`'daki PackageReference
  bloğu (EPPlus.Core, Newtonsoft.Json, Prism.DryIoc/Wpf, ExcelDataReader, Microsoft.CSharp,
  DataSetExtensions, Windows.Compatibility) ve `..\Dlls\x64\` HintPath'li DevExpress + LiveCore +
  LiveCore.Desktop + Reeb.SqlOM referansları kopyalandı (HRM/V modülleri çıkarıldı).
  Orijinal DLL'in referanslarına göre eklenenler: OrderModule, InventoryModule, InventoryUIModule,
  ManufacturingModule, ClosedXML, CoreWCF.Primitives (`Dlls\x64`), RestSharp (`..\Dlls\RestSharp.dll`, x64'te yok),
  `<FrameworkReference Include="Microsoft.AspNetCore.App" />` (orijinal `Microsoft.NET.Sdk.Web` idi;
  `CoreWCF/Configuration/WebApplicationExtensions.cs` için gerekli).
- **Bilgi kaynağı:** `ilspycmd -p` çıktısındaki csproj, orijinalin referans listesini veriyor.

### 3. Decompile edilmiş WPF pencereleri (13 view)
- **Neden:** dotPeek, `InitializeComponent` / `IComponentConnector.Connect` / `x:Name` alanlarını `.cs`'e gömmüş,
  XAML kök etiketini sınıfın kendi adı yapmış (`<CategoriesList x:Class=...>`) → MC3074.
- **Ne yapıldı (script):**
  - XAML: kök etiket → `live:LiveWindow` (VariantDetails zaten `UserControl`), `<GridControl.View>` →
    `<live:LiveGridControl.View>`, `FrameworkElement.Name=` → `x:Name=`.
  - CS: `public class X : LiveWindow, IComponentConnector` → `public partial class X : LiveWindow`;
    `internal <Kontrol> <Ad>;`, `_contentLoaded`, `InitializeComponent()`, `IComponentConnector.Connect` silindi
    (artık XAML derleyicisi `.g.cs` üretir). `__nonvirtual (((Window) this).OnClosed(e))` → `base.OnClosed(e)`.
- **Dokunulan dosyalar:** `views/**/*.xaml` (13), `Sentez/ECommerceTransferModule/Views/**/*.cs` (13)

### 4. dotPeek → ILSpy yeniden decompile
- **Neden:** dotPeek çıktısında ~7000 sözdizimi hatası: `// ISSUE: reference to a compiler-generated` (lambda/closure),
  interpolated string handler açılımı (`ref h.\u002Ector(...)`), `__methodptr`, `__nonvirtual`, enum/int karşılaştırmaları.
  Elle düzeltmek gerçekçi değil.
- **Ne yapıldı:** Dosya tarihleri hepsi 08:36 (elle değişiklik yok) doğrulandı, sonra:
  ```bash
  ilspycmd -p --nested-directories -r X:/GitHub/Sentez-Core/Dlls/x64 -r X:/GitHub/Sentez-Core/Dlls \
    -o <scratch>/ilspy "C:/Users/abdus/OneDrive/Masaüstü/ECommerceTransferModule.dll"
  ```
  Aynı göreli yoldaki 1284 `.cs` ILSpy sürümüyle değiştirildi (Views code-behind ve `AssemblyInfo.cs` hariç).
  ILSpy'da farklı isimli 10 dosya (`BaseRequest`1.cs`, kısaltılmış ArasCargo adları) dotPeek halinde kaldı (hatasız).
  `SingleOrArrayConverter`1.cs` içeriği ILSpy'ın `SingleOrArrayConverter.cs`'i ile değiştirildi.
  `AssemblyInfo.cs`'den `[assembly: Extension]` silindi (CS1112).
  `N11ProductStockAndPriceTransferPM.cs` ~688: iç scope'taki `stockItem` → `stockItemList` (CS0136).
- **Sonuç:** 7190 → 21 hata.

### 5. LiveCore sürüm farkı (4 API)
- **Neden:** Orijinal DLL, `Dlls\x64`'tekinden (2025-03-28) daha yeni bir LiveCore'a karşı derlenmiş. Diskte
  daha yeni kopya yok (X:\GitHub, D:\Hdd tarandı). Eksik üyeler: `OrderParameters.OrderDateEqualInvDate`,
  `ISystemService.Messages`, `DbCreator.ScriptProvider`, `DbScripts.LoadModuleUpdateScript(asm,res,provider)`.
- **Ne yapıldı:** `Helper/LiveCoreCompat.cs` eklendi (reflection: üye varsa kullan, yoksa varsayılan).
  - `CreateInvoiceExtension`: `GetIntPropertyOrDefault(orderParams, "OrderDateEqualInvDate") == 1`
  - `TSoftCRUDService`: `GetFirstMessageOrNull(tsoftLoginService) ?? "Hata. Tsoft giriş sorunu"`
  - `ECommerceTransferModule.ECommerceModuleUpdateScript`: `LoadModuleUpdateScript` reflection ile bulunursa
    provider'lı çağrılır, yoksa `DbScripts.LoadFromAssembly(asm, res)` (MSSQL script'i).
- **Dokunulan dosyalar:** `Helper/LiveCoreCompat.cs` (yeni, csproj'a Compile eklendi),
  `BoExtensions/CreateInvoiceExtension.cs`, `Services/TSoft/TSoftCRUDService.cs`, `ECommerceTransferModule.cs`

### 6. Gömülü kaynak adları
- **Neden:** Derleme başarılı olduktan sonra kaynaklar `ECommerceTransferModule.Sentez.ECommerceTransferModule.*.xml`
  adıyla gömülüyordu; kod `Sentez.ECommerceTransferModule.*.xml` arıyor → çalışma anında şema/script bulunamazdı.
- **Ne yapıldı:** `<RootNamespace></RootNamespace>` (orijinal proje de böyleydi).

## Sonuç / doğrulama
```bash
dotnet build ECommerceTransferModule.csproj   # 0 hata
```
- Çıktı: `X:\GitHub\Sentez-Core\Outputs\Debug\net6.0-windows\ECommerceTransferModule.dll`
- `ilspycmd -l cisde` ile tip listesi: orijinal 1471 isimli tip = yeni (+`LiveCoreCompat`, +`RefSafetyRulesAttribute`).
- Manifest kaynakları (4) ve `g.resources` içindeki 72 XAML/BAML girdisi orijinalle birebir aynı.
- Uyarılar: MSB3277 (sürüm çakışmaları), SYSLIB0014 (WebRequest obsolete), NU1903 (açığı olan paket). Hata değil.
- **Commit:** Yok. Repo git altında değil.

## Kararlar
- dotPeek çıktısını yamalamak yerine ILSpy ile yeniden decompile: daha az risk, derlenebilir C#.
- Eksik LiveCore API'leri için kodu silmek yerine reflection: yeni LiveCore ile çalışırken orijinal davranış korunur.
- Yedekler (oturum scratchpad'i, kalıcı değil): orijinal dotPeek dosyaları `bak/dotpeek_all`, `bak/broken`, `bak/Views`, `bak/views`.

## Açık kalanlar / sonraki adım
- `Sentez-Core` (veya en azından `ECommerceTransferModule`) için git repo + remote kurulmalı; şu an tüm iş yalnızca diskte.
- Eski LiveCore ile çalıştırılırsa PostgreSQL güncelleme script'i yüklenmez (yalnızca MSSQL fallback'i var).
- `BaseOutputPath` `..\Outputs`; FredericModule `..\output\Debug\net6.0-windows` kullanıyor. Birleştirilmesi istenebilir.

---

## Ek (10:20) — Shopify token alınamıyor (mypierrecardintr.myshopify.com)

### 7. Teşhis
- **Neden:** Sentez Shopify entegrasyonu token alamıyordu.
- **Kod:** `Models/Shopify/ShopifyApiAuth.cs` → `POST https://<magaza>.myshopify.com/admin/oauth/access_token`,
  `grant_type=client_credentials&client_id=<Username>&client_secret=<Password>`. Kod Shopify dokümanına uygun.
- **Test (kodun yaptığı isteğin aynısı, curl ile):**
  ```bash
  curl -X POST https://<magaza>.myshopify.com/admin/oauth/access_token \
    --data-urlencode grant_type=client_credentials --data-urlencode client_id=... --data-urlencode client_secret=shpss_...
  ```
  Yanıt: `HTTP 400 {"error":"shop_not_permitted","error_description":"Client credentials cannot be performed on this shop."}`
- **Sonuç:** Client ID/Secret geçerli (invalid_client değil), fakat Shopify bu mağazada client credentials grant'e izin
  vermiyor. Bu grant yalnızca uygulama ile mağaza **aynı Shopify organization**'ındaysa çalışır (Partner app → müşteri
  mağazası çalışmaz). Kod değişikliği yapılmadı.

### Çözüm seçenekleri
1. Uygulamayı mağaza sahibinin organization'ında (mağaza sahibinin Dev Dashboard'u) oluşturup kurmak, yeni Client ID/Secret'i girmek.
2. Kalıcı `shpat_` token edinmek (authorization code grant / admin'den custom app) → Sentez'de Username **boş**, Password=`shpat_...`
   (`ShopifyApiAuth.IsStaticAccessToken` bu yolu zaten destekliyor).
- Chat'te paylaşılan client secret rotate edilmeli.

---

## Ek (10:35) — Shopify 403 (yeni Dev Dashboard uygulaması)

### 8. Teşhis
- Yeni Client ID/Secret ile `client_credentials` → **HTTP 200**, token alındı. Verilen scope:
  `write_orders,write_products,write_inventory,read_locations,read_customers,write_fulfillments`.
- GET testleri (token ile): `shop.json` 200, `products.json` 200, `locations.json` 200, `orders.json` 200,
  **`orders/{id}/fulfillment_orders.json` 403** `{"errors":"The api_client does not have the required permission(s)."}`
- **Kök neden:** Fulfillment order uç noktaları `read/write_merchant_managed_fulfillment_orders` scope'u ister
  (3. parti depo kullanılıyorsa `read/write_third_party_fulfillment_orders`). Uygulamada yok.
  **Asıl çözüm Shopify tarafında:** Dev Dashboard → Apps → uygulama → Versions → Scopes'a ekle → Release → mağazada onayla.

### 9. Kod iyileştirmesi
- **Neden:** 403'te hata gövdesi okunmuyor, ekranda yalnızca "(403) Forbidden 123" görünüyordu. `GetOrderId` başarısız olunca
  0 dönüyor, `UpdateTrackingNo` yine de `fulfillment_order_id: 0` ile POST atıyordu. `fulfillment_orders[0]` kapalı/iptal
  fulfillment order'ı seçebiliyordu.
- **Ne yapıldı:**
  - `Models/Shopify/ShopifyApiAuth.cs`: `DescribeWebException(wex, operation)` eklendi. 403/401'de açıklayıcı mesaj
    (eksik scope adlarıyla birlikte) üretir ve token cache'ini temizler (scope güncellenince eski token 24 saat cache'te kalmasın).
  - `Services/Shopify/ShopifyCommonService.cs` yeniden yazıldı (public `UpdateTrackingNo` imzası aynı):
    `GetFulfillmentOrderId` yalnızca `open`/`in_progress` olanı seçer, bulamazsa 0 döner ve durumları gösterir;
    id ≤ 0 ise POST atılmaz; ortak `Send()` metodu; debug `MessageBox.Show` / "Send:/Return:" mesajları kaldırıldı.
- **Doğrulama:** `dotnet build` 0 hata. Uygulama içinde çalıştırılarak test edilmedi; mağazada yazma (POST) testi yapılmadı.
- **Commit:** Yok (repo git altında değil).

- **10:36 güncelleme:** Kullanıcı isteğiyle debug mesajları `ShopifyCommonService`'e geri eklendi (GET yanıtı ve fulfillment order id için `MessageBox.Show`, POST öncesi/sonrası `ShowMsg("Send:"/"Return:")`). Build 0 hata.

- **10:45 kontrol:** Kullanıcı "siparişleri aldık, gönderimde 403" dedi. GraphQL `currentAppInstallation.accessScopes` hâlâ:
  `read/write_orders, read/write_products, read/write_inventory, read_locations, read_customers, read/write_fulfillments`.
  Mağazada tek lokasyon var (`Viumod`, merchant-managed), `fulfillment_services` boş → **yalnızca**
  `read_merchant_managed_fulfillment_orders` + `write_merchant_managed_fulfillment_orders` eklenmeli (3. parti scope'ları gerekmez).
  Scope'lar Dev Dashboard'da eklenip Release + mağazada onay yapılmadıkça 403 sürer. Kod değişikliği yok.
- **10:48 kontrol:** Kullanıcı ~90 scope'luk bir liste yapıştırdı (merchant_managed dahil, `unauthenticated_*` storefront scope'larıyla).
  Ama mağazadaki kurulum (`currentAppInstallation`: app **SentezApi**, `gid://shopify/App/456790343681`) hâlâ 10 scope ile kurulu,
  `fulfillment_orders` hâlâ 403. Liste ya yayınlanmamış (Release edilmemiş) bir versiyona ya da başka bir uygulamaya ait;
  ya da yeni versiyon mağazada onaylanmamış.
- **10:50 kontrol:** Yeni versiyon Release + onay sonrası kurulum 92 scope, `read/write_merchant_managed_fulfillment_orders` dahil.
  `orders/{id}/fulfillment_orders.json` → **200**, örnek siparişte `open` durumlu fulfillment order (lokasyon Viumod) geliyor.
  POST `fulfillments.json` gerçek siparişi kapatacağı için test edilmedi; Sentez içinden tek siparişle denenecek.
  Not: verilen scope sayısı gereğinden fazla (temalar, ödeme hesapları vb.), daraltılması önerildi.

### 10. Zaten gönderilmiş siparişlerde takip no (11:35)
- **Neden:** Sipariş #66047 (`7612172828891`) için Sentez "açık fulfillment order yok. Mevcut durumlar: closed" dedi.
  GET `orders/{id}/fulfillments.json`: fulfillment `6871465459931`, status `success`, 2026-12-04 16:57, takip no `2791852217469` (PTT).
  Yani sipariş zaten gönderilmiş; kapalı fulfillment order'a yeni fulfillment oluşturulamaz.
- **Ne yapıldı (`Services/Shopify/ShopifyCommonService.cs`):**
  - `GetFulfillmentOrderId`: 0 = açık FO yok (mesaj yok), -1 = hata (mesaj gösterildi).
  - Yeni `UpdateExistingFulfillmentTracking`: en son `success` fulfillment'ı bulur; takip no aynıysa bilgi mesajı + `true`;
    farklıysa `POST fulfillments/{id}/update_tracking.json` (`notify_customer=false`) ile günceller.
  - Debug Send/Return mesajları bu yolda da var.
- **Doğrulama:** build 0 hata. Mağazada POST denenmedi (gerçek sipariş).

### 11. Debug mesajları sadece hatada + PTT kod logu (11:55)
- **Neden:** Kullanıcı isteği: başarılı işlemlerde mesaj kutusu çıkmasın; PTT'den alınan kodlar `siparişno<TAB>pttkod` olarak text'e yazılsın.
- **Ne yapıldı:**
  - `Services/Shopify/ShopifyCommonService.cs` yeniden yazıldı: başarıda hiçbir mesaj yok (MessageBox ve Send/Return bilgi mesajları
    ve "zaten gönderilmiş" bilgisi kaldırıldı). Hatada `ShowError(mesaj, sent, returned)` ile açıklama + gönderilen JSON + Shopify yanıtı
    tek uyarıda gösterilir. Ortak `PostExpectingFulfillment` (yanıtta `fulfillment` yoksa da hata gösterir).
    `System.Windows.Forms` using'i kaldırıldı.
  - `Services/PttCargo/PttCargoService.cs`: `kabulEkle2` başarılı (`hataKodu == 1`) olduğunda
    `WritePttCodeLog(item["CustomerOrderNo"], barkod)` → `<Sentez çalışma klasörü>\PttKargoKodlari.txt` dosyasına
    `File.AppendAllText(orderNo + "\t" + pttCode + "\r\n", UTF8)`. Hata yutulur (kargo akışını bozmaz).
    Mevcut `WriteLog`'dan farkı: o yalnızca Replication modunda yazıyor, bu her zaman yazar.
- **Doğrulama:** build 0 hata. Çalışma anında denenmedi.
- **Fark edilen (dokunulmadı):** PTT hata loglarında "SipNo:" alanına sipariş no yerine `msBarcodeNo` yazılıyor (hata dalında "?").

### 12. Shopify ECMOrderNo regresyonu (12:15)
- **Belirti:** `Shopify HTTP 404 (takip no güncelleme, sipariş 66492): {"errors":"Not Found"}`.
- **Kök neden:** 4 Aralık DLL'inde `ShopifyGetOrderService` `ECMOrderNo = order.order_number` yazıyor ve mükerrer kontrolünü numarayla yapıyor.
  Temmuz DLL'i (`output/Debug/net6.0-windows/ECommerceTransferModule.dll`, ilspycmd ile karşılaştırıldı): `ECMOrderNo = order.id`,
  kontrol `IsThereOrderReceipt(order.id)`. Shopify API sipariş id'si istediği için numara 404 veriyor. Kullanıcı: "bozmuşlar".
- **Ne yapıldı:**
  - `Services/Shopify/ShopifyGetOrderService.cs`: `ECMOrderNo = order.id` (eski davranış). `IsThereOrderReceipt(orderId, orderNumber)`:
    önce `ECMOrderNo=id` ile arar; yoksa `ECMOrderNo=numara AND CustomerOrderNo=numara` olan bozuk kayıtları bulup
    `update Erp_OrderReceipt set ECMOrderNo='<id>' where RecId=..` ile düzeltir, sonuç listesine "ECM No X → Y olarak düzeltildi" yazar, mükerrer oluşturmaz.
  - `Services/Shopify/ShopifyCommonService.cs`: `ResolveOrderId` — orderId < 10 hane ise `GET orders.json?name=<no>&status=any&fields=id`
    ile id bulunur (canlı testte `66492 → 7621726208219`). Tekrar aktarım yapılmamış kayıtlarda da takip no gönderimi çalışır.
- **Doğrulama:** build 0 hata; `name` filtresi canlı API'de doğrulandı. Aktarım/SQL güncellemesi çalışma anında denenmedi.
- **Dikkat:** Tekrar aktarım tarih aralığındaki siparişleri getirir; Shopify parametresinde "IncludeFulfilledOrders" kapalıysa
  gönderilmiş/kapalı siparişler gelmez → onların ECM no'su aktarımla düzelmez (ResolveOrderId yine de takip no gönderimini çalıştırır).
- **12:15 güncelleme (PTT log):** Tek dosya şişeceği için günlük dosyaya çevrildi:
  `<Sentez çalışma klasörü>\PttKargoKodlari\PttKargoKodlari_yyyy-MM-dd.txt` (klasör yoksa oluşturulur). Build 0 hata.

### 13. Trendyol Belge No'ya paket no yazılması (18:40)
- **Belirti:** Trendyol aktarımında sipariş fişinde sipariş numarası yerine paket no görünüyor.
- **Kök neden:** `TrendyolGetOrdersService` (OrderReceiptBO dalı) `DocumentNo = item.id` (shipmentPackageId) yazıyor.
  Temmuz DLL'inde (`output/Debug/net6.0-windows/ECommerceTransferModule.dll`, ilspycmd) `DocumentNo = item.orderNumber` idi.
  `ECMOrderNo = item.id` her iki sürümde de aynı — iptal sorgusu ve mükerrer kontrolü paket id'ye bakıyor, ona dokunulmadı.
- **Ne yapıldı:** `Services/Trendyol/TrendyolGetOrdersService.cs`:
  - `DocumentNo = item.orderNumber`.
  - `IsThereOrderReceipt(packageId, orderNumber)`: kayıt bulunursa ve `DocumentNo == packageId` ise
    `update Erp_OrderReceipt set DocumentNo='<orderNumber>' where RecId=..` → tekrar aktarımda eski kayıtlar düzelir,
    sonuç listesine "(Belge No X → Y olarak düzeltildi)" yazılır.
- **Toplu düzeltme SQL'i (kullanıcıya verildi, önce SELECT ile kontrol):**
  ```sql
  select RecId, ReceiptNo, DocumentNo, CustomerOrderNo, ECMOrderNo from Erp_OrderReceipt
  where SpecialCode='Trendyol' and DocumentNo=ECMOrderNo and isnull(CustomerOrderNo,'')<>'';
  update Erp_OrderReceipt set DocumentNo=CustomerOrderNo
  where SpecialCode='Trendyol' and DocumentNo=ECMOrderNo and isnull(CustomerOrderNo,'')<>'';
  ```
- **Doğrulama:** build 0 hata. Çalışma anında denenmedi.

### 14. ECommerceTransferModule git'e alındı (18:45)
- **Neden:** Global kural — diskte kalan iş kayıp sayılır; Sentez-Core git deposu değildi.
- **Ne yapıldı:** Sadece modül klasörü (`X:\GitHub\Sentez-Core\ECommerceTransferModule`) için repo; Sentez-Core tamamı 4.4 GB (binary, rar, 7z) olduğu için alınmadı.
  `.gitignore`: `bin/ obj/ .vs/ *.user *.suo`. Kaynaklarda gizli anahtar taraması yapıldı (yok).
- **Komutlar:**
  ```bash
  git init -b main && git add .gitignore *.csproj *.sln AssemblyInfo.cs "SingleOrArrayConverter\`1.cs" modulemenu.xml CoreWCF DapperLite Hepsiburada Properties Sentez shipmententegrations views
  gh repo create AbdusselamKosecik/Sentez-ECommerceTransferModule --private --source . --remote origin --push
  ```
- **Remote:** https://github.com/AbdusselamKosecik/Sentez-ECommerceTransferModule (private)
- **Commit:** `74f0963` — ECommerceTransferModule: derlenebilir kaynak + Shopify/Trendyol/PTT düzeltmeleri
- **Not:** csproj `..\Dlls\x64` ve `..\Dlls\Versions\Live.snk` referanslarına bağlı; bunlar repoda yok — yeniden kurulumda Sentez-Core\Dlls gerekir.
