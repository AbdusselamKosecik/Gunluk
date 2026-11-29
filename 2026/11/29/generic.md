# generic — 2026-11-29

## Bağlam
Kullanıcı 192.168.0.3 (DATASRV, Windows Server 2016, DHCP) üzerinde tanımsız cihazların (misafir telefonları) internete çıkmasını engellemek istiyor; önce ağdaki MAC listesi istendi. Ayrıca kendi IP'sinin neden sürekli değiştiği soruldu.

## Yapılanlar

### 1. DHCP + ARP MAC dökümü
- **Neden:** MAC beyaz listesi kurmadan önce mevcut cihazları görmek.
- **Ne yapıldı:** Yerelde DhcpServer modülü yok; 0.3'te WMI/DCOM (srv02.cred) ile `Win32_Process.Create` → EncodedCommand PowerShell: `Get-DhcpServerv4Scope/Lease -AllLeases/Reservation/OptionValue/FilterList/Filter/Policy`, `Get-NetNeighbor` → `C:\Windows\Temp\dhcp_dump\*.csv`. Dosyalar `\192.168.0.3\C$` (New-PSDrive -Credential) üzerinden okundu.
- **Excel:** scratchpad `dhcpxl.py` (lease+rezervasyon+ARP birleşimi, MAC ikinci hanesinin 2 biti = rastgele/özel MAC) → `C:\Users\abdus\Desktop\Ag_MAC_Listesi_20261129.xlsx` (sayfa Cihazlar + Özet; boş "Tanımlı (E/H)" sütunu kullanıcı işaretlesin diye).
- **Sonuç:** 193 cihaz: 145 aktif kira, 36 aktif + 3 pasif rezervasyon, 5 DHCP dışı (0.2, 0.5, 0.8, 0.139, 0.241), 3 reddedilmiş, 1 süresi dolmuş. **135'i rastgele MAC** (telefonlar), 127'si aktif kira.
- **DHCP ayarı:** tek kapsam 192.168.0.0/24, havuz .51–.250 (200 adres), kira 1 gün, gateway 0.5, DNS 0.5/0.3/0.2. Filtre listesi Allow/Deny kapalı, policy yok.

### 2. Kullanıcının IP'sinin değişmesi
- Wi-Fi MAC 5c-b4-7e-30-6e-93 kalıcı (rastgele değil), IP 192.168.0.76, DHCP 0.3.
- Sebep: kira 1 gün + havuz ~%90 dolu (çoğu telefon). PC bir günden fazla ağdan ayrılınca adres havuza döner ve başkasına verilir.
- Kullanıcının Wi-Fi DNS'i elle {0.3, 192.168.90.1} ayarlı (DHCP'nin verdiğinden farklı) — not edildi.

## Kararlar
- Henüz 0.3'te değişiklik yapılmadı; kullanıcı onayı bekleniyor.

## Açık kalanlar / sonraki adım
- Kullanıcı Excel'de tanımlı cihazları işaretleyecek → DHCP Allow listesi (Add-DhcpServerv4Filter -List Allow, Set-DhcpServerv4FilterList -Allow $true).
- Kullanıcıya 0.76 rezervasyonu önerildi.
- Kalıcı engel için firewall (0.5) tarafı / ayrı misafir SSID+VLAN değerlendirilmeli.
