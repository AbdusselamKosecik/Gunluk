# generic — 2026-12-06

## Bağlam
05.12'deki Düzce VPN kopma teşhisinden sonra kullanıcı güncel ağ topolojisini istedi.

## Yapılanlar

### 1. Ağ topolojisi çıkarıldı
- **Neden:** Mısır, Düzce ve İstanbul ağlarının güncel durumunu tek bir şemada görmek.
- **Ne yapıldı:**
  - Mısır FortiGate-30G (10.250.0.1:4443, v7.2.11, standalone) REST API'sinden şunlar okundu:
    - arayüzler, yönlendirme tablosu, IPsec tünelleri
    - DHCP kiraları (131) ve cihaz envanteri (155 kayıt)
  - Düzce MDSMHYPERV'de (192.168.1.4, WinRM, hyperv04.cred) şunlar okundu: IP yapılandırması, VM listesi, vSwitch'ler, ARP tablosu, traceroute.
  - Hepsi tek bir HTML şemaya ve tablolara dönüştürüldü.
- **Komutlar:**
  ```bash
  # parola yalnızca ortam değişkeninde (FGTPW); dosyaya yazılmadı
  python fgt.py cmdb/system/interface monitor/system/interface monitor/router/ipv4 cmdb/system/zone
  python fgt.py monitor/system/dhcp "monitor/user/device/query?count=1000" cmdb/system/ha monitor/system/status
  ```
  ```powershell
  Invoke-Command -ComputerName 192.168.1.4 -Credential (Import-Clixml ~\hyperv04.cred) { Get-VM; Get-VMSwitch; Get-NetNeighbor; Test-NetConnection 8.8.8.8 -TraceRoute }
  ```
- **Sonuç:**
  - Mısır:
    - WAN1 196.204.119.92/29 (gw .89, 100 Mbps); WAN2 lan2 192.168.50.2 (router .1).
    - LAN hard-switch 10.250.0.0/16.
    - Bloklar: .1.x sunucular ve AP'ler, .2.x yazıcılar, .5.x kameralar, .10.x DHCP istemcileri.
    - HPE Instant On switch 10.250.10.161 adresini DHCP'den alıyor.
  - Düzce:
    - FortiGate 192.168.1.1, ISS modemi 192.168.2.1'in arkasında (çift NAT).
    - ADAOSRV .3; MDSMHYPERV .4/.5.
    - VM'ler: 2016_LOGO .11 ve debian .141 çalışıyor; 2026_FS, MDSM_AD, RDP_Server03 ve RDP_Server04 kapalı.
    - PDKS .107.
  - Tüneller:
    - Mısır-Duzce açık.
    - IstanbulMIsir (78.189.171.11 → 192.168.4.0/24) kapalı.
    - "Tunnel" (169.254.1.1) eski bir kayıt.
    - VPN, New VPN ve VPNTur dial-up olarak tanımlı, bağlı istemci yok.
- **Güncelleme (12:59):** Kullanıcı isteğiyle Tailscale şemadan çıkarıldı (v2).
- **Güncelleme (13:01):** Düzce adres planı ve iç detayları çıkarıldı; Düzce ve İstanbul yalnızca tünel ucu (alt ağ, genel IP, durum) olarak kaldı (v3).
- **Çıktı:**
  - Artifact: https://claude.ai/artifact/CNvnVe92oy2fs3mnV3BRHj
  - Kopya: `OneDrive\Ag_Topolojisi_20261206.html`

## Açık kalanlar
- İstanbul tüneli kapalı. Karşı uç kontrol edilmeli; iç yapısı bilinmiyor.
- Düzce'de .237–.241 arasındaki 4 cihazın (MAC 3C:E3:6B) türü belirsiz.
- Switch'e sabit IP verilmeli; Düzce modemi bridge veya DMZ'ye alınmalı.
- 05.12'deki VPN ayar önerileri hâlâ onay bekliyor.

### 2. Kullanıcı değişikliklerinden sonra yeniden analiz + üç dilli sayfa (13:10)
- **Neden:** Kullanıcı FortiGate'te değişiklik yaptı; sayfa TR / EN / AR olarak istendi.
- **Ne yapıldı:**
  - FortiGate config 12:55 snapshot'ı ile karşılaştırıldı (`fgt.py`: interface, route, ipsec p1/p2, static, sdwan, dhcp server, firewall policy, vip, address, event log).
  - Sayfa dil seçicili (#tr / #en / #ar, Arapçada RTL) olarak yeniden yazıldı (v4).
- **Bulunan değişiklikler (FortiGate saati 12:07–12:09 = TR 13:07–13:09):**
  - Eski "Tunnel" silindi: phase1, phase2, static route 3, policy 6 ve 7.
  - API ile DHCP rezervasyonu eklendi: 10.250.1.67 → HPE Instant On (0c:97:5f:d3:7e:22). Switch yeni adreste ping'e yanıt veriyor.
- **Düzeltme:**
  - İlk sürümde "İstanbul tüneli kapalı" yazıyordu. Bu, 05.12'den kalan `ipsec.json` okunduğu için oluşmuş bir hataydı.
  - Canlı veride IstanbulMIsir ~11 saattir açık.
- **Hâlâ açık olanlar:**
  - WAN1 SLA uyarıları sürüyor: TR 12:17, 12:22, 12:44, 12:53, 13:03. Wan1_Check (500 / 5 / 5) ve DPD (3) değişmedi.
  - VIP WEB_HTTP_80 ve policy 11: internetten 10.250.1.1:80'e erişim açık, gelen trafikte NAT açık.
  - İstanbul için blackhole route yok (Düzce'de seq 5 var, mesafe 254).
  - Tunnel_local_subnet_1 ve Tunnel_remote_subnet_1 adres nesneleri kaldı.
  - FortiGate Cloud auto-join her ~10 dakikada bir başarısız oluyor; Overlay Controller hataları var.
- **Ders:** Teşhiste eski snapshot dosyası kullanılmamalı; durum her seferinde canlı sorgulanmalı.

### 3. Bağımsız HTML dosyası (13:16)
- Sayfa tam bir HTML belgesi olarak kaydedildi (doctype, head, charset; internet yoksa sistem fontlarına düşer): `OneDrive\Ag_Topolojisi_20261206.html`

