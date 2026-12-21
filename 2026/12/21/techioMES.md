# techioMES — 2026-12-21

## Demet bazlı kart ezme (bulk update / kart gönderimi)
- **Neden:** Kullanıcılar kartları okutup gönderdi, sonra silip aynı demeti başka kartlarla tekrar gönderdi; eski kartlar aynı demette aktif kalıyordu (kod bazlı kontrol yetmiyordu).
- **Ne yapıldı:** Gönderim sırasında aynı Sipariş + Model + Demet No'ya ait, yeni listede olmayan aktif kartlar kart koduna bakılmadan soft-delete (IsDeleted=1) ediliyor. DemetNo 0/null ise kontrol çalışmaz.
- **Dokunulan dosyalar:** `backend/Techtsio.Business/Business/Concrete/CardsManager.cs` (BulkInsert), `backend/Techtsio.Presentation/Controllers/BulkInstallController.cs` (Post).
- **Sonuç:** `dotnet build` temiz. Canlıda test edilmedi; geçmişte oluşmuş çift kartlar için veri düzeltmesi yapılmadı.
