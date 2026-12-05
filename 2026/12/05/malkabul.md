# malkabul — 2026-12-05

## Bağlam
Kullanıcı (00:45): Tahsis ekranının yanına otomatik tahsis ekranı. Sentez gibi ücretsiz filtreli grid; Order başlangıç/bitiş; satırdan seçip alım siparişi (cari, termin, depo = inspection); satırda depodaki boş seri toplamı ve atanan seriler; satırdaki düğmeyle popup'tan boş seri atama; altta Yenile, Fiş oluştur, Toplu tedarik hesaplama; küçük font.
Örnek: Vogue `AutomaticAllocationPM.cs` / `AutomaticAllocation.xaml` (D:\Backup\...\VUIModule).

## Yapılanlar
### 1. Tasarım
- `docs/superpowers/specs/2026-12-05-otomatik-tahsis-design.md` (`819ec05`).
- Kararlar: sipariş satırı ihtiyaç başına; miktar = Eksik (Gereken − Siparişte − Tahsisli); Toplu tedarik hesaplama ilk sürümde, önizleme + onay ile.

### 2. Uygulama (2 paralel alt ajan, `1573174`)
- **Grid:** `Avalonia.Controls.DataGrid` 12.1.2 (MIT). Bileşenler `Ekranlar/Bilesenler/FiltreliGrid.cs`, `GridFiltresi.cs`, `FiltreliGridStilleri.axaml`.
  - Başlıkta filtre: metin Türkçe harf duyarsız "içinde geçen"; sayı `>`, `<`, `>=`, `<=`, `=`, `<>`, `a-b`.
  - Sıralama, onay sütunu, alt toplamlar; yazı 12, satır yüksekliği ~24.
- **Ekran:** `OtomatikTahsisView/ViewModel`, veri `Veri/OtomatikTahsisDeposu.cs`; ana menüde Tahsis'in altında (yalnız masaüstü).
  - Satır = `Erp_Requirement`. Sütunlar Gereken / Siparişte / Tahsisli / Karantinada / Eksik / Depoda boş / Atanan seriler; satırda "Seri ata" katmanı (TahsisDeposu kuralları).
  - "Fiş oluştur": tek `Erp_OrderReceipt` tip 1. Cari aranabilir, termin en erken, depo MalKabulDepoId. Her ihtiyaç ayrı satır + `Erp_InventoryAllocation` (OrderReceiptType 1). `TedarikSiparisDeposu` ortaklaştırıldı.
  - Boş aralıkta ~97 bin satır, ~3,8 sn.
- **Toplu tedarik hesaplama:** `Veri/TedarikHesabi.cs` (saf hesap), `TedarikHesabiDeposu.cs` (`OnizleAsync` / `UygulaAsync`, tek transaction + kilit).
  - Kaynak: canlıdaki Sentez 04.12 `Y:\Sentez\VogueModule.zip` (ilspycmd). 2016 kaynağı ve Ağustos derlemesi canlıyla tutmadı.
  - Güncel Sentez çift kayıt açmıyor: tahsisli satırın miktarı güncellenir, tahsissizler silinip yeniden yazılır.
  - Doğrulama: Sentez 04.12 toplu çalıştırması (Test-001…TEST01) 303/303. Eski derlemenin yazdıkları kuruş altı fark (2026-08 modunda %100). 4429'daki ihtiyaç bayat.
  - Önizleme katmanında Yeni / Kalktı / Değişti / Aynı / Tutulan renkli fark gridi, uyarılar, onaylı Uygula. Eksik beden varsa Uygula kapalı (Sentez bedeni kendi açıyor, biz açmıyoruz).
- **Testler:** `MODFEX_DB_TEST=1 MODFEX_SUNUCU=100.119.104.122 dotnet test -o MalKabul.Tests/bin/_art` → 467/467 (31 dk; canlı yazanlar ROLLBACK).
  - Açık MalKabul.Desktop bin'i kilitlediği için ayrı çıktı klasörü kullanıldı.

## Açık kalanlar
- Canlıya kurulum (masaüstü yayını) yapılmadı; kullanıcı Windows'ta seçili satır rengini ve grid'i görmeli.
- Sütun genişliği/filtre kalıcılığı yok. Teslim tarihi süzgeci ekranda yok. Android Release (kırpmalı) derleme denenmedi.
- Sentez güncellenirse toplu hesap sapabilir; güncellemeden sonra bir Order'da karşılaştır.

