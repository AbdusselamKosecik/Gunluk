# ModfexModule — 2026-11-28

## Bağlam
2026-11-25'te yazılan stopaj → 56 cari fiş özelliği (fatura başına fiş, OnAfterPost) canlıda iki sorun çıkardı:
fatura silinince 56 fiş "başka modülden oluşturulan fiş satırını silemezsiniz" ile silinemedi ve transaction'lar karıştı.
Kullanıcı kuralları da genişletti. Hedef: günlük tek fiş + yeni oran kuralları + kayıt sonrası çalışma.

## Yapılanlar

### 1. Kural değişikliği ve günlük fiş yapısı
- **Neden (kullanıcı kararları):**
  - Her alış faturasında, kartta oran yoksa %1 (malzeme dahil). Satış faturası `Erp_Invoice.UD_HasWithholdingTax = 1` ise.
  - Fiş günlük tek: `ReceiptType=56`, `SpecialCode='WITHHOLDINGTAX'`, tarih = fatura tarihi.
  - Fatura başına fişte tek satır (toplam), bağ `Erp_CurrentAccountReceiptItem.UD_InvoiceId`.
  - İşlem OnAfterPost yerine after succeeded post'ta (transaction karışıyordu).
- **Bulgular (192.168.0.2, sadece SELECT):**
  - `SentezCore` (canlı) → `UD_InvoiceId` (bigint) ve `UD_HasWithholdingTax` var; `SentezCore_test`'te YOK.
  - `Erp_Inventory`'de `UD_WithholdingTax` yok → malzeme oranı sabit (parametre).
  - `SentezCore`'da hiç 56 fiş yok → eski yapıdan taşıma gerekmedi.
  - Sentez'in `InvoiceIntegrationExtension` / `ChequeReceiptChequeStatusControlExtension` örneği:
    `CreateEventHandlers()` override edilip `afterSucceededPostHandler` / `afterSucceededDeleteHandler` atanıyor.
- **Ne yapıldı:**
  - `WithholdingCalculator.Calculate(lines, minAmount, defaultRate)`: uygun satır (malzeme/hizmet) için kart oranı ≠0 ise o, değilse defaultRate; `Total()` eklendi.
  - Parametre ID 4 `DefaultRate` (`DecimalDefaultValue(1)`) + ekranda "Varsayılan Stopaj Oranı (%)".
  - `WithholdingReceiptSync` yeniden yazıldı:
    - `FindLinkedItems` (UD_InvoiceId ile tüm WITHHOLDINGTAX fişleri), farklı güne düşen/stopajı kalkan satırlar `RemoveFromReceipt` ile silinir.
    - Satırı kalmayan fiş silinir.
    - `FindDailyReceiptId` (firma + gün), yoksa yeni başlık; başlıkta Source alanı yok.
    - Sorgular `transaction = null`, `Get(id)` / `PostData()` / `Delete()` transaction'sız.
  - `WithholdingInvoiceExtension`:
    - `OnAfterSucceededPost` → Sync.
    - `OnBeforeDelete` → RecId saklanır.
    - `OnAfterSucceededDelete` → `RemoveInvoice` (parametre pasif olsa da).
    - Hata faturayı geri almaz, "Fatura kaydedildi fakat..." mesajı.
- **Dokunulan dosyalar:** `Withholding/WithholdingCalculator.cs`, `Withholding/WithholdingReceiptSync.cs`,
  `BoExtensions/WithholdingInvoiceExtension.cs`, `Parameters/ModfexWithholdingParameters.cs`, `Views/Parameters.xaml`,
  `Tests/WithholdingCalculatorTests.cs`, `docs/superpowers/specs/2026-11-25-stopaj-cari-fis-design.md` (Revizyon bölümü)
- **Komutlar:**
  ```bash
  dotnet test Tests                                        # 11/11 geçti
  dotnet build ModfexModule.csproj -o "$TEMP/modfexcheck"  # 0 hata (Live açıkken asıl çıktı kilitli)
  ```
- **Commit:** `e58f22e` — Stopaj: gunluk tek WITHHOLDINGTAX 56 fisi, fatura basina tek satir (UD_InvoiceId)

## Kararlar
- Başlıkta kaynak bağı olmadığı için "başka modülden oluşturulan fiş" silme engeli artık oluşmaz.
- Satış faturasında oran kuralı alışla aynı (kart oranı, yoksa varsayılan) — kullanıcıya teyit için iletildi.
- Varsayılan oran parametreye konuldu (sabit %1 yerine), 0 = kapalı.

## Açık kalanlar / sonraki adım
- Canlıda test (Live kapatılıp DLL yeniden derlenmeli). Senaryolar:
  - alış (malzeme / kart oranlı ve oransız hizmet), satış bayraklı ve bayraksız;
  - 300 eşiği;
  - tarih değiştirme;
  - fatura silme, iptal.
- Aynı anda iki kullanıcı aynı günün ilk faturasını kaydederse iki günlük fiş oluşabilir (kilit yok); bulmada en küçük RecId kullanılır.
- `SentezCore_test`'te UD alanları yok → orada açık hata verir.
