# Vuo_Devices — 2026-12-25

## Yapılanlar

### 1. Cevap gecikmesi (v0.3.2)
- **Neden:** Kullanıcı: cihazlar hemen gelen cevabı algılamıyor; eski serviste bekleme vardı.
- **Eski kod:** `X:\Gitlab\core-team1\localserver\TechtsioService\Server\Providers\UTS23\Uts23Service.cs` `SendData`: `Thread.Sleep(50)` → yeni `UdpClient` + `Connect` → `Thread.Sleep(100)` → `Send`. Toplam ~150 ms. (`WifiServer.cs` ilk çalışmada 100 ms.)
- **Ne yapıldı:** `src/servis.rs` `Gelen.geldi: Instant`; `cevapla` paketin gelişinden `CEVAP_GECIKMESI_MS` (varsayılan 150) sonrasına kadar uyur (disk yazımı uzadıysa fazladan beklemez). Uyku cihaz thread'inde, alıcı thread'i tutmaz. `main.rs`: `VUO_DEVICES_CEVAP_MS` 0-2000. Testler `0` ile çalışır (`tests/ortak/mod.rs`). README, OKUBENI güncellendi.
- **Sonuç:** `cargo test` hepsi geçti. Gerçek cihazla denenmedi.
- **Yayın:** `tekbirsoft/vuo-devices:0.3.2-8b1c8fa` (= latest), GitHub Release v0.3.2 zip.
- **Commit:** `8b1c8fa`

## Açık kalanlar
- Sahada 150 ms yetmezse `VUO_DEVICES_CEVAP_MS` artırılacak.

### 2. 192.168.1.20 güncellemesi ve asıl hata: cevapta sağlama yoktu (v0.3.3)
- **Erişim:** `toor@192.168.1.20` (srv-docker), anahtar eklendi, `toor` docker grubuna alındı. Compose: `/home/toor/vuo/device/docker-compose.yml`. Docker Hub deposu özel ve sunucuda login yok → imaj `docker save | gzip | ssh ... "gunzip | docker load"` ile aktarılıp `docker compose up -d --pull never`.
- **Gözlem (0.3.2):** 150 ms gecikme gitti ama cihazlar aynı paketi ~0.5 sn'de bir tekrarlıyordu.
- **Neden:** eski `Uts23Service.SendData`/`SendOk` cevabın sonuna `\r\n`'den önce 2 haneli sağlama ekliyor (gövdenin `SND=` dahil ASCII toplamının rakamları toplamı). Bizde yoktu.
- **Ne yapıldı:** `src/protocol.rs` `display_packet` → `paket::saglama_hesapla` ekler; test `cevap_saglamasi_eski_servisle_ayni`.
- **Sonuç:** sunucu loglarında her VERI-OK'tan sonra cihaz `OK;<mac>` dönüyor, tekrar yok. `cargo test` hepsi geçti.
- **Yayın:** `tekbirsoft/vuo-devices:0.3.3-f688938` (= latest), Release v0.3.3. **Commit:** `f688938`

### 3. Eski servis gibi cevap, seçimler ve son cevaplar (v0.4.0)
- **Neden:** Kullanıcı: VERI-OK test cevabı kalksın, eski uygulama gibi çalışsın; listede personel/operasyon/model/order görünsün; son cevaplar görünsün. Model/order için karar: bilinmeyen kart ERP'ye anlık sorulur; ERP'ye Model, Order, Varyant kart türleri eklenecek (Mito işi ayrı ajanda).
- **Eski davranış kaynağı:** `Uts23Service.RunBarcode` (kart türüne göre "Personel START"/kod, "Operasyon"/ad, "Model"/ad, "Order"/kod, "Variant", "Seri", "Makine", "Kayip Zaman"; bulunamazsa "Bulunamadi" + buzzer 0100) ve `SendOk` (sayaç paketine model adı / operasyon adı).
- **Ne yapıldı:** `src/kart.rs` (tür sabitleri 1 personel, 2 demet, 4 operasyon, 10 model, 11 order, 12 varyant; ekran metinleri). `erp.rs`: `KartBilgi`, `Baglanti::kart_sor` → `GET /api/v1/production/device-gateway/cards/{kod}` (2 sn, 404 = yok). `protocol.rs`: `ekran_paketi(buzzer)`, Türkçe harf → ASCII. `cihaz_db.rs`: `secim` tablosu. `servis.rs`: seçimler/son 5 cevap bellekte, sorulan kartlar önbellekte. `web.rs`: Personel/Operasyon/Model/Order/Varyant + Son cevap (title'da son 5).
- **Test:** `tests/erp.rs::kart_eski_servis_gibi_cevaplanir_secim_ve_son_cevap_gorunur` (sahte ERP'de tek kart ucu). Tümü geçti.
- **Yayın:** `tekbirsoft/vuo-devices:0.4.0-fd5a7fe` (= latest), Release v0.4.0, 192.168.1.20'ye `docker save|ssh docker load` ile kuruldu. **Commit:** `fd5a7fe`
- **Not:** ERP'de kart ucu yayınlanana kadar tanımlarda olmayan kart "Bulunamadi"/"BAGLANTI YOK" alır.

### 4. Mito 1.0.2.3 → 192.168.1.20
- **Kaynak:** `SaasErp_Mito` `dev` `085f4b43`, `git archive` ile temiz kopyadan. `docker build --build-arg VERSION=1.0.2.3 -f src/backend/VuoApp.Api/Dockerfile ... src/backend` ve `-f src/frontend/Dockerfile ... src/frontend`.
- **Yayın:** `tekbirsoft/mito-{api,spa}-dev:1.0.2.3` (= latest). Sunucuya `docker save | gzip | ssh docker load`; compose `:latest` kullanıyor, sunucuda `latest` etiketi 1.0.2.3'e çevrildi; `cd ~/vuo && docker compose up -d --pull never --no-deps vuoapp-api vuoapp-spa`.
- **Yedek:** `~/yedek/vuo-gecis-1.0.2.3-20261225-143726.dump` (pg_dump -Fc). Geri dönüş: 1.0.2.2 imajları sunucuda (`docker tag ...:1.0.2.2 ...:latest`); migration geri alınacaksa yedek de dönmeli.
- **Sonuç:** 1 migration uygulandı (toplam 259), api+spa healthy. Kart ucu: personel kartı 200, `adc5f4fc` demet kartı 200 (`K-0000013518 / 1`), olmayan kart 404, 92 ms. Yeni kart cihazda okutularak görülmedi.

### 5. Bulgu: hattaki bozuk paketler sahte cihaz ve yanlış adet üretiyor (düzeltilmedi, karar bekliyor)
- `/cihazlar`'da 53 cihaz var; en çok 5 paketi olan 32'sinin 66 paketinin 66'sında sağlama tutmuyor: MAC'i bozulmuş paketler.
- Gerçek cihazlarda sağlama ~%99,9 tutuyor → kural gerçek veriyle doğrulandı. Sağlaması tutmayan paketlerden gelen sahte adet: `cc50e3d08b54` 13.941, `e098061be43b` 4.006, `483fda768ec6` 2.000.
- Öneri: `VUO_DEVICES_SAGLAMA=1`.
