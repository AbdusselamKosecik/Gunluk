# sentezservis — 2026-12-31

## Bağlam
Kullanıcı: "24.12.2026'dan itibaren Trendyol'a gitmeyen faturalar var, kontrol edip gönder." Canlı sürüm `87830b5` idi.

## Yapılanlar

### 1. Trendyol'a gitmeyen faturaların tespiti
- **Neden:** 24–26.12 faturalarının çoğu Trendyol'da yoktu.
- **Ne yapıldı:** Canlı `SentezCore2026` üzerinde salt okunur sorgu (121 / IsEInvoice=2 / EArchivesWebAddress trendyol / ETTN dolu / `UD_IsTrendyolSent`=0).
- **Bulgu:** 24–30.12 arasında işaretsiz 1.224 fatura vardı. Bunların 1.207'sinde (01: 6, 03: 35, 04: 1.166) başlıkta `MarketPlaceOrderNo` ve `UD_CargoBarcode` boştu. Hepsinin kalemi `OrderReceiptItemId` ile sipariş numarası dolu bir Trendyol siparişine bağlıydı. `FisleriGetirAsync` sipariş numarası boş faturayı hiç almadığı için bunlar ne listeye ne gönderime giriyordu. 21–23.12 tarihlerinde de aynı boşluk var (örneğin 04 şirketinde 21.12'de 1.127 fatura).

### 2. Düzeltme: sipariş numarası ve barkod bağlı siparişten alınıyor
- **Ne yapıldı:** `FisleriGetirAsync` CTE'sine `OUTER APPLY` eklendi (`Erp_InventoryReceiptItem → Erp_OrderReceiptItem → Erp_OrderReceipt`). Bu kısım yalnızca başlıktaki sipariş numarası boşsa çalışıyor. `SiparisNo`, `KargoBarkodu` ve `AyniPaketFisSayisi` bölümü artık `COALESCE(başlık, sipariş)` ile hesaplanıyor. "Sipariş numarası dolu" filtresi de aynı COALESCE'e çevrildi.
- **Dokunulan dosyalar:** `src/SentezServis.Core/Fatura/TrendyolFaturaGonderici.cs`
- **Doğrulama:** Yeni sorgu canlıda 24–30.12 için denendi. Bütün faturalar geldi, barkodsuz kalan olmadı. 04 şirketinde 27 fatura "aynı pakete birden çok fatura" çıktı; bunlar elle bakılacaklara düşer. Core testleri 1114/1114 geçti.
- **Commit:** `3a0be09` — Trendyol fatura: başlıkta sipariş no / kargo barkodu boşsa bağlı siparişten alınır

### 3. Canlıya kurulum
- **Komutlar:** `web: npm run build` → `dotnet publish ... -p:PublishProfile=TekDosya` → `SentezServis.exe --paket-dogrula` (arayüz sha'sı `wwwroot/app.js` ile aynı çıktı). `deploy/tek-dosya-yayinla.ps1` PowerShell'de npm'in stderr uyarısında durdu, bu yüzden adımlar elle yapıldı.
- Yedek: `C:\Program Files\SentezServis\yedek-2026-12-31-87830b5` (exe + appsettings). Ağ yavaştı (~0,3 MB/sn). Yeni exe servis çalışırken `SentezServis.yeni.exe` adıyla kopyalandı, sha256 tuttu. Sonra servis durduruldu, eski exe silindi, yeni exe'nin adı değiştirildi ve servis başlatıldı.
- **Sonuç:** `/api/surum` → `1.0.0+3a0be09`.
- **Geri dönüş:** Servisi durdur, yedekteki exe'yi geri kopyala, servisi başlat.

### 4. Gönderim
- `trendyol-fatura-gonder` zamanlaması her 15 dakikada çalışıyor ama yalnız 3 gün geriye bakıyor. 24.12'ye uzanmak için `SentezServices.dbo.zamanlamalar.parametreler` geçici olarak `{"gun":"8",...}` yapıldı. - **Sonuç:** Çalışma 139423 (09:28–09:49 yerel): "710 fiş işlendi: 710 yuklendi." Ara sayımda 24.12 ve 25.12 neredeyse tamamen işaretliydi; 04 şirketinin 26.12'si son dakikalarda gönderildi.
- **Geri alınamadı:** İş bittikten hemen sonra VPN koptu (192.168.1.4:445 ve 192.168.1.3:1433'e ulaşılamıyor). Zamanlama hâlâ `"gun":"8"`. Zararı yok, her tur yalnızca daha geriye bakıyor. Yine de `"gun":"3"`e çevrilmeli:
  ```sql
  UPDATE SentezServices.dbo.zamanlamalar SET parametreler='{"gun":"3","azami":"0","deneme":"false"}' WHERE is_anahtari='trendyol-fatura-gonder';
  ```

## Kararlar
- Sentez'deki fatura başlıkları düzeltilmedi; servis sipariş numarasını okurken bağlı siparişe bakıyor. Böylece Sentez'e yazılan bir şey yok, yalnızca gönderilenlere `UD_IsTrendyolSent` işareti konuyor.

## Açık kalanlar / sonraki adım
- 21–23.12 faturaları da aynı sebeple gitmemiş olabilir. Bunlar ayrı bir `gun` çalışmasıyla gönderilebilir.
- 24–26.12'de Sentez başlıklarına sipariş numarası neden yazılmadı (fatura kesim süreci), araştırılmadı.
