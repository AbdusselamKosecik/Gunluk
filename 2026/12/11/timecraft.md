# timecraft — 2026-12-11

## Bağlam
Metot mühendisliğinin elle tuttuğu `YIKAMA ÇALIŞMA.xlsx` sistemden üretilmek istendi. Dosya `muftelif` kökünde, repoya eklenmedi.
- Önce SentezPlaning'e ERP'den üreten bir sürüm yazıldı (muftelif `9107261`). Kronometre, status, reçete ve tarih sütunları boş kalıyordu.
- Kullanıcı: "timecraft'a yapmamız lazım". Etüt verisi timecraft'ta (`UZM_ETUT_Study`).
- Kararlar (AskUserQuestion):
  - Geçmiş timecraft'a aktarılacak.
  - Planlamadaki buton kaldırılacak.

## Yapılanlar

### 1. Dosya ↔ etüt eşlemesi (canlı ölçüm)
- Dosyadaki sütunlar ve `EtutStudy` alanları:

  | Dosya | EtutStudy |
  |---|---|
  | ETÜT TARİHİ | StudyDate |
  | STANDART ZAMAN | CalcStandardMinutes |
  | SMV | SmvMinutes |
  | STATUS | ProductionStatus |
  | REÇETE | **Chemical** |
  | ANALİZ TARİHİ | AnalysisDate |
  | SENTEZ GİRİŞ | SynthesisDate |

- REÇETE neden Chemical: sahadaki 2/0, 2/1, 3/1 değerleri tablette Chemical'a giriliyor. `Recipe` 261 etüdün hiçbirinde dolu değil.
- `AnalysisDate` ve `SynthesisDate` hiç doldurulmamış. Dışa aktarımda yerlerine şunlar yazılıyor:
  - ANALİZ TARİHİ boşsa SmvAt.
  - SENTEZ GİRİŞ boşsa onay günü (ControlAt), çünkü SMV Sentez'e onayda yazılıyor.
- Canlıda 261 etüt var, ilki 2026-11-02. Durumlar: Onaylandı 120, SMV bekliyor 113, Taslak 28.
- Dosyanın ilk sayfasındaki "ORTALAMA SMV" değerleri **sabit yazılmış**. G'nin ya da H'nin ortalaması veya medyanı, ÜRETİM satırlarının ortalaması da tutmuyor. Bu yüzden ortalama veriden hesaplanıyor.

### 2. Kod
- `Etut/Domain/EtutCalisma.cs` (saf):
  - `SayfaOf`, `SatirKimligi` (MD5 → Guid), `Gecersiz`, `Sayi`, `Tarih`, `Metin`.
  - `Ortalamalar` (SMV + standart zaman + etüt sayısı), `PivotKur` (ort. standart zaman), `KodSirasi`, `Normalize`.
- `Etut/Services/EtutCalismaExcel.cs`:
  - `Oku`: "…SMV" sayfaları okunuyor; sütunlar başlık adından bulunuyor; tarih sütunundaki metin nota geçiyor.
  - `Yaz`: dosyanın sayfa ve sütun düzeni, ek olarak DURUM ve ETÜT NO. Arşiv satırları gri. DİĞER SMV sayfası yalnız gerekirse çıkıyor.
- `Etut/Services/EtutCalismaService.cs`:
  - `ExcelAsync(from, to)` (etüt tarihine göre).
  - `ImportAsync(stream, actor)`:
    - Yalnız CanDelete yetkisiyle.
    - ClientId'ye göre tekrar yükleme güvenli.
    - Timecraft'ta aynı işlem + model + tarih varsa satır atlanıyor.
    - Kayıtlar 200'lük parçalar halinde, tek transaction içinde yazılıyor; her biri için Audit `import`, Imported=1.
  - Not: `List.Contains` kullanıldı; C# 14'te dizi `Contains`'i ReadOnlySpan'a bağlanıyor ve EF çeviremiyor.
- `EtutStatus.Arsiv`:
  - Hiçbir geçiş yok; `LoadForWriteAsync` değiştirmeyi reddediyor (silme hariç).
  - `ListAsync` varsayılan olarak Arşiv'i göstermiyor; tablet listesi de böylece dolmuyor.
  - Web'de `CanEdit` false.
- Web `Views/Etut/Index.cshtml`:
  - "YIKAMA ÇALIŞMA" kartı: etüt tarihi aralığı ve "Excel indir".
  - "Geçmişi içe aktar" (dosya yükleme + onay penceresi), yalnız yetki yöneticisine görünüyor.
  - İş akışı filtresinde "Arşiv" var.
- `EtutController`: `CalismaExcel(from, to)`, `CalismaIceAktar(IFormFile)`; `EtutListPage.CanImport`.
- `tests/TimeCraft.Tests/EtutCalismaTests.cs`: +15 test.
  - Sayfa kuralı, sayı/kimlik, eski dosya okuma.
  - İçe aktarım + tekrar yükleme + timecraft'ta var + yetki.
  - Arşiv listesi + değiştirilemez.
  - Dışa aktarım düzeni + tarih aralığı.
- **Test:** 85/85.

### 3. Kuru çalışma (gerçek dosya, canlı DB salt okunur; geçici test silindi)
- 1.171 satır okundu: sürme 1.000, eskitme 48, kılçık 121, lazer 2.
- 2 geçersiz: ne standart zaman ne SMV var.
- 14 satır birebir tekrar.
- 212 satır timecraft'ta zaten etüt olarak var.
- **~943 satır Arşiv olarak eklenecek.**
- Kasım ve sonrası 243 satırın 31'i timecraft'ta eşleşmedi (tarih veya model farkı olabilir); bunlar da arşive girer.

### 4. Kurulum (192.168.3.228:81, site/havuz `timeCraft`, `C:\inetpub\verimlilik`)
- `dotnet publish -c Release -r win-x64 --self-contained true -o X:\Gitlab\fredericTr\timecraft-publish`
- Sunucuyla SHA256 karşılaştırması: 5.884 dosyadan yalnız **3'ü farklı** (TimeCraft.dll/.exe/.pdb).
  - Paket: `X:\Gitlab\fredericTr\TimeCraft-guncelleme-20261211-42d507c.zip` (734 KB).
- WinRM (`UserNamePassword.txt` kimliği) adımları:
  1. app_offline
  2. Stop-WebAppPool timeCraft
  3. 3 dosyanın yedeği: `C:\Deploy\TimeCraft-yedek-20261211-1533`
  4. Kopyalama
  5. Start
  6. app_offline silme
- **Doğrulama:**
  - `/Auth/Login` 200; tokensız API 401.
  - `/Etut/CalismaExcel` 302 → login (uç var). Olmayan adres 200 dönüyor, davranış farklı.
  - DLL'de "YIKAMA ÇALIŞMA" metni var.
- **Geri dönüş:** yedekteki 3 dosya `C:\inetpub\verimlilik`'e kopyalanır, havuz yeniden başlatılır.

- **Commit:** `42d507c`, push edildi.

## Açık kalanlar
- Yetki yöneticisi Etüt Kayıtları → "Geçmişi içe aktar" ile `YIKAMA ÇALIŞMA.xlsx`'i yüklemeli. Production DB'ye yazacağı için kullanıcıya bırakıldı.
- İçe aktarımdan sonra "Excel indir" ile çıktı eski dosyayla karşılaştırılmalı.
