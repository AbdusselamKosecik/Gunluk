# muftelif — 2026-12-25

## Bağlam
SentezPlaning Yıkama Planı. Asiye Hanım'ın 24.12 22:03 maili (`Yıkama Planı Güncellemeleri hk. (5).eml`): oran etiketi ve Data sayfası düzelmiş ("doğruluğunu kontrol edeceğim"). Yeni tek istek, PP SPONGE örneğiyle: ekranda her haftada tekrarlanan kapasite kalksın, yerine Excel'deki eleman ihtiyacı satırı gelsin. "Neredeyse bitmiş olacak."
Canlıda `a3a6fd9` vardı (24.12 20:48).

## Yapılanlar

### 1. Ekranda haftalık eleman ihtiyacı
- **Neden:** kapasite (855) bütün haftalarda aynı ve soldaki "Mevcut Kapasite" kolonunda zaten var; Excel'deki "Weekly Operators Requirement" satırı ekranda yoktu.
- **Ne yapıldı:**
  - API: `YikamaOzetSatirDto.ElemanIhtiyaci` (hafta başına yük ÷ kişi başı haftalık saat; vardiyalı 43,5, normal ve karma 45). `YikamaOzetKurucu.Eleman`, yuvarlanmamış yükten; böylece en yüksek haftası sağdaki "Operatör" kolonuyla hep aynı.
  - Plan çıktısındaki satır da artık bu alanı yazıyor (önceden kendi hesaplıyordu), ekran ile Excel ayrışamaz.
  - Ekran (`YikamaOzetTablo.tsx`), satır altı: kişi grubunda `eleman ihtiyacı` + `yük / kapasite %`; DYE/WHITE'ta `yük (adet)` + `%`; makine satırlarında yalnız `%`. Yük var ama kapasite girilmemişse `—`.
- **Kapsam:** makine satırlarına (1ST/2ND WET, DRYING, OZON, SIKMA) haftalık makine ihtiyacı eklenmedi, istenmedi; Excel'de de yok. "Excel'e aktar" dosyası değişmedi.
- **Commit:** `6b0fda3`

### 2. Doğrulama
- 2 yeni test ve alan adı testi önce düştü, sonra geçti; toplam 398/398, `tsc`/`eslint` temiz.
- Canlı DB kopyasıyla yeni paket (5302): özet satırları yeni alan dışında canlıyla birebir; Plan çıktısı ve Excel'e aktar 0 hücre farkı; 9 kişi grubunda ekran = Excel satırı ve en yüksek hafta = Operatör kolonu. PP SPONGE: 17,9 · 26,6 · 19,6 · 24,9 · 19,1 · 9,8 · 9,5 · 6,1 · – · 0,2 · 1,2.
- Kopyalar silindi.

### 3. Durum
- **Paket:** `X:\Gitlab\fredericTr\SentezPlaning-paket-2026-12-25-6b0fda3.zip`. **Canlıya kuruldu (01:27, kullanıcı onayıyla):** adımlar `2026/12/24/muftelif.md` §7, DB göçü yok, kapalı kalma 3 sn. Yedek: `C:\Deploy\SentezPlaning-yedek-20261225-0127` (DB dahil).
- **Canlı doğrulama:** uçlar 200, 9 kişi grubunda ekran = Excel satırı, yeni arayüz paketi yayında. Kullanıcı hesabıyla giriş yapılıp ekran gezilmedi.

## Gözlem
- Müşteri Gruplar ve Operasyonlar ekranını kullanmaya başlamış: `WSH-CLOSE POCKET BAG` satırını açıp 5293-1 ve 5357-1'i atamış. `TERS ÇEVİRME` satırını da açmış (grup adı "5180", 2 vardiyalı kişi) ama 5179 ve 5180'i atamamış; yükleri (10,4 sa) hâlâ "Eşlenmeyen"de. Program hatası değil, cevapta hatırlatıldı.

