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
