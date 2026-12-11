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

### 2. Deploy paketi (kurulmadı)
- `.\Deploy-IIS.ps1 -SkipWebBuild` çalıştırıldı (web değişmedi, dünkü dist).
- `Compress-Archive publish\*` ile paket üretildi: `X:\Gitlab\fredericTr\SentezPlaning-paket-2026-12-11-1fcc130.zip` (9.1 MB).
- Kurulum dünkü tarifle yapılacak (bkz. `2026/12/10/muftelif.md` §6):
  1. WinRM oturumu açılır; kimlik `UserNamePassword.txt` dosyasından okunur.
  2. Paket `Copy-Item -ToSession` ile kopyalanır.
  3. `Stop-WebAppPool planing`.
  4. Robocopy ile yedek alınır.
  5. Robocopy `/MIR` ile kopyalanır; `/XD data logs` ve appsettings hariç tutulur.
  6. `Start-WebAppPool planing`.

## Kararlar
- Marka için `UD_Mark` değil `MarkId -> Erp_Mark` kullanıldı.
- Yeni kolonlar E/F'ye yazıldı; şablon kolonları kaydırılmadı.

## Açık kalanlar / sonraki adım
- Ağ gelince:
  - Paketi 192.168.3.228:90'a kur.
  - `data-excel` ucunu indir; E/F dolu mu bak (marka boş gelen style sayısı).
- LOKAL TINT / FIRIN / TOP ÇEVİRME hangi WSH satırına eşlenecek, planlamaya sorulacak (dünden).
