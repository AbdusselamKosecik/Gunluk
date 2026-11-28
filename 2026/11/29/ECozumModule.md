# ECozumModule — 2026-11-29

## Bağlam
Kullanıcı "neler yapıyoruz" analizini istedi: bir HTML rapor, bir PowerPoint sunumu ve sunumun PDF'i.
Depo temizdi (`main@3bbe101`), origin doğru (`Sentez-Core/ECozumModule`).

## Yapılanlar

### 1. Kod tabanı analizi
- **Neden:** Modülün kapsamını, durumunu ve risklerini belgelemek.
- **Ne yapıldı:** `ECozumModule.cs`, `ModuleMenu.xml`, `Api/Client.cs`, `Bussines/*Manager.cs`,
  `Models/Parameter*.cs`, `PresentationModels/*`, `Views/*.xaml`, `Extensions/*` okundu.
- **Bulgular (özet):**
  - Modül: Sentez Live ERP (ExternalModule20) ↔ e-Çözüm (NetEkstre/NTE, Tenant/TNT, PosRapor).
  - Ana iş: `ReceiptManager.OnTransmission` banka hareketlerini güne göre gruplayıp banka fişi
    tip 1/2/3/4/11 ve çek fişi tip 12'ye dağıtıyor; `SpecialCode='e-cozum'` ile tekrar çalıştırılabilir.
  - Cari → `TNT api/CurrentAccounts/CreateOrUpdate`, hesap planı → `NTE api/AccountPlanCodes`;
    BO extension'larıyla kayıt sonrası otomatik.
  - POS aktarımı yarım (menüde yok, `OnTransmission_bak`); `InvoiceExtension` kayıtsız; NetEkstre/PosRapor/TenantManager boş.
  - Riskler: SQL string birleştirme (açıklama SQL'e giriyor), transaction yok, `Client.Execute` HTTP hatasında null →
    NRE, kısa Execute overload'u "application/json"u gövde gönderiyor, `start` koruması etkisiz,
    API anahtarı düz metin `ECozum/parameter.json`, UTC+3 sabit, `C209` muhtemel yazım hatası (C2009).
  - Ölçüler: ~36.7K C# satırı, ~4.3K elle yazılmış iş kodu, 312 üretilmiş model, test yok.

### 2. HTML rapor
- **Dokunulan dosyalar:** `Docs/Analiz/ECozumModule-Analiz.html` (tek dosya, inline CSS + SVG akış şeması, açık/koyu tema).

### 3. PowerPoint sunum + PDF
- **Ne yapıldı:** 9 slayt, pptxgenjs ile (teal/turuncu tema, Cambria/Calibri). Üretici script depoda.
- **Dokunulan dosyalar:** `Docs/Analiz/build-sunum.js`, `Docs/Analiz/ECozumModule-Sunum.pptx`, `Docs/Analiz/ECozumModule-Sunum.pdf`
- **Komutlar:**
  ```bash
  npm install pptxgenjs@3.12.0          # geçici klasörde
  NODE_PATH=<klasör>/node_modules node build-sunum.js Docs/Analiz/ECozumModule-Sunum.pptx
  python <pptx-skill>/scripts/office/validate.py Docs/Analiz/ECozumModule-Sunum.pptx   # PASSED
  ```
  PDF: PowerPoint COM (`Presentations.Open` → `SaveAs(pdf, 32)`).
- **Sonuç / doğrulama:** validate geçti; slaytlar PNG'ye alınıp görsel kontrol edildi, 3 düzeltme yapıldı
  (kapak başlığı sola, slayt 3 dipnot taşması, slayt 8 boşluk).
- **Commit:** `e2e8f8b` — Docs: ECozumModule teknik analiz raporu (HTML), sunum (PPTX) ve PDF

## Kararlar
- Çıktılar depoda `Docs/Analiz/` altında tutuldu (disk kaybına karşı).
- PowerPoint COM, sandbox içinde `CO_E_SERVER_EXEC_FAILURE` verdi; önce `POWERPNT.EXE /automation` başlatıp sonra COM ile bağlanınca çalıştı. `Quit()` sonrası süreç takılabiliyor → `Stop-Process POWERPNT`.

## Açık kalanlar / sonraki adım
- Kısa vade: SQL parametreleme, gün bazlı transaction, null/hata yönetimi, çift tıklama koruması, C209 doğrulaması.
- Orta vade: ParameterItem'ı listeye çevirme, API anahtarı şifreleme, POS aktarımını tamamlama, InvoiceExtension kararı, testler.
