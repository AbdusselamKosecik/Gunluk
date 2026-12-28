# ModaSimaModule — 2026-12-28

## Bağlam
Kullanıcı, yeniden hesaplanan faturaların veritabanında işaretlenmesini istedi.

## Yapılanlar

### 1. Faturaya "hesaplandı" işareti
- **Neden:** `ReceiptCalculator` ucundan geçen faturalar ayırt edilemiyordu.
- **Ne yapıldı:** `InvoiceBO` için `PostData` `Succeed` dönünce SQL ile `Erp_Invoice.UD_IsCalculated = 1` yazılır. İşaret yazılamazsa hesaplama yine başarılı döner, sebep `isaretHatasi` alanındadır.
- **Dokunulan dosyalar:** `Controllers/ReceiptCalculatorController.cs`, `docs/sql/fatura_hesaplandi_alani.sql`
- **Sonuç / doğrulama:** Derleme 0 hata, 26 test geçti. Canlıda denenmedi.
- **Commit:** `61107bb`

### 2. Eski faturalar işaretlendi
- **Neden:** Kullanıcı, Cumartesi 26.12.2026 12:00'ye kadarki faturaların hesaplanmış sayılmasını istedi.
- **Ne yapıldı:** Canlı `SentezCore2026`'da `Erp_Invoice.UD_IsCalculated = 1`; 2.000'lik RecId aralıklarıyla, bütün fatura tipleri. Koşul: `ReceiptDate < '20261226' OR (ReceiptDate < '20261227' AND ReceiptTime 12:00'den önce)`.
- **Sonuç / doğrulama:** Yazma sonrası işaretli/işaretsiz sayımı yapıldı; hedef 723.510 fatura.

## Açık kalanlar / sonraki adım
- 21:35: `UD_IsCalculated bit NULL` canlı `SentezCore2026` veritabanında açıldı ve doğrulandı.
- Modülün yeni sürümü henüz kurulmadı; işaret gerçek faturada denenmedi.
