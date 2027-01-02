# sentezservis — 2027-01-02

## Bağlam
Kullanıcı: (1) 2026'da olup 2027'de olmayan tabloları boş olarak `SentezLive2027`'ye ekle; (2) son bir haftanın kapanmamış e-ticaret siparişlerini bizim sistemden 2027'ye aktar (cariler otomatik açılsın). Her şey 2027 verisiyle çalışacak.

## Yapılanlar

### 1. Eksik tablolar
- 2026'daki tablolar `sys.columns` ve `sys.key_constraints` okunarak yeniden oluşturuldu (tipler dahil Sentez'in `Udt*` tipleri, IDENTITY, DEFAULT, PK). Script: scratchpad `ddl.py` → `eksik_tablolar_2027.sql`; tek transaction'da uygulandı (`run27.py`).
- 56 tablo eklendi (`sysdiagrams` hariç): UZM_ExternalXRef, Stg_TrendyolSiparis, Hrm_*, Rpt_*, WM_*, zz_* vb. 2027 şimdi 507 tablo.
- Eksik **sütunlar** eklenmedi (ToRecId, UZM_E_ReceiptCheckOK, PreparedType, ...); kodda yalnız UZM_E_ReceiptCheckOK geçiyor, o da TrendyolFatura yardımcı projesinde yedekli.

### 2. Sipariş devri hazırlığı (SentezServices defteri)
- Bulgular: 2027 harf duyarsız (Turkish_CI_AS), 2026 duyarlı (CS). 2027'de 127 cari, 915 stok; 847 açık siparişin 404 ürününün 402'si 2027'de var. Şirket RecId'leri farklı (2027: 01=1, 03=2, 04=3).
- `pazaryeri-otomatik` zamanlaması `aktif=0` yapıldı. `trendyol-fatura-gonder` gun=3'e geri alındı.
- Yedek: `SentezServices.dbo.pazaryeri_siparis_aktarimlari_yedek_20270102`, `pazaryeri_carileri_yedek_20270102`.
- Hedef küme: defterde SentezCore2026'ya yazılmış, 26.12.2026 ve sonrası, kapanmamış/iptalsiz/silinmemiş, ECMOrderNo dolu sipariş = 847 (01: 8, 03: 134, 04: 705).
  - Bunların cari satırı `bekliyor`'a çekildi (erp_rec_id NULL, cari_kodu korunur) → 847; sipariş satırı silindi → 847.
  - Diğer bütün cari satırları `atlandi` + erp_rec_id NULL (3.405); sipariş satırları `disaridan=1`, erp_rec_id NULL, hedef SentezLive2027 (29.645). Sebep: `BaskaHedefeAitAsync` koruması başka veritabanına ait kimlik görünce aktarımı durdurur; disaridan=1 satırlar ne yazılır ne cari üretir.

### 3. Durdu: 2027 hesap planı farklı
- Ayarlardaki ödeme aracısı / muhasebe kodları (120.01.xxx) 2027'de yok; 2027'de 120.10.001.xx biçimi var. Ad eşleşmesiyle bulunanlar: D-MARKET → 120.10.001.02, DSM GRUP (Trendyol) → 120.10.001.01 (03, 04), Boyner → 120.10.001.03 (03, 04), Amazon → 120.10.001.05 (04). Bulunamayanlar: 01'de DSM/Boyner/iyzi/AliExpress/Modasima E-Ticaret vb., 03 VIUMOD, 04 Viuma BV/Porterist/Bayden.
- Bağlantılar henüz SentezCore2026'da; servis yeniden başlatılmadı.

## Geri dönüş (2026'ya devam etmek gerekirse)
```sql
DELETE FROM dbo.pazaryeri_siparis_aktarimlari; SET IDENTITY_INSERT ... -- ya da tabloları yedekten TRUNCATE+INSERT
UPDATE dbo.zamanlamalar SET aktif=1 WHERE is_anahtari='pazaryeri-otomatik';
```

## Açık kalanlar
- Kullanıcıdan 2027 cari/muhasebe kodu eşlemesi bekleniyor; sonra appsettings Erp/Entegrasyon/Mahsup/FisAktarim → SentezLive2027, restart, `pazaryeri-otomatik` gun=8 ile açılacak.
- Bu arada yeni siparişler Sentez'e aktarılmıyor (staging'e çekilmeye de otomatik iş kapalı olduğu için çekilmiyor).

