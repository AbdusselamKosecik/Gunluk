# generic — 2026-12-28

## RDP / VPN kopmaları teşhisi (yalnızca okuma, ayar değiştirilmedi)

- **Belirti:** 192.168.1.3 ve 192.168.1.4 RDP oturumları aynı saniyede düşüyor (Reason 4360). 28.12: 08:23, 08:44, 08:54, 09:03.
- **Ölçüm (saniyede 1 ping):**
  - PC → 1.1.1.1: tüm ölçümlerde 0 kayıp. PC → ev modemi (192.168.250.1): 537 pingde 0 kayıp.
  - PC → merkez sunucuları: 537'de 64 kayıp, 6–13 sn'lik bloklar.
  - PC → merkez genel IP'si (VPN dışı): tünelle aynı anda kesiliyor → sorun FortiClient değil.
  - Eşzamanlı 95 sn ölçüm: PC → merkez genel IP 15/94 kayıp; PC → Türk Telekom DNS 195.175.39.39 ve .40 aynı bloklarda 5/94 kayıp.
  - Aynı anda merkezin içinden (192.168.1.4): FortiGate, modem, 8.8.8.8, 195.175.39.39 → hepsi 0/95 kayıp.
- **Sonuç:** Kesinti, evdeki ISS ile Türk Telekom arasındaki güzergâhta. tracert 3 ms'den 72 ms'ye çıkıyor (67.220.149.93, 89.149.183.254, 212.222.126.9 üzerinden; muhtemelen yurt dışı).
- **Not:** Sunucu 1.4'ün saati PC'den ~108 sn ileride; log karşılaştırırken düşülmeli.
- **Ayrı konu:** 26.12 15:16, 15:43, 17:34, 18:26 kopmaları merkezde, Adao Wi-Fi'ında (PC 192.168.1.143) oldu. PC'de o anlarda Wi-Fi/sistem olayı yok; nedeni kanıtlanmadı.

### Açık kalanlar
- ISS'ye kayıt açmak; telefon hotspot'u ile karşılaştırma.
- Merkezde kablolu ve Wi-Fi eşzamanlı ping testi.
