# ECommerceTransferModule — 2026-12-14

## Bağlam
Shopify siparişinden açılan cari adresinde uzun adres kesiliyor, il/ilçe çoğu zaman boş kalıyordu. Hedef: adresi tek metin yapmak, il/ilçeyi önce AI (Groq) ile, olmazsa eski düzenle bulmak.

## Yapılanlar

### 1. Shopify adres yazımı ve AI ile il/ilçe
- **Neden:** `address1` 50 karakteri geçince `address2` kayboluyordu; il/ilçe yalnızca `city`=CityCode ve `address2`=DistrictCode birebir eşleşirse doluyordu; müşteri metni SQL'e ekleniyordu.
- **Ne yapıldı:**
  - `address1 + address2 + city` (boşlar atlanır) yan yana yazılıp `Line1/2/3`'e bölünüyor. Önce kelime bölmeden, sığmazsa tam 50'den kesilir; 150'yi aşan kısım atılır ve hatalı işlemler listesine yazılır.
  - Fatura + sevkiyat tek istekte: `POST https://api.groq.com/openai/v1/chat/completions`, model `openai/gpt-oss-20b`, `temperature 0`, `reasoning_effort low`, strict json_schema `{fatura:{il,ilce}, sevkiyat:{il,ilce}}`, zaman aşımı 15 sn. Yalnızca adres metni gider.
  - Hata/boş/eşleşmeyen sonuçta Shopify `city` / `address2` ile aranır. Art arda 3 hatada o aktarımda AI denenmez.
  - `Meta_City` / `Meta_District` bellekte, önce koda sonra ada göre, harf ve Türkçe karakter duyarsız eşleşir (Afyon=Afyonkarahisar, İçel=Mersin).
  - Yeni parametre `GroqApiKey` (ParameterId 32) ve Shopify parametre ekranında alanı. Boşsa AI çağrılmaz.
- **Dokunulan dosyalar:** `Services/Shopify/ShopifyGetOrderService.cs`, `Services/Shopify/GroqAddressParser.cs` (yeni), `Services/Shopify/ShopifyAddressHelper.cs` (yeni), `Parameters/Shopify/ShopifyParameters.cs`, `views/shopify/shopifyparameters.xaml`, `ECommerceTransferModule.csproj`
- **Komutlar:**
  ```bash
  dotnet build ECommerceTransferModule.csproj
  ```
- **Sonuç / doğrulama:** Derleme 0 hata. Geçici konsol projesinde satır bölme, kart eşleştirme ve gerçek Groq çağrısı (uydurma adresler) geçti. Sentez içinde gerçek siparişle denenmedi.
- **Commit:** `00815d0` — Shopify: adresi tek metin yap, il/ilçeyi Groq ile bul

## Kararlar
- Kayıtlı carinin adresi güncellenmiyor; kullanıcı böyle kalsın dedi.
- API anahtarı koda/depoya yazılmadı, parametreden okunuyor.
- Satır bölmeyi AI değil kod yapıyor (karakter sayısı kesin olmalı).
- Alan sınırı LiveCore.dll içindeki `SentezDataSchema.xml`'den alındı: Line1-3 = 50.
- İlk prompt "Bahçelievler ... Çankaya Ankara" için mahalleyi ilçe sandı; prompt'a mahalle uyarısı ve bu örnek eklendi.

## Açık kalanlar / sonraki adım
- Yerelde Sentez verisi olan veritabanı yok; `Meta_City`/`Meta_District` gerçek kayıtlarıyla eşleşme canlıda kontrol edilecek.
- Groq anahtarı parametre ekranına girilecek (sohbette paylaşıldığı için yenilenmesi önerildi).

### 2. Gerçek il/ilçe kartlarıyla doğrulama
- **Neden:** İlk turda gerçek `Meta_City`/`Meta_District` verisi görülmemişti.
- **Ne yapıldı:** 192.168.1.3 / `SentezCore2026` yalnızca `select` ile okundu. Kodlar düz ad (`CityCode='Ankara'`, `DistrictCode='Çankaya'`), Line1-3 = 50. Güncel ilçe adlarından eski adıyla duran üçü için eşleme eklendi: Kahramankazan=Kazan, Eyüpsultan=Eyüp, Tillo=Aydınlar.
- **Dokunulan dosyalar:** `Services/Shopify/ShopifyAddressHelper.cs`
- **Sonuç / doğrulama:** 10 uydurma adres Groq + gerçek kart listesiyle doğru karta bağlandı; derleme 0 hata. Sentez içinde gerçek siparişle hâlâ denenmedi.
- **Kart verisinde görülenler (değiştirilmedi):** Mersin/İçel-Mersin, Kahramanmaraş/Maraş, Şanlıurfa/Urfa illeri çift; Manisa'da `Yunuemre` kodlu hatalı ilçe, Çanakkale'de iki Merkez.
- **Commit:** `e5994ae` — Shopify: adı değişen ilçeleri Sentez kartlarıyla eşleştir
- Yukarıdaki "Meta_City/Meta_District kontrol edilecek" maddesi böylece kapandı.

