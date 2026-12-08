# techioMES — 2026-12-09

## Bağlam
Sahadan 8 maddelik talep listesi geldi: buçuklu beden, Excel sayı biçimi (nokta/virgül, 0'ın metin olması),
Yıkama serisiz okutma düzeltme, Yıkama Yapılan İşler raporunda eski standart zaman, Hareketlerde günlük
kullanıcı / operasyon toplu değiştirme, Bant Kontrol'ün kaldırılıp Bant Kontrol 2'ye taşınması (+ kodlar).
Başlangıç: `main` = `f05881e` (techioMES ilk kayıt). Repo: https://gitlab.com/fredericTr/techioMES

## Yapılanlar

### 1. Buçuklu beden (22 → 22,5)
- **Neden:** Bulk'ta 22 gelen beden siparişte 22,5 görünüyordu.
- **Kök sebep:** Bulk yolu bedeni string olarak birebir yazıyor (parse yok). Sorun sipariş ekranı kaydında:
  `OrdersManager.PutOrderItems` her varyantı `OrderItemId` ile `FirstOrDefault()` (ORDER BY'sız) buluyordu →
  gönderilen her varyant AYNI ilk satırın Size/Color/Quantity'sini eziyordu; listedeki son beden (22,5) kazanıyordu.
  Ek: `BulkInstallController` ModelSizes/ModelColors kontrolünde `ModelId` filtresi yoktu (başka modelde 22 varsa bu
  modele 22 eklenmiyor, dropdown'da 22 çıkmıyordu); beden/renk kartı bulurken silinmişler ayıklanmıyordu.
- **Ne yapıldı:** Varyant kendi `OrderItemVariantId` ile bulunuyor (null ise atla; GET bu Id'yi dolduruyor);
  bulk'ta `x.ModelId == m.Id` ve `!x.IsDeleted` eklendi.
- **Dokunulan dosyalar:** `backend/Techtsio.Business/Business/Concrete/OrdersManager.cs`,
  `backend/Techtsio.Presentation/Controllers/BulkInstallController.cs`
- **Sonuç:** build OK. Zaten bozulmuş siparişler veride düzeltilmeli (bkz. açık kalanlar).
- **Commit:** `f441f44`

### 2–3. Excel: satırda "1111.33", toplamda "11111,22", 0 metin
- **Kök sebep:** `ReportController.GetListExcel<T>` (tüm rapor Excel'leri) ve `StivePagingExension.SetApplyForExcel`
  (tanım listeleri) her hücreyi `c.GetValue(a)?.ToString()` ile yazıyordu → ClosedXML 0.105'te string = Text hücre;
  sunucu kültürü invariant olduğu için nokta. Toplamlar decimal yazıldığı için sayı → Excel TR ayarıyla virgül.
- **Ne yapıldı:** Yeni `backend/Techtsio.Business/ExcelCellWriter.cs`: `SetTypedValue` (int→sayı "0", decimal/double→sayı
  "0.00", DateTime→tarih "dd.MM.yyyy[ HH:mm]", null→Blank, string→metin), `SetTotalValue`, `ToDecimalOrZero`
  (kültür bağımsız toplama). Toplamlar da aynı biçimde. Ortalama /0 koruması. Aylık prim Excel'inde boş gün `""` → Blank.
  Yan bulgular düzeltildi: `GetListExcel(array)` kendini çağırıyordu (StackOverflow → SeriBazliAdetRaporu,
  PlanCompliance Excel servisi çökertiyordu) → `GetListExcel(array, null, null)`.
  Tanım ekranları Excel butonu hiç çalışmıyordu: UI `/GetExcell` (çift l) açıyordu, backend `GetExcel`; 24 ekran
  `:getExcel` / `fetchTableItemsExcel` (tanımsız) kullanıyordu → URL düzeltildi (+encodeURIComponent), prop ve
  action alias'ı eklendi, Repair'e `GetExcel` route'u eklendi.
- **Dokunulan dosyalar:** `ExcelCellWriter.cs`, `ReportController.cs`, `StivePagingExension.cs`, `RepairController.cs`,
  `ui/src/services/web-api-connector.service.ts`, `ui/src/containers/datatable/DatatableHeading.vue`, `ui/src/store/modules/table.js`
- **Doğrulama:** scratchpad'de konsol projesi ile (CurrentCulture=Invariant) hücre tipleri okundu:
  1111.33m→Number '0.00', 0m→Number, 0→Number '0', null→Blank, tarih→DateTime. Backend + UI build OK.
- **Commit:** `f441f44` — Bucuklu beden ve Excel sayi bicimi duzeltmeleri

### 5. Yıkama Yapılan İşler raporu eski standart zaman
- **Neden:** Sentez'de SZ güncel, raporda eski.
- **Teşhis:** Test DB'deki SP eski; canlı (192.168.10.58/TechtsioMerkez) tanımı OBJECT_DEFINITION ile SADECE OKUNDU
  (kullanıcı onayıyla). Canlı SP SZ'yi zaten ModelRoutes'tan alıyor ama
  `Select top 1 mr.StandartTime/60 from ModelRoutes mr where ModelId.. and OperationId..` → IsDeleted filtresi ve
  ORDER BY yok. Canlıda: ModelRoutes 264.414 satır, 10.449 silinmiş; 2.539 model+operasyon çiftinde >1 satır,
  1.215'inde SZ farklı (yalnız 3'ü iki aktif satır) → rapor sıklıkla silinmiş eski etüdü okuyordu.
- **Ne yapıldı:** `ISNULL(mr.IsDeleted,0)=0` + `order by ISNULL(mr.UpdatedAt, mr.InsertedAt) desc`. Canlı tanımdan
  ALTER script + geri alma script'i. Test DB'de `SET NOEXEC ON` ile derleme kontrolü (rc=0). **Canlıya uygulanmadı.**
- **Dokunulan dosyalar:** `sql/2026-12-09-techioMES/05_REPORT_F_YapilanIslerRaporu_guncel_etut.sql`, `05_..._geri_al.sql`
- **Komutlar:**
  ```bash
  sqlcmd -S 192.168.10.58 -d TechtsioMerkez -U sa -P *** -y 0 -Q "SELECT OBJECT_DEFINITION(OBJECT_ID('REPORT_F_YapilanIslerRaporu'))"
  # aynı IsDeleted'sız ModelRoutes kullanan diğer canlı nesneler:
  SELECT o.name FROM sys.sql_modules m JOIN sys.objects o ON o.object_id=m.object_id
   WHERE m.definition LIKE '%ModelRoutes%' AND m.definition NOT LIKE '%IsDeleted%'
  ```
- **Commit:** `2d23a15`

### 8. Bant Kontrol kaldırıldı → Bant Kontrol 2
- **Ne yapıldı:** Menüden ve koddan Bant Kontrol (1) silindi; eski route Bant Kontrol 2'ye redirect.
  Bant Kontrol 2 üst çubuğa Plan Ata / Makine Ekle / Tümünü Temizle (onaylı). Her satıra İşlemler: Parametre Gönder
  (tüm cihazlar seçenekli ParameterModal 1'den taşındı), Kart Gönder (card FormModal), Temizle
  (`Machines/DeleteCurrentDevice`), Sil (`Machines/RemoveCurrentDevice`). Personel ve Operasyon "Kod - Ad".
  Kodlar sorgudan: canlı `GetCurrentDeviceList`'e `e.Code as EmployeeCode, op.Code as OperationCode`
  (script + geri alma), `GetCurrentDeviceList.cs` / `ProductionLineControl.cs` / `ProductionLinesManager` mapping.
  Kart Gönder hataları: SetBant `ProductLineId`→`ProductionLineId`; `SendCard` retry'ı `SendParameter` çağırıyordu.
- **Dokunulan dosyalar:** `ui/src/views/app/screens/p-l-control-and-management-screen2/*`, `ui/src/router/index.ts`,
  `ui/src/constants/menu.js`, `ui/src/services/productionLineControl/pi-control-service.ts`,
  `ui/src/views/app/definitions/card/components/FormModal.vue`, backend 3 dosya,
  `sql/2026-12-09-techioMES/08_GetCurrentDeviceList_kodlar.sql` (+ geri al)
- **Not:** Dapper eksik/fazla kolonu yok saydığı için SP ve API sırası önemsiz.
- **Commit:** `2d23a15` — Yikama raporu guncel etut SZ, Bant Kontrol birlestirme

### 4, 6, 7. Veri Girişi (hareketler): serisiz düzenleme + günlük toplu değiştirme
- **Madde 4 kök sebep:** `TransectionsFredericController` Post/Put seri kartını zorunlu varsayıyordu
  (`serialCardForId.ParentId` → NullReference). Yıkamada demet/seri yok.
- **Ne yapıldı (4):** Seri No boşsa `SerialCardId = Guid.Empty` (cihaz SP'si ile aynı), varyant formdaki yeni
  "Model / Renk / Beden (serisiz)" seçiminden (`GET api/TransectionsFrederic/OrderVariants/{orderId}`); düzenlemede
  seçilmezse mevcut varyant korunur. Put artık SZ'yi sadece operasyon/model değişince yeniden hesaplar
  (eskiden her düzenlemede `Operations.AverageStandardTime`'a eziyordu). SZ kaynağı: aktif+en güncel
  ModelRoutes, yoksa operasyon ortalaması (Post'ta da).
- **Ne yapıldı (6-7):** `POST api/TransectionsFrederic/BulkChange`
  `{Date, SourceEmployeeId, SourceOperationId?, TargetEmployeeId?, TargetOperationId?, ChangedExp, Preview}` →
  `{Count, SkippedOpenCount}`. Operasyon değişince SZ + IsFirst/IsLast (rota) + IsInOut güncellenir.
  Bugünün `IsClosed=0` satırları atlanır (cihaz hâlâ yazıyor). İz: `ChangedUser/ChangedDate/ChangedExp="TOPLU: ..."`.
  Doğrulama hataları 400 + mesaj. UI: Veri Girişi'nde "Toplu Değiştir" butonu → `BulkChangeModal.vue`
  (Önizle → sayı → Uygula onaylı).
- **Ek bulgu:** `$confirm` Vue 3 geçişinde kayıttan düşmüştü (Bant Kontrol "Tümünü Temizle" TypeError).
  `main.ts`'e (message,title,type,options)→Promise imzasıyla window.confirm tabanlı global eklendi.
  `general.clear-modal.*` i18n anahtarları da yok → düz Türkçe metin.
- **Dokunulan dosyalar:** `TransectionsFredericController.cs`, `TransectionsListResponse.cs`
  (`OrderVariantId`, `FredericBulkChangeRequest/Result`, `SelectItem`), `frederic-productivity-entries/*`, `ui/src/main.ts`
- **Commit:** `c46e1dc` — Veri Girisi: serisiz duzenleme, gunluk toplu personel/operasyon degisikligi

## Kararlar
- Canlı DB'ye yazma yok; canlıdan sadece SP/view tanımı ve sayım SELECT'leri okundu. SQL değişiklikleri
  `sql/2026-12-09-techioMES/` altında ALTER + geri alma olarak bırakıldı.
- Toplu operasyon değişikliğinde SZ kaynağı = model etüdü (kullanıcı seçimi); tutarlılık için tekli Veri Girişi de aynı.
- Excel sayı biçimi: ondalıklı tipler "0.00", tamsayılar "0" (binlik ayırıcı yok — kullanıcının "doğru" dediği toplam biçimi).
- Bant Kontrol 2 satır işlemleri dropdown değil ikon buton (tablo hücresi overflow:hidden dropdown'u kesiyordu).

## Açık kalanlar / sonraki adım
- **Canlıya uygulanacak:** `sql/2026-12-09-techioMES/05_*.sql`, `08_*.sql`; API + UI yayını.
- Uygulamada tıklayarak test yapılmadı (sadece build + SQL NOEXEC + Excel hücre tipi testi). Veri Girişi serisiz
  ekle/düzenle, Toplu Değiştir önizle/uygula, Bant Kontrol 2 İşlemler test DB'de denenmeli.
- Aynı "IsDeleted'sız ModelRoutes" hatası canlıda: BantHedefModelGunSonrasi, DATA_DarbogazEkrani, GetCurrentDevice,
  GetCurrentDeviceAllList, ModelOperationCheck, REPORT_F_OrderTracking, REPORT_GunlukVerimlilik, REPORT_SaatlikVerimlilik
  — kullanıcı kararı bekliyor.
- Madde 1 için mevcut bozuk veriler: OrderItemVariants'ta aynı OrderItem'da çift beden / kayıp beden tespiti + düzeltme script'i.
- Excel yan bulgular: quality-control-report yanlış endpoint (DailyProductivity), HataDurum Excel endpoint'i yorumda (404),
  failure-pivot `toExcell` tanımsız. Tüm `GetExcel` endpoint'leri `[AllowAnonymous]` (güvenlik).
- `BulkInstallController.cs:126` ham payload'ı logluyor; varyant değişimleri için tarihçe tablosu yok.

## Paket (01:20)
- **Neden:** Kullanıcı "paket çıkartır mısın" dedi.
- **Tarif (2026/11/12 §1 ile aynı):**
  ```bash
  cd X:/Gitlab/fredericTr/techioMES/ui && npm run build
  cd ../backend && dotnet publish Techtsio.Presentation/Techtsio.Presentation.csproj \
      -c Release -r win-x64 --self-contained true -p:PublishSingleFile=true -o <staging>/api
  rm -rf <staging>/api/wwwroot <staging>/api/*.pdb <staging>/api/appsettings.Development.json
  cp -r ui/dist <staging>/api/wwwroot
  cp sql/2026-12-09-techioMES/*.sql <staging>/api/sql/   # + OKU.txt
  tar.exe -a -c -f X:\Techio\Techio-paket-2026-12-09.zip -C <staging>\api *
  ```
- **Doğrulama:** staging'den `Techtsio.Presentation.exe console` (port 44307): `GET /` 200, `/api/Shifts` 401,
  `/api/TransectionsFrederic/OrderVariants/...` ve `BulkChange` 401 (yeni endpoint'ler ayakta, yetkili).
  wwwroot'taki `productivity-entries.*.js` içinde `BulkChange` var (yeni UI gömülü).
- **Çıktı:** `X:\Techio\Techio-paket-2026-12-09.zip` — 58.2 MB, SHA256 `332C7F8F…6525`. Kaynak commit `c46e1dc`.
- **Dikkat:** paketteki `appsettings.json` TEST DB (192.168.1.69) → sahadaki mevcut dosya korunmalı.
  `sql/05_*`, `sql/08_*` canlıya ayrıca uygulanmalı (geri alma script'leri yanında).