## Devam (05:06–05:40)
- Kullanıcı eşleşmeyi onayladı. 2027'de iki cari ve muhasebe hesabı açıldı: 01 `120.10.001.31` (Modaşima E-Ticaret, Shopify) ve 03 `120.10.001.06` (Viumod E-Ticaret, Shopify). 2027'deki bir pazaryeri carisi ve hesabı şablon olarak kopyalandı; unvan, VKN ve vergi dairesi (Meta_TaxOffice.CodeN ile eşlenerek) 2026 kaydından alındı.
- appsettings: 4 bağlantı SentezLive2027'ye çevrildi, pazaryeri kodları değiştirildi. Yedekler `appsettings.once-2027.json` ve `appsettings.once-pazarama.json`. Pazarama'ya `120.10.001.04` eklendi.
- **Asıl kaynak veritabanıymış:** pazaryeri hesaplarını `SentezServices.dbo.pazaryeri_hesaplari.ek` JSON'u belirliyor ve arayüz de onu düzenliyor. appsettings'teki değerleri bu tablo eziyor. JSON_MODIFY ile güncellendi, yedek `pazaryeri_hesaplari_yedek_20270102`. Eşleşme: Trendyol .01, Hepsiburada .02, Boyner .03, Pazarama .04, Shopify 01 .31 / 03 .06. Amazon için hesap tanımlı değil.
- "Cari kodu hedefte yok" diye atlanmış satırlar `bekliyor`a çekildi. `zamanlamalar.sonraki_tetik` geçmiş bir zamana ayarlanarak otomatik tur hemen tetiklendi. Bu yöntem giriş gerektirmiyor.
- **Sonuç:** Çalışma 140770'te 728 fiş SentezLive2027'ye yazıldı. Önceki elle çalıştırmada 115 Shopify siparişi yazılmıştı, toplam 843. 72 sipariş pazaryerinde iptal edildiği için yazılmadı, 4'ünün carisi atlanmış durumda, 4'ünde barkodun 2027'de karşılığı yok (8699170315858, 8699170222675, 8699170325116). 228 satır sonraki turu bekliyor.
- `pazaryeri-otomatik` parametresi `{"gun":"8"}`; bir süre sonra varsayılan 14'e geri alınmalı.

## Stok kopyası (3 ürün)
- Kaynak 2026/01, hedef 2027/01, 03, 04. Script scratchpad `stok_kopya.py`: önce `--kuru` ile denendi, sonra tek transaction'da uygulandı.
- 4795 için her şirkette 2027'deki 6404-2 kartı şablon alınarak yeni kart açıldı (kod ve ad 2026'dan). Her şirkette 28 varyant ve 28 barkod eklendi. 6329-3'e şirket başına 8 varyant ve 9 barkod, 6404-2'ye 40 varyant ve 41 barkod eklendi.
- Varyant eşleme: 2026 varyant tipinin adı (Renk, Beden) ve değer kodu (ItemCode), 2027'de aynı şirketin tipine bağlı `Erp_VariantCard` içinde arandı. Ürünün 2027'de kullandığı kart öncelikli.
- Sonuçta 8699170315858, 8699170222675 ve 8699170325116 üç şirkette de var.

