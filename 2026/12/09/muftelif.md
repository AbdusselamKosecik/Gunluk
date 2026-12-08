# muftelif — 2026-12-09

## Bağlam
SentezPlaning yıkama planı için planlamadan iki talep geldi:
1. "Kaynak yok" görünen operasyonların kaynağı etütte. Eşleme listesi:
   - 5100-1 ÖN TUTTURMA → WSH-ATTACH FRONT
   - 5401-1 PAÇA OVERLOK → WSH OVERLOCK HEM
   - 5402-1 DÜĞME DİKME → yeni satır WSH-ATTACH BUTTON
   - 5102 PAÇA KESME OVERLOK → WSH-CUT OF HEM WITH O/L MC
2. Excel'e aktarımda orderların hesaba giren bütün operasyonları gelsin. O güne kadar yalnız 8 bölüm kolonu vardı: PP / Lazer / Islak önce / Islak sonra / Islak toplam / Zımpara / Kılçık / Yıpratma.

Not: 1. maddenin bir kısmı 2026-10-30'da yapılmıştı (bkz. 2026/10/30/muftelif.md): 5100-x → ATTACH FRONT ve a48c810 ile ATTACH BUTTON.

## Yapılanlar

### 1. Canlı DB teşhisi
- **Neden:** "Kaynak yok" ekranda yük olmadığını gösteriyor. Sorunun veride mi kodda mı olduğunu ayırmak gerekiyordu.
- **Ne yapıldı:**
  - DB 192.168.1.22/SentezLive bu sefer erişilebilirdi; sqlcmd ile Erp_Process, Erp_InventoryWorkStudy ve Erp_RouteItem sayıldı.
  - Sonuç: dört kodun da üst işlemi 50 WASHING.
    | Kod | Etüt (SMV dolu) | Rota |
    |---|---|---|
    | 5100-1 | 46 | 0 |
    | 5402-1 | 20 | 0 |
    | 5102 | 2 | 56 |
    | 5401-1 | 0 | 0 |
  - 5401-1 hiçbir kartın etüdünde ya da rotasında yok.
  - API yerelde çalıştırıldı (`dotnet run --launch-profile http`, port 5299). appsettings Jwt anahtarıyla scratchpad'de HS256 dev token üretildi. `GET /api/sentez/planning/yikama-ozet` çağrıldı; liste yüklüydü, 258 order.
  - Güncel kodda yük var: ATTACH FRONT 57,2 saat (5100-1, 28 kart; 5100-5, 1 kart), ATTACH BUTTON 26,2 saat (5402-1, 7 kart).
  - Overlock Hem ve Cut of Hem O/L MC "yok" çıktı: plandaki hiçbir order'da 5102 ya da 5401-1 yok.
- **Sonuç:** Müşteride ATTACH FRONT/BUTTON için "Kaynak yok" görünüyorsa sunucuda eski paket kurulu demektir. Kodda kalan tek hata 5401-1'in eşlemesiydi.

### 2. PAÇA OVERLOK eşlemesi
- **Neden:** `Esle` OVERLOK içeren adlarda yalnız "SORT"a bakıyordu. Bu yüzden "PAÇA OVERLOK" (5401-1) Cut of Hem with O/L MC'ye gidiyordu. Test de bu yanlış beklentiyi sabitlemişti.
- **Ne yapıldı:** OVERLOK + (KESME | KESIM) → `WSH-Cut of Hem with O/L MC`; geri kalan OVERLOK → `WSH-Overlock Hem with SHORT`. Şablon etiketi değiştirilmedi.
- **Dokunulan dosyalar:** `SentezPlaning/api/Sentez/Planning/YikamaOzetEsleme.cs`, `SentezPlaning/tests/SentezPlaning.Tests/YikamaSablonGuncellemeTests.cs`

