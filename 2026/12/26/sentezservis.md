# sentezservis — 2026-12-26

## Bağlam
25.12 gecesinin devamı. İstek: 03 Hepsiburada ödeme carisi düzeltilsin, bekleyen 8 sipariş aktarılsın, programa Sentez kullanıcı bilgisiyle girilsin.

## Yapılanlar

### 1. 03/Hepsiburada ödeme carisi
- `pazaryeri_hesaplari.ek` → `OdemeAracisiCariHesapKodu`: `120.01.013` → `120.01.001` (canlıdaki fişler bunu kullanıyor).
- 25.12 siparişleri yeniden aktarıldı: 8 fiş `SentezCore2026Test`'e yazıldı.

### 2. Sentez bilgileriyle giriş (`docs/sentez-girisi.md`)
- **Nasıl:** Parola canlı `Meta_User`'dan salt okunur doğrulanır; Sentez özeti = UTF-16LE metnin tuzsuz MD5'i. Bağ `kullanicilar.sentez_kodu` (göç 029).
- **Karar:** Yetki Sentez'den gelmez. Yeni kullanıcı pasif eklenir, yönetici aktifleştirir; site internete açık ve depo terminalleri ortak parola kullanıyor. Yerel parola yedek kalır. Kaydı olmayan adlarda da 5 deneme / 15 dk sınırı var.
- **Veri:** ercihan→Yon-1, sibel.tasdelen→Muh-1, busra→URT-16, yagmur→Muh-21, naciye→Muh-20 bağlandı. `Sentez` hesabı izleyen olarak açıldı. `ahmet` bağlanmadı (Dep-2 Ahmet ADALAR olduğu kesin değil).
- **Doğrulama:** .NET 984, web 120 test; canlıda örnek hesapla yanlış parola, yetki bekliyor ve başarılı giriş denendi.
- **Commit:** `10350ff`, sunucuya kuruldu.

### 3. Sentez rolü 01 = yönetici
- **Karar (kullanıcı):** Sentez'de `01` (adı "Yönetici") rolündeki kullanıcı burada yönetici olur, onay beklemez. Şu an yalnız `Sentez` hesabı bu rolde.
- Rol Sentez'de alınırsa buradaki yetki kendiliğinden düşmez. Test 988. Commit: "Giris: Sentez rolu 01 olan kullanici yonetici".

### 4. Aktarımın ayrıntısı canlı akışta
- **İstek:** "2094 sipariş yazılacak" satırından sonrası görünmüyordu.
- **Ne yapıldı:** `PazaryeriSiparisAktarJob` ve `PazaryeriCariAktarJob` her kayıt için `[sıra/toplam] şirket pazaryeri sipariş: sonuç` satırı basar. Çalıştırma ayrıntısı ilk 200 değil bütün log satırlarını yükler.
- **Commit:** `48a52ab` (web derlemesi kırıktı), `410b0d7` düzeltti. Kurulum, süren aktarım bitince yapılacak şekilde bekletildi.

### 5. Kargo ekranında adres düzenleme
- **İstek:** Kargo numarası (PTT) ekranında adres güncellensin, Sentez'de de değişsin.
- **Ne yapıldı:** `KargoAdresServisi` (açık adres, il, ilçe, telefon → hedef Sentez `Erp_Address`), `AdresDuzenleModal.tsx`, `GET /api/ptt-kargo/iller`, `PUT /api/ptt-kargo/adres` (müdahale yetkisi + denetim).
- **Bulunan sorun:** Aktarım koşarken adres yazımı deadlock aldı. `DEADLOCK_PRIORITY LOW` + 5 deneme eklendi; aktarım hiçbir zaman kurban olmaz.
- **Doğrulama:** Test kopyasında gerçek adres değiştirilip geri alındı.

### 6. Aktarılamama nedeni sipariş detayında
- `BarkodTeshisi`: barkod hiç yok / pasif / başka şirkette / canlıda var ama kopyada yok. Örnek 04/8699170389521: canlıda var (6518), test kopyasında yok.
- **Commit:** `4e65be1` (5 ve 6). Test: .NET 990, web 121.

