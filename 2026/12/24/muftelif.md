# muftelif — 2026-12-24

## Bağlam
SentezPlaning yıkama planı: Asiye Hanım'ın 23 Aralık cevapları geldi (`Yıkama Planı Güncellemeleri hk. (2).eml`), yazılı onay alındı.
Hedef: kapsam dışı işaretlenenler hariç bütün maddeler yapılsın, **canlıya gönderilmesin**, önce yerelde denensin.
Dal: `feature/sentez-planing-gruplar` (taban `5da0a25`). Başlangıçta testler 410/410.

## Yapılanlar

### 1. Gruplar ve operasyon eşlemesi ekrandan tanımlanıyor
- **Neden:** "Şu işlem şu gruba girsin" her seferinde kod değişikliği istiyordu.
- **Ne yapıldı:**
  - Yeni ekran: Haftalık Kapasite → Parametreler → **Gruplar ve Operasyonlar**. Grup → satır (`WSH-*`) → ERP işlemi; kod kuralı (`5199*`), sprey öncesi/sonrası ayrı atama, tamir oranı, makine/kazan, kesim eşiği.
  - SQLite tabloları: `yikama_grup`, `islem_esleme`, `yikama_kazan`; `operasyon`a yeni kolonlar (`tamir_orani, adet_basi, makine, makine_saat, makine_vardiya, makine_gun`); meta `yikama.kesim-esik`, `yikama.tanim-surum`. Koddaki listeler yalnız ilk dolum.
  - Üç kapasite tipi: `kisi` (kadro), `makine` (makine × saat × vardiya × gün, satırda), `adet` (haftalık sınır; 0 ise kazan toplamı).
  - DYE ve WHITE ayrıldı (6.000 / 7.000 adet). Yeni satırlar: OZON, PRES SIKMA, SANTRİFÜJ SIKMA. Yıpratma → DESTROY, eskitme → BASIC GRINDING, 5199* → DESTROY, 5117 → LASER FOR POSITION, 5043/5044 → PERMANGANAT AĞARTMA. O/L toplamına ATTACH BUTTON ve TIE FRONT eklendi.
  - Kurutma/ozon/sıkma süresi adet başı (kazan doluluğuna bölünmez). Kurutma ve 2ND WET × 1,4 tamir.
  - Kesim %95'e ulaşınca yük kesilen adetten, öncesinde sipariş + kesim fazlasından.
  - Canlı kurulum göçü: `OperasyonStore.SablonGoc5` (meta `operasyon.sablon-2026-12-24`); elle girilen ad/SMV/sınır korunur, ortak DYE & WHITE kadrosu DYE'a geçer.
- **Dosyalar:** `api/Sentez/Planning/{YikamaTanim,YikamaOzetKurucu,TanimDogrulama}.cs` (yeni), `PlanningService.cs`, `PlanningSql.cs`, `SablonGrup.cs`, `OperasyonKatalog.cs`, `YikamaOzetEsleme.cs`, `api/Storage/{OperasyonRepository,PlaningDb}.cs`, `web/src/components/planning/{TanimPanel,YikamaOzetTablo,YikamaKadroPanel}.tsx`
- **Uçlar:** `GET/PUT /api/sentez/planning/tanim` (403 yetki, 400 hatalı değer, 409 çakışma), `GET .../tanim/islemler`
- **Commit:** `f669dcb`

### 2. Excel'ler
- `Weekly Capacity`: boş gelen kısıt, SMV, kişi, kapasite, makine, vardiya kolonları doldu; Max Loading, Operators ve Machine Requirement eklendi; dizilim şablonla aynı.
- `Data`: GENEL TOPLAM satırı TOPLAM kolonunda da formüllü. `Style-Operasyon-Data`: haftalık plan adetleri + genel toplam (filtre toplamı kapsamaz).