## 2027'de açık siparişlerin kontrolü
- 843 açık siparişin 2026 karşılıklarından hiçbiri kapalı, iptal ya da faturalı değil. 2027'de aynı siparişten iki kayıt yok.
- Pazaryerinde kargoya verilmiş olan tek sipariş 01 Shopify #3940. Kullanıcı kararı: "01 toptan, dursun".
- Birim/döviz hatası: kullanıcı sorunun önbellekten kaynaklandığını söyledi, araştırılmadı. Bilgi olarak: 118 kalemde UnitId NULL (ürünün 2027'de `Erp_InventoryUnitItemSize` ana birimi yok). ForexId 2026'da da NULL.

## Adres il/ilçe çözücü + yerel NER (commit `989bd92`, canlı)
- **Neden:** Son 30 günde 176 caride il ya da ilçe bulunamamıştı. Kullanıcı `savasy/bert-base-turkish-ner-cased` modelinin eklenmesini istedi.
- **Ölçüm (176 adres):** eski kurallar 82, yeni kurallar 133, model eklenince 138 adreste il+ilçe bulundu.
- **Model hakkında bulgu:** Model il ile ilçeyi ayırmıyor, çoğunlukla mahalle adlarını "yer" olarak işaretliyor. Metinde yazmayan ilçeyi bulamaz. Asıl kazanç `Meta_Town` mahalle listesinden geldi (31 adres).
- **Dosyalar:** `Cariler/AdresCozucu.cs` (saf mantık). Adımlar: alan → bileşik il alanı ("Kayseri melikgazi", "Kocaeli/Kartepe") → il alanında ilçe adı → bulanık il (Damerau 1, "Antalay") → metinde ilçe, sayıya bitişik ilçe ("8kozan"), bulanık ilçe → mahalle (ilde tek ilçe) → NER (parçalar sözcüğe bölünür, yalnız listede olan kabul edilir). `Cariler/NerAdresModeli.cs` (OnnxRuntime 1.32 + Microsoft.ML.Tokenizers 3.0 BertTokenizer, cased). `SentezCariYazici.IlIlceCozAsync`: il/ilçe/mahalle sözlüğü veritabanı başına önbelleğe alınıyor. Shopify dışında metin, alandan bulunmuş ili değiştiremez. `Host/Program.cs`: `modeller/ner-tr` klasörü varsa model yükleniyor. `deploy/ner-modeli-hazirla.py` modeli ONNX'e çevirip int8'e sıkıştırıyor (110 MB). Testler: `AdresCozucuTestleri.cs`, toplam 1127/1127.
- **Model hazırlama:** scratchpad `ner/venv` (torch 2.16 cpu, transformers 4.57, optimum, onnxruntime 1.32) ile `python deploy/ner-modeli-hazirla.py <klasör>`. Etiketler: B/I-LOC, ORG, PER, O.
- **Canlı:** model `C:\Program Files\SentezServis\modeller\ner-tr` klasöründe (sha doğrulandı). Exe yedeği `yedek-2027-01-02-3a0be09`. `/api/surum` → 989bd92. Açılışta modelle ilgili uyarı yok.
- Ölçüm aracı: scratchpad `ner/olcum` (`dotnet run -- .. eski|yeni|ner`), örnek veriler `ner/ornekler.json`, `iller.json`, `mahalleler.json`.

### PTT "Bu dosya daha once islendi" (09:45)
- **Neden:** 2027'ye aktarılan siparişler PTT defterinde (`ptt_kargo_gonderileri`, anahtar `hedef_veritabani+erp_rec_id`) yeni sayıldı. PTT `dosyaAdi` = sipariş no olduğu için 2026'da barkod almış 48 (toplam 75) sipariş reddedildi.
- **Veri düzeltmesi:** 75 satırın 2026 barkodu `SentezLive2027.Erp_OrderReceipt` siparişlerine yazıldı (`UD_KargoTakipNumarası/ZPLField/CargoInvoiceNo`, `UD_CargoCompany=5`). 2027 defter satırları `iptal` ("2026 barkodu siparise yazildi") yapıldı. Barkodun defterde benzersiz indeksi (`UX_ptt_barkod`) olduğu için 2027 satırına aynı barkod yazılamıyor.
- **Kod:** `PttKargoServisi` dosyası. Defterde kaydı olmayan sipariş, başka veritabanında aynı sipariş noyla `basarili` kaydı varsa PTT'ye gönderilmez, o barkod siparişe yazılır.
- **Kontrol:** 2026 ile 2027 açık siparişleri `ISNULL(CustomerOrderNo,DocumentNo)` ile eşlendi. 397 eşleşme var: 357 aynı takip numarası, taşınacak 0, farklı 1 (2027 RecId 267, 2027'de 7340040539263730, 2026'da 7340040539263648, dokunulmadı).
- **İl/ilçe:** 2027'de ilçesi boş 12 Shopify siparişi vardı. Bunlardan 7'sinin ilçesi mahalle tablosundan kesin bulundu ve `Erp_Address.DistrictId` güncellendi (adres 286 Doğubayazıt, 277 Keçiören, 297 Konak, 307 Tuzla, 308 Şahinbey, 309 Selçuklu, 276 Şişli/Perpa). 4'ü belirsiz kaldı: 24 Ilıca (Çeşme mi Narlıdere mi belli değil), 10 Akbayır/Şanlıurfa, 26 Fatih/Osmaniye, 35 Tunç/Mardin. 115 (#3940, 01 toptan) bırakıldı.
- **Deploy:** exe yedeği `yedek-2027-01-02-989bd92`, `/api/surum` 59536f5 döndü. Testler 1127/1127 geçti.
- **Commit:** `59536f5`

### Planlamada depo yeri "--" (11:05)
- **Neden:** 2027'de `Erp_WarehouseLocationTotal` tablosunda yalnızca bugünkü fişlerden oluşan 00 satırları var. Raf bakiyesi 2026'dan devredilmedi. Ekranda 00000722/723/727 ve 00000003/004 siparişleri "--" gösteriyordu.
- **Ne yapıldı:** `PlanlamaSql.DepoYeri` değiştirildi. Raf stoğu bulunamazsa `COALESCE(...,'00')` ile "00" döner. Bu değişiklik ekranı, planlama yazımını ve `UD_RAF1` geri yazımını etkiler.
- **Kullanıcı kararı:** "kodla yap". Raf bakiyesi devri yapılmadı.
- **Açık:** 2026 raf bakiyelerini 2027'ye devretmek gerekiyor, yoksa toplayıcılar gerçek rafı göremiyor. 03/00000004 Shopify siparişinin bir kaleminde varyant yok.
