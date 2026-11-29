# ModfexModule — 2026-11-29

## Bağlam
Günlük WITHHOLDINGTAX 56 fiş yapısı 2026-11-28'de yazıldı (`e58f22e`). Kullanıcı mevcut faturalar için
elle yeniden hesaplama komutu istedi: fatura listesi ve fatura ekranında "Modfex > WithholdingTax Re calculate".

## Yapılanlar

### 1. Modfex > WithholdingTax Yeniden Hesapla komutu
- **Neden:** Özellik devreye girmeden önce kaydedilmiş veya parametre değişikliğinden etkilenen faturaların stopajını
  kaydetmeden yeniden üretebilmek.
- **Ne yapıldı (`ModfexModule.cs`, `RegisterModuleCommands`):** Mevcut "Modfex" alt menülerine
  (`Erp_InvoiceReceiptNoList` → parent1, `InvoicePM` → parent2) iki komut eklendi.
  - `WithholdingTaxRecalculateList` (liste):
    - `param.SelectedFields` → RecId listesi.
    - Her biri için `InvoiceBO.Get(id)` ve `WithholdingReceiptSync.Sync(bo, container, p)` çalışır.
    - `Message` penceresiyle ilerleme gösterilir; en sonda başarı sayısı ve en çok 20 hata özeti verilir.
  - `WithholdingTaxRecalculate` (ekran):
    - `param.BoObj` üzerinde çalışır.
    - Kayıt yeni veya kaydedilmemiş değişiklik varsa "Önce faturayı kaydedin" uyarısı verir.
  - Parametre pasifse iki komut da uyarıp çıkar (`GetActiveWithholdingParameters`).
  - Fatura kaydedilmez. Sync zaten kayıt sonrası transaction'sız çalışacak şekilde yazıldığı için doğrudan çağrılabildi.
- **Dokunulan dosyalar:** `ModfexModule.cs`
- **Komutlar:** `dotnet build ModfexModule.csproj -o "$TEMP/modfexcheck"` → Build succeeded
- **Commit:** `7ef1948` — Stopaj: fatura listesi ve fatura ekranina Modfex > WithholdingTax Yeniden Hesapla

### 2. İki rapor: Fatura Kapatma - Ödeme Yöntemi / Fatura - Stopaj İlişkisi
- **Neden:** Kullanıcı hangi faturanın hangi ödeme yöntemiyle kapatıldığını ve hangi faturanın hangi stopaj satırıyla
  ilişkili olduğunu görmek istedi.
- **Bulgular (Sentez kaynağı + 192.168.0.2 SentezCore, sadece SELECT):**
  - Fatura kapatma `FinanceModule.CloseInvoicePaymentService` → `Erp_ReceiptPaymentItem`.
    - Fatura tarafı: `SourceModule=11`, `SourceId=Erp_Invoice.RecId`, `IsPaid=1`, `PaidAmount`, `PaidDate`;
      `CrossRecId` = ödeme satırının RecId'si.
    - Ödeme tarafı: `SourceModule=0`, `SourceId=Erp_CurrentAccountReceiptItem.RecId`.
  - Faturaya kasa atanmışsa (`Erp_Invoice.CashId`) kapalı sayılır; `UnclosedInvoicesRpr` de aynı kuralı kullanır.
  - Banka entegrasyonlu cari satır (tip 25): `SourceModule=15`, `SourceItemId=Erp_BankReceiptItem.RecId`.
    Banka hesabı ve havale tipi banka satırında; cari satırda `BankAccountId` boş.
  - Canlıda örnek: 00000001 nolu fatura 3-Gelen Havaleler ile 102.02.001 hesabından kapatılmış.
- **Ne yapıldı:**
  - `Reports/InvoicePaymentClosingRpr.cs` (`ReportBase`, frx yok, grid rapor):
    - Base `Erp_Invoice`, `inv_pay` join'i `JoinExpComp` ile (SourceModule=11 ve IsPaid=1 koşulu join içinde).
    - Zincir: pay → pay_item → pay_receipt / kasa / banka / ödeme kartı / bank_item → bank_acc.
    - "Ödeme Yöntemi" = Kasa Ataması | "Banka - <banka fiş tipi>" | <cari fiş tipi>.
      Ad tipleri `BankReceiptType.BankReceiptTypes` / `CurrentAccountReceiptType.CurrentAccountReceiptTypes` sözlüğünden CASE ile üretilir.
    - Bir fatura birden çok ödemeyle kapandıysa her eşleşme ayrı satırdır. İptal faturalar hariç.
  - `Reports/InvoiceWithholdingRpr.cs`:
    - Base 56/WITHHOLDINGTAX fiş satırları; fatura ham SQL join'iyle `UD_InvoiceId` üzerinden bağlanır (UD alanı meta veride olmayabilir).
    - Kolonlar: fatura, cari, stopaj tutarı, yön, stopaj fiş no/tarih, GL hesap. "Fatura Silinmiş" kolonu yetim satırları gösterir.
  - `ModfexModule.cs`: `RegisterRpr` içinde `_container.Register<IReport, ...>` kayıtları yapıldı.
  - `ModuleMenu.xml`: "Raporlar" grubu altında iki `DefaultReport` eklendi.
  - `WithholdingReceiptSync.InvoiceLinkColumn` public yapıldı.
