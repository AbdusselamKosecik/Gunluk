# fortilog — 2026-12-03

## Yapılanlar

### FortiLog — yeni uygulama (FortiGate log ekranı)
- **Neden:** Portala FortiGate logları; kullanıcı ayrı uygulama istedi, Sentez kullanıcısıyla giriş.
- **Ne:** `X:\Gitlab\modfex-apparel\fortilog` (yeni GitLab deposu modfex-apparel/fortilog, push-to-create). .NET 10 minimal API + tek sayfa HTML; FortiMac'in giriş/oturum kalıbı (Sentez Meta_User MD5, rol 01, 5 hatada 5 dk kilit, 8 saat oturum, X-FortiLog başlığı, CSP). Her giriş/arama `logs/islem-YYYYMM.log`.
- **Sorgu tekniği:** zaman aralığı → IX_FortiGateLogs_ReceivedAt ile MIN/MAX(Id) → sorgu `Id BETWEEN` (kümelenmiş aralık), keyset sayfalama `Id < önceki`. Ölçüm (canlı): 1 saat 0,2 sn; 24 saatte site 3,7 sn; 7 günde deny 8 sn; 1 saat özet 3,7 sn. Liste en fazla 31 gün, özet en fazla 24 saat.
- **Kurulum:** `yayinla.ps1` (BOM'lu; Bash heredoc `\` → `\` yaptığı için UNC yolları Edit ile düzeltildi) → `C:\Server\FortiLog`, servis `FortiLog` delayed-auto, http://10.250.1.1:8096; .env ilk kurulumda sunucudaki FortiSyslog + FortiMac ayarlarından üretilir (ekrana basılmaz). `FortiLog.exe --deneme` salt okunur test.
- **Portal:** `portal/site/uygulamalar.json` "FortiGate Logları" kartı (bilgiislem grubu) → `\10.250.1.1\c$\Server\Portal\` kopyalandı.
- **Doğrulama:** /api/saglik ok, yanlış parolayla giriş 401 (Sentez'e ulaşıyor). Gerçek girişle ekranı kullanıcı deneyecek.
