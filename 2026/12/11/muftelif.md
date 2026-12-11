# muftelif — 2026-12-11

## Bağlam
Dün (2026-12-10) SentezPlaning'e Style-Operasyon-SMV "Data Excel"i eklendi ve IIS'e
(192.168.3.228:90, site/pool `planing`) kuruldu (`6477965`). Planlama bugün:
"Data Excel'ine model üzerindeki Marka adı ve Group Name gelecek."

## Yapılanlar

### 1. Data Excel'e Marka + Group Name
- **Neden:** Planlama master data'yı marka/grup bazında filtrelemek istiyor.
- **Kaynak alanlar (ERP):**
  - Marka: `Erp_Inventory.MarkId -> Erp_Mark.MarkName`. SentezSelvedge'de
    (`SentezSelvedge/api/Sentez/SentezSql.cs`) canlıda çalışan yol. `UD_Mark`
    KULLANILMADI: çoğu modelde boş (UretimPlanService yorumu).
  - Group Name: `Erp_Inventory.GroupId -> Erp_InventoryGroup.GroupName`.
- **Kart çözümü:** süre sorgularıyla aynı `KartCte` kuralı (tam kod, yoksa rotalı
  varyant). Böylece marka, SMV'si okunan kartın kendisinden gelir.
- **Yerleşim:** E=BRAND, F=GROUP NAME. Şablonda bu iki kolon boştu (WSH bloğu G'den
  başlıyor). Şablon kolonlarının yeri değişmesin diye buraya yazıldı.
- **Dokunulan dosyalar:**
  - `SentezPlaning/api/Sentez/Planning/PlanningSql.cs`: yeni `ModelBilgiKod` (@kodlar).
  - `SentezPlaning/api/Sentez/Planning/StyleDataVeri.cs`:
    - `StyleModelBilgi(Marka, GrupAdi)` eklendi.
    - `StyleDataSatiri` alanlarına `Marka` ve `GrupAdi` eklendi.
    - `Kur(...)` metoduna opsiyonel `model` sözlüğü eklendi.
  - `SentezPlaning/api/Sentez/Planning/StyleDataExport.cs`: E/F başlık ve değerleri, kolon genişlikleri 16/22.
  - `SentezPlaning/api/Sentez/Planning/PlanningService.cs`:
    - `StyleModelBilgileriAsync` eklendi.
    - `StyleDataExcelAsync` bunu çağırıp sonucu `Kur`a veriyor.
  - `SentezPlaning/tests/SentezPlaning.Tests/StyleDataVeriTests.cs`:
    - +1 test: E/F hücreleri ve G'deki ilk WSH sütunu.
    - Markası olmayan style satırı düşmüyor; hücre boş kalıyor.
- **Komutlar:**
  ```bash
  dotnet test SentezPlaning/tests/SentezPlaning.Tests   # 378/378
  ```
- **Sonuç / doğrulama:** Testler yeşil. Canlı SQL denenemedi: 192.168.1.22:1433 ve
  192.168.3.228:5985'e erişim yok (VPN/ağ kapalı).
- **Commit:** `1fcc130`: feat(sentez-planing/yikama): Data Excel'e modelin markasi (Erp_Mark) ve Group Name'i

### 2. Fermuarlı modelde "Zip fly"
- **İstek:** "Modelin altındaki aksesuar kartındaki ürünlerin gruplarında Fermuar olan varsa Zip fly yazacak."
- **Şablonda ne var (v85 Data sayfası):**
  - Fermuarlı style'ların 267 satırının hepsinde üç hücrede "X" yerine "Zip fly" yazıyor.
  - Bu hücreler G (MFG-BUTTON HOLE), AV (WSH- ATTACH FRONT) ve BB (FIN-ATTACH FLY BUTTON).
  - Bizim Data sayfasında bunlardan yalnız **WSH- ATTACH FRONT** var. Oraya yazıldı.
  - Hücreye, style'da bu işlem olmasa da yazılıyor.
