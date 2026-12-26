# WarehouseMobil — 2026-12-26

## Bağlam
İstek: girişin Sentez olup olmadığını kontrol et, toplama listesinde renk/beden göster, toplama bitince Sentez'e fatura kaydet,
Zebra'ya etiket bas. İlk ikisi yapıldı; fatura ve etiket karar bekliyor.

## Yapılanlar

### 1. Giriş kontrolü + harfli parola
- **Neden:** Giriş zaten Sentez `Meta_User` + MD5(UTF-16LE); ama tuş takımı yalnız rakam verdiği için harfli parola girilemiyordu.
- **Ne yapıldı:** `LoginActivity`: "HARFLİ PAROLA GİR" → sistem klavyesiyle parola penceresi. `SentezRepo.login` artık rol ve pasif kullanıcıyı da eler.
- **Doğrulama:** Test DB'de 32 etkin kullanıcının parolası 32 haneli hex (MD5 biçimi). Emülatörde (Terminal_API23) kullanıcı listesi Sentez'den geldi,
  yanlış parola reddedildi. Doğru parolayla giriş DENENMEDİ (parola bilinmiyor).

### 2. Toplama listesinde renk/beden
- **Ne yapıldı:** `PICK_SQL`: `Erp_InventoryVariant.Variant1Id/Variant2Id` → `Erp_VariantItem.ItemName` (1 = Renk, 2 = Beden). `PickLine.color/size`,
  `PickAdapter`, `item_pick_line.xml`.
- **Doğrulama:** `SentezCore2026Test`, Dep-6 (RecId 55): 100 satır, 100'ünde renk ve beden dolu; emülatörde ekranda görüldü.
- **Derleme:** `JAVA_HOME="C:/Program Files/Android/openjdk/jdk-21.0.13.1" ./gradlew :app:assembleDebug`
- **Commit:** `2ef7539` (0.2.0, versionCode 2)

