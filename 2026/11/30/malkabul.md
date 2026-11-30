# malkabul — 2026-11-30

## Bağlam
Kullanıcı istedi: "El terminaline spot sayım ekleyelim. Depo yerindeki ürünler serili ise serileri, serisiz ise ürünleri getirsin, okutunca yanında tamam/değil desin. Sentez'in spot sayımı var; 100 numaralı fişte 00000003 örneğini açtım, ona göre oluşturalım."

Kararlar (AskUserQuestion):
- Sonuç: **Sentez'e tip 100 spot sayım fişi** yazılır; fark ve düzeltme Sentez'de yapılır.
- Serisiz: **ürün okutulur + sayılan miktar girilir**.
- Yerde kayıtlı olmayan seri: **"FAZLA" olarak işaretlenir**, hareket yapılmaz.

## Yapılanlar

### 1. Sentez spot sayım fişinin çözümlenmesi (canlı DB, salt okunur)
- **Örnek fiş 00000003** (`Erp_InventoryReceipt` RecId 796596):
  - Başlık: `ReceiptType=100`, `ReceiptUpType=10`, `ReceiptSubType=10`, `InWarehouseId=40`, `IsApproved=1`.
  - Kalem: `InventoryId` (0022 lastik), `UnitId`, `Quantity=100`, `ReceiptSubType=10`, `CountingType=1`, `IsApproved=1`.
  - Eski 00000001/2 fişlerinde üst/alt tip 0.
- **Tetikleyiciler:** `EditInventoryTotalD` ve `EditInventorySerialCardTotalID` tip 100 görünce `return` ediyor. Sonuç: spot fişinin kalemi de seri hareketi de stok, depo yeri ve seri yeri toplamlarını değiştirmez; fiş yalnızca belgedir.
- **Beklenen listenin kaynağı:**
  - Seri: `Erp_InventorySerialCardTotal` (seri × depo × yer).
  - Serisiz: `Erp_WarehouseLocationTotal` (stok × varyant × yer). Burada `HasSeries=0` olanlar alınır.
- **Tuzak:** `Erp_WarehouseLocationTotal`, varyantlı stokta varyant satırlarının yanında bir de varyantsız toplam satır tutar. O satır elenmezse serisiz stok iki kez listelenir; test bunu yakaladı.
- **Komut:** scratchpad `sorgu2.ps1` (yalnız boş olmayan kolonları yazar) ile `powershell -ExecutionPolicy Bypass -File sorgu2.ps1 s1.sql`.