- **SQL (`ModelBilgiKod` içinde `ZipFly`):**
  - `EXISTS Erp_RecipeItem ri` koşulu: `ri.OwnerInventoryId = kart`.
  - Birleşim: `Erp_Inventory a ON a.RecId = ri.InventoryId`, sonra `Erp_InventoryGroup ag ON ag.RecId = a.GroupId`.
  - Eşleşme: `UPPER(ag.GroupName) LIKE N'%FERMUAR%'`. Collation Turkish_CS_AS büyük/küçük harf duyarlı.
  - IsDeleted filtresi YOK: depodaki diğer RecipeItem sorgularında da yok, kolon doğrulanamadı.
- **Kod:**
  - `StyleModelBilgi` ve `StyleDataSatiri` kayıtlarına `ZipFly` eklendi.
  - `StyleDataExport` içine `ZipFlySatiri` ve `ZipFlyMetni` sabitleri eklendi; açıklama satırı 5'e not düşüldü.
  - Test eklendi: fermuarlı modelde "Zip fly" yazılıyor, fermuarsızda hücre boş kalıyor.
- **Sonuç:** 379/379 test geçti. Canlı SQL denenemedi (ağ kapalı).
- **Commit:** `57427f5`: feat(sentez-planing/yikama): Data Excel'de fermuarli modelde "Zip fly"

### 3. Canlı SQL kontrolü + IsDeleted filtresi
- Ağ geldi (13:40).
- `Erp_RecipeItem`'da `IsDeleted` ve `InUse` kolonları VAR.
- Fermuar grubunda 10.687 reçete satırı ve 3.817 model var; hepsi `IsDeleted=0`, `InUse=1`.
- Yine de `ISNULL(ri.IsDeleted,0)=0` filtresi eklendi.
- **Commit:** `6febdc4`: fix(sentez-planing/yikama): Zip fly sorgusunda silinmis recete satiri sayilmaz (379/379)

### 4. IIS kurulumu: 192.168.3.228:90 (`planing`)
- Paket: `X:\Gitlab\fredericTr\SentezPlaning-paket-2026-12-11-6febdc4.zip`.
  - `Deploy-IIS.ps1 -SkipWebBuild` ile üretildi; web dünden beri değişmedi.
  - Eski paketler silindi.
- Kurulum dünkü tarifle yapıldı (`2026/12/10/muftelif.md` §6): WinRM, `Copy-Item -ToSession`, Stop, yedek, robocopy `/MIR` (exit 3 = normal), Start.
- Yedek: `C:\Deploy\SentezPlaning-yedek-20261211-1343`.
- DLL 13:43:08; havuz Started; DB 630.784 bayt (dokunulmadı).
- **Doğrulama:**
  - Token sunucuda, sunucunun Jwt anahtarıyla üretildi (10 dk).
  - `/` 200. `operasyon/style/data-excel` 200 (199.531 bayt).
  - Excel `C:\Deploy\data-check.xlsx` olarak sunucuya da kaydedildi.
  - Başlık A–G: Style, FIT, WASH, New--C/O, BRAND, GROUP NAME, WSH-DYE. Şablon bloğu G'de kaldı.
  - 303 satır.
  - Marka: CITIZENS OF HUMANITY 175, AGOLDE 125.
    - Boş 3: `2361-1664`, `2361-3090`, `2361B-3090`. Bu kartlarda ERP'de MarkId yok.
  - Grup: Pantolon 229, Şort 53, Gömlek 15, Ceket 4, Etek 2. Boş yok.
  - WSH- ATTACH FRONT: Zip fly 155, X 12, boş 136.

### 5. Yıkama özeti: tek satırı toplayan TOPLAM satırları kaldırıldı
- **İstek:** "Yıkama özeti operasyon × hafta'da tek satırlarda toplamlarını kaldıralım."
  - Soruldu, seçilen anlam: tek üyeli toplam satırları.
  - Operasyon satırlarındaki Toplam sütunu DEĞİL.
- **Önce:**
  - WSH-PP SPRAY üç kez aynı sayıyla görünüyordu: satır, sarı grup toplamı, "PP Sürme — TOPLAM".
  - WSH-POTASSIUM'un da tek üyeli grup toplamı vardı.