### 3. Çökme düzeltmesi (11:15)
- **Belirti:** Otomatik Tahsis'te Order Test → TEST01, Yenile'ye basınca uygulama kapanıyor (WER: CLR20r3, System.StackOverflowException).
- **Teşhis:**
  - Headless testte ve konsol koşturucuda tekrar etmedi.
  - Uygulama stderr'i bir dosyaya yönlendirilerek açıldı, kullanıcı hatayı tekrarladı; yığın `BindingExpression.WriteValueToSource` → `ConvertAndPublishValue` → `String.Format(DateTime)` sonsuz döngüsü.
  - Sebep: DataGridTextColumn bağlantıları varsayılan olarak çift yönlü. Termin (DateTime + `StringFormat dd.MM.yyyy`) biçimli metni kaynağa geri yazıp tekrar biçimliyordu.
- **Düzeltme:** `OtomatikTahsisView.axaml` içindeki 37 sütun bağlantısı `Mode=OneWay` yapıldı. Regresyon testi `MalKabul.Tests/GridBaglantiTestleri.cs` (3 grid, bütün sütunlar tek yönlü).
- **Commit:** `MalKabul.Desktop\bin\_calistir`'a yeniden derlenip açıldı, kullanıcı denemesi bekleniyor.

### 4. Toplu tedarik hesaplama tahsisleri de temizler (12:30)
- **İstek:** "Yeniden hesapla dediğimizde tahsisleri temizlemiyor, temizlemesi lazım. Sorarak. Sadece siparişler kalması lazım."
- **Ne yapıldı:**
  - `TedarikHesabiDeposu`: önizlemede `TemizlenecekTahsis` (sayı) ve `TemizlenecekTahsisMiktari` hesaplanıyor.
  - Kapsam: hesaplanan (Order, model, tür) üçlülerinin ihtiyaçlarına bağlı aktif stok tahsisleri (`TahsisDeposu.StokTahsisiKosul`: InventoryReceiptType dolu, 129/29 değil). Üçlüler OPENJSON ile SQL'e veriliyor.
  - Uygula: aynı transaction'da, ihtiyaç yazımından önce bu tahsisler yumuşak siliniyor (`IsDeleted=1, DeletedAt, DeletedBy`).
  - Kalanlar: alım siparişi bağları (OrderReceiptType 1) ve üretime çıkış / iade (129/29) hareketleri.
  - Onay mesajı tahsis varsa "DİKKAT: N stok tahsisi (miktar) silinecek…" ile başlıyor; özet satırına "silinecek tahsis" eklendi; sonuç mesajında "N tahsis temizlendi" var.
- **Dokunulan:** `Veri/TedarikHesabiDeposu.cs`, `OtomatikTahsisViewModel.cs`, `UygulamaMetinleri.cs` (TR/EN/AR); testler `TedarikHesabiDbTestleri.cs`, `OtomatikTahsisEkraniTestleri.cs`.
- **Doğrulama:**
  - Normal testler: 317 geçti.
  - DB testleri (Test-001…TEST01, ROLLBACK): 7/7 geçti. Stok tahsisi 0'a iniyor, sipariş bağı ve 129/29 sayıları değişmiyor.
- **Commit:** `7bec3ba`.
- Derlenen sürüm `MalKabul.Desktop\bin\_calistir2`'den açıldı (eski pencere `_calistir`'ı kilitliyor). Kullanıcı denemesi bekleniyor.

### 5. Fiş oluştur: aynı stok + renk tek sipariş satırı (14:50)
- **İstek:** "Otomatik birleştirmen lazım siparişte. Order Order olmaz sipariş verme ekranında."
- **Ne yapıldı:**
  - `TedarikSiparisDeposu.FisOlusturAsync`: istek satırları (InventoryId, InventoryVariantId) ile gruplanıyor. Her grup tek `Erp_OrderReceiptItem` (+ varyant), miktar toplam. Satır açıklaması Order listesi, `UD_OrderAraligi` ilk-son Order.
  - Satır altında her ihtiyaç için ayrı `Erp_InventoryAllocation` (OrderReceiptType 1). Karantina onayındaki otomatik tahsis zaten aynı sipariş satırına bağlı birden çok ihtiyacı RecId sırasıyla dolduruyor.
  - Eski Tahsis ekranındaki "eksiklere sipariş aç" tek Order'lık; aynı yazma fonksiyonunu tek parçayla kullanıyor.
  - `FisOnizlemeSatiri`: artık bir grup (Ihtiyaclar). Ekranda stok · renk, alt satırda stok adı · "Order: …", miktar = toplam eksik.
  - `Dagit`: girilen miktarı termine (sonra RecId) göre dağıtıyor. Önce her ihtiyacın eksiği kadar, fazlası son ihtiyaca.
- **Testler:** VM birleştirme/dağıtım + DB'de 2 kumaş ihtiyacı → 1 satır 350, 2 bağ (ROLLBACK). Normal testler: 319 geçti; DB testleri: 58 geçti.
- **Commit:** `51b893f`. `bin\_calistir`'dan açıldı.