### 2. Veri katmanı: `SpotSayimDeposu`
- **Dosya:** `MalKabul/Ekranlar/Veri/SpotSayim.cs`.
- **`SpotKalem` (ObservableObject):**
  - Alanlar: seri veya stok × varyant, Beklenen, Sayilan, KayitliYer (fazla serinin Sentez'deki "depo / yer" bilgisi).
  - Durum hesabı: Bekliyor, Tamam, Fark (0 = eksik) veya Fazla.
- **`SpotSayimKurallari`:**
  - `Durum(beklenen, sayilan)`.
  - `Miktar(metin)`: 0 kabul edilir, "12,5" ve "12.5" aynı okunur.
- **`BeklenenlerAsync(depo, yer)`:** yerdeki seriler ve serisiz stok × varyant (varyantsız toplam satırı elenmiş halde).
- **`CozAsync(metin)`:**
  - Önce seri kodu aranır. Bulunursa fazla kalem olur: sayılan = Sentez'deki stok miktarı (stokta değilse kart miktarı), KayitliYer doldurulur.
  - Seri değilse `Erp_InventoryBarcode`, o da değilse tam stok kodu denenir.
  - Hiçbiri tutmazsa `BarkodBulunamadi`.
- **`KaydetAsync`** (kilit + yer kontrolü):
  - `SonrakiNoAsync(100)` ile numara alınır, başlık `BaslikEkleAsync(tip 100, üst tip 10, özel kod "UZMSP", giriş deposu)` ile yazılır.
  - Stok × varyant başına bir kalem yazılır: sayılanların toplamı, okutulmayanlar 0 sayılır, `girisYer` = yer. Varyantlıysa varyant satırı da eklenir.
  - Sayılan serilere `SeriHareketiEkleAsync(100, …, yer)` ile seri hareketi yazılır.
  - Son adımda Sentez örneğine uymak için UPDATE: başlıkta `ReceiptSubType=10`, kalemlerde `ReceiptSubType=10, CountingType=1`. Şablon (FisSql) bu alanları 0/null yazıyor.
- **Ek değişiklik:** `SayimDeposu.MalzemeAsync` private'tan internal'a alındı (stok koduyla çözüm için).

### 3. Terminal ekranı: `SpotSayimViewModel` / `SpotSayimView`
- **Akış:**
  - Depo seçilir (varsayılan: sayım deposu ayarı).
  - Yer okutulur (raf etiketi veya kod) ya da listeden seçilir; beklenenler listelenir.
  - Seri okutulunca TAMAM yazar. Aynı seri tekrar okutulursa uyarı verir.
  - Listede olmayan seri FAZLA olarak eklenir; mesajda Sentez'deki yeri gösterilir.
  - Serisiz ürün okutulur ya da satıra dokunulur, ardından sayılan miktar girilir (FARK / EKSİK / TAMAM).
  - Serili ürünün ürün barkodu kabul edilmez ("seri etiketini okutun").
  - Varyantlı ürünün varyantsız barkodu: listede tek aday varsa o satır seçilir, birden çoksa satıra dokunulması istenir.
- **Korumalar:**
  - Sayım sürerken başka yer açılmaz ("önce kaydet ya da vazgeç"). Listeden seçimde de aynı kural geçerli: ComboBox ayrı `YerSecimi` özelliğine bağlı, bu yüzden açık `Yer` okutmayla aynı yoldan değişiyor.
  - Okutulmamış kalem varken ilk KAYDET uyarı verir ("{n} kalem EKSİK yazılacak"), ikinci basış fişi yazar.
- **Görünüm:** satır yeşil = tamam, kırmızı = fark/fazla. Üstte büyük yer kodu ve "✓ n · Bekleyen n · Sorunlu n" özeti var.
- **Menü:** TerminalMenu'de "Sayım" düğmesinin altına "Spot sayım" eklendi.
- **Metinler:** `UygulamaMetinleri.cs` içinde TR/EN/AR `Spot*` anahtarları ve `MenuSpotSayim`.
- **Dokunulan dosyalar:** `SpotSayimViewModel.cs`, `SpotSayimView.axaml(.cs)`, `TerminalMenuView.axaml`, `TerminalMenuViewModel.cs`, `UygulamaMetinleri.cs`.

### 4. Testler
- **Dosya:** `MalKabul.Tests/SpotSayimTestleri.cs`.
  - Kural Theory testleri (Durum, Miktar).
  - Sahte depolu 9 ekran testi.
  - 2 canlı DbFact (ROLLBACK): depo 41'in boş bir yerine 2 seri ve serisiz iplik konuyor.
    - Beklenen: 3 kalem; fazla seri doğru yerle çözülüyor.
    - Kayıt: tip 100 fişi üst/alt tip 10 ve "UZMSP" ile yazılıyor; 2 kalem (stok × varyant), CountingType 1, yer dolu, 1 seri hareketi.
    - Kayıttan sonra stok, seri yeri ve iplik yer toplamı değişmiyor.
- **Ekran görüntüsü:** `EkranGoruntusuTestleri`'ne `malkabul-15-spot-sayim.png` eklendi (420 px, görsel olarak kontrol edildi).
- **Komut:**
  ```bash
  MODFEX_DB_TEST=1 dotnet test MalKabul.Tests        # 358/358 geçti
  MODFEX_TEST_CIKTI=<klasör> dotnet test MalKabul.Tests --filter "FullyQualifiedName~EkranGoruntusu"
  ```
- **Hatalar ve düzeltmeleri:**
  - xUnit InlineData'da `int` değeri `double?` parametreye dönüşmüyor; değerler `10d` yapıldı.
  - Varyantsız toplam satırı yüzünden serisiz stok iki kez listeleniyordu; NOT EXISTS filtresi eklendi.

### 5. APK
- **Komutlar:**
  ```bash
  dotnet publish MalKabul.Android -c Release -o <scratchpad>/apk30
  cp <apk30>/com.modfex.malkabul-Signed.apk dagitim/malkabul-2026-11-30.apk
  ```
- **Sonuç:** `adb devices` boş döndü; hiçbir terminal bağlı olmadığı için APK kurulmadı.
- **Commit:** `70182a1` — El terminali: spot sayim (Sentez fis 100, ust/alt tip 10)

## Kararlar
- Spot fişi sayım başına (yer başına) **ayrı bir fiş**tir; günlük tek başlık kullanılmaz. Özel kod: `UZMSP`.
- Okutulmayan beklenen kalemler fişe **0 miktarla** yazılır, böylece Sentez onları eksik görür.
- Fazla seri: listeye eklenir ve fişe sayılan olarak yazılır (fiziksel olarak o yerde). Yer değiştirme hareketi yapılmaz; kullanıcı kararı.
- Yalnızca yerli depolar desteklenir: yeri olmayan depoda "DepodaYerYok" mesajı çıkar. Örneğin A deposunda yer yok.

## Açık kalanlar / sonraki adım
- `dagitim/malkabul-2026-11-30.apk` terminallere (1ed69882, 39916cf0) kurulacak.
- Kullanıcı ilk spot fişini Sentez'de açıp kontrol etmeli: kalemler, yer ve "sayım farkı" işlemi örnek 00000003 gibi davranıyor mu?
- 29.11'deki serisiz kart düzeltmeleri hâlâ kullanıcının kararını bekliyor.

### Uygulama logosu (13:10)
- **Neden:** Kullanıcı: "tüm desktop ve mobil uygulamalara repository bazlı farklı logo".
- **Ne yapıldı:** Avalonia varsayılan logosu yerine Modfex/Selvedge işareti dili: yuvarlak kare, degrade, solda kumaş kenarı şerit (#E0913A, #DC4A3F), ortada "MK" (Segoe UI Bold, #FCEEDD); bu uygulamanın rengi #2F6FD0→#173A75. `Assets/uygulama.ico` (16–256), MainWindow `Icon`, Desktop csproj `ApplicationIcon`, Android `Icon.png` (400). `avalonia-logo.ico` silindi. Üretici: Pillow betiği (scratchpad `logo/logo.py`, renk tablosu 10 uygulama için günlüklerde).
- **Doğrulama:** Desktop derlemesi 0 hata. **Commit:** `c430aec` (push: main).

### 6. Masaüstü sürümün yeniden derlenip açılması
- **Neden:** Kullanıcı spot sayımı ve yeni logoyu (`c430aec`) masaüstünde denemek istedi.
- **Komutlar:**
  ```bash
  dotnet build MalKabul.Desktop -c Debug          # 0 hata
  MalKabul.Desktop/bin/Debug/net10.0/MalKabul.Desktop.exe
  ```
- **Sonuç:** Uygulama açıldı ("Modfex — Mal Kabul" penceresi). Kodda değişiklik yapılmadı, commit yok.

### T-AKS-1785 mal kabulde gelmiyor (15:10)
- **Durum (salt okunur):** T-AKS-1785 (KOLİ 58*38*40, stok 97627) TEST01 ihtiyacı 420; 11:52'de Tahsis ekranından açılan 00000002 siparişinin 15. satırı (965437), ihtiyaca bağlı. Diğer satırlardan tek fark stok kartı **HasSeries=0** (grup 28; diğer aksesuarlar grup 5 serili).
- Masaüstü satır listesi serisiz satırda yalnız "el terminalinde Serisiz ekle" notu gösteriyordu; terminal "Seri oluştur al" serisizleri listelemez. Terminal "Serisiz ekle" veri katmanı canlıda ROLLBACK denemesiyle çalıştı (`MalKabulFisDeposu.SerisizEkleAsync`, 965437, 1 adet → başarılı, geri alındı).
- **Ne yapıldı (kullanıcı: "serisiz ürün mobilde de desktopta da alınmalı"):** `SatirListeViewModel.Ac`: serisiz satır → `SerisizEkleViewModel(Siparis)`; `SerisizBilgi` metni TR/EN/AR güncellendi. Test 213 geçti / 145 atlandı (Release; Debug çalışan uygulama kilidi). Commit `4a79cb9` (push: main). Emülatöre x64 APK kuruldu; PM66 bağlı değil, terminaldeki sürüm eski olabilir.
- **15:35 devam:** Kullanıcı el terminalinde "Seri oluştur ve al" ekranındaydı (ekran görüntüsü: satır 1–14, 15. satır yok). `SeriOlusturAlViewModel` artık serisiz satırları da listeler (altında "tıklayın, miktarla alınır" notu); serisiz satır seçilince `SerisizAc` → `SerisizEkleViewModel(sip, yer, satir)` o satır seçili açılır (yeni opsiyonel `satir` parametresi). Testler: `Yalniz_serili_satirlar_listelenir` → `Serisiz_satirlar_da_listelenir` + `Serisiz_satir_secilince_serisiz_ekle_acilir_seri_formu_acilmaz` (kırmızı → yeşil), suite 214 geçti / 145 atlandı. Commit `6462458`. Emülatöre x64 APK kuruldu, masaüstü yeniden başlatıldı. PM66 bağlı değil.
- **15:50 Tahsis edilemiyor + stok hatası:** Kullanıcı koliyi aldı, onayladı; Tahsis ekranında tahsis edemedi.
  - Onay zaten otomatik tahsis yapmıştı (Erp_InventoryAllocation 224068: tip 17, seri yok, 420). Tahsis ekranı "Tahsisli"yi yalnız `SerialCardId IS NOT NULL` sayıyordu → 0/420. `TahsisDeposu.StokTahsisiKosul` (`ISNULL(InventoryReceiptType,0)<>0` + aktif) ile serisiz stok tahsisi de sayılır (ihtiyaç listesi + ekstra kontrolü). Test `Serisiz_tahsis_ihtiyac_satirinda_tahsisli_sayilir` kırmızı → yeşil.
  - **Kök neden (stok):** serisiz onay (17) kalemi kaynağa `TransferOutReceiptItemId` ile bağlanıyordu; Sentez `EditInventoryTransferOutflowReceipt` bu bağda kaynak kalemin Quantity/NetQuantity'sini düşürür → mal kabul kalemi 1331597 0 oldu, WI01 −420. Canlıda bu tek kayıt (17 tipinde TransferOut dolu 1 satır). Düzeltme: bağ kalem açıklaması `MK {kalem}` (`KaynakOnEki`; FisSql KalemEkle Explanation = @Explanation, `FisYazimi.KalemEkleAsync(aciklama:)`); bekleyen sorgusu eski TransferOut bağını da sayar. Test `Serisiz_onay_mal_kabul_kalemini_dusurmez_karantina_eksiye_inmez` kırmızı (10↔4) → yeşil. DB suite (MODFEX_DB_TEST=1, ROLLBACK) 359 geçti / 2 kaldı — ikisi değişiklikten önce de kırmızı (Pastal_onayi_acikken…, Canli_TEST01_kesim…).
  - Commit `7f9793c` (push: main).
  - **Canlı onarım** (scratchpad `sqldene/onar1785.cs`, deneme ROLLBACK → `--onayla` COMMIT): 1331597 Quantity=NetQuantity=420, IsClosed=0 (önce 0/0/1). TransferOut bağı bırakıldı — boşaltmak kaynağı tetikleyicisiz (iç içe aynı tetikleyici çalışmıyor) 420'ye getiriyor, stok düzelmiyordu. Sonuç: WI01 0, raf 4336 0, WH01 420, raf 4942 420; tahsis 224068 duruyor.