### 3. Shopify aktarımında anlık log
- **Neden:** Aktarım ekranın iş parçacığında çalışıyor, log en sonda tek seferde yazılıyordu; kullanıcı ilerlemeyi göremiyor, ekran kilitlenmiş görünüyordu.
- **Ne yapıldı:**
  - Yeni `ShopifyTransferLog`: saatli satırlar; "Toplam N sipariş alındı", "Yeni N sipariş bulundu (kayıtlı, iptal)", "[3/39] Sipariş X: aktarılıyor / yeni müşteri, adres teyit ediliyor / adres teyit edildi / tamamlandı, fiş no", "AKTARILMADI - neden", "Aktarım tamamlandı: ...". Log yazılamazsa aktarım etkilenmez.
  - Servis üçüncü parametre olarak `Action<string>` alır; `ShopifyTransferPM.WriteProgress` satırı yazar, `EditCore.ScrollToEnd()` ile alta kayar, `Dispatcher.Invoke(..., DispatcherPriority.Render)` ile çizdirir. Render önceliği tıklama/zamanlayıcıyı aktarım ortasında çalıştırmaz.
  - Aynı satırlar çalışma klasöründeki `Ecom<gün>.<ay>.<yıl>.txt` dosyasına da anında eklenir (zamanlanmış ve elle çalıştırma).
  - Yeni sipariş sayısı tek sorguyla, yalnızca bilgi için alınır. Sipariş başına `IsThereOrderReceipt` kontrolü aynen durur (mükerreri o önler).
  - 250 sipariş gelirse uyarı yazılır: Shopify isteği `limit=250`, sayfalama yok.
- **Dokunulan dosyalar:** `Services/Shopify/ShopifyTransferLog.cs` (yeni), `Services/Shopify/ShopifyGetOrderService.cs`, `PresentationModels/Shopify/ShopifyTransferPM.cs`, `ECommerceTransferModule.csproj`
- **Sonuç / doğrulama:** Derleme 0 hata. Geçici WPF penceresinde gerçek `LiveTextEdit` ile 16/16 satır anında göründü ve alta kaydı (`CaretIndex` ile kaymıyordu). Sayım sorgusu SentezCore2026'da 250 sipariş için 110 ms. Sentez içinde gerçek siparişle denenmedi.
- **Commit:** `32b13c6` — Shopify: aktarım adımlarını anında ekrana ve dosyaya logla

### 4. Ölçümler (salt okunur, değişiklik yok)
- Yerel Gemma 3 4B: 20 uydurma adreste 16 doğru, ort. 16,4 sn; önerilmedi. Listeden arama denemesi 19 adreste 18 doğru, 0 yanlış.
- Son 30 gün: günde en çok 232 Shopify siparişi, dakikada en çok 22 yeni cari. Groq temel limiti 8.000 token/dk; istek başına ~500 token varsayımıyla ~16 istek/dk, yani yoğun dakikada 429 gelebilir.
- Shopify carilerinin `ECMCurrentAccountCode` alanı son 30 günde hep boş; cari bu alanla arandığı için tekrar gelen müşteriye de yeni kart açılıyor olabilir. Nedeni bulunmadı.

### Açık kalanlar (14.12 ikinci tur)
- Onay bekliyor: önce il/ilçe listesinde arama, sonra Groq; 429'da bekleyip tekrar deneme.
- Karar bekliyor: 250 üstü için sayfalama; boş `ECMCurrentAccountCode`.

