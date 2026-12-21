# timecraft (+ timecraft_Washing) — 2026-12-22

## Bağlam
Kullanıcılardan 3 şikayet: (1) yıkama "geçmişi içe aktar" sonrası sayfa yenilenince veriler kayboluyor,
(2) dikim etüt onayından Sentez'e giden süreler yanlış yerlere gidiyor, rapora güncel süre gelmiyor,
(3) dikim etüt aramasında yıkama bilgileri kalmış.

## Yapılanlar

### 1. İçe aktarılan arşiv "kayboluyor" (yıkama)
- **Neden:** İçe aktarılanlar `WorkflowStatus=Arsiv`. `EtutStudyService.ListAsync` iş akışı filtresi boşken Arşiv'i gizliyordu
  (tablet dolmasın diye). İçe aktarmadan sonra `?workflowStatus=Arsiv` ile açılıyor, menüden/yenilemede filtre sıfırlanınca liste boş.
  Canlıda kontrol: 956 Arşiv kaydı duruyor (veri kaybı yok).
- **Ne yapıldı:** `ListAsync(..., includeArchive=false)` parametresi; web `EtutController.Index` `includeArchive: true` geçer. Tablet API değişmedi.
- **Dokunulan:** `Etut/Services/EtutStudyService.cs`, `Controllers/Etut/EtutController.cs`, `tests/.../EtutCalismaTests.cs`

### 2. Dikimde yıkama bilgileri
- **Neden:** Web `ReferenceAsync` ve API `reference` yıkama adlarını ortak tablodaki BÜTÜN etütlerden (seri ayrımsız) + wash_reference.json'dan veriyordu; dikim ekranında Yıkama filtresi/sıralaması duruyordu.
- **Ne yapıldı:** Dikimde (IsSewing) yıkama listesi boş; yıkamada `scope.Filter()` ile kendi serisi. `Views/Etut/Index.cshtml`: dikimde yıkama kutusu, datalist, "yıkama" sıralaması ve arama ipucu gizlendi.
- **Dokunulan:** `Etut/Api/EtutApiController.cs`, `Controllers/Etut/EtutController.cs`, `Views/Etut/Index.cshtml`

- **Komutlar:** `dotnet test tests\TimeCraft.Tests` (iki repoda), yama timecraft → timecraft_Washing `git apply` ile taşındı.
- **Sonuç:** 136/136 iki repoda. Sunucuya kurulum YAPILMADI.
- **Commit:** timecraft `7e158e9`, timecraft_Washing `5165f0b`

### 3. Sentez süreleri (İNCELEME, kod değişmedi)
- 2026-12-14 (`e533cbb`) beri dikim onayı süreyi işlem kartına + işlemin geçtiği BÜTÜN modellerin rotasına (Erp_InventoryWorkStudy) yazıyor.
  `UZM_ETUT_RouteTimeLog` örnek: 1401-31 etüdü A327-1765 için, süre A298/A297/A290 modellerine de yazılmış; 2324-2 etüdü A5169-1371, A5043'lere de gitmiş.
  → "işaretlediğim yerlere süre geliyor" büyük olasılıkla bu.
- 1401-31: StandartTime1 eski değere (0.7061) dönmüş, Actual 0.1744 — başka bir program/kişi StandartTime1'i ezmiş olabilir.
- Personel verimlilik raporu Sentez'i değil Techtsio `Operations.AverageStandardTime`'ı okuyor → Sentez güncellemesi rapora kendiliğinden gitmez.

## Açık kalanlar
- Hata 2 için kullanıcı kararı: yalnız etüt modeline mi yazılsın, yanlış yazılanlar RouteTimeLog'dan geri alınsın mı; Techtsio'ya hangi yolla aktarılacağı.
- İki projenin IIS'e yeniden kurulması.
