# ModfexModule — 2026-12-05

## Yapılanlar

### Stopaj: "UD_InvoiceId alanı veritabanında tanımlı değil" hatası (15:20)
- **Belirti:** İrsaliyeden faturaya aktarımda (InventoryReceiptPM → GenerateInvoiceFromInventoryReceipt) hata: "Fatura kaydedildi fakat stopaj cari fişi güncellenemedi… UD_InvoiceId alanı tanımlı değil". Kullanıcı Sentez güncellemesinin alanları sildiğini düşündü.
- **Teşhis:**
  - Kolon SentezCore'da ve SentezCore_test'te duruyor; Meta_DataField 231'de kayıtlı.
  - Default trace: 04.12 12:08'de Sentez LIVE (sa, MODFEXSRV) güncellemesi tabloları ALTER etmiş, ama kolonlar yerinde.
  - Canlıda 28.11'den sonra fatura yok: hata sonrası işlem geri alınmış.
  - Asıl sebep: aktarımda fatura `PostData(transaction)` ile dış transaction'da kaydediliyor; `OnAfterSucceededPost` anında `Transaction` hâlâ açık.
  - `Query` transaction'sız `GetDataTableList` çağırıyordu → SQL hatası → Sentez `null` döndürüyor (Logs\SqlError.Log) → `HasLinkColumn` false → yanıltıcı mesaj.
- **Düzeltme:** `WithholdingReceiptSync`:
  - `Query` artık `bo.Transaction` kullanıyor ve null dönerse açık hata veriyor.
  - Stopaj fişinin Get/PostData/Delete işlemleri, fatura dış transaction'daysa aynı transaction'da yapılıyor; fatura geri alınırsa fiş de geri alınıyor.
- **Doğrulama:** Release build tamam, birim testleri 19/19 geçti. Gerçek aktarım denemesi DLL kurulduktan sonra yapılacak.
- **Commit:** `ed0aed3`.
- **Açık:** DLL istemcilere/sunucuya kurulmadı (yer kullanıcıdan öğrenilecek). `ModfexModule.csproj` değişikliği önceden vardı, commit'lenmedi.