### 5. İl/ilçe önce kartlarda, sonra Groq; limit yönetimi; sayfalama
- **Neden:** Yoğun dakikada Groq limiti aşılabilir (dakikada 22 yeni cari görüldü); 429'da AI tüm aktarım için kapanıyordu; 250'den fazla sipariş alınmıyordu. Kullanıcı önerilen sırayı onayladı.
- **Ne yapıldı:**
  - `ShopifyAddressScanner`: (1) Shopify `city` + `address2` kartlarla birebir eşleşirse o; (2) adres metninde sondan ilk il + o ile bağlı tek ilçe. Mahalle/cadde/bina adları ilçe sayılmaz, "Merkez" yalnızca il adının yanındaysa sayılır. **Metinde il yoksa karar vermez.** Birden çok ihtimalde null.
  - Yalnızca bulunamayan adres Groq'a gider (bulunanın metni gönderilmez). Groq da bulamazsa eski düzen (Shopify alanları ayrı ayrı).
  - `ShopifyAiAddressFinder`: 429'da `retry-after` ≤ 15 sn ise bekleyip bir kez dener; uzunsa o saate kadar AI atlanır, sonra yeniden açılır. Başka hatada art arda 3'te kapanır.
  - `LoadOrders` + `ShopifyPaging`: `Link` başlığındaki `rel="next"` izlenir (aynı sunucu ve https şartı), en çok 100 sayfa. Devam sayfası alınamazsa eldeki siparişlerle sürer ve loga yazar.
- **Dokunulan dosyalar:** `Services/Shopify/` altında `ShopifyAddressScanner.cs`, `ShopifyAiAddressFinder.cs`, `ShopifyPaging.cs` (yeni), `GroqAddressParser.cs`, `ShopifyGetOrderService.cs`; `ECommerceTransferModule.csproj`
- **Sonuç / doğrulama:** Derleme 0 hata. Metin taraması 5.591 gerçek adreste (yalnızca yerelde, cevap anahtarı mevcut kartlar): il hiç yanlış değil; karar verdiğinde %99,3-99,7 doğru; kalan ~%59-72 kararsız. İlk sürüm il yokken ilçeden il tahmin ediyordu, 82 adreste ili yanlış buldu, kaldırıldı. Limit ve sayfalama mantığı sahte yanıtlarla 11 testten geçti; gerçek 429, gerçek çok sayfalı Shopify yanıtı ve Sentez içi aktarım denenmedi.
- **Commit:** `bd014a8`

### 6. ECMCurrentAccountCode neden boş (bulundu, değiştirilmedi)
- SQL Agent görevi **Cari MailM** (192.168.1.3, açık, her saat) şirket 2/5/7'de SpecialCode'u Trendyol, Hepsiburada, Morhipo, Shopify, AMAZON, web, amazon, amazon-tr olan carilerde (TPN% hariç) `ECMCurrentAccountCode = NULL` yapıyor, ayrıca `IsSendMail=1`. Önceki hali `Cari Mail` 2023-12-13'ten beri var, şimdi kapalı.
- Sonuç: saat başı geçince aynı müşteriye yeni cari açılıyor. Aynı e-postayla birden fazla kartı olan ~3.600 Shopify müşterisi var.
- **Görev kapatılmadan önce:** modül kayıtlı carinin adresini güncellemiyor; görev kapatılırsa taşınan müşterinin siparişi eski adresle açılır. Önce adres konusu kararlaştırılmalı.

### Düzeltme ve açık kalanlar
- Bugün 08:00 aktarımındaki 236 adresten yalnızca 36'sı il ile bitiyor, Line3 hiç dolu değil: o bilgisayarda büyük ihtimalle eski DLL çalışıyor. Yeni DLL dağıtılmalı.
- 3. bölümdeki "250 sipariş uyarısı" kaldırıldı, yerini sayfalama aldı.
- Karar bekliyor: Cari MailM görevi ve tekrar gelen müşterinin adresi.

### 7. Dağıtım için Release DLL
- **Neden:** Kullanıcı aktarım bilgisayarlarına yüklemek için DLL istedi.
- **Ne yapıldı:** `bd014a8` temiz kaynaktan Release derlendi. Kod değişmedi.
- **Komutlar:**
  ```bash
  dotnet build ECommerceTransferModule.csproj -c Release --no-incremental
  ```
- **Çıktı:** `X:\GitHub\Sentez-Core\Outputs\Release\net6.0-windows\ECommerceTransferModule.dll` (3.951.104 bayt, SHA256 `cf77d3d4…9b3626f`). `Outputs\Debug` altındaki DLL 02:10 tarihli, eski; dağıtılmamalı.
- **Sonuç / doğrulama:** 0 hata; yeni sınıflar DLL içinde, API anahtarı yok. Sentez içinde denenmedi, hiçbir bilgisayara kopyalanmadı.
