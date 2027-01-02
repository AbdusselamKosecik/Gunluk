# Modasima — 2027-01-02

## Bağlam
2027 verisi `SentezLive2027`'de (192.168.1.3) toplanıyor. Soru: şimdiye kadar ne aktarıldı? Aktarım betikleri: `2026/12/30/generic.md`.

## Yapılanlar

### 1. SentezLive2027 ↔ SentezCore2026 durum kontrolü (salt okunur)
- **Neden:** Kalan işi belirlemek.
- **Ne yapıldı:** `sys.partitions` satır sayıları iki veritabanında karşılaştırıldı; `CompanyId` olan tablolarda 2026 tarafı 2/5/7 + genel ile sınırlandı. Bağlantı `sql/depo-yeri/calistir.py` yöntemiyle. Yalnız SELECT; içerik karşılaştırması bu turda yapılmadı.
- **Aktarılmış, sayısı tutan:** 3 şirket, parametre 3.178, vergi 17, ödeme planı 19, indirim 22, varyant tipi 13, özel alan tanımı 162 / liste değeri 196, birim seti 13 / birim 59, banka 48, sektör 124, ülke/il/ilçe/mahalle, vergi dairesi 1.446, GTİP 32.289. Üç "0" deposu ve 5.361 depo yeri (3 x 1.787).
- **Boş:** stok kartı (7.898), varyant, barkod, fiyat listesi, cari (967.550), adres, hesap planı (4.332), hizmet, masraf, banka/kasa, personel, bütün fiş, stok ve bakiye tabloları.
- **Kısmen:** depo 3/37, varyant kartı 3/38, varyant kalemi 10/2.961, kullanıcı 1/102, proses 19/88, rota 1/25 (proses/rota/ödeme kartı bilerek aktarılmadı).
- **Bulgu:** 1-2 Ocak 2027 tarihli siparişler `SentezCore2026`'ya yazılıyor: 01: 2, 03: 85, 04: 457 = 544 (son giriş 02.01 03:01). Oradaki şirketlerin dönemi 31.12.2026'da bitiyor. 2027 tarihli stok fişi, fatura, cari ve muhasebe fişi yok.
- **Bulgu:** Yıl parametresi (grup 32/1) 2027'de hâlâ 2026.

## Açık kalanlar / sonraki adım
- Kart aktarım sırası: hesap planı → (Erp_TaxIA, Erp_Discount.GLAccountId) → grup/marka/sezon/varyant kartları → stok + varyant + barkod + fiyat → cari + adres → banka/kasa/hizmet/masraf → devirler.
- Carilerin hepsi mi, yalnız bakiyeli/hareketli olanlar mı: kullanıcı kararı.
- SentezCore2026'daki 2027 tarihli siparişlerin taşınması ve servisin hedefinin değiştirilmesi: kullanıcı kararı.

