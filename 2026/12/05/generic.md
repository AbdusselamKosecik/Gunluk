
## Mısır–Düzce site-to-site VPN sürekli kopuyor (teşhis, değişiklik yok)
- **Erişim:** FortiGate 10.250.0.1:4443 REST API.
  - POST `/logincheck` → `ccsrftoken` → `X-CSRFTOKEN`.
  - Betik: scratchpad `fgt\fgt.py`, şifre `FGTPW` ortam değişkeniyle verildi.
- **Gözlem (05.12 07:28–10:29, bellekteki son 1000 VPN olayı):**
  - Mısır-Duzce (178.244.240.218) 4 kez düştü: 07:37, 08:51, 08:54, 10:21. Hepsi `IPsec DPD failure` ile.
    - P1 ayarı: dpd on-demand, retry 3 × 20 sn. Her seferinde 20–30 sn içinde kendiliğinden tekrar kuruluyor.
  - IstanbulMIsir de 07:36'da aynı anda DPD failure verdi → sorun Düzce tarafında değil, bizim WAN'da.
  - SD-WAN health-check **Wan1_Check** (wan, ping 8.8.8.8 + 1.1.1.1; interval 500 ms, failtime 5, recoverytime 5):
    - 3 saatte **62 kez dead**, toplam 1.622 sn (~27 dk). En uzun kesinti 146 sn (08:50). Saat başı 13–22 kesinti.
    - Monitör sayaçları: sent 129.445 / received 121.369 → **%6,2 paket kaybı**. Gecikme 35 ms.
  - Her DPD failure'dan önceki 2 dakikada 52–146 sn'lik bir WAN dead aralığı var (birebir eşleşme).
  - Health-check `update-static-route enable`: wan dead olunca wan default rotası kalkıyor, trafik lan2 (192.168.50.1) default'una düşüyor. IPsec wan'a bağlı olduğu için tünel o sürede ayakta tutulamıyor.
  - WAN arayüzü: 196.204.119.92/29, gw .89; link **100 Mbps** full duplex (auto); rx/tx error 0.
  - Ek: eski "Tunnel" (169.254.1.1) Düzce ile aynı selector (10.250.0.0/16 ↔ 192.168.1.0/24), 3 saatte 351 başarısız P1 denemesi; statik rota seq 3.
- **Kök neden:** Mısır WAN hattında sık, kısa kesintiler ve paket kaybı (ISS veya fiziksel hat).
- **Öneriler (onay bekliyor):**
  1. ISS'ye hat kaydı açılması; kablo/port kontrolü (100 Mbps link).
  2. Wan1_Check'i yumuşatmak: interval 1000 ms, failtime 10, recoverytime 10.
  3. Mısır-Duzce DPD: retry 5 × 20 sn.
  4. Eski "Tunnel" P1/P2, statik rota seq 3 ve adres nesnelerini silmek.
