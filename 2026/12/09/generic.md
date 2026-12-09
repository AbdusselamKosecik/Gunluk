
### Frederic için 08–09.12 özeti (WhatsApp metni)
- **Neden:** Müşteriye WhatsApp ile iletilecek iş özeti istendi.
- **Kaynak:** Günlük dosyaları:
  - 2026/12/08: `techioMES.md`
  - 2026/12/09: `FredericModule.md`, `fredericbarcodecheck.md`, `techioMES.md`, `muftelif.md` (SentezPlaning), `timecraft.md`
- **Not:** Özete iç IP adresleri, şifreler ve commit numaraları konmadı. Modfex projeleri (bantdurumekrani, kontrolpanosu, IKManager, modfex-apparel) kapsam dışında tutuldu.

### Ercihan Bey'in telefonu yine internete çıkamıyor (08:35)
- **Neden:** Kullanıcı, telefonun yine internete giremediğini bildirdi. Önceki gün (08.12) çözülmüştü: gerçek MAC `68:30:36:3f:24:d6` için `Ercihan-bey-tel_24d6` objesi açılıp `Wan1-Izinli` grubuna eklenmişti.
- **Kontrol (FortiGate REST, scratchpad `fgt/fgt.py`; şifre yalnızca FGTPW env ile):**
  - `Ercihan-bey-tel_24d6` ve `_93e7` objeleri yerinde, ikisi de `Wan1-Izinli` (41 üye) içinde. Yani kural tarafı sağlam.
  - DHCP'de 10.250.10.130 kirası hâlâ `68:30:36:3f:24:d6 iPhone-Ercihan` adına kayıtlı, ama yaklaşık 14 saattir yenilenmemiş.
  - Telefon **ARP tablosunda yok** ve toplam 1826 oturumun hiçbiri 10.250.10.130'a veya iki MAC'ten birine ait değil. Yani telefon şu an FortiGate'e bu MAC ile hiç trafik göndermiyor.
  - Sahadaki neredeyse bütün cihazlar son yaklaşık 22 dakikada yeniden DHCP almış; toplu bir Wi-Fi kopması veya yeniden bağlanma olmuş gibi görünüyor.
  - O sırada ağda olan, izin listesinde bulunmayan iPhone'lar:
    - 10.250.10.108 `9e:a1:91:b4:e5:42`
    - 10.250.10.65 `04:bf:d5:7a:7c:75`
    - 10.250.10.143 `b6:4f:29:bb:c4:bb`
- **Tahmin:** Telefon yeniden bağlanırken yeni bir "Özel Wi-Fi adresi" (rastgele MAC) üretti ya da Wi-Fi'a hiç bağlı değil. Kurala hiçbir değişiklik yapılmadı.
- **Kalıcı çözüm önerisi:** Telefonda Ayarlar > Wi-Fi > (ağ) > *Özel Wi-Fi Adresi = Kapalı* yapılırsa telefon gerçek MAC'ini kullanır; bu MAC zaten izinli.
- **Açık:** Telefondaki güncel "Wi-Fi Adresi" öğrenilip doğru MAC teyit edilecek. Bilinmeyen cihazlara tahminle izin verilmedi.