- **Kural:**
  1. Tek üyeli kapasite grubu (`SablonGrup.Gruplar` içinde `Uyeler.Count==1`) için ayrı satır yok.
     - Kadro, müsait saat, günlük saat, kapasite ve yük % operasyon satırına `with` ile taşınır.
     - Satıra `TekUyeliGrup=true` yazılır.
     - Bu yüzden `YikamaOzetSatirDto` class'tan record'a çevrildi.
  2. Tek satırlı bölüm (bugün yalnız PP Sürme) için "— TOPLAM" satırı eklenmez.
     - Satırın grup kapasitesi yoksa bölüm (parametre) kapasitesi satıra taşınır.
     - PP SPRAY'de kadro kapasitesi kalır; PP bölüm parametre kapasitesi ekranda artık yok.
- **Çıktılar:**
  - `PlanningExport` (Yıkama Özet sayfası): kapasite/yük % alt satırları, kapasitesi olan tek satırda da yazılır.
  - `YikamaPlanExport` "KAPASİTE GRUPLARI": `GrupToplam || TekUyeliGrup`. 8 grup aynen duruyor.
  - Ekran (`YikamaOzetTablo.tsx`): alt satırın koşulu `kapasiteSaat.length > 0`.
- **Doğrulama:**
  - Yerel API canlı DB'ye bağlandı (258 order, 10 hafta).
  - POTASSIUM ve PP SPRAY tek satır geldi (tek-grup, kişi 6, 270 sa).
  - "PP Sürme — TOPLAM" yok. Plan çıktısında 8 kapasite grubu var.
  - Testler 379/379; tsc temiz.
  - Servis DB'ye bağlı olduğu için bu kural birim testle kapsanmıyor.
- **Gruplama açıklaması (kullanıcı sordu):** iki seviye var.
  - **Bölüm** (gri): 7 kapasite bölümü (`YikamaOzetEsleme.Satirlar.Bolum`). Kapasite Parametreler'den gelir.
  - **Şablon kapasite grubu** (sarı): v85 Weekly Capacity satır 53–87 (`SablonGrup.Gruplar`). Kapasite Yıkama Kadrosu'ndan gelir.
  - ERP işlemi bir WSH satırına önce adıyla, sonra bölümüyle eşlenir (`YikamaOzetEsleme.Esle`).
- **Commit:** `ca60f2f`
- **Paket:** `X:\Gitlab\fredericTr\SentezPlaning-paket-2026-12-11-ca60f2f.zip`.
  - Tam build (web dahil), bundle `index-zUeQlO91.js`.
  - Henüz sunucuya kurulmadı.

### 6. `ca60f2f` IIS'e kuruldu + key ağacı
- **Kurulum:** dünkü tarifle yapıldı.
  - Yedek: `C:\Deploy\SentezPlaning-yedek-20261211-1358`.
  - DLL 13:57:34; havuz Started; DB 630.784 bayt.
  - `/` 200, bundle `index-zUeQlO91.js`.
  - `yikama-ozet`: 35 satır, 11 hafta.
    - WSH-POTASSIUM ve WSH-PP SPRAY `tekUyeliGrup=true`.
    - "PP Sürme — TOPLAM" yok.
- **Key ağacı:** kullanıcı "hangi key'in altında hangi key'ler var" diye sordu.
  - Canlı `yikama-ozet.operasyonlar` verisinden çıkarıldı.
  - Hiyerarşi: Bölüm → Grup → WSH → ERP işlemi.
  - Dosya: `X:\Gitlab\fredericTr\Yikama-Key-Agaci-2026-12-11.md`.
  - Dikkat çekenler:
    - 5221-x KİRLETME işlemlerinin bölümü boş, ama PP SPRAY'e düşüyor.
    - 5030 KILÇIK SÖKME'nin bölümü Islak İşlem, ama REMOVE TACKING'e düşüyor.
    - Eşlenmeyen işlemler: 189 FIRIN ve 5082 LOKAL TINT (ikisi de 0 sa).

### 7. Planlama maili: sürme eşlemesi, Data kolonları, 5117
- **Sürme işlemleri:** Listelenen 29 işlemin hepsi zaten WSH-PP SPRAY'e düşüyor. Yeni açılacaklar da üç kuralla otomatik gelir:
  1. Adında SÜRME geçiyorsa PP SPRAY'e düşer.
  2. Adında KİRLETME ya da YOĞUNLUK geçiyorsa PP SPRAY'e düşer.
  3. Adı tutmasa da rotada `UD_IslemBolumu = PP Sürme` ise PP SPRAY'e düşer.
  - İstisna: adında LAZER geçen işlem önce WSH-LASER'a düşer, çünkü o kural daha önce bakılıyor.
  - Testlerle sabitlendi (`Surme_ve_kirletme_islemleri_PP_SPRAY_e_duser`).