### 7. Shopify indirimi fiş indirimi oldu
- **Neden:** İndirimi kalem fiyatından düşüyorduk; kampanya ürünü 0,00 TL görünüyor, indirim görünmüyordu (kullanıcı: "0 olmaz, fiş indirimi girmemiz lazım").
- **Ne yapıldı:** `FisIndirimi.cs`: kalem gerçek fiyatla, sonda `ItemType=100` satırı (oran + tutar), kalemlere oranlı dağıtım. Canlı 67867 fişiyle aynı rakamlar (birim test). İndirim `discount_allocations`'tan; kargo indirimi ve çıkarılan kalem sayılmaz.
- **Veri:** 21–26.12 Shopify siparişleri yeniden çekilip test kopyasındaki fişler güncellendi.
- **Commit:** `3b945d1`. Test: .NET 994, web 121.

### 8. Fiş alanları canlıyla aynı yapıldı
- **Neden:** Kullanıcı "diğer alanları da kontrol et" dedi. 2.607 ortak fiş (21.12'den beri) bütün sütunlarıyla karşılaştırıldı.
- **Bulgular:** Trendyol tutarları 2.490/2.490 aynı. Eksikler: `AccessCode=V`, `IsMicro`, cari risk çarpanları, kargo firması adı, Shopify `SpecialCode`/ödeme tipi/`MarketPlaceOrderNo`/kalem açıklaması/ilçe. Eski entegrasyon Shopify kurallarını Aralık'ta değiştirmiş, `IsMicro`'yu 3 Aralık'ta yazmaya başlamış.
- **Mikro ihracat kuralı (eski proje):** yalnız Trendyol `micro=true`; 54/54 eşleşme.
- **Ne yapıldı:** `SentezSiparisYazici`, `SentezCariYazici`, `AdresTarayici` (adres metninden ilçe; eski projedeki Groq/AI adımı alınmadı). Hesap ayarı: Shopify `FisOzelKodu=Shopify`, `CariOzelKodu=web`, `EarsivOdemeTipi` ve ödeme carisi boşaltıldı (eski: `DIGER`; 01 `120.01.048`, 03 `120.01.003`).
- **Test kopyası:** 2.671 fiş/cari SQL ile düzeltildi, 28 adrese ilçe yazıldı (canlıyla 16/16 aynı).
- **Commit:** `83577f7`. Test 1009.

### 9. Shopify'da yanlış "Merkez" ilçesi
- **Neden:** İl ile ilçe aynı yazılınca (İstanbul/İstanbul) ilçe "Merkez" sayılıyordu; ikinci karşılaştırmada 80 adres yanlış çıktı.
- **Ne yapıldı:** Shopify'da bu kural kapatıldı; ilçe (gerekirse il) adres metninden kesin eşleşmeyle bulunur, plaka kodu da çözülür.
- **Sonuç:** 300 adreste canlıyla farklı 80 → 0, aynı 172, boş 94 (kargo ekranından tamamlanacak). 21–26.12: 178 yeni + 122 güncellenen Shopify fişi, 0 fiyatlı kalem yok, 207 fiş indirimi satırı.
- **Commit:** `b033b0f`. Test 1013.

### 10. Filtreler ve sipariş planlama ekranı
- **Neden:** Kullanıcı isteği: aktarılmayanlar filtresi, kargoda eksikler filtresi, planlamada sekme/tümünü seç/tümünü sil/atanan kişi/şirket-pazaryeri seçimi/kalem grupları.
- **Pazaryeri siparişleri:** `durum=aktarilmayan` süzgeci ve sayacı. Tanım: iptal edilmemiş ve aktarım defterinde `aktarildi`/`iptal_*` olmayan sipariş (hiç denenmemiş olan dahil; iade normal yazıldığı için sayılır).
- **Kargo:** "Bilgiler" filtresi: Eksikler, tek tek eksik türü, Eksiksiz (istemcide süzülür).
- **Planlama:** Planla / Otomatik planla sekmeleri; Durum varsayılanı "Hepsi", "Atanan" sütunu, kişi sayaçları filtre düğmesi; şirket ve pazaryeri listesi `GET /sayaclar` → `kaynaklar`'dan; Tümünü seç (en çok 5.000), Seçilenleri sil / Tümünü sil (onaylı). Kalem grupları 1 / 2 / 3 / 4-5 / 6+ (`KalemGruplari.Aralik`), otomatik dağıtım da bunları kullanır.
- **Kararlar:** "Sil" yalnız planı siler, sipariş silinmez. Yazma 100'erlik isteklerle (Cloudflare 100 sn sınırı). Başkasına atanmışı yeniden atarken onay.
- **Test:** .NET 1017, web 125. **Commit:** `53a2fe7`.

### 11. Sipariş saati ve son kargo
- **Neden:** Aynı gün kargoda saat önemli; planlamada saatle seçmek gerekiyor.
- **Bulgu:** Saat zaten çekiliyor ve `ReceiptTime`'a yazılıyordu. Canlıyla ortak 2.839 siparişte (Trendyol, Hepsiburada, Shopify) dakikası dakikasına aynı. Boyner ve Pazarama UTC saklandığı hâlde çevrilmiyordu: fiş 3 saat geriydi. Boyner'in UTC olduğu gece boşluğundan çıkarıldı (canlıda Boyner fişi yok, birebir karşılaştırma yapılamadı).
- **Ne yapıldı:** `UtcSaklayanPazaryerleri`'ne Boyner ve Pazarama eklendi; içerik özetine `|tr-saati` eklendi ki sonraki aktarımda bu fişler yenilensin. Planlamaya başlangıç/bitiş saati, "Tarih / saat" ve "Son kargo" sütunları geldi. Trendyol `agreedDeliveryDate` → `pazaryeri_siparisleri.kargo_son_zamani` (göç 030, 20.12'den itibaren dolduruldu), süzgeç bugün / yarın / gecikmiş (`PlanlamaTerminleri`).
- **Not:** Trendyol verisinde 00:00–14:58 siparişleri aynı gün, sonrası ertesi iş günü çıkmalı. "Son kargo" yalnız Trendyol'da var ve çekilmiş duruma dayanır.
- **Kurulum:** scratchpad'deki `kur.sh <yeni> <eski>` (yayinla.ps1 → robocopy → durdur, değişeni taşı, başlat).
- **Test:** .NET 1025, web 126. **Commit:** `8c32668`; düzeltme `4f3c135` (Trendyol fişinde `ECMOrderNo` paket numarasıdır, son kargo sipariş numarasıyla eşlenince hiç sonuç gelmiyordu). `a916c58`: 23:59:59.999 ertesi güne yuvarlanıyordu, saniyeye kırpıldı (göç 031 eskileri düzeltir); "yarın" süzgeci "sonraki günler" oldu (cumartesi yarın = pazar, işler pazartesiye kalıyor).

