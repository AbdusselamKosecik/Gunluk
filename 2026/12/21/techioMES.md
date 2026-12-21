# techioMES — 2026-12-21

## Demet bazlı kart ezme (bulk update / kart gönderimi)
- **Neden:** Kullanıcılar kartları okutup gönderdi, sonra silip aynı demeti başka kartlarla tekrar gönderdi; eski kartlar aynı demette aktif kalıyordu (kod bazlı kontrol yetmiyordu).
- **Ne yapıldı:** Gönderim sırasında aynı Sipariş + Model + Demet No'ya ait, yeni listede olmayan aktif kartlar kart koduna bakılmadan soft-delete (IsDeleted=1) ediliyor. DemetNo 0/null ise kontrol çalışmaz.
- **Dokunulan dosyalar:** `backend/Techtsio.Business/Business/Concrete/CardsManager.cs` (BulkInsert), `backend/Techtsio.Presentation/Controllers/BulkInstallController.cs` (Post).
- **Sonuç:** `dotnet build` temiz. Canlıda test edilmedi; geçmişte oluşmuş çift kartlar için veri düzeltmesi yapılmadı.

## Paket (16:55)
- Tarif 2026/12/09 "Paket" ile aynı (ui build + dotnet publish self-contained single-file, wwwroot=ui/dist). Bu sefer `appsettings.json` pakete KONMADI (sahadaki korunsun).
- **Çıktı:** `X:\Techio\Techio-paket-2026-12-21-1c39d9c.zip` — 58.2 MB, SHA256 `11DBD050AD77…`. Kaynak commit `1c39d9c`.
- **69'a kurulum:** yapılamadı. 445/5985/81 açık ama `\\192.168.1.69\c$` erişimi yok, kayıtlı kimlik (`*.cred`) yok, TrustedHosts'ta 69 yok. Kullanıcıdan kimlik/kurulum yolu bekleniyor.
