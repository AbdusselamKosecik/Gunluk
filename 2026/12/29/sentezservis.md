# sentezservis — 2026-12-29

## Yapılanlar

### 1. Erp_Invoice 120/121 tekrar eden DocumentNo düzeltmesi (SentezCore2026, canlı)
- **Neden:** (CompanyId, DocumentNo) filtreli unique index (ReceiptType IN (120,121)) kurulabilsin. Kullanıcı kararı: cari anahtarda olmasın (perakende), boşlar filtreyle dışarıda, ilk kayıt (en küçük RecId) aynen kalır, sonrakilere -1, -2 eklenir.
- **Yedek:** `dbo.zz_Invoice120_121DocNoYedek` (140 satır: RecId, eski DocumentNo vb.).
- **Sonuç:** 74 fatura güncellendi (120: 23, 121: 51), kalan tekrar 0. Erp_Invoice'ta trigger yok. UpdatedBy=1.
- **Tuzak:** pyodbc autocommit=False iken batch içi BEGIN/COMMIT iç içe kalır, bağlantı kapanınca rollback olur. İlk deneme bu yüzden hiç yazmadı; `autocommit=True` ile tekrarlandı.
- **Geri alma:** `UPDATE i SET DocumentNo=y.DocumentNo FROM Erp_Invoice i JOIN dbo.zz_Invoice120_121DocNoYedek y ON y.RecId=i.RecId`
- **Sıradaki (onay bekliyor):**
  ```sql
  CREATE UNIQUE INDEX UX_Erp_Invoice_Company_DocumentNo ON dbo.Erp_Invoice (CompanyId, DocumentNo)
  WHERE ReceiptType IN (120,121) AND DocumentNo IS NOT NULL AND DocumentNo <> '';
  ```

### 2. Unique index kuruldu
- `UX_Erp_Invoice_Company_DocumentNo` (CompanyId, DocumentNo) WHERE ReceiptType IN (120,121) AND DocumentNo dolu. Tüm SET seçenekleri ON (NUMERIC_ROUNDABORT OFF) ile.
- **Test:** RecId 858058'i tekrar MOD2026000095802 yapmayı denedim, transaction içinde, sonra ROLLBACK → engellendi (hata 2601). Değer -1 olarak kaldı.
- Geri alma: `DROP INDEX UX_Erp_Invoice_Company_DocumentNo ON dbo.Erp_Invoice`
- Not: Sentez güncellemesi tanımadığı indexleri silerse yeniden kurulmalı.

### 3. Kesilmiş faturaları hesaplatan iş (`fatura-hesapla`)
- **Neden:** Terminalin kestiği, hesaplanmayan faturada cari hareket fişi (`CurrentAccountReceiptId`) eksik kalıyor.
- **Ne yapıldı:** Her saat :05 ve :35'te, 26.12.2026 ve sonrasının işaretsiz satış faturaları sırayla `POST http://192.168.1.4:3132/ReceiptCalculator` ucuna gönderilir (LiveServer `C:\Api`). Her faturadan sonra işaret ve tutar veritabanından doğrulanır; tutar değişirse tur durur.
- **Dokunulan dosyalar:** `src/SentezServis.Core/Fatura/FaturaHesaplaJob.cs`, `Program.cs`, `docs/fatura-hesapla.md`, testler
- **Sonuç / doğrulama:** 1090 test geçti; canlıya kuruldu. Tek fatura (03 / 00334699) alan alan karşılaştırıldı: tutar aynı, cari fişi oluştu. İlk tur JOB-137835: 20 fatura, 0 hata, fatura başına ~4 sn. Kalan ~1.320 fatura zamanlanmış turlarla işlenecek.
- **Commit:** `36d1dd9`