### 12. Test kopyası bırakıldı, hedef canlı Sentez
- **Neden:** Kullanıcı "Sentez testi komple iptal" dedi; `SentezCore2026Test` SQL'de OFFLINE yapılmıştı, aktarım/planlama/kargo hedefsiz kalmıştı.
- **Kararlar (kullanıcı):** hedef canlı `SentezCore2026`; eski entegrasyonu kullanıcı durduruyor, onun fişlerine dokunulmaz; fiş karşılaştırmadaki kalem ekleme de canlıya açık.
- **Ne yapıldı:**
  - Sunucu ve yerel `appsettings.json`: `EntegrasyonBaglantiCumlesi` ve `Baglantilar:FisAktarim` → `Database=SentezCore2026`. Eski ayar sunucuda `eski-a916c58/appsettings.json.onceki`.
  - Göç 032: test kopyasına ait 3.050 fiş izi ve 3.498 cari `yedek_20261226_*` tablolarına alınıp silindi (kimlikler canlıda başka kayıtlara denk gelirdi); `disaridan` kolonu.
  - `SentezdeOlanlarAdimi`: aktarımın kapatılamayan ilk adımı; fişi canlıda olan sipariş işaretlenir, cari açılmaz, fiş değişmez. Defterde başka veritabanının kimliği varsa iş durur.
  - Boyner: eski entegrasyon paket no'yu `SpecialCode`'a yazmış (ECMOrderNo NULL); ikisine de bakılır. Yoksa 12 sipariş ikinci kez yazılırdı.
  - Bozulan paket (`Unpackaged`) ve iptal siparişe fiş/cari açılmaz.