### 2. 2027 Mizanlar.xlsx → SentezLive2027: hesap planı, cariler, adresler, kasa/banka
- **Neden:** Kullanıcı masaüstündeki dosyanın tanımları, carileri ve adresleriyle ilgili şirketlere aktarılmasını istedi. Dosyada tutar yok; 2027 için yeniden kodlanmış hesap planı (01/03/04 sayfaları).
- **Ne yapıldı:** `sql/2027-mizan/aktar.py` tek transaction'da yazar, doğrular, tutmazsa geri alır (`prova` / `yaz`). Hedef tablolar boştu. 2026 yalnız okundu.
- **Sonuç:** Hesap 01: 706, 03: 468, 04: 504. Cari 01: 71, 03: 26, 04: 30 (127). Adres 132. Cari grubu 23, kategori 13. Banka 22, banka hesabı 64, kasa 3. Döviz kartı TL (17) ve CNY (18) eklendi.
- **Kararlar:** Cari kodu = hesap kodu, alıcı/satıcı hesabı aynı hesap (2026 düzeni). Cari unvanı 2026 kartından, hesap adı dosyadan. Cari açılan gruplar: 120, 136.30, 320, 329, 331, 336, 340. Eşleme `esle.py`'de elle; şirketin kendi kartı yoksa diğer şirketin kartı kullanıldı. Adres yoksa aynı VKN'li karttan alındı.
- **Aktarılmayan:** adsız / "…" yer tutucular (60/33/41) ve aynı kodun ikinci kullanımı: 159.20.001 EURO, 195.10 + 195.10.001 Personel Maaş Avansları, 360.40.001 Kurumlar Vergisi; 01'de ayrıca ikinci 159.20.
- **Düzeltilen hatalar:** 03/04 sayfalarında başlık satırı yok, `100 KASA` atlanmıştı → sonradan eklendi (2 hesap), betik düzeltildi. Amazon 03/04 adresi 2026'da boştu → 01 kartından dolduruldu (`amazon.py`).
- **Doğrulama:** hesap planı dosyayla birebir; 132 adres ve 2026 kartı olan 123 cari 2026 ile aynı (bağ kolonları hariç; Amazon düzeltmesinden önce). Sentez ekranında bakılmadı.
- **Komutlar:** `python sql/2027-mizan/aktar.py prova`, `... yaz`, `python sql/2027-mizan/dogrula.py`
- **Commit:** sentezservis `9b88f35`
- **Açık:** tekrar eden kodlara yeni kod; 2026 kartı bulunamayan 4 cari (01: 120.10.001.08, 320.10.001.05, 329.10.016, 340.10.001); açık adresi olmayan 20 cari; üst hesabı olmayan 120.20 (hepsi), 195.30, 770.90 (01), 100.10 (03/04); 03 Halkbank USD banka kartı; 103/101.20 çek bağları; Erp_TaxIA ve Erp_Discount hesapları.

### 3. Eksik hesapların açılması (SentezLive2027)
- **Neden:** Kullanıcı 2. maddede açık kalan, olmayan hesapların açılmasını istedi.
- **Ne yapıldı:** `sql/2027-mizan/ekler.py yaz`. 20 hesap: 120.20, 159.20.002 (EURO), 196.10 + 196.10.001 (Personel Maaş Avansları), 360.40.002 (Kurumlar Vergisi) üç şirkette; 100.10 (03, 04); 159.30, 195.30, 770.90 (01). 03 Halkbank USD banka hesabı 102.02.003 → 102.20.001.02 (IBAN boş).
- **Karar:** Dosyadaki ikinci 195.10/195.10.001, altı boş 196 ana hesabının altına 196.10 olarak açıldı (yazım hatası sayıldı). 195.30 ve 770.90 adları bizim; muhasebe isterse değiştirir.
- **Sonuç:** Hesap 01: 714, 03: 474, 04: 510. Üstü olmayan hesap 0, çift kod 0, banka kartı olmayan 102 detay hesabı 0.
- **Commit:** sentezservis `3d2d342`
- **Hâlâ açık:** 4 carinin VKN/adresi, 20 carinin açık adresi, çek hesabı bağları (mizanda karşılık yok), "…" satırları, açılış bakiyeleri.

### 4. Adsız ve "…" hesapların eklenmesi (SentezLive2027)
- **Neden:** Kullanıcı yer tutucu satırların da açılmasını istedi.
- **Ne yapıldı:** `sql/2027-mizan/boslar.py yaz`. Dosyadaki 134 satır (01: 60, 03: 33, 04: 41) + dosyada olmayan üst hesap 120.30.001 (üç şirkette) = 137 hesap. Adı hiç yazılmamış satırlara "…" verildi.
- **Karar:** 01'deki 7 EXP satırı 159.20.001–007 yerine 159.30.001–007 (ithalat başlığı altı; 159.20.001/002 USD/EURO dolu). Yer tutuculara cari kartı açılmadı.
- **Sonuç:** Hesap 01: 775, 03: 508, 04: 552 = 1.835. Dosya + eklerle birebir, üstü olmayan 0, çift kod 0.
- **Commit:** sentezservis `9957ca4`

