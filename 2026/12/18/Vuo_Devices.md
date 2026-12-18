# Vuo_Devices — 2026-12-18

## Bağlam
14.12'deki tasarım onay bekliyordu. Kullanıcı onayladı: "`ana.db` API ile Vuo SaaS ERP'ye atacak, bilgileri oradan alacak;
açık kalanları onayladım, diğerlerini yap."

## Yapılanlar

### 1. Derleme ortamı
- **Neden:** gömülü SQLite (`rusqlite` + `bundled`) C derleyicisi ister.
- **Komut:** `winget install --id BrechtSanders.WinLibs.POSIX.MSVCRT -e` (gcc 16.2; yeni terminalde PATH'e gelir).

### 2. Cihaz kaydı ve toplama (v0.2.0)
- **Modüller:** `src/paket.rs` (çözme, sağlama), `hesap.rs` (adet farkı, duruşu saatlere bölme), `cihaz_db.rs`
  (cihaz başına dosya, paket başına tek transaction), `ana_db.rs` (saatlik/günlük/haftalık/aylık, detaydan baştan hesap),
  `servis.rs` (cihaz başına thread, sınırlı kuyruk, toplayıcı), `web.rs` (`/cihazlar`, `/rapor.json`, `/health`).
- Cevap (`VERI-OK`) artık paket diske yazıldıktan sonra gider. Docker'da kayıtlar `/veri` volume'ünde.
- **Doğrulama:** 32 birim + 6 uçtan uca test (zorla kapatma, bozuk dosya), emülatör testleri 12/12, Docker'da durdur-başlat.
- **Yük:** `YUK_SN=62 cargo test --release --test yuk -- --ignored --nocapture` → 188 cihaz, 6087 adet, cevapsız 0, %99 17 ms,
  `ana.db` toplamı birebir. NVMe SSD'de; HDD'de ölçülmedi. 30 dakikalık uzun koşu yapılmadı.
- İlk 62 sn'lik koşuda toplam tutmadı: test açılış turu bitmeden okuyordu. `son_toplama` alanı eklendi, test onu bekliyor.
- **Commit:** `a5a81c9`, `ece4522`

### 3. ERP bağlantısı taslağı
- `docs/superpowers/specs/2026-12-18-erp-baglantisi-design.md`. ERP kodu yazılmadı.

## Kararlar
- Sağlaması tutmayan paket gerçek cihazla doğrulanana kadar sayılır ve cevaplanır, yalnız loglanır (`VUO_DEVICES_SAGLAMA=1` reddeder).
- MAC'te `.` ve büyük harf kabul edilir (emülatör listesinde `e8.db:84:...` var).
- ERP'ye yalnız saatlik satır gider, üstüne yazar (öneri, kurulda kesinleşecek).

## Açık kalanlar / sonraki adım
- ERP parçası için kurul (SaasErp_Mito `/review-board`), sonra sprint.
- Gerçek cihazdan `/logs` örneği ile sağlama kuralının doğrulanması.
- ERP MQTT: kullanıcı adı boşsa broker herkese açık, `MqttHub` her topic'e izin veriyor; tenant ayrımı şart.
- Yeni Windows zip ve Docker Hub imajı yayınlanmadı.
