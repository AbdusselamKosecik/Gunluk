
## 192.168.1.3 (ADAOSRV) RDP bağlanmıyor
- **Belirti:** Kullanıcı (10.250.10.178, ADAO\it) 1.3'e RDP ile bağlanamıyor.
- **Ağ kontrolü:** Ping, 3389, 445, 5985 açık (hyperv04.cred ile WinRM çalışıyor).
- **Tespit:**
  - ADAOSRV (HP sunucu, ADAO domain controller, DomainRole=5, RDS rolleri kurulu) **15:09'da beklenmedik kapanmış**.
    - Kernel-Power 41, EventLog 6008. Açılış 15:12.
    - Agentless Management Service 15:12:49: 527 "Critical Temperature Threshold Exceeded", 5135 "Server Critical Fault: CPU Thermal Fault".
    - KP41 geçmişi (60 gün): 01.11, 12.11 ×3, 26.11, 03.12 08:39, 04.12.
  - Açılıştan sonra RDP'de `1149 User authentication succeeded` var ama LSM'de oturum yok (quser boş), RdpCoreTS 142/226 "TCP socket READ failed, error 64".
  - **Tssdis (RD Connection Broker)** açılışta 15:12:46 başlayıp 15:12:48'de durmuş (StartMode Auto, Stopped). Muhtemelen WID veritabanı henüz hazır değildi. Broker yokken oturum yönlendirilemiyor.
- **Düzeltme:** `Start-Service Tssdis` (15:43).
- **Doğrulama:**
  - Tssdis, RDMS, TScPubRPC, MSSQL$MICROSOFT##WID = Running.
  - SessionBroker/Admin 15:43:09 olay 2080 "Connectivity to the database was restored" (önceki açılışlarda da aynı olay vardı).
- **Ek gözlem:** 192.168.1.132 (ADAO-01) bugün `ADAO-01\Administrator` ile 1.190 kez yanlış şifre denemiş (4625, 0xc000006a, type 3). O makinede kayıtlı eski bir kimlik bilgisi var (ağ sürücüsü/servis).
- **Açık:**
  - Termal hata: fan, toz, oda sıcaklığı ve iLO IML kontrol edilmeli; sunucu tekrar tekrar kapanıyor.
  - Tssdis gecikmeli başlatma ya da kurtarma ayarı (`sc failure Tssdis`) düşünülebilir.

## 1.3 ADAOSRV log incelemesi (16:07) — ikinci kapanma
- **Donanım:** HPE ProLiant ML30 Gen10 Plus, Xeon E-2314 (4 çekirdek), Windows Server 2019 Standard.
- **İkinci kapanma:** 15:52:19'da beklenmedik kapanma (6008), 16:03:22'de açılış (11 dk kapalı).
  - 15:40–15:52 System ve Application loglarında hiçbir uyarı yok: tamamen ani kesilme.
  - Minidump ve MEMORY.DMP yok → yazılım çökmesi (BSOD) değil, donanımsal kesme (termal koruma veya güç).
- **İlk kapanma (15:09) IML kayıtları (AMS):**
  - 527 "Critical Temperature Threshold Exceeded"
  - 5135 "Server Critical Fault: CPU Thermal Fault, Processor 1"
  - 514 "Server is operational again after thermal shutdown"
  - 12809 "Unexpected Shutdown and Restart"
  - 15:52 için yeni IML olayı düşmedi (AMS yalnızca açılışta okunanları yazıyor olabilir; iLO IML'ine bakılmalı).
- **Yük:** CPU %19–26, sqlservr 12 GB. Düşük yükte termal hata → soğutma arızası şüphesi (CPU fanı/soğutucu, toz, termal macun, kasa fanı).
- **Diğer:**
  - 4870 "SSD wear status Ok/Other" iki SATA diskte sürekli gidip geliyor (HPE dışı SSD'lerde AMS okuma tutarsızlığı olabilir).
  - sut.exe ve NetworkCap.exe her açılışta çöküyor (HPE araçları, kritik değil).
  - WID 17890 (bellek page-out).
- **Şimdi:** Tssdis bu açılışta kendiliğinden çalışıyor; it (16:04) ve administrator (16:05) oturumları açık.
- **Öneri:** Yerinde fan ve soğutucu kontrolü ve iLO IML/sıcaklık sensörleri incelenmeli. Sorun giderilene kadar SQL/RDS yükü dikkatle izlenmeli.
