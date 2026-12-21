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

## Devam (02:15) — kullanıcı kararı: süreler 1.69'a da yazılsın, dikim/yıkama kendi serisi

### 4. Onaylanan süre Techtsio (192.168.1.69 / TechtsioMerkez) model rotalarına da yazılır
- **Neden:** REPORT_GunlukVerimlilik / SaatlikVerimlilik / YapilanIsler … `ModelRoutes.StandartTime` (SANİYE) okuyor; Sentez değişikliği oraya gitmiyordu
  (örn. 1425-19 rota 60 sn, olması gereken 73,758). `Operations.AverageStandardTime` zaten güncel çıktı.
- **Ne yapıldı:** `Etut/Services/EtutTechtsioSync.cs` (IEtutTechtsioSync, tek transaction, dk×60). Onay Sentez tx'i commit olduktan SONRA çağrılır;
  hata onayı geri almaz, mesaja "Ancak Techtsio'ya (1.69) yazılamadı" eklenir (web kırmızı gösterir) + `techtsioSync` audit olayı.
  Dikim (timecraft): işlemin bütün model rotaları + Operations. Yıkama (timecraft_Washing): yalnız etüdün modeli × işlem. Seri ayrımı EtutScope'tan.
  Bağlantı `ConnectionStrings:Techtsio` (yoksa yazım kapalı). `EtutSetup.cs` kaydı, `EtutStudyService` yeni opsiyonel parametre.
- **Test:** EtutSewingTests yeni test (saniye, hata onayı düşürmez). 137/137 iki repoda.
- **Commit:** timecraft `d6bc0af`, timecraft_Washing `4d00072`.

### 5. Geçmiş onayların 1.69'a eşitlenmesi (CANLI VERİ DEĞİŞTİ)
- Hedef: Sentez'den — dikim: RouteTimeLog'daki işlemlerin kart süresi ×60 (bütün modeller); yıkama: onaylı 5xxx etütlerin model×işlem StandartTimeActual ×60. 147 hedef satır.
- Önizleme + eski değer yedeği (Id, eski, yeni): `doc/sql/2026-12-22-techtsio-oncesi-yedek.txt` (iki repoda).
- Sonuç: ModelRoutes 192 satır, Operations 0. Tekrar önizleme: fark 0.
- **Geri dönüş:** yedek dosyasındaki Id → eski StandartTime ile UPDATE.

### 6. Kurulum paketleri
- `dotnet publish ... -r win-x64 --self-contained -p:RuntimeFrameworkVersion=10.0.12` → `X:\Gitlab\fredericTr\timecraft-publish-20261222` (dll DD99B240…),
  `timecraft_Washing-publish-20261222` (2CC0F830…). 3.228:5985 erişilebilir; kurulum yönetici şifresi bekliyor.
- Sunucuda DLL değişimi YETMEZ: site `appsettings.json`'a `ConnectionStrings:Techtsio` eklenmeli (yoksa 1.69 yazımı kapalı kalır).
- APK: Android kodunda değişiklik yok → yeni APK gerekmiyor.

## Açık kalanlar
- 81 ve 84'e kurulum (şifre) + sunucu appsettings'e Techtsio bağlantısı; kurulumdan sonra bir onayla canlı doğrulama.

### 7. Canlı kurulum (02:20) — 81 timecraft `d6bc0af`, 84 timecraft_Washing `4d00072`
- **Kimlik:** `C:\Users\abdus\srv228.cred` (Export-Clixml; kullanıcı kaydetti). WinRM 192.168.3.228.
- **Siteler:** 81 `timeCraft` → `C:\inetpub\verimlilik`; 84 `timeCraftWashing` → `C:\inetpub\verimlilik_washing`.
- **Adımlar:** paket 3 dosyası → `C:\Deploy\<tag>`; yedek (dll/exe/pdb + appsettings.json); app_offline → havuz durdur → kopyala → başlat.
  `appsettings.json` `ConnectionStrings`'e `Techtsio` (1.69) eklendi (iki site).
- **Sorun:** ilk betikte PS5 `ConvertFrom-Json` dosyadaki sondaki virgülü reddetti → 84 adımı durdu (84 DLL kopyalanmamıştı, site eski sürümde açıktı).
  Doğrulama kaldırılıp 84 baştan kuruldu. Ders: sunucu appsettings'i PS5 ile JSON doğrulama yapma (.NET virgülü kabul ediyor).
- **Doğrulama:** DLL özetleri paketle aynı (81 DD99B240…, 84 2CC0F830…), iki site 200, olay günlüğünde son 15 dk hata 0.
- **Geri dönüş:** `C:\Deploy\verimlilik-yedek-20261222-0220`, `C:\Deploy\verimlilik_washing-yedek-20261222-0220` içindeki dosyalar site klasörüne + havuz yeniden başlat.
- Onay → 1.69 yazımı canlıda henüz bir gerçek onayla denenmedi.
