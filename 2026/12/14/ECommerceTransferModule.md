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