### 3. Eski haftalık operasyon parametresi kaldırıldı
- `OperasyonGoc`, `OperasyonKapasite`, `OperasyonDogrulama`, `SablonKapasite`, `operasyon/param` ve `operasyon/goc` uçları. `operasyon_param` tablosu ve verisi **duruyor**, okunmuyor.
- **Commit:** `7e9b21e` (README'ye "Gruplar ve operasyonlar" bölümü de burada)

### 4. İnceleme düzeltmeleri
- Sentez'de `InUse = 0` ama rota/etütte geçen 35 işlem ekranda yoktu; yükün 4.240 saati (PP SPONGE, rodeo) bunlardaydı. Şimdi "Sentez'de kullanım dışı" etiketiyle görünüyor.
- Karma satırda bütün satır kazan doluluğuna bölünüyordu: TACKING'e tek ıslak işlem almak tacking yükünü siliyordu. Artık yalnız kazan başı pay bölünür (`YukHesap.KazanPayi`).
- Adet alanına "6.000" yazınca 6 kaydediliyordu.
- Listede olmayan ama elle atanan hafta Weekly Capacity'den düşüyordu.
- `index.html` tarayıcı önbelleğinde kalıyordu; yeni API ile eski ekran çöküyordu. `Cache-Control: no-cache` + olmayan `/api` yolu 404 (`api/Program.cs`).
- Satır değiştirince önceki panel ekranda kalıyordu: iki kardeş bileşende aynı React `key`.
- **Commit:** `6fb7840`

## Doğrulama
- Testler 390/390 (eski parametre testleri silindi, yenileri eklendi).
- Yerel veriyle (258 order, 10 hafta) önce davranış değiştirmeden yeniden yazım ölçüldü: 0 fark. Sonra yeni kurallar: 2ND WET 464,2 → 649,9 (× 1,4), DRYING 27,8 → 2.785,7 sa (en yoğun hafta 448,9 / 1.008), DYE en yüksek %117, Touch Up Laser %121, PP Spray %155.
- Tarayıcıda: yeni grup + satır açma, işlem atama, kaydetme, 409/400, 39 satır/grubun tek tek açılması.

## Yerelde çalıştırma
```bash
cd SentezPlaning/api && dotnet run        # http://localhost:5299
cd SentezPlaning/web && npm run dev       # http://localhost:5280
```
Göç öncesi yerel DB yedeği: `SentezPlaning/api/data/sentez-planing.2026-12-24-oncesi.db`.
Tuzak: `api/wwwroot` içinde 18 Kasım'dan kalma eski derleme var; 5299'dan açılırsa eski ekran gelir, 5280 kullanılmalı.

## Kararlar
- Kurutma yalnız × 1,4 (şablondaki × 2 değil): rotalarda ikinci kurutma zaten ayrı satır, × 2 çift sayardı.
- 5066 MAKİNE SIKMA ıslakta kaldı. Yüzde, girilen sınıra göre; makine kapasitesi yanında gösterilir (WHITE 7.000 / makineler 2.340).
- Gri "bölüm TOPLAM" satırları kalktı. Haftalık Yük tablosu ERP bölümünü kullanır; yalnız elle atama bölümü değiştirir.
- Ekranı düzenleme yetkisi `Planing:TanimYetkilileri`; boşken giriş yapan herkes.

## Açık kalanlar / sonraki adım
- ~~Yerel deneme → onay → canlıya geçiş~~ → yapıldı, aşağıdaki §7.
- Müşteriye sorulacak: ekranı kim düzenleyecek; 5076 OZON (ISLAK) Sentez'de 0,15 (mailde 0,3); 5202 PRESS SIKMA hiçbir rotada yok; 5123 TOP ÇEVİRME 447 sa eşlenmemiş; PP SPONGE kadrosu 0; WHITE sınırı 7.000 ama makineler 2.340.
- Küçük, ertelendi: süresi "aynı yıkama" basamağından gelen kartlarda elle atama Haftalık Yük bölümünü değiştirmez.

## Ek: Asiye Hanım'ın 24.12 (09:16) cevabı — `Yıkama Planı Güncellemeleri hk. (3).eml`

Dört cevap (sarı zeminli) + ek `Yeni Sip List.xlsm`. Makro çalıştırılmadan openpyxl ile okundu.

### 1. DYE/WHITE saat kapasitesi makine saatiyle
- **Neden:** "7,25 molalar düşülmüş kişi saati; makine mola kullanmadığı için 7,5; belki 8, yıkama ile görüşüyoruz." 22.10'da 7,25 kararı verilmişti, bu cevap onu değiştiriyor.
- **Ne yapıldı:** `yikama_grup.makine_saat` (REAL, varsayılan 7,5; eski kurulumda açılışta kolon eklenir). Yalnız `adet` tipindeki grupta okunur; kişi grupları 7,25'te kalır. Ekran: Parametreler → Gruplar ve Operasyonlar → WSH-DYE → "Çalışma (saat/vardiya)".
- **Dokunulan:** `SablonGrup` (`MakineVardiyaSaat`, `Grup.VardiyaSaati`), `YikamaTanim.TanimGrup.MakineSaat`, `YikamaOzetKurucu`, `YikamaPlanExport`, `TanimDogrulama` (1-24), `OperasyonRepository`, `PlaningDb`, `planning.ts`, `TanimPanel`, `YikamaKadroPanel`, `YikamaOzetTablo`, README.
- **Sonuç:** DYE 391,5 → 405 sa/hafta (şablonun G55'i). Yük ve yüzdeler değişmedi (adetten geliyor); başka hiçbir satır oynamadı. 8 girilince 432.
- **Doğrulama:** 392/392 test, `tsc`/`eslint` temiz, gerçek DB kopyasıyla API + tarayıcı (8,5 kaydet → kadro ve özet 459).
- **Commit:** `75ea96d`

### 2. Kod gerektirmeyenler
- **Kurutma × 2:** "Reçetede adımlar ayrı ayrı varsa 2'ye gerek yok" dedi. Var: Sentez'de rota başına kurutma 1 kez 1.066, 2 kez 2.640, 3 kez 1.150 kart; ekteki dosyada da (607 reçete) çoğunlukla 2 ayrı adım. Program zaten yalnız × 1,4.
- **Excel satır 84-85 kayması:** "Sorun göremedim" dedi, ama kayma var. Formül `SUMIF(Data!$AU$10:$AU$647,"X",Data!BW$11:BW$647)`: işaret 10'dan, adet 11'den başlıyor. 13:23 haftası Cut of Hem 8,21 (doğrusu 39,76), Attach Front 27,02 (doğrusu 46,26). Doğrusu `$AU$11:$AU$647`. Program Excel formülü kullanmadığı için etkilenmez.
- **Yeni Sip List.xlsm:** `formulas orj` = yıkama reçeteleri (2016-2023), `fit template` = model bilgisi. Güncel değil; bilgiler Sentez'den alınacak, dosya programa bağlanmadı.

### Not
- Yerel API/web, bellek azalınca Claude Code tarafından kapatıldı; "Yerelde çalıştırma" komutlarıyla yeniden açılır.
- Açık sorular (yukarıdaki liste) bu mailde cevaplanmadı.

### 3. Kullanıcı kararı (11:24): açık sorular parametre kalsın, süreler Sentez'den
- **Yetki:** şimdilik giriş yapan herkes düzenler (`Planing:TanimYetkilileri` boş). Kısıtlama isteği müşteriden gelirse listeye Sentez kullanıcı kodu yazılır.
- **5076, 5202, 5123, PP SPONGE kadrosu, WHITE sınırı, pres/santrifüj makine sayısı:** müşteriye sorulmayacak, kendileri ekrandan girecek. Kod değişmedi; hepsi zaten parametreydi.
- **Doğrulama (DB kopyası, API):** WHITE sınırı 7.000 → 2.340: en yoğun hafta %49 → %146,5. Santrifüj 1 → 3 makine: %33,2 → %11,1. PP SPONGE 0 → 4 normal kişi: %330,6. 5123 → DESTROY: 239,4 → 686,8 sa, eşlenmeyen 452,8 → 5,5; toplam yük aynı.
- **Süre:** kodda sabit süre yok, yerel DB'de elle girilmiş SMV de yok. Sentez'deki bugünkü değerler: 5075 0,2143 · 5076 0,15 · 5085 0,30 · 5123 10 · 5202 0,17 dk.
- **5123 TOP ÇEVİRME neden eşlenmiyor (11:31, Sentez salt okunur sorgu):** Sentez'de var (üstü 50 WASHING, 10 dk, 1 Nisan 2026'da açılmış) ve 11 rotada geçiyor, ama hepsinde `UD_IslemBolumu` boş. Bölüm bir rotada bile dolarsa program öğrenir (`IslemCte`). Bölüm "Islak İşlem" olursa süre kazan başı sayılıp 50/70/100'e bölünür; ekrandan elle atamada bölünmez, adet başı 10 dk kalır (447 sa). 10 dk'nın kazan mı adet başı mı olduğu müşteriye sorulacak.
- **Karar (11:36):** 5123 için özel kural/parametre konmayacak, müşteriye de sorulmayacak; grubu kendileri açıp işlemi ekrandan ekleyecek.

### 4. Müşteriye onay raporu (11:50)
- **İstek:** "bunlar değişti, onaylarsanız güncelleyeyim" diye mail metni.
- **Ne yapıldı:** `C:\Users\abdus\Downloads\Yikama-Plani-Guncelleme-Raporu.txt`. İçerik: 13 madde, eklenenler, rakam değişimi, kaldırılanlar, müşterinin gireceği değerler, kapsam dışı, Excel 84-85 düzeltmesi, onay. 5123 bilerek yazılmadı.
- **Ölçüm (258 sipariş, 10 hafta, eski sürüm → yeni):** DRYING 27,8 → 2.785,7 · 2ND WET 467,1 → 649,9 · DESTROY 736 → 239,4 · BASIC GRINDING 239,4 → 736 · O/L & ATTACH FRONT 94,8 → 216,6. Lazer, Touch Up, Tacking, PP aynı.
- **Canlı:** hâlâ 11 Aralık sürümü (`5da0a25`). Müşteri onayı + kullanıcının "kur" demesi beklenecek; kurulum tarifi `2026/12/10/muftelif.md` §6.

## Ek: Müşteri onayı ve canlı kurulum (15:50-16:00)

Müşteri onayladı: "Yapılanları güncelleyebilirsiniz. Hazır güncellerken adını da Yıkama Planı olarak değiştirin, Haftalık Kapasite yerine."

### 5. Ekran adı: Haftalık Kapasite → Yıkama Planı
- **Ne yapıldı:** menü (`web/src/i18n/{tr,en}.json`), sayfa başlığı ve sekme (`PlanningPage.tsx`), README. Adres `/haftalik-kapasite` aynı kaldı (yer imleri bozulmasın).
- **Çakışma:** menüde zaten "Yıkama Planı" vardı (`/yikama`, haftalık plan ile fiili yıkama çıkışı). İki aynı ad olmasın diye onun menü adı **"Yıkama Plan-Fiili"** yapıldı. Bu, müşterinin istemediği tek ek değişiklik; geri almak için `nav.yikama`.
- **Bulgu:** `/yikama` ekranı canlıda boş. `orders` tablosunda `yikama_bitis`, `kesim_bitis`, `sonislem_bitis` 797 kaydın hiçbirinde dolu değil (kurulumdan önceki DB'de de böyleydi); Kesim ve Finish ekranları da aynı alanlara dayanıyor. Kod değişmedi.
- **Commit:** `d66affb`

### 6. Kurulum öncesi deneme (canlı DB kopyasıyla)
- Canlı DB'nin kopyası alındı; eski paket (`5da0a25`) ve yeni paket yan yana çalıştırıldı (5301 / 5302, `Planing__SqlitePath` ile ayrı kopya, `Planing__ResmiTatil__Enabled=false`). Kopyalar iş bitince silindi.
- Göç: `Operasyon katalogu 2026-12-24 tanimina gecirildi: 26 satir`, tanım sürümü 1. Kadrolar korundu, `WSH-DYE & WHITE` kadrosu (6) DYE'a geçti.
- 417 order, 12 hafta, eski → yeni (saat): DRYING 43,9 → 4.676,3 (en yoğun hafta %72,8) · 2ND WET 855,7 → 1.191,1 · DESTROY 1.321,6 → 786,3 · BASIC GRINDING 734,3 → 1.321,6 · LASER 1.447,8 → 1.395,8 (5199 → DESTROY, 52 sa) · O/L & ATTACH FRONT 463,8 → 741 · OZON 94 · SANTRİFÜJ 392,2 (%50,6) · DYE en yüksek %111,7 · WHITE %101,7. Touch Up, Tacking, PP aynı.
- Testler 392/392, `tsc` temiz.

### 7. IIS kurulumu — 192.168.3.228:90 (`planing`)
- **Paket:** `.\Deploy-IIS.ps1` → `X:\Gitlab\fredericTr\SentezPlaning-paket-2026-12-24-d66affb.zip` (8,7 MB) → sunucuda `C:\Deploy\SentezPlaning-d66affb`.
- **Adımlar:** `2026/12/10/muftelif.md` §6 ile aynı; eklenen güvenlikler: `web.config` hash'i farklıysa dur, son 3 dakikada istek varsa dur, yedekteki DB hash'i canlıyla aynı değilse dur, havuz `finally` içinde yeniden başlar.
- **Yedek:** `C:\Deploy\SentezPlaning-yedek-20261224-1557` (DB dahil, kurulumdan önceki hali).
- **Kapalı kalma:** 3 sn.
- **Doğrulama:** 12 uç 200; `yikama-ozet`, `yikama-kadro`, `tanim`, `weeks` denemedeki sonuçla birebir aynı; dışarıdan yeni paket `index-QBpf43hv.js`, `Cache-Control: no-cache`. Canlıda kullanıcıyla giriş yapılıp ekran gezilmedi, giriş sayfası açıldı; ekran aynı paketle yerelde görüldü.
- **Geri dönüş:** havuzu durdur, yedeği `C:\inetpub\Planing`'e geri kopyala (`data` dahil), havuzu başlat. Yalnız program geri alınırsa göç görmüş DB eski sürümle denenmedi.

### Açık kalanlar
- Müşterinin gireceği: pres/santrifüj makine sayısı (şu an 1/1), WHITE sınırı (7.000; makineler 2.340). PP SPONGE kadrosu canlıda zaten 19, rapordaki "şu an 0" yalnız yerel veri içindi.
- Eşlenmeyen 5 işlem (25,7 sa): 5222-1, 5179, 5180, 5082, 189. Ekrandan atanabilir.
- Dal `feature/sentez-planing-gruplar` henüz `main`'e alınmadı; canlı bu daldan kuruldu.
- Kesim / Finish / Yıkama Plan-Fiili ekranlarının bitiş tarihleri neden boş, bakılmadı.

## Ek: Asiye Hanım'ın 17:48 maili — `Yıkama Planı Güncellemeleri hk. (4).eml` (20:30-20:50)

İki şikâyet: "Data sayfasına plan gelmiyor" ve "Oran kapasite/yük değil yük/kapasite olmalı, bazıları ters hesaplanmış" (ekran görüntüsünde satır etiketleri işaretli). "Bakmaya devam ediyorum" diyor, yani devamı gelebilir.

### 8. Oran: hesap doğru, etiket yanıltıyordu
- **Ölçüm:** canlı `yikama-ozet`te 192 yüzdenin 192'si yük ÷ kapasite (tek fonksiyon: `YikamaOzetKurucu.Yuzde`). Yazı DYE/WHITE'ta "yük / kapasite (adet) / yük %", diğerlerinde "kapasite / yük %" idi.
- **Ne yapıldı:** `YikamaOzetTablo.tsx`: etiket hücredeki satırlarla aynı sırada, alt alta: `yük (adet)` / `kapasite (adet|saat)` / `yük / kapasite %`. "Excel'e aktar"daki `yük %` satırı da aynı ada geçti (`PlanningExport.cs`). Sayılar değişmedi.

### 9. Data sayfası: plan dosyada var, toplamlar boş görünüyordu
- **Ölçüm:** canlıdan inen iki dosyada 308/308 satırda haftalık adet var (Plan çıktısı AH-AS, Data Excel BM-BX), hafta toplamları Orders sayfasıyla aynı (200.755). Ama 334 toplam formülünün (13 + 321) hiçbirinde kayıtlı değer yoktu: ClosedXML formülü hesaplamadan yazıyor, Excel Korumalı Görünüm'de hesap yapmıyor → toplamlar boş/0.
- IIS kaydı: aynı kullanıcı 17:37'de Sentez'den çekmiş, 17:38-17:39'da üç Excel'i de yeni sürümden indirmiş; yani eski dosya değil.
- **Ne yapıldı:** `CiktiVeri.Kaydet` (`EvaluateFormulasBeforeSaving`) ve Data'nın sol üstüne (A6, dondurulmuş alan) "HAFTALIK PLAN ADETLERİ → BM - BY kolonları (tıklayın)" bağlantısı (`CiktiVeri.PlanLinkiYaz`).
- **Kesin değil:** müşterinin tam neyi göremediği mailde yazmıyor; cevapta ekran görüntüsü istenecek. Bu makinede Excel COM ile açılmadı (0x80080005), Korumalı Görünüm gözle denenmedi; dosyada değerlerin yazılı olduğu XML'den doğrulandı.

### 10. Doğrulama ve durum
- 4 yeni test önce düştü sonra geçti; toplam 396/396, `tsc`/`eslint` temiz. `ArayuzSozlukTests`te bir test satır sonuna (CRLF/LF) bağlıydı, bağımsız yapıldı.
- Canlı DB kopyasıyla yeni paket: iki Data dosyasında yalnız A6 (ve üretim saati) değişti, özet satırları ve `weeks` canlıyla birebir aynı.
- **Commit:** `a3a6fd9`. **Paket:** `X:\Gitlab\fredericTr\SentezPlaning-paket-2026-12-24-a3a6fd9.zip`.
- **Canlıya kuruldu (20:48, kullanıcı "kur" dedi):** adımlar §7 ile aynı, DB göçü yok. Kapalı kalma 3 sn. Yedek: `C:\Deploy\SentezPlaning-yedek-20261224-2048` (DB dahil).
- **Canlı doğrulama:** yeni paket `index-DpylyAu4.js`; iki Data dosyasında 334 toplam formülünün hepsinde değer var, genel toplam 200.755, A6 bağlantısı yerinde. Müşteriye cevap metni verildi, gönderilmesi kullanıcıda.