- **Doğrulama:** .NET 1031, web 126 test geçti. Canlıda salt okuma: 25–26.12'den yazılacak 85 sipariş, Boyner 0. Uçlar: hedef canlı, planlama 0 açık sipariş (canlıda hepsi kapalı), kargo 22 eksik, PTT açık. Canlıya aktarım çalıştırılmadı.
- **Commit:** `678fea2`, `5fa5188` (14:11'de kuruldu).

### 13. Shopify kargo bedeli fişe masraf satırı olarak yazılıyor
- **Neden:** Kullanıcı #67955 fişinde kargonun eksik olduğunu gördü (sipariş 974,70, fiş 899,80) ve elle örnek masraf girdi. 23.09'daki "kargo fişe yazılmaz" kararı değişti.
- **Kural:** `ItemType = 101`, kart şirketin `KR01` satış masrafı (`Erp_Expense`, `ExpenseType = 2`), oran karttan (%1,18). Bedel KDV dâhil: 74,90 = 74,02648745 + 0,87351255. Net, kalemlere `ItemTotal` oranında dağılır (`DistributedExpense`, `NetItemTotal`, `NetUnitPrice`). 1250335 fişinin rakamları birim testinde.
- **Dosyalar:** `SiparisAktarimi/KargoMasrafi.cs` (yeni), `Toplamlar.cs`, `SentezSiparisYazici.cs`, `PazaryeriSiparisHazirlaJob.cs` (özete kargo), `ShopifySaglayici.cs` (`discounted_price`), `PlanlamaSql.cs` (101 satırı ürün sayılmaz), testler, docs.
- **Canlı veri:** 04 şirketine (CompanyId 7) `KR01` kartı eklendi (RecId 70). 01 ve 03'te vardı; 02 "Sil" ve boş 2027 şirketlerine eklenmedi.
- **Geriye dönük:** JOB-136849 (03, Shopify, 26.12, cari adımları kapalı): 25 fiş güncellendi, yeni fiş 0. Yedek: `SentezServices.dbo.yedek_20261226_kargo_fis/_kalem/_varyant`. Eski entegrasyonun kargolu fişleri irsaliyeli, dokunulmadı.
- **İptal kontrolü:** Pazaryerinde iptal/bozulmuş olup Sentez'de açık kalan fiş 0 (son sipariş çekimi 18:02).
- **Doğrulama:** 31/31 Shopify fişinde genel toplam = ödenen; .NET 1034/1034. Kurulum 18:50, `/api/surum` = e242a13.
- **Commit:** `e242a13`
- **Açık:** `sp_WM_SiparisFaturala` 101 satırlı siparişi 51008 ile reddediyor ve masrafı faturaya 0 yazıyor. KR01 KDV oranı (%1,18) muhasebeye sorulmalı.

### 14. Fiş güncellenince planlanmış siparişin depo yeri korunur
- **Neden:** `GuncelleAsync` kalemleri silip yeniden yazıyor, planlamanın yazdığı `UD_RAF1` kayboluyordu.
- **Ne yapıldı:** `SentezSiparisYazici.cs`: silmeden önce ürün+varyant bazında yerler okunur, aynı işlemde geri yazılır (yalnız `DeletedBy` dolu sipariş). Sonradan giren ürünün yeri `PlanlamaSql.DepoYeri` kuralından gelir.
- **Doğrulama:** .NET 1035/1035; eşleştirme sorgusu canlıda salt okuma ile #67955'te denendi. Uçtan uca denenmedi (canlıda planlı sipariş 0). Kurulum 19:00, `/api/surum` = eb7042d.
- **Commit:** `eb7042d`
- `sp_WM_SiparisFaturala` masraf düzeltmesi mobil tarafta; biz dokunmuyoruz.

### 15. E-ticaret sunumu
- **İstek:** Yapılan e-ticaret işleri için sunum dosyası.
- **Ne yapıldı:** 12 slayt, konuşmacı notlu: https://claude.ai/artifact/SGQdPUDPEgvcgUCYfwfefY (özel; PowerPoint/PDF için Share > Export). Akış, Aralık hacmi, dört ekran görüntüsü, Shopify tutarı, kurallar, indirimsiz irsaliyeler, canlıya geçiş, bekleyen konular.
- **Rakamlar (canlı, salt okuma, 21:20):** 1-26 Aralık 26.353 sipariş (Trendyol 23.991, Shopify 2.113, Boyner 147, Hepsiburada 101, Pazarama 1); yazılan 343 fiş; barkod eksiğiyle atlanan 380 siparişin 5'i Sentez'de hiç yok (Shopify/03 4, Trendyol/04 1).
- **Karar:** Görüntülerde müşteri adı, adres, telefon, sipariş ve takip no maskelendi. Kodda değişiklik yok.

## Açık kalanlar
- `ahmet` hesabının Sentez kodu; `Sentez` hesabının zayıf parolası.
- (26.12, md. 12) Test hedefiyle ilgili maddeler geçersiz. Eski entegrasyonun durduğu teyit edilecek; ilk canlı aktarım küçük bir aralıkla denenecek; canlıda depo yeri (raf) tanımlı değil.
# sentezservis — 2026-12-26

## Bağlam
SentezCore2026'ya geçiş (test'ten). Kullanıcı yedek aldı. Hedef: şirket 01/03/04 '0' depolarında depo yeri takibini açmak.