## Açık kalanlar / sonraki adım
- Müşteriye cevap metni verildi, gönderilmesi kullanıcıda.
- `feature/sentez-planing-gruplar` hâlâ `main`'e alınmadı.

## Ek: Asiye Hanım'ın 09:33 maili — `Yıkama Planı Güncellemeleri hk. (6).eml` (12:20-12:40)

Eleman ihtiyacı düzenlemesi tamam ("Düzenleme olmuş"). Dört konu:
1. Yanlışlıkla eklenen satır/grup silinemiyor.
2. Var olan satır başka gruba eklenemiyor (cep torba kapama → O/L & ATTACH FRONT).
3. Kapasite çalışma takvimine göre hesaplansın; tatil haftasında vardiyalı ve normal çalışanın günü farklı olabiliyor.
4. Gruplar ve Operasyonlar yapısı dikimde de olsun, kısıtlı makinelerin yükü görülsün. "Olur mu?"

### 4. Silme ve gruba taşıma (1 ve 2)
- **Kök neden:** taşıma vardı ama satırın içindeki "Grup" listesinde gizliydi. Müşteri CEP TORBA KAPAMA grubuna hedef grubun adını (`WSH-TOTAL O/L & ATTACH FRONT`) yeni satır diye yazmış; ikinci, boş bir satır oluşmuş. Silme hiç yoktu, yalnız pasife alma vardı.
- **Ne yapıldı:**
  - Satır ve grupta **Sil** (iki adımlı onay). Yalnız ekrandan eklenenler silinir; programın kendi 26 satırı ve 13 grubu ad kuralının hedefi olduğu için silinmez (düğme kapalı, sunucu da 400 döner). Satır silinince atamaları kalkar, işlem otomatik kurala ya da Eşlenmeyen'e döner. Grup silinince içindeki satırlar "Grubu olmayanlar"a geçer, kadrosu silinir.
  - Grup ekranında **"Var olan bir satırı bu gruba taşı"** listesi. Aynı adlı satır başka gruptaysa "Bu gruba taşı" çıkar; başka bir grubun adı satır diye yazılırsa uyarır, eklemez.
  - `PUT tanim` artık tanımın tamamı: gelmeyen, ekrandan eklenmiş satır/grup silinir. Sürüm eskiyse hiçbir şey silinmez.
- **Dosyalar:** `TanimDogrulama`, `YikamaTanim` (`SablonSatirlar`/`SablonGruplar`), `OperasyonStore`, `OperasyonRepository`, `PlanningController`, `planning.ts`, `TanimPanel.tsx`.
- **Doğrulama:** 400/400 test (2 yeni, önce düştü), `tsc`/`eslint` temiz. Müşterinin DB kopyasında tarayıcıdan aynı iş yapıldı: WSH-CLOSE POCKET BAG → O/L grubuna, yanlış satır ve boş CEP TORBA KAPAMA grubu silindi, kaydedildi. Canlıyla karşılaştırma: başka hiçbir satır değişmedi, işlem toplamı 30.094,7 = 30.094,7.
- **Commit:** `39b0adf`. **Paket:** `X:\Gitlab\fredericTr\SentezPlaning-paket-2026-12-25-39b0adf.zip`. **Canlıya kuruldu (12:34, kullanıcı onayıyla):** kapalı kalma 3 sn, DB göçü yok. Yedek: `C:\Deploy\SentezPlaning-yedek-20261225-1234` (DB dahil). Doğrulama: yeni paket yayında, müşterinin tanımı aynen duruyor (sürüm 7, 29 satır, 15 grup), işlem toplamı aynı.
- Müşterinin canlı tanımına dokunulmadı; düzeltmeyi kendisi ekrandan yapacak (adımlar cevapta).