## Fatura/etiket için bulgular (salt okuma)
- Canlıda satış faturasını (tip 121) bugün `Ter-1/2/5/6` kullanıcıları kesiyor; her tip 121 irsaliye bir `Erp_Invoice`'a bağlı, satırlar `OrderReceiptItemId` taşıyor.
- sentezservis 12/21 günlüğü: Terminal 5 ve 6 sipariş indirimini faturaya taşımıyor (2026'da ~4.360 irsaliye, ~590 bin TL).
- `UZM_CreateReceipt*` yalnız irsaliye yazar, tutarları 0 bırakır; fatura için uygun değil.
- Siparişte `UD_ZPLField` ZPL değil, kargo numarası. Etiketi biz çizeceğiz. Planlı 100 siparişin hepsinde `UD_CargoBarcode` dolu.
- Zebra USB/paylaşımlıysa `modfex-apparel/yaziciaktarici` (TCP 9100 → Windows kuyruğu) kullanılabilir.

## Açık kalanlar / sonraki adım
- Mevcut terminal akışının yerine mi geçilecek, etiketin içeriği ve yazıcının bağlantısı: kullanıcı yanıtı bekleniyor.
- `local.properties` DB kullanıcısı `sa`; APK'ya gömülüyor. Sahaya çıkmadan kısıtlı kullanıcı şart.

### 3. Kargo bilgi fişi + Zebra baskısı
- **Neden:** Sipariş kapanıp fatura kesildikten sonra pakete yapışacak fiş. Müşteri bedeninin görünmesini istemiyor → beden, ürün adı, fiyat yok.
- **Ne yapıldı:** `print/CargoSlip.kt` (model), `print/SlipRenderer.kt` (yazılar resim olarak ^GFA, barkod yazıcının ^BC'si), `print/ZebraPrinter.kt`
  (TCP 9100; önce ~HS ile kâğıt/kapak/duraklatma kontrolü), `data/db/SlipRepo.kt` (Erp_Invoice.RecId → fiş). Parametreler: yazıcı IP, SEÇ, TEST ETİKETİ BAS.
- **Kaynak:** Eski FRX bulunamadı; işaretli fotoğraftan çizildi (logo, Fatura Tipi, ETTN, fiyat ve toplamlar kalktı; alıcı çerçevede; saat tarihin yanında).
- **Yazıcılar:** 192.168.1.34 ZQ620 Plus, 192.168.1.32 ZQ620; ikisi de 203 dpi, ZPL, boşluklu etiket, boy ~1317–1330 nokta.
- **Adres:** Teslimat adresi (`Erp_OrderReceipt.AddressId`) kullanılır. Canlıda son ~3.000 siparişin 101'inde fatura adresinden farklı; eski fiş fatura adresini basıyor.
- **Doğrulama:** Emülatör + sahte yazıcı (PC'de TCP 9100 dinleyen betik, ZPL çözülüp PNG'ye çevrildi): test fişi, 1 ve 12 kalemli gerçek test faturaları, "kâğıt yok" uyarısı.
  Gerçek yazıcıda baskı YAPILMADI. Debug sürümde: `adb shell am start -n com.modasima.warehousemobil.debug/com.modasima.warehousemobil.ui.SettingsActivity --el invoiceId <RecId>` sonra TEST ETİKETİ BAS.
- **Commit:** `d2af32e` (0.3.0, versionCode 3)

### Fatura kaydı için ek bulgular
- Sipariş kapanınca: `Erp_Invoice` (121) + `Erp_InventoryReceipt` (121, InvoiceId) + Item (OrderReceiptItemId) + ItemVariant (OrderReceiptItemVariantId).
- Belge no: 01 ve 03 `MOD2026…`, 04 `VME2026…`. Sayaç tablosu bulunamadı. Aralıkta 03'te COUNT−DISTINCT = 63 mükerrer belge no var.
- **Sıradaki iş:** SentezServis'te fatura yazma ucu; toplama bitince çağrılıp ardından fiş basılacak (henüz bağlı değil).

### 4. Fatura + sipariş kapatma doğrudan veritabanından
- **Neden:** Kullanıcı kararı: SentezServis beklenmeyecek; liste, fatura ve kapatma doğrudan DB'den.
- **Ne yapıldı:** `docs/mssql/05-sentez-fatura.sql` → `sp_WM_SiparisFaturala(@SiparisId,@KullaniciId,@KalemSayisi,@ToplamAdet)`.
  Erp_Invoice + Erp_InventoryReceipt + Item + ItemVariant (121) tek işlemde; stok ve IsClosed Sentez tetikleyicilerinden. Tutar/indirim siparişten kopya.
  Belge no: `Erp_Parameter` 29/93 serisi + yıl + 9 hane, yalnız tip 121'in en büyüğü + 1 (alış kayıtlarında başka şirketin serisi var).
  Reddettikleri: başkasına atanmış, iptal, kapalı, kısmi sevk, e-fatura mükellefi, toplama sırasında değişmiş sipariş. Fatura varsa onu döner.
- **Uygulama:** `PickActivity.finishOrder/printSlip`, `SentezRepo.invoiceOrder`, Parametreler'de "SON FİŞİ TEKRAR BAS".
  Düzeltme: alt düğme gerçek modda okutma yerine geçmiyor; siparişler fiş no yerine RecId ile gruplanıyor (03/04 aynı no).
- **Doğrulama (yalnız SentezCore2026Test):** geri alınan işlemde 12 sipariş + 1 indirimli (1.069,80 = 1.069,80), tekrar çağrı "VAR", iki red durumu;
  kolonlar Ter-6 kaydıyla karşılaştırıldı. Emülatörde uçtan uca 1 fatura KALICI yazıldı: RecId 1125123, MOD2026000119999, sipariş 00314996.
- **Commit:** `ca9c368` (0.4.0, versionCode 4)

### Canlıya geçmeden
- Prosedürü SentezCore2026'ya kurmak (onay bekliyor), `sa` yerine kısıtlı kullanıcı, gerçek yazıcıda baskı.
- Eski terminaller aynı anda çalışırsa belge no çakışması tamamen önlenemez (onlar kilidimize uymuyor); prosedür gördüğü çakışmada geri alır.

### 5. Canlıya prosedür + PM66 kurulumu
- **Onay:** kullanıcı ("onay verdim sen çalıştır, apk kur bağlı cihaza").
- **Canlı:** `SentezCore2026`'ya yalnız `sp_WM_SiparisFaturala` kuruldu (13:22). Öncesinde kolonlar ve tetikleyiciler testle aynı çıktı.
  Olmayan siparişle çağrıldı → "Sipariş bulunamadı"; canlıda hiçbir sipariş faturalanmadı. Geri alma: `DROP PROCEDURE dbo.sp_WM_SiparisFaturala`.
  Canlıda o an kimseye planlanmış açık sipariş yoktu.
- **Cihaz:** Point Mobile PM66 (adb 39916cf1, Android 6.0.1, 480×800). 0.4.1 debug APK kuruldu; **test DB**'ye bağlı, demo kapalı, yazıcı 192.168.1.34 (ping var).
- **Ne yapıldı:** `scan/PointMobileScanner.kt` (device.sdk.ScanManager reflection; okuma ekranında sonuç türü EVENT, çıkışta eski değer; yayın `device.scanner.EVENT`).
  Giriş ekranı 480×800'e sığdırıldı (seçilince liste tek satır).
- **Doğrulanmadı:** PM66'da gerçek barkod okutma (giriş parolası gerekiyor), gerçek yazıcı baskısı.
- **Commit:** `10bd8b2` (0.4.1, versionCode 5)

### 6. Gerçek yazıcı: soluk baskı, kesilen üst satır, boş etiket
- **Durum:** İlk gerçek baskıda (.34) üst satır kesildi, yazı soluktu, ardından boş etiket çıktı.
- **Yazıcı ayarları (iki cihaz, `^XA^HH^XZ` ve SGD getvar ile okundu):** koyuluk 12,5/30, hız 4,8 ips, gap/notch, mod REWIND, üst kayma 0, etiket boyu 1330 / 1317. Kalıcı ayar değiştirilmedi.
- **Ne yapıldı:** `SlipRenderer`: `^MD8^PR3` (koyuluk ~20,5, yavaş), çizim 1296 → 1200 nokta, üstte 84 nokta pay, daha kalın yazı, barkod yüksekliği 100–190 arası uyarlanır,
  ürün satırı "kod - renk - adet" (el yazısı örnek: "1204 - Siyah - 2"), en fazla 7 satır.
- **Doğrulama:** .34'e 2 test etiketi; metraj sayacı her baskıda +1 etiket / +17 cm → boş etiket yok. Boş etiketin nedeni (çizimin aralığa taşması) tahmindir. Koyuluk ve hiza gözle bakılmadı.
- **Commit:** `ba96132` (0.4.2, versionCode 6)

### 7. Yatay fiş, dönük barkod
- **Neden:** Bazı yazıcıların kafasında ölü noktalar var; dik barkodda bir çubuk tamamen silinip barkod okunmuyor. 90° dönükte her çubuk yalnız bir yerden kesilir.
- **Ne yapıldı:** `SlipRenderer` baştan: 1200×576 yatay çizim, 90° döndürülüp basılır, barkod `^BCR`. Sol sütun gönderen/alıcı/belge, sağ sütun barkod/ürünler. Adres hiç kesilmez, yer kalmazsa gönderen satırları azalır.
- **Doğrulama:** Sahte yazıcıda test, 12 kalemli ve en uzun adresli fatura; .34 ve .32'ye birer gerçek test etiketi (çıktı: baski 1 ([226159, 1511151, 3838323], '+12.5', '1330') baski 1 ([613194, 4074189, 10338254], '+12.5', '1317') ). Barkodun okunduğu elle denenmedi.
- **Commit:** `d52d693` (0.5.0, versionCode 7), PM66'ya kuruldu.

### 8. Fiş boyutları ve .32'de üst üste binme
- **Neden:** Kullanıcı: başlık bilgileri ve yazı boyu aynen kalsın; adres ve barkod küçülsün, kalemler dörtte bir küçülsün; .32'de barkod altındaki yazı barkoda giriyor.
- **Sebep:** .32'de kayıtlı `LEFT POSITION +23` yalnız yazıcının çizdiği barkodu kaydırıyordu, resim (^GFA) kaymıyordu.
- **Ne yapıldı:** `print/Code128.kt` ile barkod resmin içine çizilir (yazıcı ayarı değiştirilmedi). Çubuk 4→3 nokta, yükseklik 200→160; adres 24→19, alıcı 27→22, kalem 28→21 (en fazla 10 satır).
- **Doğrulama:** zxing ile 3 fiş okundu; 5/20/60 ölü nokta simülasyonunda 20/20 okundu. .32'ye 1 gerçek test: +1 etiket ama 41 cm besleme (beklenen 17). Hemen ardından yazıcı "kapak açık" bildirdi; nedeni kapak/kâğıt işlemi olabilir, .32'de boş etiket sorunu DOĞRULANMADI. Ölçüm için 2 test etiketi daha kuyruğa gönderildi.
- **Karar:** Başlıktaki tüm firma bilgileri (pierrecardinlingerie satırları dahil) kalır.
- **Commit:** `46a2253` (0.5.1, versionCode 8), PM66'ya kuruldu.

### 9. 01 şirketi örneği, 01/03 başlığı
- **Ne yapıldı:** `SlipRepo` 01 ve 03 başlığını `Erp_Company`'den tam okur: telefon, faks, posta kodu/ilçe/il, vergi dairesi (`Meta_TaxOffice`), VKN, Mersis, sicil; boş alan satırı basılmaz. 04 sabit metin kaldı.
- **Doğrulama:** test DB'den 01 faturası MOD2026000002054 (RecId 1061905, 5 kalem) ve 03 faturası MOD2026000119999 çizildi, barkodlar zxing ile okundu. 01 fişi .32'ye basıldı: baski 1 ([613198, 4074229, 10338356], '+12.5', '1317') (öncesi: once ([613197, 4074222, 10338339], '+12.5', '1317').
- **Eksik veri:** Sentez'de 01'in Mersis no'su ve üç şirketin faksı boş.
- **Commit:** `0293ded` (0.5.2, versionCode 9)

### 10. İade adresi
- **Ne yapıldı:** `CargoSlip.RETURN_ADDRESS` (üç şirkette aynı) firma bilgilerinin altına kalın yazılır: "Hacıkadirler Köyü, Hacıkadirler Mevkii, Ankara Sk. Güntav İnş. Sit. No:54/2 Gümüşova / Düzce".
  Türkçe harfler kullanıcının klavyesiz yazdığından düzeltildi; "Güntav" yazımı teyit bekliyor. Yer daralırsa firma + iade bölümü 17 → 13 puana küçülür, satır atılmaz.
- **Doğrulama:** 01, 03, 04 test faturaları çizildi, barkodları zxing ile okundu; üçü .32'ye gönderildi. Yazıcı sayaçları (etiket, inç, cm):
```
192.168.1.32 once [613198, 4074229, 10338356] 159,0,0,1317,
01 [613199, 4074236, 10338373]
03 [613200, 4074242, 10338390]
04 [613201, 4074249, 10338407]
159,0,0,1317,000,0,0,0,000,0,0,0 000,0,0,0,0,0,4,0,000000
```
- **Commit:** `5d65759` (0.5.3, versionCode 10)

### 11. İade kutusu, şirket kodu, ürün/adet tablosu; canlıya geçiş
- **Ne yapıldı:** İade adresi siyah şeritli kutuda, 19 punto kalın. Unvan `Erp_Company.CompanyCode` ile ("04-VİUMA…"). Ürünlerde ÜRÜN/ADET başlığı, adet sağda hizalı, arada noktalı çizgi.
  Test etiketi artık veritabanı istemeyen, dolu bir 04 örneği (alıcı "TEST – KARGOYA VERMEYİN").
- **Canlıya geçiş (kullanıcı kararı):** `SentezCore2026Test` ve `SentezCore2026Logs` OFFLINE. `local.properties` `wm.db.name=SentezCore2026`; PM66 da canlıya alındı, eski test fatura kaydı (last_invoice) silindi.
- **Doğrulama:** canlıdan yalnız SELECT ile VME2026000330034 ve 330117 fişleri çizildi, barkodlar okundu. .32'ye 1 test etiketi: +1 etiket, 16 cm. Canlıda uygulamadan fatura KESİLMEDİ.
- **Durum:** canlıda hiç kimseye atanmış açık sipariş yok → toplama listesi boş.
- **Commit:** `478cfa4` (0.5.4, versionCode 11)

### Açık
- `sa` ile canlı bağlantı; kısıtlı SQL kullanıcısı gerekli. PM66'da barkod okuma ve gerçek girişle uçtan uca akış denenmedi. "Güntav" yazımı teyit bekliyor.

### 12. Kısıtlı SQL kullanıcısı ve giriş ekranı
- **Kısıtlı kullanıcı (kullanıcı onayıyla, canlıda):** `wm_terminal` (`docs/mssql/06-kisitli-kullanici.sql`). Yalnız gereken tablolarda SELECT + `sp_WM_SiparisFaturala` EXECUTE; INSERT/UPDATE yok.
  Parola yalnız `local.properties` içinde (git dışı): `wm.db.user/pass`; `sa` bilgisi `wm.admin.*` altına taşındı, APK'ya girmiyor. Disk giderse: `ALTER LOGIN wm_terminal WITH PASSWORD` ile yenile, `local.properties`'i güncelle, APK'yı yeniden derle.
  Doğrulama: izinler HAS_PERMS_BY_NAME ile, prosedür -1 siparişle ("Sipariş bulunamadı"); tetikleyici/Edit* zinciri dbo sahipli, dinamik SQL yok. Gerçek siparişte bu kullanıcıyla fatura henüz kesilmedi.
- **Giriş ekranı (istek: "personel seçmek ızdırap"):** son giren hazır seçili (DEĞİŞTİR ile başkası), liste iki sütun ve yalnız Dep-/Ter- kodları, "TÜM PERSONEL" düğmesi. PM66'da ekran görüntüsüyle kontrol edildi.
- **İade adresi:** "Güntav" yazımı kullanıcı tarafından onaylandı.
- **Commit:** `fa80ef5` (0.5.5, versionCode 12), PM66'da kurulu; cihazdaki kayıtlı `sa` bilgisi silindi.

### 13. Canlı veri kontrolü, imzalı sürüm, MDM
- **Canlı veri (15:45, salt okuma):** açık+atanmış sipariş 0. 20–26 Aralık siparişlerinin tümü kapalı, son sipariş 26.12 08:44'te eklenmiş. Tetikleyiciler açık (SentezServis 15:09'da tetikleyici kapatarak toplu yer güncellemesi yapmış); gerçek depo yerleri tanımlı (depo 1/32/45).
- **İmzalı release:** `app/build.gradle.kts` signingConfig, anahtar `C:/Users/abdus/.android/warehousemobil.jks` (kopyası `dagitim/`, git dışı), alias `warehousemobil`, parola `local.properties` `wm.sign.pass`. **Anahtar + parola ayrıca yedeklenmeli; kaybolursa kurulu uygulama güncellenemez.** Küçültme kapalı (jTDS/ScanManager reflection).
  Demo varsayılan kapalı, yazıcı varsayılan 192.168.1.34. Paket adı `com.modasima.warehousemobil` (PM66'daki `.debug`'dan ayrı uygulama).
- **Komut:** `./gradlew :app:assembleRelease -x lintVitalRelease -x lintVitalAnalyzeRelease` → `dagitim/WarehouseMobil-0.6.0.apk`
- **Doğrulama:** v1+v2 imza, APK'da sa ve imza parolası yok; emülatörde temiz kurulumda canlı kullanıcı listesi geldi.
- **MDM:** ManageEngine MDM Plus `https://192.168.1.4:8383` (8020 yönlendirir). Uygulama havuzuna "Depo Terminali" 0.6.0 eklendi. Dağıtım YAPILMADI: kayıtlı cihaz Terminal-5 (PM67, Android 11, iş profili), 15:51'de yeni davet bekliyor; hangi cihaz olduğu sorulacak.
- **Commit:** `3729077`

### 14. Masraf (kargo) satırının faturaya taşınması — HAZIR, CANLIYA KURULMADI
- **Neden:** Shopify siparişi #67955'te (RecId 1271523, şirket 03) masraf satırı var (ItemType 101, ExpenseId 68 = KR01, 74,90). Kurulu prosedür masraflı siparişi 51008 ile reddediyor.
- **Bulgu:** KR01 kartında KDV oranı 1,18 (yüzde 1,18 hesaplanıyor; muhtemelen eski %18 çarpanı). Fiş toplamı 975,58; kargo KDV dahil 74,90 ise 974,70 olmalı. Kart şirket 01 ve 03'te böyle.
- **Bulgu:** 14.12'de Ter-5'in faturaladığı 22 masraflı siparişin hiçbirinde masraf, indirimlilerde indirim faturaya geçmemiş (ör. 67090: sipariş 673,31, fatura 1259,80). Muhasebeye gösterilecek.
- **Ne yapıldı:** `docs/mssql/05-sentez-fatura.sql`: 101 satırı ExpenseId/ExpenseAmount/ExpenseRate ile, başlık ExpensesTotal/DistributedExpensesTotal ve kalem DistributedExpense siparişten taşınıyor. Masraf KDV oranı 0/1/10/20 değilse 51013 ile duruyor.
- **Doğrulama:** canlı şemada SHOWPLAN ile derlendi (çalıştırılmadı). Gerçek fatura denemesi YOK; masraflı kesilmiş satış faturası örneği de yok.
- **Açık:** muhasebeden KDV oranı + KDV dahil mi; KR01 ve fiş düzeltmesi; test DB'de deneme (SentezCore2026Test kapalı); sonra canlıya kurulum onayı. #67955 atanmamış, kargo barkodu boş (takip 2791852219300, kullanıcının verdiği paket no 7666144772315).
- **Commit:** `ee9d630`

### 15. Masraf birebir taşınır (kullanıcı kararı)
- **Karar:** "Sentez ne yaptıysa onu yap, ne eksik ne fazla." Masraf siparişteki tutar ve KDV oranıyla (%1,18 dahil) aynen faturaya geçer; madde 14'teki 51013 KDV kontrolü kaldırıldı. KDV'yi %10'a yeniden ayırma denemesi yazıldı, commit edilmeden geri alındı.
- **Bulgu:** 18:52'de 25 açık Shopify siparişinin satırları yeniden yazılmış, masraf 74,03 + 0,87 = 74,90 (büyük ihtimalle SentezServis `e242a13`). #67955 toplamı 974,70; elle girilen satır ezildi. Terminal tarafından canlıya sipariş yazılmadı.
- **Uyarı (kullanıcıya söylendi):** kargo KDV'si %1,18; 24/a'ya göre %10 olmalı. Düzeltilecekse yeri KR01 kartı / SentezServis.
- **Doğrulama:** canlı şemada SHOWPLAN ile derlendi, çalıştırılmadı. Canlıya kurulum onay bekliyor.
- **Commit:** `5cdb3c4`

### 16. 0.6.1: yazıcı seçimi, ürün kodu sırası, FreeMDM ile dağıtım
- **İstek:** toplama listesi ürün koduna göre; yazıcılar 01=.30, 03=.32, 04=.33, 05=.34, 06=.216 (192.168.1.x); girişten sonra yazıcı seçtirip onunla devam; APK "bizim sisteme" (FreeMDM) ve tüm cihazlara.
- **Ne yapıldı:** `SentezRepo.PICK_SQL` ORDER BY ürün kodu (sayısal), renk, beden. `ZebraPrinter.KNOWN` 5 yazıcı. `LoginActivity.enterMenu` girişten sonra kapatılamayan yazıcı seçimi açar, seçim `Prefs.printerIp`'ye yazılır, son seçilen işaretli gelir; menü başlığında "YAZICI 04" görünür.
- **Bulgu:** .30/.32/.33 ZQ620, .34 ZQ620 Plus, hepsi 576 nokta. **.216 Zebra gibi görünmüyor:** 9100 kapalı, yalnız 80/443 açık, MAC 08-3b-c1. IP doğrulanmalı.
- **Doğrulama:** sorgu canlıda wm_terminal ile salt okuma çalıştı; seçim emülatörde demo modunda denendi (04 → .33 kaydedildi). Yeni yazıcılara baskı ve gerçek girişten sonraki seçim denenmedi.
- **Dağıtım:** `dagitim/WarehouseMobil-0.6.1.apk` (versionCode 14, imzalı) FreeMDM paneline (`http://192.168.1.4:8097`) yüklendi, 6 cihaza gönderildi (4 PM66, 2 PM67); cihazda kullanıcı onayı istiyor. ManageEngine kaldırıldığı için madde 13'teki MDM bilgisi geçersiz.
- **Commit:** `01decc7`
- **Açık:** masraf destekli fatura prosedürü (madde 15) canlıya kurulmadı; SentezServis planlama değişikliği (`258f881`) yayınlanmadı.

### 17. Barkod okutunca ekranın kapanması (0.6.2)
- **Şikâyet:** Toplama, sayım ve depo yeri ekranlarında barkod okutunca önceki ekrana dönüyor.
- **Neden:** PM66 okuyucusunun normal modu klavye (Scan Demo çıkışta tür 2'ye geri alıyor). Barkodun ardından iki ENTER gelirse ikincisi odaktaki geri düğmesine basıyor. Emülatörde `input text` + 2 × `keyevent 66` ile üretildi. Gerçek cihazda Depo Terminali içindeki okutma henüz izlenmedi.
- **Düzeltme:** `ScannerBridge.onKeyEvent` karakter/ENTER/TAB tuşlarının basma ve bırakmasını tüketir; yazı alanı olmayan pencereler `showScanSafe()` ile korunur; menüde de tuşlar yutulur. Aynı barkod hem tuş hem yayın olarak gelirse 700 ms içindeki ikincisi sayılmaz.
- **Doğrulama:** emülatörde menü + 5 modülde çift ENTER ile ekran yerinde kaldı.
- **Commit:** `00668b2`

### 18. Okuyucu barkodu uygulamaya vermiyordu (0.6.3) ve eksik prosedürler
- **Kök neden:** `device.sdk` paylaşılan kütüphanesi manifestte bildirilmediği için ScanManager sınıfı yüklenmiyor, okuyucu EVENT moduna geçmiyordu (PM66 kaydında RESULT_COPYPASTE).
- **Düzeltme:** `<uses-library android:name="device.sdk" android:required="false"/>`; ayrıca yapıştır tuşu gelirse barkod panodan okunur.
- **Doğrulama:** gerçek PM66'da mod 2 → 3, ekrandan çıkınca geri 2. Fiziksel okutma kullanıcıdan bekleniyor.
- **Prosedürler:** canlıda yalnız SiparisFaturala vardı. `docs/mssql/07-sentez-sorgu.sql` ile `sp_WM_StockQuery` ve `sp_WM_WarehouseList` (salt okuma) canlıya kuruldu, wm_terminal'e EXECUTE verildi; 8699170180364 → 4201 (01: 4250, 03: -2, 04: -47).
  **00–04 SQL dosyaları örnek şemadır, Sentez'de çalıştırılmaz; 03-sp.sql bütün sp_WM_* prosedürlerini siler.**
- **Açık:** sayım, transfer, mal kabul prosedürleri yok (stok yazar, karar gerekiyor). 0.6.3 henüz yalnız bağlı PM66'da.
- **Commit:** `12741e6`

### 19. Canlıya kurulan prosedürler (kullanıcı onayıyla, 20:11 sonrası)
- **Fatura:** `05-sentez-fatura.sql` yeni hali (masraf satırı birebir taşınır) canlıya kuruldu. Eski hali `dagitim/sql-yedek/sp_WM_SiparisFaturala-20261226-oncesi.sql` (git dışı) ve git geçmişinde. -1 ile "Sipariş bulunamadı"; masraflı gerçek fatura henüz kesilmedi.
- **Sayım:** `08-sentez-sayim.sql`: `sp_WM_CountShelf`, `sp_WM_CountPost` ve yeni tablo `dbo.WM_Sayim`. **Sentez stoğu değişmez**, farkı ofis düzeltir. Beklenen = 01+03+04 aynı raf toplamı. Bilinmeyen barkod da kaydedilir. Geri alınan işlemle denendi (4201 sistem, 4000 sayılan, fark -201).
- **Kurulmadı — transfer:** Sentez'de raftan rafa transfer örneği yok (tip 17'nin aynı depolu satırları yersiz). 03/04 siparişlerinin rafı kendi şirketinin yer toplamından geliyor; yalnız 01'de taşınırsa planlama eski rafı gösterir. Test DB'de tasarlanmalı.
- **Kurulmadı — mal kabul:** 2026'da tek alış siparişi (Erp_OrderReceipt tip 1) girilmiş; bekleyen belge kaynağı belirsiz.
- **Commit:** `4440be9`

### 20. Raf ve stok kuralı (kullanıcı kararı)
- Ürün 01/03/04'te aynı rafta kabul edilir, ana stok 01. Transfer yalnız 01'de yazılacak; planlama rafı 01'den okuyacak (sentezservis `79ca6b7`, yayınlanmadı).
- Veri: karşılaştırılan 2814 kayıttan 9'unda raf farklı; 01'de her varyantın stoklu tek yeri var. `SentezTest` boş şema, transfer denemesine uygun değil; `SentezCore2026Test` kapalı.
- Stok sorgu/sayım hâlâ üç şirketin toplamını gösteriyor; yalnız 01 mi olacağı soruldu.

### 21. Transferde raf kontrolü (0.6.4)
- **Şikâyet:** transfer okutulan her kodu raf kabul ediyordu.
- **Ne yapıldı:** `docs/mssql/09-sentez-transfer-kontrol.sql` (`sp_WM_TransferCheck`, salt okuma, canlıya kuruldu). Kaynak/hedef raf 01'de yoksa, ürün 01'de ya da o rafta yoksa, miktar yetmezse, hedef = kaynak ise adım ilerlemez ve neden yazılır. Kuyruktaki miktar da düşülür.
- **Doğrulama:** 9 durum canlıda salt okuma ile denendi. Ekran cihazda henüz denenmedi.
- **Açık:** kuyruğu GÖNDER hâlâ çalışmaz; `sp_WM_TransferPost` yok, test DB bekliyor.
- **Commit:** `2b3c462`

### 22. İlk gerçek faturalar kontrol edildi
- 20:32–20:35, Dep-2, şirket 04, Trendyol: VME2026000330162–330166 (5 fatura, tek kalem/tek adet). Önceki son numara Ter-1'in 330161'i.
- Salt okuma ile sipariş–fatura–irsaliye karşılaştırması: tutar, KDV, cari, depo, varyant, çıkış rafı farkı 0; siparişler kapandı; tek fatura, tekil numara; stok ve raf toplamı düştü.
- Eski terminalden fark: `UD_ReceiptClosedTypeMobile`/`UD_ReceiptClosedListMobile` irsaliyede boş; `UD_KargoTakipNumarası` bizde dolu.
- Masraflı ve indirimli/çok kalemli gerçek fatura henüz kesilmedi.

### 23. Toptan toplama (0.7.0)
- **İstek:** 01'in açık siparişinden seçip ürün veya koli barkodu okutmak; 120 satış irsaliyesi kesilecek.
- **Bulgu:** Temmuzdan beri terminalden toplanan toptan siparişlere irsaliye kesilmiş, faturayı sonra Muh-1 kesmiş. Koli barkodu = `Erp_InventoryBarcode.InventoryAssortmentId` → `Erp_InventoryAssortmentItem`; 542 koliden 94'ünün içeriği dolu.
- **Ne yapıldı:** `docs/mssql/10-sentez-toptan.sql` (canlıya kuruldu): `sp_WM_ToptanListe / Satir / Barkod / Irsaliye`, tablo `WM_Toptan` (IstekId ile çift irsaliye önlenir). Ekran `WholesaleActivity`, kurallar `WholesaleEngine`. Yarım toplama cihazda saklanır.
- **Kararlar:** Sipariş satır kimliği yazılır, siparişi Sentez tetikleyicisi kapatır (kullanıcı). Eksik toplanan sipariş açık kalır, çıktı basılmaz (öneri; kullanıcı itiraz etmedi). Tutar/KDV/iskonto sipariş satırından adet oranında. Çıkış yeri: 01'de en çok stoklu raf, yoksa 00. Masraf satırı varsa kesilmez. Koli sığmazsa hiç sayılmaz.
- **Doğrulama:** 4 birim testi; emülatörde demo veriyle uçtan uca; liste/satır/barkod canlıda `wm_terminal` ile okundu; irsaliye prosedürü yalnız derlendi (SHOWPLAN) ve hata yolu denendi. **Gerçek irsaliye henüz kesilmedi.**
- **Not:** Eski terminalin 00005944 irsaliyesinde GrandTotal iskontosuz (30.885,19); satırlara göre 25.165,71 olmalı.
- **Paket:** `dagitim/WarehouseMobil-0.7.0.apk`; PM66 bağlı olmadığı için cihaza kurulmadı.
- **Commit:** `5c85839`

### 24. 0.7.0 bütün cihazlara gönderildi (21:19)
- Kullanıcı isteğiyle `dagitim/WarehouseMobil-0.7.0.apk` (versionCode 18, imza öncekiyle aynı) FreeMDM'e (192.168.1.4:8097) yüklendi, 6 cihaza (4 PM66, 2 PM67) gönderildi.
- Cihazlarda kurulum onayı gerekir. Önceki sürümler: 5 cihazda 0.6.1, birinde 0.6.4.

### 25. Ekran görüntüleri ve sunum
- Kullanıcı isteğiyle emülatörde (Terminal_API23, demo modu) 23 ekran görüntüsü alındı: `docs/ekran-goruntuleri/`. Ayarlar ekranında sunucu bilgisi yerine örnek değer var; yazıcı IP'leri görünüyor.
- 13 slaytlık sunum: https://claude.ai/artifact/XfwbdvXUwqybmNUmzN2DfC (özel).
- **Commit:** `995a7eb`
