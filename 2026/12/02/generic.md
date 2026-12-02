# generic — 2026-12-02

## Bağlam
Ağ 192.168.0.0/24'ten 10.250.0.0/16'ya taşındı; eski dosya sunucusu 192.168.0.3 (DATASRV) artık 10.250.1.2. AD'deki eski adresler güncellenecek. Uzaktan erişim: MODFEXSRV Tailscale IP'si 100.119.104.122 (= 10.250.1.1). 10.250.1.2'ye doğrudan erişim yok, işlemler MODFEXSRV üzerinden yapıldı.

## Yapılanlar

### 1. AD kullanıcı home klasörleri 192.168.0.3 → 10.250.1.2
- **İstek:** "tüm kişilerde eklenen diskleri `\192.168.0.3\Users Folder\<ad>` yerine `\10.250.1.2\Users Folder\<ad>` yap, tüm gruplara ve kişilere".
- **Tespit:** 53 kullanıcıdan 40'ında `homeDirectory` = `\192.168.0.3\Users Folder\<ad>`, `homeDrive` = U:. profilePath/scriptPath boş. `\10.250.1.2\Users Folder` altında 40 klasörün hepsi var (`nourhançhany` dahil; nourhan.hany'nin klasör adı bu, aynı bırakıldı).
- **Yöntem:** Uzak oturumda (DCOM Win32_Process) çalışan betik. Çift atlama (double hop) sorunu yüzünden `DirectoryEntry('LDAP://10.250.1.2', user, pass)` açık kimlikle kullanıldı. Ön ek `\192.168.0.3\` → `\10.250.1.2\`.
- **Tuzaklar:**
  - LDAP filtresinde `\` için `\5c` yazılmalı; `\5c` hiçbir şeyle eşleşmedi.
  - Bir deneme geç bitti ve 5 kullanıcıyı (mohamed.hassan, ibrahim.saied, sedra.khaled, mohamed.mosbeh, mohamed.elsayed) önceden değiştirdi.
  - Çözüm: her satırı `Add-Content` ile anında yazan betik.
- **Yedek:** MODFEXSRV `C:\Yedek\ad_homedirectory_oncesi_20261202_010404.txt` (35 kişi; diğer 5'in eski değeri de aynı kalıpta: `\192.168.0.3\Users Folder\<sam>`).
- **Doğrulama:** Yeniden okundu; 40/40 `\10.250.1.2\...`, 192.168.0.3 kalmadı.

### 2. GPO "Map Drive Z" (Z: Modfex Data)
- **Tespit:** SYSVOL'a IP ile erişim "Access denied" (SYSVOL hardened path, Kerberos ister). `\datasrv.modfextr.local\SYSVOL\modfextr.local` ile erişildi. GPO'lar: Default Domain, Default DC, Map Drive "Z" `{707544F4-5B81-4910-B73F-2E9EE14F47FD}`, disable ICS. Logon script yok. Tek eski adres: Drives.xml `path="\192.168.0.3\Modfex Data"` (Z:, action U).
- **Ne yapıldı:**
  - `\10.250.1.2\Modfex Data` var (26 klasör).
  - Drives.xml'de path `\10.250.1.2\Modfex Data` yapıldı.
  - GPO kullanıcı sürümü +1: GPT.INI ve LDAP `versionNumber` 262144 → 327680. İstemciler ancak sürüm değişince GPP'yi yeniden işler.
- **Yedek:** MODFEXSRV `C:\Yedek\gpo_mapdriveZ_20261202\` (Drives.xml, GPT.INI).

## Açık kalanlar
- İstemcilerde etki: home (U:) sonraki oturum açışta, Z: `gpupdate /force` + oturum kapat/aç ile gelir.
- Önceki günün açıkları (AP SSH bilgisi, FortiGate internet kuralı, DNS temizliği) duruyor.

### 3. FortiGate SSL CA sertifikası kuruldu (bu PC + 10.250.1.1)
- **İstek:** "fortigate kurulumunu çalıştır, sonra arkada sunucuya 10.250.1.1'e kur".
- **Dosya:** `Downloads\Fortinet_CA_SSL.cer`. CN=FGT30GTK25018374, öz-imzalı, 21.02.2026–22.02.2036, thumbprint `969FB3C0C4524BD088B870EC16ABE9F52DBE2715`. FortiGate SSL denetiminin CA'sı. 30.11 yapılandırmasında politikalar `certificate-inspection` kullanıyor; `deep-inspection` profili tanımlı ama kullanılmıyor. Deep inspection'a geçilirse sertifika uyarısı çıkmasın diye gerekli.
- **Bu PC:** `certutil -addstore Root` (UAC ile, LocalMachine\Root). Normal oturum Access denied verdi.
- **10.250.1.1:** dosya `C:\Windows\Temp\` altına kopyalandı. `Import-Certificate -CertStoreLocation Cert:\LocalMachine\Root` (DCOM Win32_Process) → OK.
- **Doğrulama:** iki makinede de LocalMachine\Root'ta thumbprint mevcut.
- **Açık:** DATASRV (10.250.1.2) ve diğer PC'ler için en temizi GPO: Default Domain Policy → Computer → Public Key Policies → Trusted Root.

### 4. FortiGate site-to-site VPN'lerde Phase 2 kalkmıyor — teşhis (değişiklik yapılmadı)
- **Erişim:** https://10.250.0.1:4443, oturum `/logincheck` + `ccsrftoken` çerezi → `X-CSRFTOKEN` başlığıyla REST API (`monitor/vpn/ipsec`, `cmdb/vpn.ipsec/phase1-interface|phase2-interface`, `log/memory/event/vpn/raw`). SSH (22) LAN'dan kapalı.
- **Tüneller:** Mısır-Duzce (178.244.240.218, uzak 192.168.1.0/24), IstanbulMIsir (78.189.171.11, uzak 192.168.4.0/24), Tunnel (169.254.1.1, uzak 192.168.1.0/24, kullanılmayan kopya). Hepsi IKEv1 main, PSK, DH 14/5. P1 kalkıyor, P2 down.
- **Log:** FortiGate her ~1 dakikada quick mode başlatıyor (initiator, stage=1, sonra devam yok). ~45 sn sonra uzak taraf P1 SA'yı siliyor. Döngü sürekli.
- **Kök neden:** 30.11 yedeğinde `*_local_subnet_1` = 192.168.0.0/24. Ağ taşınınca 10.250.0.0/16 yapılmış. Uzak uçlar (Düzce, İstanbul) hâlâ Mısır'ı 192.168.0.0/24 bekliyor → P2 seçicileri (proxy-id) uyuşmuyor, uzak taraf teklifi reddediyor.
- **Çözüm (uzak uçlarda):** Düzce ve İstanbul cihazlarında Mısır tünelinin remote subnet'i 192.168.0.0/24 → 10.250.0.0/16 (policy/route adres nesneleri dahil). Bizim taraf doğru.
- **Ek bulgu:** Düzce için firewall policy 4 (`vpn_Mısır-Duzce_local_0`, lan→Mısır-Duzce) ve 5 (`vpn_Mısır-Duzce_remote_0`) 30.11 yedeğinde var, şimdi yok. P2 kalksa bile Düzce trafiği geçmez; geri eklenmeli.
- **Diğer:** RIB'de iki varsayılan rota var (wan 196.204.119.89 ve lan2 192.168.50.1).
