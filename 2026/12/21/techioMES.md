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

## 96403 Fashion okutma düzeltmesi (18:35) — CANLI YAZMA, kullanıcı onaylı
- **Bulgu:** 96403 transection'ları yalnız Fashion'da (10.10.10.200/TechtsioMerkez, 2869 kayıt); dikimde (172.16.1.2) 0. Okutmalar demetin parent kartına (`Transections.SerialCardId`) yazılıyor.
  Sentez (192.168.1.22, `Erp_WorkOrderProduction.UD_SerialNumber`=demet, `UD_SerialCodes`) ile karşılaştırma: demet 17,18 Sentez'de NATURAL/M, 19,20 NATURAL/XS; ilk gönderimde bedenler ters gitmiş, sonra silinip doğru tekrar gönderilmiş, ama 1371 okutma eski (silinmiş, sonradan başka siparişlere geçmiş) parent kartlarda ve yanlış varyantta kalmış.
- **Düzeltme:** `Transections_yedek_20261221_96403` (1371 satır) yedek; sonra `SerialCardId` ve `OrderVariantId` aynı sipariş+demetin aktif parent kartına güncellendi (silme yok).
- **Dikkat:** sqlcmd'yi `-I` (QUOTED_IDENTIFIER ON) ile çalıştır, yoksa indexed view yüzünden UPDATE 1934 hatası verir.
- **Sonuç:** 17→56649203 M 341, 18→9D6CE1FC M 357, 19→C6CC5F02 XS 344, 20→66177404 XS 330; toplam 2869 değişmedi.
- **Geri alma:** yedek tablodan `UPDATE t SET SerialCardId=y.SerialCardId, OrderVariantId=y.OrderVariantId FROM Transections t JOIN Transections_yedek_20261221_96403 y ON y.Id=t.Id`.

## Gün yedeği (18:37)
- Fashion'da 02.12 ve 18.12 günlerinin TÜM transection'ları: `Transections_yedek_20261221_gun` (15285 + 13282), ilgili `TransectionItems_yedek_20261221_gun` (79). 96403 güncellemesinden SONRA alındı; 96403'ün önceki hali `Transections_yedek_20261221_96403`'te.