- **Komutlar:** `dotnet build ModfexModule.csproj -o "$TEMP/modfexcheck"` → Build succeeded.
  Rapor SQL'leri sqlcmd ile elle denendi; 1. rapor yukarıdaki satırı verdi, 2. rapor boş döndü (henüz 56 fiş yok).
- **Commit:** `834a588` — Raporlar: Fatura Kapatma - Odeme Yontemi ve Fatura - Stopaj Iliskisi

### 3. Stopaj UD alanlarını SentezCore_test'e taşıma
- **Neden:** Kullanıcı canlıda açılan alanların ve meta karşılıklarının teste taşınmasını istedi; testte stopaj kodu
  `UD_InvoiceId` olmadığı için açık hata veriyordu.
- **Bulgular (iki DB `UD_%` kolon karşılaştırması):**
  - Testte eksik olanlar: `Erp_CurrentAccountReceiptItem.UD_InvoiceId` (UdtInt64), `Erp_Invoice.UD_HasWithholdingTax` (UdtBool),
    `Erp_GLAccount.UD_Arabic`. Sonuncusu stopaj dışı, taşınmadı.
  - `Erp_Service.UD_WithholdingTax` iki tarafta da vardı.
  - Meta tablosu `Meta_DataField`. Canlıda RecId 230 ve 231; testte max RecId 228 idi.
  - `Meta_DataFieldValue`'da bu alanlara ait kayıt yok. Kolonlarda default constraint yok, hepsi nullable.
  - Testte olup canlıda olmayanlar (dokunulmadı): `Erp_BankReceipt.UD_InvoiceId` ve `UD_MarketBank` (InventoryReceipt/Invoice/OrderReceipt).
- **Ne yapıldı:** Tek transaction'lı script çalıştırıldı.
  - Ön koşul kontrolleri: kolon yok, meta/RecId boş, kaynak var.
  - Kolonlar `ALTER TABLE ADD` ile eklendi.
  - Meta kayıtları `IDENTITY_INSERT` ile aynı RecId'lerle canlıdan kopyalandı.
  ```sql
SET NOCOUNT ON; SET XACT_ABORT ON;
USE SentezCore_test;
IF COL_LENGTH('Erp_CurrentAccountReceiptItem','UD_InvoiceId') IS NOT NULL OR COL_LENGTH('Erp_Invoice','UD_HasWithholdingTax') IS NOT NULL
   THROW 50001, 'Kolonlar testte zaten var', 1;
IF EXISTS (SELECT 1 FROM Meta_DataField WHERE RecId IN (230,231) OR (TableName='Erp_Invoice' AND FieldName='UD_HasWithholdingTax') OR (TableName='Erp_CurrentAccountReceiptItem' AND FieldName='UD_InvoiceId'))
   THROW 50002, 'Meta kaydi veya RecId testte dolu', 1;
IF (SELECT COUNT(*) FROM SentezCore.dbo.Meta_DataField WHERE RecId IN (230,231)) <> 2
   THROW 50003, 'Kaynak meta kayitlari bulunamadi', 1;
BEGIN TRAN;
ALTER TABLE dbo.Erp_CurrentAccountReceiptItem ADD UD_InvoiceId dbo.UdtInt64 NULL;
ALTER TABLE dbo.Erp_Invoice ADD UD_HasWithholdingTax dbo.UdtBool NULL;
SET IDENTITY_INSERT dbo.Meta_DataField ON;
INSERT INTO dbo.Meta_DataField (RecId,TableName,FieldName,DataType,UsageType,Caption,Explanation,UIElementType,Usage,Decimals,IsMultiLine,IsVisible,DefaultValue,CompanyIds,WorkplaceIds,UserIds,WorkListSelectSql,WorkList,WorkListSelectedField,WorkListParamField,ItemOrderNo,InUse,InsertedAt,InsertedBy,IsDeleted,UpdatedAt,UpdatedBy,DeletedAt,DeletedBy)
SELECT RecId,TableName,FieldName,DataType,UsageType,Caption,Explanation,UIElementType,Usage,Decimals,IsMultiLine,IsVisible,DefaultValue,CompanyIds,WorkplaceIds,UserIds,WorkListSelectSql,WorkList,WorkListSelectedField,WorkListParamField,ItemOrderNo,InUse,InsertedAt,InsertedBy,IsDeleted,UpdatedAt,UpdatedBy,DeletedAt,DeletedBy
FROM SentezCore.dbo.Meta_DataField WHERE RecId IN (230,231);
SET IDENTITY_INSERT dbo.Meta_DataField OFF;
COMMIT;
PRINT 'Tamam';
  ```
- **Sonuç / doğrulama:** İki DB'de kolon tipleri/nullable ve Meta_DataField 230/231 satırları birebir aynı.
- **Commit:** Proje kodu değişmedi (yalnız DB).

## Kararlar
- Komut adları liste/ekran için ayrı (`...List` / tekil), çünkü aksiyonlar farklı (SelectedFields vs BoObj).
- Yetki kontrolü eklenmedi (mevcut Modfex komutlarında da yok).

## Açık kalanlar / sonraki adım
- Raporları Live'da açıp kolon/filtre görünümünü kontrol et. Rapor menüsünde güvenlik (secname) tanımlı değil.
- Çek/senet ile kapatmada yöntem sadece "24-Çek/Senet Entegrasyon" olarak görünür, çek detayı yok.
- Canlıda deneme: listede çoklu seçim, ekrandan tek fatura, pasif parametre uyarısı.
