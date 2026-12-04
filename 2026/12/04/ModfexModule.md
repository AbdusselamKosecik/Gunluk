# ModfexModule — 2026-12-04

## Bağlam
Kullanıcı: "Order iptalinde Tahsis varsa iptal edilecek, tahsisler silinecek, onay sorulacak. Sentez ModfexModule'de yapılacak."
Repo: `X:\GitHub\Sentez-Core\ModfexModule` (github.com/Sentez-Core/ModfexModule).

## Yapılanlar
### 1. Order iptali → stok tahsisi silme (WorkOrderBO extension)
- **İnceleme:** Order = `Erp_WorkOrder`; iptal formdaki `IsCancelled` işaretlenip kaydedilerek yapılır (WorkOrderBO, ValueFiller kalemlere yayar). Canlıda hiç iptal edilmiş Order yok.
  - `BusinessObjectBase.PostData` sırası (LiveCore.dll, ilspycmd ile): PreBeforePost (transaction yok), ardından BeginTransaction, BeforePost, Commit, AfterSucceededPost.
- **Kullanıcı kararları:**
  - Yalnız STOK tahsisi silinir: aktif `Erp_InventoryAllocation`, InventoryReceiptType 129/29 değil, `OrderReceiptType` boş. Alım siparişi bağları (OrderReceiptType 1) ve 129/29 hareketleri kalır.
  - Üretime çıkıp iade edilmemiş miktar varsa uyarılır, iptal yine yapılabilir.
- **Ne yapıldı:**
  - `BoExtensions/OrderIptalKurali.cs` (saf kurallar ve SQL).
  - `BoExtensions/OrderIptalExtension.cs`:
    - PreBeforePost: DB'de iptal değil ama formda iptal → tahsis sayılır, Evet/Hayır sorulur. Hayır'da `e.Cancel` ile kayıt durur.
    - BeforePost: aynı transaction içinde `IsDeleted=1, DeletedAt, DeletedBy=ActiveUser`.
  - Kayıt: `ModfexModule.cs` RegisterBO → `AddCustomExtension("WorkOrderBO", OrderIptalExtension)`.
  - Testler: `Tests/OrderIptalKuraliTests.cs`.
- **Doğrulama:**
  - `dotnet test`: 19/19 geçti. Release build 0 hata; çıktı `..\output\Release\net6.0-windows\ModfexModule.dll`.
  - Canlı kuru çalıştırma (BEGIN TRAN…ROLLBACK), Order 81574: 25 stok tahsisi (11.250) silindi, üretimde kalan 5.828 dokunulmadı, ROLLBACK sonrası 25 geri geldi.
- **Commit:** `d250cf0`.

## Açık kalanlar
- DLL Sentez istemcilerine/sunucuya kopyalanmadı: yayın yeri kullanıcıdan öğrenilecek. Gerçek bir iptalde Sentez ekranında deneme yapılmadı.
- `ModfexModule.csproj`'daki önceden kalan Parameters.xaml değişikliği commit'lenmedi (bana ait değil).
- Doküman Merkezi yayını: Tailscale'den `\100.119.104.122\c$` "Permission denied"; kullanıcı `cmdkey /add:100.119.104.122 ...` çalıştırırsa `yayinla.ps1 -Sunucu 100.119.104.122`. Doküman eklemeleri commit `ec2d14b` (FortiGate Logları kılavuzu, İK'ya BioTime eksik okutma bölümü).
