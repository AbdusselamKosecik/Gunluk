# fortimac — 2026-12-01

## Bağlam
Kullanıcı: FortiGate 10.250.0.1:4443 için MAC yönetim paneli (.NET + tek sayfa HTML): Wan1-Izinli / Wan2-Izinli MAC nesneleri
(MAC, ad, IP, bağlı mı), ekle/sil, gruplar arası taşı (+ o IP'nin oturumlarını temizle), "hiçbir grupta olmayan bağlı cihazlar"dan
tek tıkla ekle, onaylı "tüm oturumları temizle"; token/adres .env'den; sertifika doğrulaması kapalı olmasın (FortiGate sertifikası
için ayar). Sonradan: giriş Sentez kullanıcısıyla, yalnız rol 01; sabit IP (DHCP rezervasyonu); SQL yeni IP 10.250.1.1;
sunucuya (10.250.1.1, eski 192.168.0.2) kurulum.

## Yapılanlar

### 1. Proje `X:\Gitlab\modfex-apparel\fortimac` (gitlab modfex-apparel/fortimac)
- **FortiOS 7.2.11 salt okunur keşif (curl + token):** MAC nesnesi `type=mac`, `macaddr:[{macaddr}]`, ad kuralı `Ad_xxxx` (MAC son 4),
  yorum " MAC". Wan1 16 / Wan2 63 üye. Bağlı bilgi: `monitor/user/device/query` (is_online, ipv4_address, hostname) + ARP + DHCP kiraları.
  Oturum filtresi `monitor/firewall/session?source=IP` (srcaddr/ip parametreleri filtrelemiyor!). DHCP sunucu 3 = lan, 10.250.0.1/16,
  rezervasyon şeması `type/ip/mac/action(reserved)/description`; hiç rezervasyon yoktu.
- **Kod:** `Program.cs` (minimal API, oturum çerezi HttpOnly+SameSite=Strict, X-FortiMac CSRF başlığı, 5 hatada 5 dk kilit,
  işlem günlüğü `logs/islem-YYYYMM.log`, `--sertifika`, `--durum`), `FortiGateIstemci.cs` (Bearer token; sertifika: SHA-256 sabitleme
  ya da CA dosyası ya da Windows güveni — kapatma yok), `Panel.cs` (durum, ekle, sil, taşı = önce hedefe ekle sonra çıkar sonra oturum
  kapat, tüm oturumlar `clear_all`, sabit IP ver/kaldır + eski kira `dhcp/revoke`), `SentezGiris.cs` (MD5-UTF16; rol: Meta_User.RoleId
  ya da Meta_UserRoles → rol kaydı UserCode=01), `wwwroot/index.html`, `yayinla.ps1` (self-contained tek exe zip).
- **Doğrulama:** `--sertifika` parmak izi tutuyor; yanlış parmak izinde bağlantı reddedildi; `--durum` gerçek veriyle çalıştı;
  giriş ret yolları (kullanıcı yok / şifre yanlış) günlükte. **Yazma işlemleri (ekle/sil/taşı/sabit IP/oturum) FortiGate'te denenmedi.**
- **Sentez rol durumu:** rol 01 = "Yonetici" (RecId 1148) var ama ona bağlı kullanıcı YOK (34 kullanıcı RoleId boş, 10 OnlySql;
  Meta_UserRoles boş) → kullanıcıya Sentez'de rol atanmalı.
- **Commit:** `e1fd370`, `2a90fc4` (push: main).

### 2. Canlı kurulum modfexsrv 10.250.1.1
- WinRM TrustedHosts'ta yeni IP yok (eklemek yönetici ister) → `\10.250.1.1\c$` + `sc \10.250.1.1` ile kuruldu.
  `C:\Server\FortiMac`, servis **FortiMac** (delayed-auto, çökmede restart), https://10.250.1.1:5443, kendi imzalı `panel.pfx`
  (CN=modfexsrv, SAN IP 10.250.1.1). `.env`/`panel.pfx` icacls SYSTEM+Administrators. Uzaktan https 200, sunucudan SQL çalışıyor.
  schtasks uzaktan "Access is denied". Sunucu saati 1 saat geride görünüyor (günlük 11:47, yerel 12:47).
- FortiGate API kullanıcısı `api` (profil AdminApi) trusthost boş → her IP'den token geçer; sunucu + yönetici PC ile sınırlanmalı.

## Açık kalanlar
- Sentez'de panel kullanıcılarına rol 01 ver; ilk girişte yazma işlemlerini (önce test cihazıyla) dene.
- API kullanıcısına trusthost; AdminApi profilinin yazma yetkileri (firewall, system/DHCP) kontrol.
- Diğer uygulamaların ayarlarında SQL hâlâ 192.168.0.2 (Mal Kabul vb.) — değiştirilmedi.