### 3. Excel Order Detay'a bütün operasyon satırları
- **Neden:** İstek 2.
- **Ne yapıldı:**
  - `GetYikamaOzetAsync` döngüsü order × rapor satırı dakikasını (adet × satır dakikası) biriktiriyor.
  - Sonuç `YikamaOzetDto.OrderSatirDakika` içinde tutuluyor. `[JsonIgnore]` olduğu için ekrana gitmiyor. Anahtar `OrderAnahtar(WorkOrderNo, InventoryCode)`, büyük harfe çevrilmiş.
  - `PlanningExport.OrderSayfasi`, "Order Detay" ve "Suresi Yok" sayfalarına yük alan her WSH-* satırı için bir kolon ekliyor. Kolonlar şablon sırasında, mevcut 21 kolonun sağında (harfler kaymıyor), başlıkları açık camgöbeği. TOPLAM satırında SUM formülü var.
  - Yük almayan satır kolon olmuyor.
  - `ArayuzSozlukTests` sözleşme testi JsonIgnore alanları atlayacak şekilde daraltıldı.
- **Dokunulan dosyalar:** `SentezPlaning/api/Sentez/Planning/PlanningModels.cs`, `PlanningService.cs`, `PlanningExport.cs`, `SentezPlaning/tests/SentezPlaning.Tests/PlanningExportOperasyonTests.cs` (yeni), `ArayuzSozlukTests.cs`
- **Komutlar:**
  ```bash
  dotnet test SentezPlaning/tests/SentezPlaning.Tests
  curl -H "Authorization: Bearer <dev token>" http://localhost:5299/api/sentez/planning/export -o export.xlsx
  ```
  ```powershell
  powershell -ExecutionPolicy Bypass -File .\Deploy-IIS.ps1
  Compress-Archive -Path .\publish\* -DestinationPath X:\Gitlab\fredericTr\SentezPlaning-paket-2026-12-09-487dcf3.zip -Force
  ```
- **Sonuç / doğrulama:**
  - 369/369 test geçti.
  - Canlı export: Order Detay 39 kolon, 258 order. Toplamlar Yıkama Özet sayfasıyla tutuyor:
    - ATTACH FRONT: 3427 dk ≈ 57,1 saat (özet 57,2)
    - ATTACH BUTTON: 1577 dk ≈ 26,3 saat (özet 26,2)
    - PP SPRAY: 5130,2 saat (özet 5130,3)
  - Paket: `X:\Gitlab\fredericTr\SentezPlaning-paket-2026-12-09-487dcf3.zip` (8,6 MB).
  - Deploy-IIS.ps1 `*>` ile çalıştırılınca NuGet uyarıları `$?`'yi false yapıyor; zip ayrıca alındı.
- **Commit:** `487dcf3` — feat(sentez-planing/yikama): PACA OVERLOK -> Overlock Hem; Excel Order Detay'a butun operasyon satirlari

## Kararlar
- Satır etiketi "WSH-Overlock Hem with SHORT" korundu; kullanıcının yazdığı "WSH OVERLOCK HEM" bu satıra karşılık geliyor.
- Order kolonları dakika (adet × dk) birimiyle yazılıyor, mevcut bölüm kolonlarıyla aynı birim.
- Yük almayan şablon satırı Order Detay'da kolon olmuyor.

## Açık kalanlar / sonraki adım
- Paket sunucuya (SentezPlaning IIS) kurulmalı. Kurulumdan sonra ATTACH FRONT ve ATTACH BUTTON'da "Kaynak yok" kalkmalı.
- 5401-1 PAÇA OVERLOK hiçbir etütte yok. 5102 de güncel 258 order'lık listede yok. Bu iki satır, etüde girilene veya ilgili order plana gelene kadar "Kaynak yok" görünmeye devam edecek; bu bir veri durumu, kod hatası değil.
- 5123 TOP ÇEVİRME hiçbir satıra eşlenmiyor ve eşlenmeyenler satırında 447 saat tutuyor. Planlamaya sorulabilir.
