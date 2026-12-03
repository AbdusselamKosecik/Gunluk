# fortisyslog — 2026-12-03

## Yapılanlar

### Loglar 1 Aralık 07:33'ten beri yazılmıyordu
- **Kullanıcı:** "FortiGate logları var mı, onu da ana sayfaya ekler misin"; "son X gün kaydı olsun".
- **Bulgu:** dbo.FortiGateLogs 33,6 milyon satır, ~100 GB (21.11–01.12; günde 4–5 milyon satır ≈ 10 GB). Sunucu IP değişince üç şey kırıldı: (1) canlı `C:\Server\FortiSyslog\Servis\appsettings.Production.json` SQL `tcp:192.168.0.2,1433`; (2) `AllowedSourceIps` yalnız 192.168.0.5 (FortiGate artık lan 10.250.0.1); (3) FortiGate `log.syslogd setting server = 192.168.0.2`.
- **Yapılan (canlı ayar, `.yedek-20261203`):** SQL → `tcp:localhost,1433`; AllowedSourceIps → `["10.250.0.1","192.168.0.5"]`; `Retention: RetentionDays 30` (kullanıcı seçti; eski 90 gün diski doldururdu — C: 641 GB boş). Servis yeniden başladı.
- **Yapılamayan:** FortiGate syslog sunucusunu 10.250.1.1 yapmak — FortiMac API anahtarının log ayarına yazma yetkisi yok (PUT 403). Kullanıcı FortiGate'te değiştirecek: `config log syslogd setting / set server 10.250.1.1 / end`.
- Depo: `deploy/appsettings.Production.example.json` yeni adresler + 30 gün.
