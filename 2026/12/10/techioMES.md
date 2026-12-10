# techioMES — 2026-12-10

## Bağlam
Kullanıcı: "192.168.10.58'de Yapılan İşler raporunda yukarı yuvarlıyor."
Dünkü paket (`c46e1dc`, Excel tipli hücre değişikliği `f441f44`) sahaya kurulmuş varsayımıyla incelendi.

## Yapılanlar

### 1. Excel ondalık hücrelerin 2 haneye yuvarlanması
- **Neden:** `f441f44` ile Excel'e değerler sayı olarak yazılmaya başlandı; ondalıklar için
  `NumberFormat = "0.00"` verildi. Hücre değeri tam ama görünen değer 2 haneye yuvarlanıyor.
  Yapılan İşler raporunda `StandartTime = ModelRoutes.StandartTime/60` (sn→dk) → örn. 0,41666 → "0,42".
  Eskiden `ToString()` ile tam hassasiyet yazılıyordu.
- **İncelenen ve elenen:** SP'de `convert(int, Sum(...))` aşağı keser (yukarı değil); UI grid ham değer gösterir.
- **Ne yapıldı:** `ExcelCellWriter.DecimalFormat` `"0.00"` → `"General"`. Tamsayı biçimi `"0"` aynı.
  Tüm Excel raporlarını (GetListExcel + toplamlar `SetTotalValue`) etkiler.
- **Dokunulan dosyalar:** `backend/Techtsio.Business/ExcelCellWriter.cs`
- **Sonuç / doğrulama:** `dotnet build Techtsio.Presentation` 0 hata. Canlı (192.168.10.58) ve test
  (192.168.1.69) DB'lere bu sırada ağdan erişilemedi (ping kayıp) → canlıda Excel ile doğrulanmadı.
- **Commit:** `bbe6ecd` — Excel: ondalik hucreler 2 haneye yuvarlanmasin

## Açık kalanlar / sonraki adım
- Yeni API paketi sahaya kurulmalı.
- Şikayet ekrandaki grid içinse (Excel değil) ayrıca bakılmalı: grid ham değer gösteriyor, SP'deki
  `StandartTime` sütun tipi canlıdan kontrol edilmeli (int ise /60 tamsayı bölmesi aşağı keser).