## Yapılanlar

### 1. Depo yeri geçişi (RAF1 → Erp_WarehouseLocation → fiş satırları)
- **Kararlar (kullanıcı):** yalnız '0' depo (Erp_Warehouse 1 / 32 / 45 = şirket 2 / 5 / 7); yalnız `Erp_InventoryBarcode.UD_RAF1`; her şirket kendi barkodundaki rafı kendi yer kaydıyla; tüm geçmiş fişler; raf yok/eşleşmiyor → '00' Boş depo yeri; test'te deneme ve doğrulama istenmedi; mesai dışı canlıda.
- **Bulgular:** `Erp_WarehouseLocation` boştu. Fiş satırı update tetikleyicileri `EditInventoryTotal -1/+1` ile yer bazlı stok toplamını kendisi taşır → tetikleyiciler açık bırakıldı; satır başı cursor yüzünden ~143 satır/sn (2,43 milyon satır ≈ 4,5–5 saat).
- **Tuzak:** pyodbc'de tetikleyici sonuç kümeleri okunmadan commit edilince UPDATE yarıda kalıp geri alınıyordu (rowcount hep 1, yazılan 0). Çözüm: `SET NOCOUNT ON; ...; SELECT @@ROWCOUNT` + tüm `nextset()` okunur.
- **Ne yapıldı:** `sql/depo-yeri/01_depo_yerleri_ve_esleme.sql` → 4.893 yer (3 '00' dahil), 9.679 varyant eşlemesi (`dbo.zz_DepoYeriVaryant`), varyantsız ürün rafı 0 (`zz_DepoYeriUrun`), `zz_DepoYeriBos`. `calistir.py guncelle 5000` → önce Variant In/Out, sonra Item In/Out (kalem: varyantları tek yerdeyse o, değilse 00). Yalnız NULL'ları doldurur, yeniden başlatılabilir.
- **Komutlar:**
  ```bash
  python sql/depo-yeri/calistir.py src/SentezServis.Host/appsettings.json esleme
  python sql/depo-yeri/calistir.py src/SentezServis.Host/appsettings.json guncelle 5000
  ```
- **Commit:** `b193429` — Depo yeri gecisi

### 2. Tetikleyiciler kapalı toplu güncelleme (kullanıcı isteği)
- **Neden:** Tetikleyicili yol ~5 saat sürecekti; 14:52'de durduruldu (varyant-in bitmiş, varyant-out 95 bin).
- **Ne yapıldı:** `calistir.py hizli`: `Erp_InventoryReceiptItemUpdate` ve `...VariantUpdate` DISABLE → `02_toplu_guncelle.sql` (4 set-based UPDATE) → ENABLE (finally). Kapalı süre 41 sn (14:53:58–14:54:39).
- `03_yer_toplamlari.sql` (`calistir.py toplam`): `Erp_WarehouseLocationTotal` 3 deponun yerleri için silinip Sentez `EditInventoryTotalD` + `EditWarehouseLocationTotal` kurallarıyla set-based yeniden kuruldu → 20.740 satır. İlk sürüm `IN (SELECT FROM @Yer) OR ...` filtresiyle 1 milyar okumaya düştü; depo id filtresi + HASH ipuçlarıyla saniyeler.
- **Doğrulama:** varyant düzeyinde yer toplamı = `Erp_InventoryTotal.ActualStock` (TotalDate NULL) üç depoda fark 0. Kalem düzeyinde fark 1 / −12 / −4.114: Sentez'in kendi kalem toplamı varyant toplamıyla tutmuyor (önceden var olan tutarsızlık).
- Boş kalan satır 0; 6 tetikleyici açık. `Erp_Warehouse.FollowUpWarehouseLocation = 1` (1, 32, 45).
- **Commit:** `6bca3d0`

