# muftelif — 2026-12-10

## Bağlam
- `http://192.168.1.69:81/` açılmıyor diye soruldu. Teşhis: Kestrel'deki `techtsio` Vue uygulaması (bu repoda değil); `index.html` 200 ama `/assets/js/app.af83002f.js` **404** → yarım kalan dağıtım (index.html 8 Aralık 22:20 build'inden, app.*.js eşleşmiyor). Çözüm: aynı build'in `dist`'ini tamamen kopyalamak. Sunucuya erişim yok (`\\192.168.1.69\c$` yok), düzeltilmedi.
- Planlama (SentezPlaning) `http://192.168.3.228:90/` — çalışıyor (200).
- Planlamadan mail (Yıkama planı kontrolleri, ek: `Frederic Template v85 week12 PLAN.xlsm`):
  1. Data sayfasını (tüm Style-Operasyon-SMV = master data) sistemden çekebilmek,
  2. Style seçince görülen operasyonlar sınırlı → tüm operasyonlar gelsin,
  3. Sistemden çekilen Excel rakamları doğrulanamıyor,
  4. Parametre sayfasında eleman sayısı girildi ama Kaydet aktif değil; hafta seçilmezse tüm haftalara aynı değer.

## Yapılanlar

### 1. Ölçüm (ERP, salt okunur)
- **Neden:** "tüm operasyonlar" kapsamını belirlemek.
- **Ne yapıldı:** `Erp_Process` ağacı: ebeveynli işlemler yalnız DİKİM (40, 3785 alt) ve WASHING (50, 338 alt). Etüt satırları: DİKİM 192.837, WASHING 2.813 (648 kart). Rotalı kart 4.687, etütlü 2.494.
- Şablonun `Data` sayfası: 648 satır; A=Style, B=Fit, C=Wash, D=New/CO, G..BT MFG-/WSH-/FIN- kolonları; WSH'lerde "X" + yanında SMV kolonu.
- Eski durum: Style×Yıkama ekranı ERP işlemlerini ~22 WSH şablon satırına toplayıp gösteriyordu, eşlenmeyenler hiç görünmüyordu; Plan çıktısının Data sayfasında sadece "x" vardı, SMV yoktu.

