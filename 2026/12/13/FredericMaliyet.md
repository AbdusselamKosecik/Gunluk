# FredericMaliyet — 2026-12-13

## Bağlam
Program patrona sunulacak; ekranlar dağınık (iki pencere, 28 sekme), bölüm maliyeti yalnızca Excel'de görünüyor.

## Yapılanlar

### 1. Maliyet panosu tasarımı
- **Neden:** Solda menü, tek Hesapla, sekme sekme gezilen pano istendi.
- **Ne yapıldı:** Üç ekranın görüntüsü alındı, kod okundu, kısa tasarım yazıldı. Kod değişmedi.
- **Bulgular:** 720 toplamları Excel yazılırken hesaplanıyor (`ExportGroupToSheet`), ayrılmalı. 700'ler ekranında Borç/Alacak
  başlıkları ters (Excel'de doğru).
- **Dokunulan dosyalar:** `docs/superpowers/specs/2026-12-13-maliyet-dashboard-design.md`
- **Commit:** `f8d196f` — docs(maliyet): tek pencere maliyet panosu tasarimi

## Kararlar
- Kullanıcı mevcut WPF programının yenilenmesini seçti (web değil).
- Öneri olarak tasarıma kondu, onay bekliyor: kişi bazlı ücret diske yazılmaz; sunum ayı Ekim 2026 (Kasım sarf tutarı 0).

---

## Yapım (aynı gün): maliyet panosu ve Doküman menüsü

### 2. Hesabın ekrandan ayrılması
- **Neden:** 720 toplamları Excel yazılırken, işçilik ise pencere kodunda hesaplanıyordu; ekranda göstermek için ayrılmalıydı.
- **Ne yapıldı:** `Cost/` klasörü: `Period`, `DataSource` (bağlantılar tek yerde, SQL hatası sunucu adıyla mesaja çevrilir),
  `OverheadReport` (yükle / kur / uyarılar), `OverheadExcel` (12 sayfa), `LaborCalculation`, `LaborExcel` (13 sayfa),
  `ExcelFile` (geçici dosyaya yazıp yerine taşıma), `SnapshotStore` (son ay, `%LOCALAPPDATA%\FredericMaliyet\son-hesap.json`; kişi ücreti yok).
  Formüller betikle satır satır taşındı, eksik satır olmadığı karşılaştırıldı.
- **Doğrulama:** Eski exe ile yeni çıktı hücre hücre karşılaştırıldı. Ekim genel gider: hesap sayfaları aynı, yalnızca Mizan ve 730 alt
  listelerinde satır sırası farklı (SQL sırası belirsiz, eski sürümde de değişiyor). Kasım işçilik: 13 sayfa, ~1,7 milyon satır, içerik aynı.
  Tek istisna: PDKS'de 3445 ve 2266 sicilleri ikişer kişiye tanımlı; hangi adın geldiği SQL sırasına bağlı, süre ve ücretleri 0.

### 3. Yeni ekran
- `UI/ShellWindow`: sol menü (Özet, Bölümler, İş Emirleri, Giderler, İşçilik, Personel, Doküman), dönem, kayıt kesim, Hesapla, Excel'e aktar.
- `UI/ShellState`: genel gider önce gelir (3-5 sn), işçilik arkada (3-4,5 dk); hata olunca eski ayın rakamı kalmaz.
- Eski `Home`, `MainWindow`, `700Ler` pencereleri silindi.

### 4. Bulunan ve düzeltilen hatalar
- **Türkçe Windows'ta genel gider Excel'i çöküyordu:** `=ROUND(W-I*J,2)` formülünde Türkçe ayraç `;` olduğu için XlsIO ParseException.
  `1304cc4` (2026-11-06) ile gelmiş, 10 Aralık exe'sinde de var. Geliştirme makinesi en-US olduğu için görülmemişti. Yazım InvariantCulture ile yapılıyor.
- `OverheadAllocation.props` sözlüğü eş zamanlı erişimde bozuluyordu → ConcurrentDictionary.
- Bozuk / eski biçimli kayıt açılışı engelliyordu; "Kaydedildi" yazısı sonraki işçilik hatasını gizliyordu; işçilik Excel'i özet biçimi.
- Bölüme girmeyen 720 tutarı artık uyarı veriyor.
- 700'ler ekranındaki ters Borç / Alacak başlıkları düzeldi.

### 5. Doküman menüsü
- **Neden:** Kullanıcı neyin nereden alınıp nasıl birleştirildiğinin adım adım, çok basit dille, ekran resimleri ve örnek veriyle anlatılmasını istedi.
- **Ne yapıldı:** `UI/DocumentPage.cs`, `UI/DocumentBlocks.cs`, `UI/Docs/*.png`. Örnek veri `Cost/SampleData.cs` (tamamen uydurma);
  dokümandaki genel gider rakamları programın kendi hesabından üretilir. Kural değişirse `SampleDataTests` kırılır, resimler yeniden çekilmelidir.
- **Dikkat:** Resimler gerçek veriyle çekilmedi (mali veri repoya girmesin diye).

### Komutlar
```bash
dotnet test FredericMaliyet.Tests        # 50 test
cd FredericMaliyet && dotnet publish FredericMaliyet.csproj -p:PublishProfile=FolderProfile
```
- **Çıktı:** `bin/Release/net9.0-windows/publish/win-x64/FredericMaliyet-20261213.zip` (exe + SNI dll, .NET 9 Desktop Runtime gerekir).
- **Commitler:** `maliyet-pano` dalı; plan `5e0be1b`, hesap ayrımı `e119145`, akış `e4c7910`, sonrası ekran, düzeltmeler ve Doküman. Kullanıcı onayıyla `main`'e alındı (fast-forward, `82c36b8`; birleştirme sonrası 50/50 test).

## Açık kalanlar / sonraki adım
- Muhasebeye: Kasım sarf tutarı 0; Kasım'da Numune Dikim kıdem 50.555,40 + ihbar 42.393,51 = 92.948,91 TL (720.04.003/004, masraf yeri 45) hangi bölüme yazılacak.
- Eski exe bir kez 0xC0000005 ile kapandı, nedeni bulunamadı; yeni sürümün işçilik hesaplarında tekrarlamadı.
- Küçük işler: kayıt uyarısı ikinci başarılı kayıttan sonra temizlenmiyor; kayıttaki mizanda 195 iş avansı hesaplarında kişi adı geçebilir;
  hesapta kullanılan kayıt kesim tarihi başlıkta yazmıyor; işçilik hesabı hızlandırılabilir (`GetCalGeneral` doğrusal arama).