## Açık kalanlar
- `dbo.zz_DepoYeriVaryant/Urun/Bos` yardımcı tabloları duruyor; Sentez'de kontrol sonrası silinebilir.
- Kalem düzeyi `Erp_InventoryTotal` tutarsızlığı (özellikle 04 Tokat −4.114) ayrıca incelenebilir.

### 3. Toplamların yeniden kurulması — kullanıcı kendisi yapacak
- **İnceleme:** Insert tetikleyicilerinde toplam çağrıları: kalem `EditInventoryTotal`(varyant NULL) + `EditServiceTotal` + `EditBoxTotal`; varyant `EditInventoryTotal`. `EditInventoryTotal` → `EditInventoryTotalD` iki kez (tarihsiz + yer toplamı, tarihli).
- `Erp_InventoryTotal` sipariş alanlarını `Erp_OrderReceiptItem(Variant)` tetikleyicileri (`EditInventoryOrderTotal`) da yazar → tüm silmede sipariş tarafı da yeniden oynatılmalı (2.624 satırda sipariş miktarı dolu). Talep/shipment kaynakları boş.
- Satırlar: RI 1.177.405, RIV 1.479.382, ORI 1.018.317, ORIV 1.006.926 → cursor ile 8–12 saat.
- **Karar:** Kullanıcı (Sentez geliştiricisiyle) kendisi halledecek.

### Sipariş planlama: saat varsayılanları ve raf sırası (WarehouseMobil oturumundan)
- **İstek:** planlamada başlangıç saati 00:00, bitiş 23:59 varsayılan olsun; sıradan aktarırken raf adresine göre gitsin, 00'lar en son gelsin.
- **Ne yapıldı:** ekranda saatler 00:00/23:59 gelir. Sunucu bitiş saatini hariç tuttuğundan 23:59 gönderilmez, bütün gün sayılır. Varsayılan sıralama "Depo yeri"; "İlk N'yi planla" ve otomatik planlama bu sırayı kullanır. Raf sırasında 00/000 gerçek raflardan sonra, yeri bulunamayanlar en sonda. Hem 00'ı hem gerçek rafı olan sipariş gerçek rafıyla sıralanır.
- **Dosyalar:** `PlanlamaSql.cs`, `PlanlamaDeposu.cs`, `SiparisPlanlamaSayfasi.tsx` ve testleri.
- **Doğrulama:** web 128, Core 1036 test geçti; sıralama ifadesi canlı SQL Server'da örnek değerlerle denendi (salt okuma).
- **Açık:** sunucuya 19:32'de kuruldu (`/api/surum` = 258f881; .NET 1036, web 128 geçti). Raflar metin sırasıyla (10A, 1A, 2A...). Terminalin toplama listesi UD_RAF1'e göre sıralı, orada 00 hâlâ başta.
- **Commit:** `258f881`

### Depo yeri önce 01'den okunur
- **Karar (kullanıcı):** ürün üç şirkette de aynı raftadır; ana şirket ve ana stok 01. K6 değişti: yer önce 01'de, yoksa siparişin şirketinde aranır.
- **Dosyalar:** `PlanlamaSql.cs` (DepoYeri), sınır testi, planlama tasarım belgesi.
- **Doğrulama:** Core testleri geçti; canlıda salt okuma ile 549 açık satırda 3 yer değişiyor (04'te 00 → gerçek raf).
- **Yayın:** 192.168.1.4, 20:18; `/api/surum` = 79ca6b7. Önceki sürüm sunucuda `eski-258f881`. Kurulum `kur.sh 79ca6b7 258f881`.
- **Commit:** `79ca6b7`
