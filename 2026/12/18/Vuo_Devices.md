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

## Öğleden sonra: ERP bağlantısı (v0.3.0)
Kullanıcı "kurulsuz yap" dedi; yukarıdaki "ERP parçası için kurul" maddesi düştü.

- **Servis:** `src/erp.rs` (ayrı thread, `ureq` + rustls), `src/ana_db.rs` sürüm 2: `saatlik` üzerindeki tetikleyiciler yalnız değişen saati
  `gonderilecek` tablosuna yazar. ERP 2xx dönünce ve değer aynıysa silinir. Ayar: `VUO_DEVICES_ERP_URL`, `VUO_DEVICES_ERP_KEY`.
- **Tuzak:** SQLite'ta tetikleyicideki `INSERT OR IGNORE`, dıştaki UPSERT'in çakışma kuralına yenilir; `WHERE NOT EXISTS` gerekir.
- **ERP:** ayrıntı `SaasErp_Mito.md`.
- **Doğrulama:** 35 birim + 8 uçtan uca test. Gerçek ERP'ye karşı (tek kullanımlık Postgres/Redis) 20.000 saatlik geçmiş gönderilirken hat kesildi;
  geri gelince kendiliğinden tamamlandı, toplamlar `ana.db` ile aynı. Docker imajı derlendi, HTTPS çalıştı.
- **Yük:** iki koşu hedefi kaçırdı (6 geç cevap; %99 195 ms), adetler hep doğruydu. Eski/yeni sürüm dönüşümlü 4'er koşuda ve çıplak fsync
  ölçümüyle sebebin disk yavaşlaması olduğu görüldü (2,5 → 13 ms; eski sürüm de yavaşladı). Yavaş diskte cevap gecikir.
- **Commit:** `553d063`

### Açık kalanlar
- ERP'de anahtar açıp sahadaki servise girmek; gerçek cihaz `/logs` örneği; MQTT tenant ayrımı; Windows zip ve Docker Hub yayını.

### v0.3.0 yayını
- GitHub Release `v0.3.0` (`Vuo_Devices-0.3.0-553d063-win-x64.zip`, `bash windows/paketle.sh`), Docker Hub `tekbirsoft/vuo-devices:0.3.0-553d063` ve `latest`.
- Yayından önce ikisi de denendi: exe derleyicisiz ortamda açıldı, paket sayıldı, HTTPS çalıştı. `kur.ps1` çalıştırılmadı.

### v0.3.1
- `http://` yerel ag adreslerinde kabul edilir (`src/erp.rs` `yerel_mi`); internette https zorunlu. Konteynerden `host.docker.internal` denendi.
- Docker `tekbirsoft/vuo-devices:0.3.1-ba502be` + `latest`, GitHub Release `v0.3.1`. **Commit:** `ba502be`
