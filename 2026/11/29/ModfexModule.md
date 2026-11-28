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

## Kararlar
- Komut adları liste/ekran için ayrı (`...List` / tekil), çünkü aksiyonlar farklı (SelectedFields vs BoObj).
- Yetki kontrolü eklenmedi (mevcut Modfex komutlarında da yok).

## Açık kalanlar / sonraki adım
- Canlıda deneme: listede çoklu seçim, ekrandan tek fatura, pasif parametre uyarısı.
