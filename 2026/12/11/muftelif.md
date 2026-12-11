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

## Kararlar
- Marka için `UD_Mark` değil `MarkId -> Erp_Mark` kullanıldı.
- Yeni kolonlar E/F'ye yazıldı; şablon kolonları kaydırılmadı.

## Açık kalanlar / sonraki adım
- 3 style'ın kartında marka girilmemiş (`2361-1664`, `2361-3090`, `2361B-3090`). ERP'de doldurulmalı.
- Geri dönüş: `C:\Deploy\SentezPlaning-yedek-20261211-1343` → `C:\inetpub\Planing` (havuz durdurularak).
- LOKAL TINT / FIRIN / TOP ÇEVİRME hangi WSH satırına eşlenecek, planlamaya sorulacak (dünden).
