# generic — 2026-12-30

## İstanbul ofisi → Düzce 1.4 RDP kopması (teşhis, ayar değişmedi)
- **Durum:** PC İstanbul ofisinde, `eticaret_5G` Wi-Fi, 192.168.4.44; ağ geçidi 192.168.4.1. 192.168.1.x'e siteler arası tünelle (~42-50 ms) gidiliyor. RDP 08:58:40'ta düştü (4360).
- **Ölçüm (0,5 sn'de bir, 450 ms zaman aşımı):**
  - PC → 192.168.4.1, 1.1.1.1: 0-1 kayıp. PC → 192.168.1.1/1.3/1.4: 147'de 14-18, 167'de 16-24 kayıp; hepsi aynı anda, ~20 sn'de bir 1,5-3 sn.
  - PC → 85.96.181.209 (Düzce genel IP): 167'de 6-7 kayıp, aynı anlarda.
  - Düzce 1.4 → FortiGate, modem, 1.1.1.1, TT DNS: 0/170. 1.4 → 192.168.4.1: 1/170.
  - 1.4'te ham soket ile sayım: PC'den 129 istek gitti, 129'u ulaştı, 129 cevap çıktı, 15'i 450 ms içinde dönmedi → sorun DÖNÜŞ yolunda (Düzce → İstanbul).
  - Son 70 sn'lik pencerede (4 sn zaman aşımı) 138'de 1 kayıp: sorun aralıklı; önceki kayıpların ne kadarı gecikme bilinmiyor.
- **Sonuç:** 1.4 ve PC'nin interneti değil. Aday: Düzce çıkışı/FortiGate tüneli veya İstanbul FortiGate'in tüneli. Kesinleştirmek için FortiGate log'ları gerekli (İstanbul: 192.168.4.1:4443, Düzce: 192.168.1.1:443).
- **Düzeltme:** 28.12'deki "ev ISS'si ↔ TT güzergâhı" sonucu tek başına yeterli olmayabilir; İstanbul ofisi TT üzerinden gittiği hâlde Düzce'ye benzer kayıp var.

### İstanbul FortiGate (MODASIMA-FW01, FGT80E) incelemesi — salt okunur
- CPU %2, bellek %54, 419 oturum; wan1/port1 hata sayacı 0. wan1 → modem 192.168.2.1.
- Tünel `IST-DZC-VPN`: wan1 → 178.244.240.218 (Düzce'nin ikinci hattı), 3,3 gündür kesintisiz, p2 up. DPD on-demand 3x20 sn. Rota 192.168.1.0/24 → IST-DZC-VPN.
- Tünelde toplam gelen 18,6 GB / giden 0,6 GB. Hat dolması varsayımı ÇÜRÜDÜ: kopma anlarında tünel trafiği ~0, wan1 < 1 Mbit/s, gecikme önceden artmıyor; 3-4 sn ani susma.
- Hem 85.96.181.209 hem 178.244.240.218 üstündeki tünel birlikte susuyor; Düzce'nin dışarı çıkışı temiz → en güçlü aday Düzce FortiGate/modem (dışarıdan gelen oturumların cevap yolu). Düzce paneli görülmeden kesin değil.
- **Güvenlik:** SSL VPN (port 10443, kaynak `all`) 11 dakikada 225 başarısız giriş, 198 farklı IP, 185 farklı kullanıcı adı. Dağıtık şifre denemesi. Değişiklik yapılmadı, kullanıcı onayı bekliyor.
