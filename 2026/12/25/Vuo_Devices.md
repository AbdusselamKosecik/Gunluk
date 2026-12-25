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
