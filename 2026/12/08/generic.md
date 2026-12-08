# generic — 2026-12-08

## Bağlam
Mısır ağında Ercihan Bey'in telefonu (10.250.10.130) internete çıkamıyordu.

## Yapılanlar

### 1. iPhone internete çıkamıyor (10.250.10.130)
- **Neden:** İnternet çıkışı MAC adresine bağlı izin listeleriyle veriliyor:
  - policy 2 "TurkeyMAC" → adres grubu `Wan1-Izinli` (40 MAC)
  - policy 1 "Genel" → adres grubu `Wan2-Izinli` (27 MAC)
- **Teşhis:**
  - Listede kayıtlı adres: `Ercihan-bey-tel_93e7` = 5E:50:C4:C2:93:E7. Bu, iOS'un "Özel Wi-Fi adresi" özelliğinin ürettiği rastgele MAC.
  - Telefon şu an gerçek MAC'iyle bağlanıyor: 68:30:36:3F:24:D6 (DHCP adı iPhone-Ercihan, 10.250.10.130).
  - Bu MAC hiçbir izin listesinde olmadığı için trafik hiçbir politikaya uymuyor ve varsayılan engel kuralına düşüyor.
- **Ne yapıldı:** FortiGate API ile adres nesnesine ikinci MAC eklendi. Eski MAC de korundu.
  ```
  PUT /api/v2/cmdb/firewall/address/Ercihan-bey-tel_93e7
  {"macaddr":[{"macaddr":"5e:50:c4:c2:93:e7"},{"macaddr":"68:30:36:3f:24:d6"}]}
  ```
  - Geri almak için: macaddr listesini yalnızca 5e:50:c4:c2:93:e7 olarak bırakmak yeterli.
- **Sonuç:** Hemen ardından telefonun oturumları policy 2 ile dışarı çıkıyor (2 oturum).

## Kararlar / not
- iPhone ve Android'lerde Wi-Fi ayarındaki özel/rastgele MAC değişince internet kesiliyor. Şirket Wi-Fi'sinde bu özellik "Kapalı" ya da "Sabit" olmalı.
