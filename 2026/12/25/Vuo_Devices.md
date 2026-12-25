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
