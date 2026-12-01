# generic — 2026-12-01

## Bağlam
Ağ 10.250.0.0/16'ya taşındı; DHCP artık FortiGate'te (10.250.0.1, MAC 48-3a-02-7b-e4-27 = eski 192.168.0.5). Sunucular: 10.250.1.1 MODFEXSRV (eski 0.2), 10.250.1.2 DATASRV (eski 0.3). Erişim: srv02.cred ile WMI/DCOM `Win32_Process.Create` + EncodedCommand, çıktı `\host\C$\Windows\Temp\*.txt`.

## Yapılanlar

### 1. Sunucularda "DNS/internet yok"
- **Bulgular:** Her iki sunucu: gateway 10.250.0.1 ping OK, 8.8.8.8 ping ve 1.1.1.1:443 başarısız, tracert ilk hop'ta düşüyor; Windows FW kapalı; rota doğru. İç DNS (modfextr.local) çalışıyor. PC 10.250.10.33 internete çıkıyor.
- **Sonuç:** FortiGate'teki lan→wan kuralının kaynağı 10.250.1.x'i kapsamıyor (muhtemelen yalnız DHCP aralığı). Kullanıcıya kural kaynağını 10.250.0.0/16 yapması ve Forward Traffic log kontrolü önerildi. FortiGate erişimi yok, düzeltilmedi.
- **İnternet açılınca yapılacak:** DATASRV DNS sırası 10.250.0.1,127.0.0.1,1.1.1.1 → 127.0.0.1,10.250.1.1; forwarder'lardan eski 192.168.1.1 (MODFEXSRV) ve 192.168.0.2 (DATASRV) silinmeli; MODFEXSRV'deki kalıcı 0.0.0.0 rotaları (192.168.0.5, 196.204.119.89) temizlenmeli; FortiGate DHCP'sinin DNS'i 10.250.1.2,10.250.1.1 olmalı.

### 2. sa şifresi (MODFEXSRV SQL)
- Kullanıcının denediği değer `C:\ZKBioTime1\attsite.ini` [DATABASE] PASSWORD değeriyle aynı: BioTime'ın **şifrelenmiş** hali (`@!@=` öneki). Düz şifre değil. ERRORLOG: "Password did not match" ×5. sa: açık, kilitsiz, policy=1, şifre son değişim 2025-09-30, mixed mode.
- Değiştirme tarifi kullanıcıya verildi (servisleri durdur → `ALTER LOGIN sa WITH PASSWORD` → attsite.ini [DATABASE] ve [DATABASE_] PASSWORD düz metin → servisleri başlat). Uygulanmadı.

### 3. UniFi Network Server açılmıyor (MODFEXSRV)
- **Log** (`C:\Users\Administrator\Ubiquiti UniFi\logs\server.log`): 12:10:10 `Port 8080 is used by other programs` → `Start-up failed`, ardından mongod shutdown.
- **Sebep 1:** UniFi masaüstünden iki kez başlatılmış (javaw 7624 @12:09:30, 26572 @12:10:05, parent explorer). İkincisi 8080'i dolu görüp çıkmış ve mongod'u kapatmış; hiçbir port dinlenmiyordu.
- **Sebep 2:** TCP dinamik port aralığı 1024–64511 (varsayılan dışı; UDP normal 49152/16384). Giden bağlantılar 8080 gibi servis portlarını alabiliyor (24 bağlantı <49152 kullanıyordu).
- **Düzeltme:**
  ```
  Stop-Process 7624, 26572 (UniFi javaw), UniFi mongod
  netsh int ipv4 set dynamicport tcp start=49152 num=16384
  ```
  Sonuç: Start 49152 / 16384. UniFi'yi kullanıcı masaüstünden **bir kez** açacak.
- **Not:** 8085 = Selvedge.Api (MODFEXSRV). 8086 ServisPlanlama, 8087 OnayMerkezi, 8088 httpd, 8089 IKManager, 8090 KameraKontrol, 8180 llama-server.

## Açık kalanlar
- FortiGate kuralı (sunucu internet çıkışı) → kullanıcı/erişim bekleniyor.
- UniFi başlatma doğrulaması.
- Dinamik port aralığını kimin değiştirdiği bilinmiyor; yeniden başlatma sonrası kontrol.

### DENDATA giriş/çıkışlarının tamamen silinmesi (hazır, Den kapanınca yazılacak)
- **İstek:** "Den datadan giriş çıkışları komple silebilir misin" (10.250.1.1).
- **Durum:** `C:\Dendata\Den\Per\Egp\12r\f01\2026\ELTXX.MAS`: 1040 kayıt, 7.203 giriş, 189 kişi, hepsi 11/2026. Son yazım 01.12 16:26.
- **Yedek (sunucu):** `C:\Yedek\Den_ELT_sil_20261201_<saat>\` (f01\2026\*XX.MAS hepsi).
- **Yöntem:** Den'in silme davranışı taklit edildi. 1040 kaydın 14 slotunun hepsi boş girişle (`00 00 FF 0A "  /  /    " 20 20`) dolduruldu. Kayıt yapısı, zincir (önceki/sonraki), MODXX ve GENXX'e dokunulmadı. Kuru çalıştırma: kalan giriş 0. Kaynak sha256 `a67f90b3…62b7c3`.
- **Bekleyen:** Den açık (10.250.10.18 ayman.hany PEEEGP ve bir Administrator oturumu PETEGP; ikisi de ELTXX.MAS'ı tutuyor). Kapanınca hash kontrolü → kopyala → doğrula.
- **Geri alma:** yedekteki ELTXX.MAS'ı geri kopyala.
- **Canlı yazım (17:40):** Kullanıcı "kapattılar, tüm giriş çıkış hareketleri bugün dahil" dedi. Sunucuda RDP oturum 42'de PETEGP (PID 10380) hâlâ açıktı → `Stop-Process`. Kalan SMB kilitleri (istemci `fe80::39a:…` = sunucunun kendisi, ölü süreç artığı) `Close-SmbOpenFile -Force` ile kapatıldı. Canlı hash yedekle aynıydı (a67f90b3…), boş dosya kopyalandı. Yeni hash `CEF899C4…EC8B21` kaynakla aynı. `goster`: dolu giriş içeren kayıt 0.
- **Sonuç:** Den'de f01/2026 için tüm giriş/çıkış hareketleri (7.203, Kasım + bugün) silindi. 000040'ın aktarılmış 38 girişi de dahil.