- **Data sayfası yeni yerleşim:**
  - E=CUSTOMER (AGO/COH), F=BRAND, G=PRODUCT GROUP, H=FLY. WSH bloğu I'dan başlıyor (`SablonIlkKolon=9`).
  - CUSTOMER: markada AGOLDE geçiyorsa AGO, CITIZENS geçiyorsa COH. Marka boşsa kod 'A' ile başlıyorsa AGO, değilse COH. Tanınmayan marka olduğu gibi yazılır.
  - FLY: ZipFly ise "Zip fly". Değilse grup Pantolon/Şort/Etek/Tulum/Bermuda ise "Button fly". Diğerlerinde boş.
  - ATTACH FRONT hücresindeki "Zip fly" kaldırıldı, hücre yeniden X.
- **5117 → WSH-LASER FOR POSITION:**
  - `YikamaOzetEsleme.KodEsleme` (koda göre istisna) eklendi.
  - `Esle(..., processCode)` opsiyonel parametresi eklendi.
  - Kodu ileten yerler: ErpOperasyon.ProcessCode, StyleErpIslemleri, yük hesabı.
  - 5199-x LAZER YIPRATMA WSH-LASER'da kaldı.
- **Doğrulama (yerel API, canlı DB, 258 order):**
  - 5117: LASER FOR POSITION 6,9 sa + LASER 797,3 sa = 804,2 sa (eski LASER toplamı, kayıp yok).
  - Data: 208 satır. COH 112, AGO 96.
  - Pantolon: Zip 112, Button 78. Şort: Button 8, Zip 1. Etek: Zip 1. Gömlek: boş 6, Zip 1 (fermuarlı gömlek). Ceket: boş 1.
  - 396/396 test.
- **Commit:** `f53df99`
- **Paket:** `X:\Gitlab\fredericTr\SentezPlaning-paket-2026-12-11-f53df99.zip` (web değişmedi, -SkipWebBuild).
- **IIS kurulumu (14:12):**
  - Yedek: `C:\Deploy\SentezPlaning-yedek-20261211-1412`.
  - DLL 14:10:34; havuz Started; DB 630.784 bayt.
  - `/` 200, bundle `index-zUeQlO91.js`.
- **Sunucuda doğrulama (canlı liste):**
  - 5117 → LASER FOR POSITION 7 sa. LASER 1.507,3 sa. Lazer TOPLAM 1.514,4 sa.
  - Data Excel 200 (202.565 bayt), 303 satır. A–H başlıkları doğru, WSH bloğu I'dan başlıyor.
  - Müşteri: COH 178, AGO 125.
  - Fly: Pantolon Zip 135 / Button 94; Şort Button 35 / Zip 18; Etek Zip 2; Gömlek ve Ceket boş (15 ve 4).

### 8. Data Excel: "WSH-PP SPRAY" başlığı "PP SPRAY" oldu
- **İstek:** Planlama: "Başlıklarda WSH-PP SPRAY yerine PP SPRAY olacak."
- **Ne değişti:** Yalnız Excel'de görünen ad değişti (`StyleDataExport.BaslikAdlari` + `Baslik()`). Değişen yerler:
  - şablon bloğunun başlığı,
  - ERP bloğunun 8. satırı.
- **Ne değişmedi:** İç etiket `WSH-PP SPRAY` aynı kaldı (katalog, kadro ve SMV anahtarı). Şablon v85 de WSH-PP SPRAY yazıyor.
- **Test:** +1 test, toplam 397/397.
- **Commit:** `e4cf628`
- **Kurulum:**
  - Yedek: `C:\Deploy\SentezPlaning-yedek-20261211-1422`.
  - DLL 14:22:34; havuz Started.