### 5. Takvim ve dikim (3 ve 4): kodlanmadı, kullanıcı kararı
- İkisi de yıkama kapsamında ilk kez isteniyor; Ekim'deki takvim işi dikim içindi.
- **Takvim, bugünkü durum:** kapasite her hafta sabit (vardiyalı 7,25 × 6, normal 9 × 5). Çalışma takvimi (`work_days`) dikim için var, 1 Ocak Cuma tatil işlenmiş; yıkama okumuyor. Örnek: 53:26'da PP SPONGE %107,7 görünüyor, normal çalışan 4 günle %134,7 olurdu (921,1 / 684).
- **Netleşmesi gereken:** vardiyalı/normal gün sayısı haftaya elle mi girilecek; makine satırları ve DYE/WHITE adet sınırı da tatilde düşecek mi; eleman ihtiyacı o haftanın gününe mi bölünecek.
- **Dikim:** hangi makineler, makine sayıları ve operasyon → makine bilgisinin Sentez'de olup olmadığı bakılmadı.

### Gözlem
- 5293-1 "Arka Cep Torba Kapama" CLOSE POCKET BAG'e atalı, ama 5357-1 "Ön Cep Torba Kapama" TIE FRONT B/LOOPS'ta (dün CLOSE POCKET BAG'deydi, büyük ihtimalle yanlışlıkla). İkisi de yalnız 3 kartta, yüklü listede yok; yük 0.
- Sentez SQL portuna bu bilgisayardan birkaç dakika ulaşılamadı (12:27-12:31), kendiliğinden düzeldi; canlı etkilenmedi.

### 6. Yıkama kapasitesi resmi tatile göre (13:15-…) — kullanıcı kararı: "Takvim işini Google'dan alalım, resmi tatiller baz alalım"
- **Neden:** kapasite her hafta vardiyalı 6 / normal 5 gün sayılıyordu; tatil haftasında yük % düşük görünüyordu (mail 6, madde 3).
- **Kaynak:** Google'ın herkese açık "Türkiye'deki Tatiller" takvimi (iCal, anahtar yok; adres `GoogleTatilTakvimi.Url`). Canlı sunucudan da erişiliyor (200). "Kutlama" günleri (31 Aralık, 10 Kasım) ve yalnız kamuya verilen idari izinler (adı "Holiday" geçenler, ör. 25.05.2026) alınmaz.
- **Kural:** vardiyalı Pzt-Cmt, normal Pzt-Cum; tatil 1, arife 0,5 gün düşürür (Cumartesi tatili yalnız vardiyalıyı düşürür). Kişi kapasitesi, eleman ihtiyacı, makine kapasitesi (vardiyalıyla aynı gün), DYE/WHITE haftalık sınırı (6 güne orantılı) ve alttaki Haftalık Yük tablosu o haftanın günüyle hesaplanır. "Mevcut Kapasite sa/hafta" kolonu tatilsiz haftayı gösterir.
- **Elle düzeltme:** Parametreler → Kapasite → **Çalışma Günleri**; boş kutu otomatik (`yikama_hafta_gun`, `PUT /api/sentez/planning/hafta-gun`).
- **Ekran/Excel:** hafta başlığında "5 / 4 gün" (tatil haftası sarı, üstüne gelince tatilin adı); Plan çıktısı Weekly Capacity satır 2-3 ve Yıkama Özet'in altında çalışma günleri; Kapasite sayfasında ÇALIŞMA GÜNÜ kolonu.
- **Dayanıklılık:** liste günde bir çekilip `resmi_tatil` tablosuna yazılır, hesap ağa çıkmaz; Google'a ulaşılamazsa son liste kullanılır, 1 saatte bir yeniden denenir; liste hiç yoksa ekran uyarır.
- **Dosyalar:** yeni `CalismaGunu.cs`, `GoogleTatilTakvimi.cs`, `CalismaGunuRepository.cs`, `HaftaGunPanel.tsx`; değişen `ResmiTatilService/SyncService`, `YikamaOzetKurucu`, `SablonGrup`, `YikamaTanim`, `PlanningService/Controller/Export/Models`, `YikamaPlanExport`, `YikamaOzetTablo`, `CapacityPanel`, `PlanningPage`.
- **Doğrulama:** 412/412 test (12 yeni), `tsc` temiz, yeni lint bulgusu yok. DB kopyasında gerçek Google listesi geldi (188 gün, 2021-2031), elle gün yaz/geri al ve hatalı giriş 400 çalıştı.
- **Commit:** `7d4eb5f`.
- **Varsayım (müşteri onaylamadı):** makineler ve DYE/WHITE sınırı da tatilde düşer.

### Bulgu: canlıdaki DİKİM takviminde Ramazan Bayramı 2027 bir gün kaymış
- Eski kaynak (Nager.Date) bayramı 10-12 Mart veriyordu; Google ve Diyanet takvimi haberleri 9-11 Mart. Canlı `work_days`: 8 Mart 540, 9 Mart 270, 10-12 Mart 0. Doğrusu: 8 Mart 270, 9-11 Mart 0, 12 Mart 540. Kayıtlı güne senkron dokunmadığı için kendiliğinden düzelmez.
- **Düzeltildi (13:31, kullanıcı onayıyla "Düzelt hacim"):** programın kendi ucundan (`PUT /api/sentez/uretim-plan/calisma-takvimi`, 5 gün); yazmadan önce eski değerler kontrol edildi. Sonuç: 8 Mart 270, 9-11 Mart 0, 12 Mart 540; çevredeki günler değişmedi.

### 7. İngilizce ad ve Sentez birim süreleri (13:30 isteği)
- "eleman ihtiyacı" → Excel'deki adı **Weekly Operators Requirement**.
- Gruplar ve Operasyonlar'da her satırın yanında içindeki ERP işlemlerinin **Sentez birim süresi** (`Erp_Process.StandartTime`; ör. "0,75 dk/adet", birden fazlaysa aralık). Hesap zaten bunu kullanıyordu, elle SMV yok; ekranda "SMV 0" yazdığı için görünmüyordu. Yalnız etütten gelen işlemde karttaki etüt süresi (`StandartTime1`) kullanılır.
- **Commit:** `85fb782`.

### Gerçek siparişlerle deneme (6 ve 7)
- Canlıyla karşılaştırma: tatilsiz 11 haftada fark 0; yalnız 2026-53 değişti. PP SPONGE 855 → 684 sa, %107,7 → %134,7, ihtiyaç 20,5 → 25,6; WHITE %101,7 → %122; DRYING %68,3 → %81,9. Plan çıktısında fark yalnız Weekly Capacity'de (gün satırları + 53. hafta).
- Ekran: başlık, Çalışma Günleri (4,5 yaz → 769,5 sa / %119,7, geri al → otomatik), birim süreler; konsol hatasız.
- **Paket dersi:** `publish` mutlaka `-r win-x64 --self-contained false` ile alınır; `-r`'siz paket 26 MB ve `web.config`'i farklı (processPath dotnet). Doğru komut: `dotnet publish api/SentezPlaning.Api.csproj -c Release -r win-x64 --self-contained false -o publish` (önce `publish` silinir, web `npm run build`).

### Kurulum: `85fb782` canlıda (13:58, kullanıcı "Şimdi kur")
- 13:42 ve 13:52'de kullanan vardı, betik durdu; kullanıcı beklemeden kurmamı istedi. Kapalı kalma 3 sn, DB kopyalamada değişmedi. Yedek: `C:\Deploy\SentezPlaning-yedek-20261225-1358` (DB dahil). Yeni tablolar (`resmi_tatil`, `yikama_hafta_gun`) açılışta kendiliğinden oluştu.
- Doğrulama: Google listesi geldi, 2026-53 = 5 / 4 gün, PP SPONGE 684 sa / %134,7; diğer haftalar ve işlem toplamı (30.094,7) aynı.
- Müşteri sil/taşı ekranını kullanmış (tanım sürümü 7 → 10): WSH-CLOSE POCKET BAG O/L grubunda, yanlış satır ve CEP TORBA KAPAMA silinmiş.
- **Ders:** bekleyen `Invoke-Command` yerelde durdurulunca sunucudaki yarısı (wsmprovhost) çalışmaya devam ediyor; elle kapatılmazsa sonradan ikinci kez kurar.

### 8. Sıralama (14:00 isteği: "hem ana kategoriler hem alt kategoriler")
- **Neden:** sıra yalnız satır/grup seçilince sağda çıkan oklarla değişiyordu, fark edilmiyordu.
- **Ne yapıldı:** Gruplar ve Operasyonlar listesinde grup ve satır **sürükle-bırak** (yeşil çizgi bırakılacak yeri gösterir), yanında yukarı/aşağı ok. Satır başka gruba da bırakılır. Her taşımada bütün sıralar ağaca göre baştan numaralanır; özet tablo, Weekly Capacity ve Data kolonları aynı dizilir. Kütüphane eklenmedi.
- **Dosyalar:** yeni `web/src/components/planning/siralama.ts`, `TanimPanel.tsx`, `YikamaTanimTests.cs`.
- **Doğrulama:** 413/413 test, sıralama kuralları ayrıca node ile denendi (repoda web test altyapısı yok). DB kopyasında tarayıcıdan 3 taşıma + ok + kaydet; özet, Weekly Capacity ve Data yeni sırada, işlem toplamı aynı, konsol hatasız.
- **Commit:** `ca45f9a`. **Paket:** `X:\Gitlab\fredericTr\SentezPlaning-paket-2026-12-25-ca45f9a.zip`. **Canlıya KURULMADI**, "kur" bekleniyor.

### Süre kaynağı ölçümü ("süreleri operasyonun standart zamanından alıyoruz, değil mi?")
- **Rotadaki işlem** (listedeki 3.891 kayıt): evet, `Erp_Process.StandartTime`; rotada iki kez geçen iki kat sayılır.
- **Yalnız etütte olan işlem** (937 kayıt): karttaki etüt süresi (`Erp_InventoryWorkStudy.StandartTime1`); 610'u standart zamandan farklı.
- Hepsi standart zamana geçse: PP SPONGE yaklaşık -948 sa (6.129 → ~5.180, -%15; ör. 5208-2 standart 0,7546, kartlarda 0,75-1,285), TACKING +20, TIE FRONT -15, diğerleri önemsiz. **Değiştirilmedi**, kullanıcı kararı.

### 9. Hesap penceresi, küçük formüller, makineler alt operasyonda (14:10-14:50)
- **İstekler:** "Altlarına küçük olarak formülünü yaz, popup açıp hesabı göster", "makine sayısını da getir", "alt operasyona makine eklememiz gerekiyor", "Parametrelerdekileri kaldıralım, alt kategorilere girelim, sabit bir değer olmasın".
- **Hesap penceresi:** Yıkama Özeti'nde ya da Haftalık Yük'te bir sayıya tıklayınca açılır: siparişler (adet × dk/adet ÷ 60, işlem işlem süre ve kaynağı rota/etüt), kapasite, yüzde, eleman, makine. Uç: `GET /api/sentez/planning/yikama-ozet/detay?satir=`. Kırılım özetle aynı döngüde toplanıp bellekte tutulur (`DetayOnbellek`); ilk halinde pencere Sentez'i baştan sorguluyordu, 4 sn sürüyordu, şimdi 0,03 sn.
- **Küçük formüller:** her sayının altında; "Formülleri göster" kutusu kapatır, tercih tarayıcıda kalır.
- **Makine:** adet grubu dışındaki her satıra makine/vardiya/saat/gün girilir. Kişi grubunda bilgi amaçlı ("Weekly Machine Requirement", "yük / makine %"), grubun kapasitesi yine kişiden.
- **Kalkanlar:** Kapasite ekranındaki Lazer ve Islak makine kutuları, gruptaki sabit "makine ihtiyacında vardiya (lazer 3)" böleni; kullanıcı kararıyla Haftalık Yük tablosunun Lazer ve Islak kolonları (iki tablo çelişiyordu: 53. hafta %156 / %73). Excel'de de aynı. Lazer değeri (5 makine × 7,25 sa × 2 vardiya) açılışta `WSH-LASER` satırına bir kez taşınır (meta `operasyon.lazer-makine.backfill`). `weekly_capacity`'deki eski kolonlar silinmedi, okunmaz.
- **Sonuç:** makinesi girilmemiş satırlarda "Makine" kolonu boş; eskiden operatör sayısından tahmin ediliyordu.
- **Dosyalar:** yeni `YukDetay.cs`, `HesapPenceresi.tsx`, `formul.ts`; `PlanningService.cs`, `YikamaOzetKurucu.cs`, `SablonGrup.cs`, `PlanningExport.cs`, `YikamaPlanExport.cs`, `PlaningDb.cs`, `YikamaOzetTablo.tsx`, `WeekLoadTable.tsx`, `CapacityPanel.tsx`, `TanimPanel.tsx`, README.
- **Doğrulama:** 415/415 test, `tsc` ve eslint temiz. Canlı DB kopyasında 26 satır × 12 hafta = 312 hücrede pencere toplamı = tablodaki sayı (en büyük fark 0,05 sa, yuvarlama). Tarayıcıda 6 pencere, makine girişi + kaydet, formül kutusu denendi; konsol hatasız.
- **Commit:** `2b33e08`, `4e81edd`. Paket: `X:\Gitlab\fredericTr\SentezPlaning-paket-2026-12-25-4e81edd.zip`.

### Kurulum: `4e81edd` canlıda (14:48, kullanıcı "Şimdi güncelle")
- Sıralama (`ca45f9a`) da bu paketle kuruldu. Kapalı kalma 3 sn, DB kopyalamada değişmedi. Yedek: `C:\Deploy\SentezPlaning-yedek-20261225-1448` (DB dahil).
- Canlı özet 3,9 sn, pencere 0,03 sn. Bu bilgisayardan (VPN) sayfa açılışı ve tanım kaydından sonraki yenilenme ~23 sn; sorgular ağdan geçtiği için, canlıda yok.

### Açık kalanlar
- Müşteri makine sayılarını satırlara girecek (lazer, ıslak, kurutma, ozon, sıkma dolu; zımpara, PP, kılçık, yıpratma boş).
- Etütteki süre mi standart zaman mı (PP SPONGE ~-%15): kullanıcı kararı bekleniyor.
- Dikim makine yükü (mail 6, madde 4): kapsam/fiyat.

### Bulgu: WSH-CLOSE POCKET BAG "Kaynak yok" → sipariş yanlış karttan süre okuyor (15:00, henüz DÜZELTİLMEDİ)
- Satırdaki iki işlem (`5293-1`, `5357-1`, 0,75'er dk) hiçbir rotada yok; yalnız 3 kartın etüdünde var: `2189-1355-WASHED BLACK`, `2299-1355-WASHED BLACK`, `2305-576-WBLK`. Listede bu kartların siparişi var: 95713 (502), 96640 (302), 96702 (302 adet).
- **Kök neden:** `PlanningSql.KartCte` kartı yalnız model koduyla seçiyor (birebir kod, yoksa rotası olan ilk varyant); yıkamaya ve iş emrine bakmıyor. 95713 → `2189-1355` (PLAN FOR DYE), 96702 → `2305-576-BEZAL`, 96640 → `2299-1355` (PFD).
- **Etki:** 417 siparişin 71'inde (27.496 / 200.755 adet, %14) seçilen kart, Sentez iş emrinin kartından farklı; 65'inde rota da farklı ya da yok. 417 siparişin hepsinin iş emri ve tek kartı bulunuyor.
- **Öneri:** kart, sipariş numarasıyla iş emrinden alınsın (`Erp_WorkOrder.WorkOrderNo` → `Erp_WorkOrderItem.InventoryId`); iş emri yoksa bugünkü kural. Pocket bag'e yaklaşık 28 saat gelir. Diğer satırların değişimi ölçülmedi. Kullanıcı onayı bekleniyor.

### 10. Makine grupları: aynı makineyi kullanan operasyonlar (15:10-15:40)
- **İstek:** "Lazerde 2 operasyon aynı makineleri kullanıyor, 3 de 5 de olabilir, nasıl tanımlarız" → "Makineye grup ekleyelim, ona göre yapalım, tanımlamalarda"; "grupta 2 operasyon aynı gruptaysa birlikte hesaplanacak, aynı makine yani".
- **Ne yapıldı:** makine sayısı/saat/vardiya/gün artık satıra değil **makine grubuna** girilir (Parametreler → Gruplar ve Operasyonlar → Makine grupları); operasyon grubunu seçer ya da makine grubunda operasyonlar işaretlenir. Aynı grubu kullananların yükü toplanır, tek kapasiteye bölünür, özet tabloda ve Excel'lerde mavi **"Makine: …"** satırında görünür (kullanan son grubun altında). O operasyonların kendi satırında makine ve % yazmaz (iki kez sayılmasın). Grubu tek operasyon kullanıyorsa eskisi gibi satırda.
- **Geçiş (açılışta bir kez, `yikama.makine-grubu.backfill`):** satırlardaki makineler kendi adlarıyla grup olur; `WSH-LASER` + `WSH-LASER FOR POSITION` → LASER grubu. Tanım sürümü artar, güncellemeden önce açık kalmış ekran kaydedemez (409).
- **Dosyalar:** yeni tablo `makine_grubu`, kolon `operasyon.makine_grubu`; `YikamaTanim.cs` (`MakineGrubu`, `MakineyiKullananlar`), `YikamaOzetKurucu.cs` (`MakineToplami`), `TanimDogrulama.cs`, `OperasyonStore/Repository.cs`, `YikamaPlanExport.cs`, `TanimPanel.tsx` (`MakineDetay`), `YikamaOzetTablo.tsx`, `HesapPenceresi.tsx`, README.
- **Doğrulama:** 418/418 test. Canlı DB kopyasında: lazer dışında hiçbir satır değişmedi, işlem toplamı aynı (30.094,9); LASER 52. hafta 255,9 + 4,2 = 260,1 sa / 435 = %59,8. Ekranda 3 operasyonlu ortak grup, satırdan yeni grup açma, grup silme, kaydetme; iki Excel; konsol hatasız.
- **Bulgu:** 1ST WET ve 2ND WET aynı 5 makineyse 53. hafta %73 + %27 değil **%99,7** (597,9 / 600). Müşteriye sorulacak.
- **Commit:** `97f3dcb`, `05db5d3`. **Paket:** `X:\Gitlab\fredericTr\SentezPlaning-paket-2026-12-25-05db5d3.zip`. **Canlıya KURULMADI**, "kur" bekleniyor.

### Kurulum: `05db5d3` canlıda (15:22, kullanıcı "Güncelle böyle")
- Makine grupları canlıda. Kapalı kalma 3 sn, DB kopyalamada değişmedi. Yedek: `C:\Deploy\SentezPlaning-yedek-20261225-1522` (DB dahil).
- **Karar:** "Kaynak yok" bulgusu (71 siparişin kartının yalnız model koduna göre seçilmesi) kullanıcı kararıyla **düzeltilmiyor** ("düzeltme kaynak kısmını").
