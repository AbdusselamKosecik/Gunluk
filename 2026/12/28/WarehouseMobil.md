# WarehouseMobil — 2026-12-28

## Bağlam
0.7.0 cihazlarda; Dep-8, Dep-9, Dep-10 sabahtan beri uygulamayla fatura kesiyor. 06 numaralı yazıcıdan fiş çıkmıyor.

## Yapılanlar

### 1. Yazıcı 06 basmıyor (192.168.1.216)
- **Bulgu:** 216'da bir Hikvision kamera yanıt veriyor (80/443/554/8000), 9100 kapalı. 190–241 arası dolu, baktıklarımızın çoğu kamera. Yazıcı da aynı adresi kullanıyor (menüsünde 216 yazıyor). 36'ya alma denemesi kaydolmadı.
- **Karar (kullanıcı):** kameranın adresi değiştirilecek; öneri 192.168.1.242. Kamera girişini kullanıcı yapacak, NVR'de adres de güncellenmeli. **Henüz yapılmadı.**
- Diğer yazıcılar (30/32/33/34) sabit IP, maske 255.255.255.0, ağ geçidi 192.168.1.1. Bilgisayar bu ağa VPN ile bağlı, ARP görülmez.

### 2. Fişlerim ekranı (0.7.1)
- **İstek:** kesilen fişlerin listesi, basılmayanları yeniden yazdırma, basmazsa yazıcı değiştirme.
- **Ne yapıldı:** `SlipListActivity` (son 3 gün, operatörün 121 faturaları; dokun veya kargo barkodu okut), `SlipPrinter`, `PrinterPicker`. Toplama'daki FİŞ BASILAMADI penceresine YAZICI DEĞİŞTİR eklendi. Basıldı bilgisi cihazda (`slips_wait`/`slips_done`); 0.7.1 öncesi ve başka cihazdan kesilenler "—".
- **Doğrulama:** birim testleri geçti; emülatörde gerçek fiş listesi ve ulaşılamayan yazıcıyla hata yolu denendi. Yeni ekrandan gerçek yazıcıya baskı denenmedi.
- **Paket:** `dagitim/WarehouseMobil-0.7.1.apk` (versionCode 19), henüz dağıtılmadı.
- **Commit:** `8ddcddf`

### 3. Fatura kontrolü
- 26.12 20:36'dan beri uygulamadan 71 fatura (70 Trendyol, 1 Hepsiburada; 10'u çok ürünlü): siparişle tutar/KDV/satır farkı 0, hepsi kapalı, çift numara yok. Masraflı/indirimli örnek hâlâ yok.

### 4. Yazıcı 06 → 192.168.1.36
- Kullanıcı yazıcıyı USB ile 36 yapacak; kamera değişikliğinden vazgeçildi. Uygulama listesinde 216 yerine 36 yazıldı, 0.7.1 paketi yeniden derlendi. **Commit:** `94dcac7`

### 5. Müşteri adı, sipariş numarası, boş raf 00 (0.7.2)
- **İstek:** toplama satırında müşteri adı ve sipariş numarası; boş depo yeri 00 gelmeli.
- **Neden boştu:** raf kaydı hiç olmayan üründe planlama `UD_RAF1`'i NULL bırakıyor (o an tek satır: 00338589). Terminalde raf adımı geçilemiyordu.
- **Ne yapıldı:** `PICK_SQL` boş rafı 00 getirir, cari adı ve `MarketPlaceOrderNo` eklendi (`PickAdapter`, `item_pick_line.xml`). `sp_WM_SiparisFaturala` boş rafta deponun 00 yerini kullanır (önce yalnız 000 arıyordu, o yer yok); canlıya kuruldu. Eski hali: `dagitim/sql-yedek/sp_WM_SiparisFaturala-20261228-oncesi.sql`.
- **Doğrulama:** yeni sorgu canlıda `wm_terminal` ile 202 satır: boş raf 0, carisiz 0, numarasız 0. Emülatörde görünüm.
- **Paket:** `dagitim/WarehouseMobil-0.7.2.apk` (versionCode 20), FreeMDM'e yükleniyor; cihazlara kullanıcı gönderecek.
- **Commit:** `2f747db`

### 6. Yazıcı 06 ağda
- Kullanıcı USB ile ayarladı: ZEBRA06, ZQ620 Plus, SSID Adao, WPA PSK, sabit 192.168.1.36/24, ağ geçidi 192.168.1.1. 9100 açık, durum hatasız; deneme etiketi gönderildi. Kameraya dokunulmadı.

### 7. Toplama sipariş bazlı (0.7.3)
- **İstek:** bir siparişin tüm kalemleri bitmeden ikinciye geçilmesin.
- **Ne yapıldı:** `groupedByOrder()` (`PickEngine.kt`), `SentezRepo.pickList` sonunda. Siparişler ilk ürün koduna, kalemler kendi içinde ürün koduna göre.
- **Doğrulama:** `PickOrderTest`; canlıda 205 bekleyen siparişte 11 çok kalemlinin 11'i eskiden bölünüyordu, yeni sırada 0.
- **Paket:** `dagitim/WarehouseMobil-0.7.3.apk` (versionCode 21), FreeMDM'e yükleniyor.
- **Commit:** `a8e4cab`

### 8. Siparişin içi depo yerine göre (0.7.4)
- **İstek:** önce sipariş sipariş, siparişin içi depo yerine göre.
- **Ne yapıldı:** `groupedByOrder()` sipariş sırasından sonra rafa göre dizer; sayılar sayı gibi (2A, 10A'dan önce), 00 en sonda. Siparişlerin kendi sırası değişmedi (ilk ürün kodu).
- **Doğrulama:** `PickOrderTest` 2/2. **Paket:** `dagitim/WarehouseMobil-0.7.4.apk` (versionCode 22), FreeMDM'e yükleniyor.
- **Commit:** `ed225c9`

### 9. Barkod sipariş numarasının yanında (0.7.5)
- İstek: sipariş numarasının yanına barkod. Ürünün okutulacak barkodu (`PickLine.barcode`) pazaryeri numarasıyla aynı satırda (`PickAdapter`, `item_pick_line.xml` `numbers`). Emülatörde görüldü.
- Paket: `dagitim/WarehouseMobil-0.7.5.apk` (versionCode 23), FreeMDM e yükleniyor. **Commit:** `a028c38`
