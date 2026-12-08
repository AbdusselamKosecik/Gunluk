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

### 2. Telefon policy 2'ye uyuyor ama internet yok (18:08)
- **Belirti:** Oturumlar TurkeyMAC (policy 2) ile eşleşiyordu ama lan2 (WAN2) üzerinden çıkıyordu. Diğer Wan1-Izinli cihazları wan'dan çıkıyor.
- **Neden:**
  - SD-WAN kuralı 1 "Oncelik" (kaynak: Wan1-Izinli → wan) bu telefonu tanımıyordu.
  - Firewall politikası, adres nesnesindeki iki MAC'i de eşleştiriyor. SD-WAN kuralı ise pratikte yalnızca ilk MAC'i (eski 5e:50…) kullanıyor gibi davrandı.
  - Kanıt: kural yeniden kaydedilip oturumlar kapatıldıktan sonra da trafik lan2'den çıkmaya devam etti.
- **Ne yapıldı:**
  - Yeni adres nesnesi oluşturuldu: `Ercihan-bey-tel_24d6` (type mac, 68:30:36:3f:24:d6). `Wan1-Izinli` grubuna eklendi (41 üye).
  - `Ercihan-bey-tel_93e7` tekrar tek MAC'e döndü (5e:50:c4:c2:93:e7).
  - SD-WAN kuralı 1 aynı kaynakla yeniden kaydedildi (PUT, değişiklik yok).
  - Telefonun oturumları API ile kapatıldı (`monitor/firewall/session/close`).
- **Sonuç:** Yeni oturumlar policy 2 → wan üzerinden çıkıyor.
- **Ders:** MAC tipi adres nesnesine birden fazla MAC yazılmamalı; her MAC için ayrı nesne açılmalı.