### 2. Kararlar (kullanıcıya soruldu)
- Operasyon kapsamı: **yalnız yıkama** (WASHING ağacı), eşlenmeyenler dahil. Dikim yok.
- Style kümesi: **yüklenen listedekiler** (Sentez'deki tüm kartlar değil).
- Excel biçimi: **yalnız şablon biçimi** (Data benzeri geniş tablo). Sağa ERP işlem bloğu eklendi ki "tüm operasyonlar" da şablon biçiminde dursun.

### 3. Backend
- **Ne yapıldı:**
  - `StyleDataVeri.cs` (yeni, saf): `StyleErpIslem` kaydı (style, ProcessCode, ad, bölüm, sprey sonrası, dakika, kaynak rota/etüt, şablon satırı=`YikamaOzetEsleme.Esle`). `Kur(liste, islemler, katalog)` → satır = style×fit×yıkama; her WSH satırı için ERP toplam dakika + **planın kullandığı SMV** (`SmvCozucu.Coz`, boş matrisle — yük hesabıyla aynı: katalog SMV>0 ise o, yoksa ERP toplamı). Eşlenmeyen kova sadece işlem varsa kolon olur.
  - `StyleDataExport.cs` (yeni, ClosedXML): `Data` sayfası; satır 8 grup başlığı, 9 başlık, 10'dan veri; G'den itibaren her WSH için [X][SMV], `TOPLAM SMV`, bir boş kolon, sonra ERP işlem kolonları ("kod ad", 8. satırda eşlendiği WSH). Katalog SMV'si kullanılan hücre turuncu + yorumda ERP toplamı. Autofilter + freeze.
  - `PlanningService`: `StyleErpIslemleriAsync` (ham işlemler, `OperasyonSureleriKod` sorgusu, liste sürümüyle 2 dk önbellek) ve `StyleDataExcelAsync`. `StyleMatrisiAsync` artık bunun üzerine kurulu (tek sorgu).
  - `PlanningController`: `GET api/sentez/planning/operasyon/style/erp`, `GET api/sentez/planning/operasyon/style/data-excel` (liste yoksa 400).
- **Dokunulan dosyalar:** `SentezPlaning/api/Sentez/Planning/{StyleDataVeri,StyleDataExport,PlanningService,PlanningController}.cs`, `SentezPlaning/tests/SentezPlaning.Tests/StyleDataVeriTests.cs`

### 4. Frontend
- `api/planning.ts`: `StyleErpIslem`, `ESLENMEYEN_SATIR`, `styleErpIslemleri()`, `styleDataExcel()`.
- `MatrisPanel.tsx`: her WSH satırının altında ona eşlenen ERP işlemleri (kod, ad, bölüm, dk, rota/etüt); en altta "Şablon satırına eşlenmeyen ERP işlemleri"; başlıkta işlem sayısı + toplam dk; aday listesinde "N operasyon · M ERP işlemi".
- `PlanningPage.tsx`: başlığa **Data Excel** butonu (liste yoksa pasif); `style-erp` sorgusu.
- `CapacityPanel.tsx` + `PlanningPage.tsx`: hafta seçilmezse form **ilk haftanın** değerleriyle dolar (boş formla tüm haftalara yazmak dokunulmayan alanları sıfırlardı), tek buton "Kaydet (bütün haftalar)" → `capacity-batch`.

### 5. Doğrulama
- **Komutlar:**
  ```powershell
  dotnet test   # SentezPlaning/tests/SentezPlaning.Tests
  npx tsc -b; npm run build   # SentezPlaning/web
  # API yerelde (Development, canlı SentezLive), dev JWT ile:
  GET http://localhost:5299/api/sentez/planning/operasyon/style/erp
  GET http://localhost:5299/api/sentez/planning/operasyon/style/data-excel
  ```
- **Sonuç:** testler 377/377 (8 yeni). Yerel listede (258 order, 185 style) 3.120 ERP yıkama işlemi, 12'si eşlenmeyen (5082 LOKAL TINT ×8, 189 FIRIN ×3, 5123 TOP ÇEVİRME). Excel: 208 satır, 23 WSH + 151 ERP kolonu; 1.351 WSH SMV hücresinin tamamı kendi ERP kolonlarının toplamına eşit. ESLint: değişen dosyalar temiz; `PlanningPage.tsx`'teki 2 `set-state-in-effect` hatası önceden de vardı.
- Not: rota öneki `api/sentez/planning` (`api/planning` değil).
- **Commit:** `6477965` — feat(sentez-planing/yikama): Style-Operasyon-SMV Data Excel'i, matriste tum ERP islemleri, haftasiz kapasite kaydi

### 6. IIS kurulumu — 192.168.3.228:90 (site/havuz `planing`)
- **Neden:** Kullanıcı "Kurarmısın IIS'e" dedi.
- **Paket:** `.\Deploy-IIS.ps1` (build + publish, `SentezPlaning\publish`) → `X:\Gitlab\fredericTr\SentezPlaning-paket-2026-12-10-6477965.zip` (8,7 MB).
- **Erişim:** SMB admin paylaşımı YOK, WinRM varsayılan kimlikle reddediyor (0x8009030e); `muftelif\UserNamePassword.txt` kimliğiyle `New-PSSession` çalışıyor.
- **Adımlar:**
  ```powershell
  Copy-Item <zip> -Destination C:\Deploy\SentezPlaning-6477965.zip -ToSession $s
  # sunucuda:
  Expand-Archive ... C:\Deploy\SentezPlaning-6477965
  Stop-WebAppPool planing
  robocopy C:\inetpub\Planing C:\Deploy\SentezPlaning-yedek-20261210-2245 /E /XD logs
  robocopy C:\Deploy\SentezPlaning-6477965 C:\inetpub\Planing /MIR /XD data logs /XF appsettings.json appsettings.Development.json appsettings.Production.json app_offline.htm
  Start-WebAppPool planing
  ```
- **Doğrulama (sunucuda, sunucunun Jwt anahtarıyla token; anahtar dışarı çıkmadı):** `/` 200; liste 409 order; `operasyon/style/erp` 200 → 4.288 işlem, 242 style, 7 eşlenmeyen (5082 LOKAL TINT ×6, 189 FIRIN ×1); `operasyon/style/data-excel` 200 (193 KB); `weeks` 200. Dışarıdan `http://192.168.3.228:90/` yeni bundle `index-D39y0TPc.js` (içinde "Data Excel" butonu). DLL 2026-12-10 22:44:28. Yedek DB 630.784 bayt.
- Not: PS 5.1'de `"... $(@(... 'WSH-(' ...).Count)"` çift tırnak içinde parse hatası veriyor; değeri önce değişkene al.

## Açık kalanlar / sonraki adım
- Geri dönüş gerekirse: `C:\Deploy\SentezPlaning-yedek-20261210-2245` → `C:\inetpub\Planing` (havuz durdurularak).
- Eşlenmeyen 3 işlem (LOKAL TINT, FIRIN, TOP ÇEVİRME) hangi WSH satırına gidecek — planlamaya sorulacak.
- `techtsio` (192.168.1.69:81) eksik `app.af83002f.js` — sunucu sahibi tam `dist` kopyalamalı.
