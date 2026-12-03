# portal — 2026-12-03

## Bağlam
Kullanıcı: "10.250.1.1'de 80 portuna bir uygulama; tüm içeride çalışan web uygulamalarına buradan girilsin. SentezServis başka porta, nginx buna göre; localden girişte local IP'ler, mf.uzmanadres.com'dan domain adresleri, yoksa local adresler."

## Yapılanlar
- **Tespit:** nginx (NSSM servisi `nginx`, C:\Server\Nginx) 80'de; SentezServis zaten :81. nginx'te default_server yoktu → IP ve mf.uzmanadres.com ilk bloğa (mf-s → SentezServis) düşüyordu. Port haritası: 81 SentezServis, 8085 Selvedge, 8086 ServisPlanlama, 8087 OnayMerkezi, 8088 ZKBioTime, 8089 IKManager, 8090 KameraKontrol, 8095 DokumanMerkezi, 5443 FortiMac, 8180 llama, FortiGate https://10.250.0.1:4443.
- **Portal:** `X:\Gitlab\modfex-apparel\portal` (gitlab modfex-apparel/portal) statik site → `C:\Server\Portal`; adres seçimi `app.js` (hostname uzmanadres.com ise alan adı/yerel, değilse location.hostname:port).
- **nginx:** yedek `nginx.conf.yedek-20261203-1022`; portal bloğu `listen 80 default_server; server_name mf.uzmanadres.com 10.250.1.1 modfexsrv … _`; `nginx -t` OK; `nginx -s reload` uzaktan Access denied → `sc stop/start nginx`.
- **Doğrulama:** Host 10.250.1.1 / mf.uzmanadres.com → portal 200; mf-s → İşlem Merkezi 200; mf-selvedge 200; mf-ik, mf-service 302 (giriş, önceki gibi); Tailscale 100.119.104.122 → portal.
- **Commit:** `d26c31b`

## Açık kalanlar
- *.uzmanadres.com dışarıdan yanıt vermiyor (Cloudflare → origin zaman aşımı); 01.12 ağ taşımasından beri sunucunun internet/VIP sorunu, bu değişiklikten bağımsız.
- nginx `mfr` bloğu hâlâ 192.168.0.62:8088 (eski IP).
- Tarayıcıda görsel kontrol yapılamadı (chrome-devtools profili başka oturumda açık).
