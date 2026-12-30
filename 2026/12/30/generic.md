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
