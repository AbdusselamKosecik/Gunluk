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

## Kararlar
- Komut adları liste/ekran için ayrı (`...List` / tekil), çünkü aksiyonlar farklı (SelectedFields vs BoObj).
- Yetki kontrolü eklenmedi (mevcut Modfex komutlarında da yok).

## Açık kalanlar / sonraki adım
- Raporları Live'da açıp kolon/filtre görünümünü kontrol et. Rapor menüsünde güvenlik (secname) tanımlı değil.
- Çek/senet ile kapatmada yöntem sadece "24-Çek/Senet Entegrasyon" olarak görünür, çek detayı yok.
- Canlıda deneme: listede çoklu seçim, ekrandan tek fatura, pasif parametre uyarısı.
