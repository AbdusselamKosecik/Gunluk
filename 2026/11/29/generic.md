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

### 3. Tanımsız cihazları ayrı ağa alma (192.168.251.0/24, gateway yok)
- **Neden:** Kullanıcı: tanımsız cihazlar (telefonlar) IP alsın ama internete çıkamasın ve 0.x aralığını işgal etmesin ("tanimsiz cihazlar baska networkte kalsin, bu aralik bize lazim").
- **Tanımlı liste:** "telefon harici hepsi" → geçerli MAC'li 37 rezervasyon (0.227 `0d` ve 0.228 `05` geçersiz MAC olduğu için atlandı) + 11 cihaz (0.61, .62, .74, .76, .83, .112, .120, .185, .193, .224, .235). Toplam 48 MAC. Liste: `2026/11/29/dhcp_tanimli_mac.csv`. Dışarıda kalanlar: sabit MAC'li 7 telefon + rastgele MAC'li cihazlar.
- **Yedek:** 0.3'te `Export-DhcpServer -File C:\Yedek\dhcp_yedek_20261129.xml -Leases`.
- **Ön kontrol:** Sunucu genelinde seçenek yok. Router (3) / DNS (6) yalnızca 0.0 kapsamında. Böylece yeni kapsam gateway miras almaz.
- **Uygulama** (0.3'te WMI `Win32_Process.Create` + EncodedCommand, transcript `C:\Windows\Temp\dhcp_dump\adim2.txt`):
  ```powershell
  Add-DhcpServerv4Scope -Name 'Tanimsiz' -StartRange 192.168.251.10 -EndRange 192.168.251.250 -SubnetMask 255.255.255.0 -LeaseDuration 08:00:00 -State InActive
  Add-DhcpServerv4Superscope -SuperscopeName 'Modfex' -ScopeId 192.168.0.0,192.168.251.0
  Add-DhcpServerv4Policy -Name 'Tanimli' -ScopeId 192.168.0.0 -Condition OR -MacAddress (@('EQ') + <48 MAC, tiresiz>)
  Add-DhcpServerv4PolicyIPRange -ScopeId 192.168.0.0 -Name 'Tanimli' -StartRange 192.168.0.51 -EndRange 192.168.0.250
  Set-DhcpServerv4Scope -ScopeId 192.168.251.0 -State Active
  ```
  Mantık: 0.0 kapsamının tüm aralığı politikaya ait. Politikaya uymayan istemci 0.0'dan adres alamaz ve superscope'taki 251'e düşer. 251'de router/DNS seçeneği yok, yani internet de 0.x de erişilemez.
- **Geçiş:** Listede olmayan 137 aktif 0.0 kirası `Remove-DhcpServerv4Lease` ile silindi (liste `C:\Windows\Temp\dhcp_dump\silinen_kiralar.csv`). 0.0'da 47 aktif kaldı.
- **Geri alma:** `Remove-DhcpServerv4Policy -ScopeId 192.168.0.0 -Name Tanimli` (gerekirse `Remove-DhcpServerv4Superscope -SuperscopeName Modfex`, `Remove-DhcpServerv4Scope -ScopeId 192.168.251.0 -Force`) veya `Import-DhcpServer` ile yedekten.
- **Yeni cihaz ekleme:** `Set-DhcpServerv4Policy -ScopeId 192.168.0.0 -Name Tanimli -MacAddress (@('EQ') + mevcut + yeni)`. Tam liste yeniden verilir.
- **Bilinen açık:** 0.x IP + 0.5 gateway'i elle giren cihaz yine çıkar. Kalıcı çözüm router (0.5) tarafında.

### 4. Geri alındı (251 ağı)
- **Neden:** Kullanıcı, 251'deki cihazların 0.x'e erişmesini istedi. Bu router (0.5) tarafında 251.1 + firewall kuralı ya da 0.3'te RRAS gerektiriyor. Kullanıcı bunun yerine değişikliğin geri alınmasını seçti.
- **Komutlar** (0.3, transcript `C:\Windows\Temp\dhcp_dump\geri_al.txt`):
  ```powershell
  Remove-DhcpServerv4Policy -ScopeId 192.168.0.0 -Name Tanimli
  Remove-DhcpServerv4Superscope -SuperscopeName Modfex
  Remove-DhcpServerv4Scope -ScopeId 192.168.251.0 -Force
  ```
- **Sonuç:** Yalnız 192.168.0.0 kapsamı (.51–.250, 1 gün), politika yok, seçenekler eskisi gibi (3=0.5, 6=0.5/0.3/0.2). Kaldırma anında 251'de 13 kira vardı. Bu cihazlar IP yenilerken 0.x alacak (en geç 8 saat; Wi-Fi kapat/aç hemen). Silinen 137 eski kira geri yüklenmedi; cihazlar yeniden bağlandıkça 0.x'ten yeni kira alır.
- **Sonraki adım (istenirse):** Router modeli öğrenilip 251.1 + "251→0.x izin, 251→WAN yasak" kuralı.
