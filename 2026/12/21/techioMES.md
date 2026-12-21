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

## 69'a kurulum (17:25)
- **Sunucu yapısı:** 192.168.1.69 (MERKEZANALIZ), API+UI = Windows servisi `UZM_WEB` → `C:\Techsio\Web\Techtsio.Presentation.exe` (port 81). IIS YOK (app_offline işe yaramaz). Cihaz servisi `UZM_Device` → `C:\Techsio\Server\TechtsioService.exe` (dokunulmadı).
- **Erişim:** kimlik `%USERPROFILE%\srv69.cred` (fredericturkey\administrator). WinRM için TrustedHosts'ta 69 yok; SMB `\\192.168.1.69\c$` + `sc.exe \\192.168.1.69` (net use IPC$) yeterli.
- **Adımlar:** yedek `C:\Techsio\Web-yedek-20261221` (exe, endpoints.json, appsettings.json, web.config, wwwroot); çalışan exe `Techtsio.Presentation.exe.old-20261221` olarak yeniden adlandırıldı (kilitliyken rename olur), yeni exe + endpoints.json + wwwroot kopyalandı; appsettings/web.config/SNI dll'e dokunulmadı.
  ```powershell
  sc.exe \\192.168.1.69 stop UZM_WEB; sc.exe \\192.168.1.69 start UZM_WEB
  ```
- **Doğrulama:** exe hash = paket; servis RUNNING; `GET :81/` 200, `/api/Shifts` 401.
- **Geri dönüş:** servisi durdur, `.old-20261221` exe'yi ve yedek wwwroot'u geri koy, başlat.