- **Doğrulama (sunucu Excel'i):**
  - Başlıkta "PP SPRAY" var.
  - ERP bloğunda 39 işlemin 8. satırı "PP SPRAY".
  - "WSH-PP SPRAY" hiçbir yerde kalmadı.

### 9. Kod kod kaynak dökümü (rota / etüt) — bilgi, kod değişikliği yok
- **İstek:** Kullanıcı "kod kod göster; şunun altında bu var, bu rotadan geliyor, bu etütten geliyor" dedi.
- **Kaynak:** sunucudaki `operasyon/style/erp` ucu (her satır = style × ERP işlemi, `kaynak` alanıyla).
- **Çıktı:** `X:\Gitlab\fredericTr\Yikama-Kod-Kaynak-2026-12-11.md`. Her WSH satırı için tablo: kod, ad, SS, rotadan gelen style sayısı, etütten gelen style sayısı, dk aralığı, bölüm.
- **Gözlemler:**
  - Islak işlemler, lazer, zımpara, eskitme ve kılçık sökme rotadan geliyor.
  - 52xx sürme/kirletme, 5100-x tutturma, 5354-1, 5401-1, 5402-1 ve 53xx kılçık detayları etütten geliyor.
  - Kılçık 50xx işlemleri ikisinden de geliyor (rota+etüt). Aynı style'da işlem iki tarafta varsa rotadaki sayılıyor.
  - **5063 YIPRATMALARI HAVA İLE AÇMA** şu an BASIC GRINDING'e düşüyor. Şablondaki boş **WSH-OPEN GRINDING W/AIR** satırının karşılığı olabilir; planlamaya sorulacak.

### 10. PP SPONGE satırı: 52xx sürme serisi, ayrı kadro
- **İstek:** Planlama, etütten gelen 52xx sürme/kirletme listesi için şunu dedi: "bunlar PP SPONGE olacak, ayrı bir yerde görünecek".
  - Kapasite soruldu, cevap: **ayrı kadro**.
- **Kural (`YikamaOzetEsleme.PpSponge`):**
  - Kodu `52` ile başlayan VE adında SÜRME, KİRLETME ya da YOĞUNLUK geçen işlem → `WSH-PP SPONGE`.
  - Bu kontrol KİRLETME ve LAZER kurallarından önce yapılıyor.
  - Kapsananlar: 5201-xx…5205-xx katalog kodları ve 5206…5221.
  - Hariç: 5200 ESKİTME (→ DESTROY) ve 5293-1 TORBA KAPAMA.
  - Klasik PP PP SPRAY'de kalıyor: 5049, 5051, 5052, 5104, 5107–5109, 5096, 5098, 5135.
  - 59xx "PP Sürme Ön" gibi yeni genel kodlar da PP SPRAY'e düşüyor.
- **Yeni satır:**
  - `Satirlar` içine `new(85, "WSH-PP SPONGE", BolumPP)` eklendi.
  - `SablonGrup` içine tek üyeli grup eklendi: varsayılan **0 kişi**, normal mesai. Gerçek sayı Yıkama Kadrosu'ndan girilecek.
  - PP Sürme bölümünde artık 2 satır var, bu yüzden "PP Sürme — TOPLAM" yeniden görünüyor (tek satır kuralı gereği).
- **Katalog:**
  - `OperasyonStore.SablonGoc4` (meta `operasyon.sablon-2026-12-11`): katalogda olmayan tohum satırlarını bir kez ekliyor.
  - `TOHUM_OPERASYON_SAYISI` 22 → 23 (`ArayuzSozlukTests` bu sayıyı nöbette tutuyor).
- **Excel:** Data başlığı "PP SPONGE" (`BaslikAdlari`).
- **Test:** 406/406. Eşleme tablosu testi eklendi; 52xx sürme ve hariç tutulanlar ayrı ayrı sınanıyor.
- **Commit:** `2e8ead0`
- **Kurulum:**
  - Tam build, bundle `index-DQ1ksmbu.js`.
  - Yedek: `C:\Deploy\SentezPlaning-yedek-20261211-1440`.
- **Sunucuda doğrulama:**
  - PP SPRAY 2.792,1 + PP SPONGE 7.287,9 = 10.080 sa. Önceki PP SPRAY 10.080,1 sa, yani kayıp yok.
  - PP SPONGE'a 29 işlem düşüyor; planlamanın listesindeki 29 işlemle birebir aynı.
  - PP SPRAY'de 10 işlem var.
  - Eşlenmeyen yalnız FIRIN ve LOKAL TINT.

### 11. Yıkama Özeti kartı yukarı alındı
- **İstek:** "Yıkama Özeti'ni bir üste alabilir misin?"
- **Ne yapıldı:** `web/src/pages/PlanningPage.tsx` içinde "Yıkama Özeti (Operasyon × Hafta)" kartı, "Haftalık Yük (Kapasite Kullanımı)" kartının üstüne taşındı. Yalnız kartların sırası değişti.
- **Kontrol:** tsc temiz.
- **Commit:** `505cbf6`
- **Kurulum:**
  - Tam build, bundle `index-Cgwg6iD_.js`.
  - Yedek: `C:\Deploy\SentezPlaning-yedek-20261211-1448`.
  - Sunucu `/` 200 dönüyor ve yeni bundle'ı veriyor.

### 12. 5063 HAVA İLE AÇMA → WSH-OPEN GRINDING W/AIR
- **İstek:** Planlama: "BASIC GRINDING'den çıkarıp OPEN GRINDING W/AIR'e bağlaman lazım."
- **Kural:**
  - Eşleme ada göre: adında `HAVA ILE ACMA` ya da `HAVA ACMA` geçen işlem OPEN GRINDING W/AIR'e gider.
  - Bu kontrol YIPRATMA kuralından önce yapılıyor.
  - 59xx "Hava Açma" gibi yeni açılacak işlemler de aynı satıra düşer.
  - Satırın "boş kalır" yorumları güncellendi.
- **Test:** 410/410.
- **Commit:** `1e1cf71`
- **Kurulum:** yedek `C:\Deploy\SentezPlaning-yedek-20261211-1459`.
- **Sunucuda doğrulama:**
  - 5063 → OPEN GRINDING W/AIR, 7 sa.
  - Yıpratma satırları: DESTROY 1.349,7 · BASIC 752,6 · OPEN GRINDING 7 · Cut of Hem scissor 259,1.
  - Toplam 2.368,4 sa (TOTAL GRINDING = bölüm toplamı).

### 13. "YIKAMA ÇALIŞMA.xlsx" sistemden üretiliyor
- **İstek:** "YIKAMA ÇALIŞMA.xlsx'i çıkaracak şekilde yapabilir misin?" Dosya: `muftelif\YIKAMA ÇALIŞMA.xlsx`, metot mühendisliğinin elle tuttuğu etüt çalışması.
- **Dosyanın sayfaları:**
  - SÜRME OPERASYONLARI ORT. SMV
  - SÜRME PİVOT
  - SÜRME SMV (1.000 satır)
  - ESKİTME-YIPRATMA SMV
  - KILÇIK ÇAKMA-TEMZİLEME SMV
  - LAZER SMV
  - OPERASYONLAR
- **ERP ile karşılaştırma (canlı):**
  - SMV (H) = `Erp_InventoryWorkStudy.StandartTime1`. Dolu 701 satırın 662'sinde birebir aynı.
  - Kronometre STANDART ZAMAN (G), ETÜT TARİHİ, STATUS, REÇETE ve ANALİZ TARİHİ ERP'de YOK.
  - SENTEZ GİRİŞ = `InsertedAt`.
  - ERP'deki 52xx etütlerinin yarısından fazlası varsayılan değer taşıyor: 0,7546 → 905 kayıt, 0,75 → 390 kayıt.
- **Kullanıcı kararları:**
  - Veri ERP'den üretilecek; elle tutulan sütunlar boş kalacak.
  - Kapsam tüm etüt kayıtları; tarih filtresi var.
- **Kod:**
  - `YikamaCalisma.cs` (DB'siz): sayfa ayrımı (`SayfaOf`), `VarsayilanMi`, `Ortalamalar`, `PivotKur`, `KodSirasi`.
  - `YikamaCalismaExport.cs`: aynı sayfa ve sütun düzeni. Ek sütun "SMV KAYNAĞI" (Varsayılan satırlar turuncu).
  - `PlanningSql.CalismaEtutleri` (@from/@to, InsertedAt) ve `WashingIslemleri`.
  - `PlanningService.YikamaCalismaExcelAsync`.
  - `GET yikama-calisma-excel?from&to`: iki uç da dahil; to < from ise 400.
  - Ön yüz: "Yıkama Çalışma" butonu ve tarih aralığı penceresi.
  - `YikamaOzetEsleme.Normalize` artık internal.
- **Sayfa kuralı:**
  - SÜRME: 52xx sürme, kirletme, yoğunluk.
  - KILÇIK: kılçık, ip bağlama, tutturma (dosyada 5354-1 ve 5100-1 de bu sayfada).
  - ESKİTME-YIPRATMA: eskitme, yıpratma, hava ile açma, destroy.
  - LAZER: adında lazer geçenler (lazer yıpratma dahil).
- **Ortalama ve pivot:** varsayılan değerler sayılmıyor. Ölçülmüş kayıt yoksa "Belirlenmedi".
- **Test:** +24 test, toplam 433/433. tsc temiz; ESLint'in eski iki hatası değişmedi.
- **Doğrulama:**
  - Yerel API + canlı DB: 1,7 sn, 150 KB.
  - Sürme 2.476 kayıt (1.292 varsayılan / 1.184 ölçülmüş), eskitme-yıpratma 46, kılçık 197, lazer 15.
  - Ters tarih aralığı 400 dönüyor.
- **Ortalamalar dosyadakinden farklı:** sistem ERP'deki SMV'den hesaplıyor, dosya kronometre değerinden.
  - 5206-1: 0,9936 (sistem) / 0,9122 (dosya). 5207-1: 1,0617 / 0,947. 5212-1: 2,0874 / 1,3482.
  - Dosyadaki ortalama değerler (0,9122, 0,947 …) etüdü olmayan modellere de yazılmış. Bu kayıtlar ölçülmüşten ayırt edilemiyor.
- **Commit:** `9107261`
- **Kurulum:**
  - Bundle `index-DGIR-m30.js`.
  - Yedek: `C:\Deploy\SentezPlaning-yedek-20261211-1512`.
  - Sunucuda `yikama-calisma-excel` 200 dönüyor (150 KB).
- **Not:** `YIKAMA ÇALIŞMA.xlsx` repoya eklenmedi (kullanıcı verisi).

### 14. YIKAMA ÇALIŞMA planlamadan kaldırıldı → timecraft
- **Karar:** Kullanıcı "timecraft'a yapmamız lazım" dedi. Sorulduğunda "planlamadan kaldır" seçti.
- **Neden:** Etüt verisi (kronometre, status, reçete, tarihler) timecraft'ta. Bkz. `2026/12/11/timecraft.md`.
- **Komut:** `git revert --no-commit 9107261`; 9 dosya geri alındı, 707 satır silindi.
- **Test:** 410/410; tsc temiz.
- **Commit:** `5da0a25`
- **Kurulum:**
  - Yedek `C:\Deploy\SentezPlaning-yedek-20261211-1532`.
  - Bundle `index-Cgwg6iD_.js`, yani 505cbf6 ile aynı (buton yok).

## Kararlar
- Marka için `UD_Mark` değil `MarkId -> Erp_Mark` kullanıldı.
- Yeni kolonlar E/F'ye yazıldı; şablon kolonları kaydırılmadı.

## Açık kalanlar / sonraki adım
- PP SPONGE kadrosu girilmeli (şu an 0 kişi; yük % hesaplanmıyor).
- Lazer, Zımpara, Kılçık ve Yıpratma'da sarı grup bölümün tamamını kapsıyor. Bu yüzden grup toplamı ile bölüm toplamı aynı yükü tekrarlıyor (kapasite kaynakları farklı). Kaldırılsın mı, sorulacak.
- 3 style'ın kartında marka girilmemiş (`2361-1664`, `2361-3090`, `2361B-3090`). ERP'de doldurulmalı.
- Geri dönüş: `C:\Deploy\SentezPlaning-yedek-20261211-1343` → `C:\inetpub\Planing` (havuz durdurularak).
- LOKAL TINT / FIRIN / TOP ÇEVİRME hangi WSH satırına eşlenecek, planlamaya sorulacak (dünden).