### 5. 2027 için güncel data.xlsx → SentezLive2027: stok kartı, varyant, barkod (01/03/04)
- **Neden:** Kullanıcı dosyadaki ürünlerin varyant ve barkodlarıyla bütün şirketlere aktarılmasını, SİYAH-BEYAZ / BEYAZ-SİYAH gibi ters yazımların birleştirilmesini istedi.
- **Ne yapıldı:** `sql/2027-stok/aktar.py` (prova / yaz), tek transaction. Kaynak dosyanın kopyası `stok_2027.csv` (fiyat ve stok sütunları hariç).
- **Sonuç (her şirkette):** 305 kart, 7.394 varyant, 5.617 barkod. Dosya 7.403 satır; 9 satır birleşti. Grup 60, kategori, marka 26 aktarıldı. Renk 212 değer, bedenler 4 kartta.
- **Renk birleştirme:** dosyada ters yazılan tek çift BORDO-SİYAH → SİYAH-BORDO (88 satır). 6800'de 9 beden çakıştı, iki barkod aynı varyanta bağlı. SIYAH/YESIL/MAVI → SİYAH/YEŞİL/MAVİ, tire çevresi boşlukları silindi.
- **Kararlar:** Kart temeli 2026 01 kartı; Shopify, Hepsiburada ve raf bilgisi şirketin kendi kartından (barkod aynı ürün kodundaysa). KDV şirketin kendi %10 kaydı (2026'da 04'ün 209 kartı şirket 3'ün kaydına bağlıydı). Satış kanalı ve sıralaması dosyadan. Rota ve sezon boş.
- **Tuzaklar:** 2026 Turkish_CS_AS, 2027 Turkish_CI_AS: K.ATLET > K.Atlet gibi 4 alt kategori üstüne katıldı. Parametreli `select into #t` tablosu sorgu bitince siliniyor, önce `create table` gerekir.
- **Doğrulama:** `dogrula.py`: üç şirket dosyayla birebir; 01 kartları 281 kolonda 2026 ile aynı; raf/HB/Shopify kodları aynı. Sentez ekranında bakılmadı.
- **Commit:** sentezservis `77d9872`
- **Açık:** 1.786 varyantın barkodu yok (Viuma 21 ürün/1.733, Pierre Cardin 4 ürün/53; 2026'da da yok). Fiyatlar (MLYT, KONS) ve stok miktarı aktarılmadı. 6208 BORDO 75B/80B/85B barkodları 12 haneli.

### 6. Alış ve satış fiyatları (SentezLive2027)
- **Neden:** Kullanıcı dosyadaki fiyatların alış ve satış fiyatlarına eklenmesini istedi.
- **Ne yapıldı:** `sql/2027-stok/fiyat.py yaz`, kaynak `fiyat_2027.csv`. 2026 düzeni: MLYT = alış (PriceType 1), KONS = alış (1) ve satış (2); ürün bazında, USD, KDV hariç, tarihsiz.
- **Sonuç:** 292 ürün x 3 fiyat x 3 şirket = 2.628 satır, dosyayla birebir.
- **Kararlar:** 2906 ve 2907'nin dövizi dosyada boş, USD sayıldı. Fiyatı 0 olan 13 Viuma ürünü yazılmadı: V1008, V1025, V1031, V1215, V1230, V6040, V6045, V6104, V6115, V6116, V6800, V6825, V6826.
- **Bulgu:** 64 üründe KONS = MLYT x 0,50 (diğerlerinde x 1,25); hepsi SS/DSS sıralamasında. Dosyadaki gibi yazıldı, kullanıcı onayı bekliyor.
- **Aktarılmayan:** 2026'daki diğer fiyat kodları (AF, PS, TS, HSY, EPSF, ESF-x, PERSONEL); dosyada yok.
- **Commit:** sentezservis `151c823`

### 7. MLYT satış fiyatına da eklendi (SentezLive2027)
- **Neden:** Kullanıcı maliyet fiyatının satış tarafında da olmasını istedi (2026'da yalnız alıştı).
- **Ne yapıldı:** `sql/2027-stok/fiyat.py yaz`; betik artık yalnız eksik satırı ekliyor. MLYT, PriceType 2: 292 ürün x 3 şirket = 876 satır.
- **Sonuç:** Toplam 3.504 fiyat satırı, dosyayla birebir.
- **Commit:** sentezservis `2958607`

### 8. Karar: açılış stoğu sayımdan girilecek
- Kullanıcı sayımları sonra yapacak. 2026'nın 31.12 depo stoğu SentezLive2027'ye taşınmayacak; stok sayıma kadar 0 kalır.
- Bekleyen: açılış bakiyeleri (kapanış mizanı ya da 2026'dan hesap), 64 yarı fiyatlı ürünün onayı, 13 Viuma ürününün fiyatı, 1.786 varyantın barkodu, 2026'ya yazılan 2027 siparişleri.

### 9. 20 kullanıcının taşınması (SentezLive2027)
- **Neden:** Kullanıcı 2026 kullanıcı numaralarını (Meta_User.RecId) verdi: 9, 11, 20, 25, 26, 55, 81, 88, 101, 106, 108, 109, 112–119.
- **Ne yapıldı:** `sql/2027-kullanici/aktar.py yaz`. Aynı RecId, kod ve parola. Ek olarak: Rol-Depo (RecId 7), 4 departman (02, 03, 05, 08; şirket 01), 10.035 yetki satırı, 4.682 ekran düzeni satırı.
- **Kararlar:** Yetkide şirket 2/5/7 → 1/2/3 (yalnız Dep-1'de var). Yetkideki ItemId'ler kayıt değil menü/ekran kodu, aynen kaldı. InsertedBy = 1.
- **Doğrulama:** `kontrol.py`: 21 kayıt (20 + rol), yetki ve ekran düzeni sayıları ile parolalar 2026 ile aynı. Sentez'e giriş denenmedi.
- **Bulgu:** 7 kullanıcı aynı parolayı paylaşıyor; 11 ve 55 aynı ada sahip (Dep-1, Dep-6).
- **Commit:** sentezservis `aa19f60`

### 10. Kur tipleri: Meta_ForexPrm (SentezLive2027)
- **Neden:** Kullanıcı istedi; tablo 2027'de boştu, kurlar ve dövizli fişler buna bağlı.
- **Ne yapıldı:** `sql/2027-mizan/kur_tipleri.py yaz`. 4 kayıt, aynı RecId: 1 Genel Alış, 2 Genel Satış, 3 Efektif Alış, 4 Efektif Satış. 2026 ile bütün kolonlarda aynı.
- **Açık:** `Meta_ForexRate` (günlük kurlar, 2026'da 50.913 satır, son 02.01.2027) 2027'de boş; kullanıcıya soruldu.
- **Commit:** sentezservis `d2de4f5`

### 11. Ahmet ADALAR'ın taşınması (SentezLive2027)
- **Neden:** Kullanıcı istedi. 2026'da RecId 12, kod Dep-2; rolü ve departmanı yok, kendine ait yetkileri var.
- **Ne yapıldı:** `sql/2027-kullanici/aktar.py` artık numara alıyor: `python aktar.py prova 12`, sonra `python aktar.py yaz 12`. Rolü 2027'de olmayan kullanıcıda durur. Aynı RecId, kod, parola; 285 yetki, 1.051 ekran düzeni satırı.
- **Doğrulama:** `kontrol.py`: 2027'deki 20 kullanıcı + Rol-Depo, yetki ve ekran düzeni sayıları ile parolalar 2026 ile aynı. Girişi denenmedi.
- **Bulgu:** 11 (Dep-1 Hüseyin YILMAZ) bölüm 9'da taşınmıştı, şimdi 2027'de yok; kullanıcı ya da başka biri silmiş. Geri eklenmedi, 55 (Dep-6) aynı adla duruyor.
- **Bulgu:** SentezCore2026 ilk denemede OFFLINE'dı (06:12'de tam yedek, 07:39'da SSMS işlemi), ikinci denemede ONLINE. Aktarım betikleri 2026 açıkken çalışır. Kalan taşımalar 2026 kapatılmadan bitmeli.
- **Commit:** sentezservis `0b53b1f`
