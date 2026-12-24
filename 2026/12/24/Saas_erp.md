# Saas_erp — 2026-12-24

## Bağlam
Kullanıcı backend'in .NET'ten Rust'a çevrilmesine karar verdi.

## Yapılanlar

### Backend'in Rust'a taşınması: ilk dilim (dal `rust-backend`)
- **Neden:** Kullanıcı kararı. Ölçüm (`origin/dev` bee40d403): 1.674 uç, 1.212 handler, yaklaşık 217 bin satır C#. Tek seferde değiştirmek canlı ERP'yi riske atar.
- **Ne yapıldı:** `docs/architecture/adr-0008-rust-backend-kademeli-tasima.md` yazıldı; CTO, Şüpheci ve Güvenlik koşullu onay verdi (koşullar ADR §7). `src/backend-rs`: Rust sunucusu .NET'in önünde durur, taşınan ucu yanıtlar, kalanını değiştirmeden iletir. Ret kararını hep .NET verir. İlk uçlar: `GET auth/me`, `GET tenants/my`.
- **Komutlar:**
  ```bash
  git worktree add -b rust-backend X:/GitHub/vuo-app/wt/rust origin/dev
  cd src/backend-rs && cargo test && cargo clippy --all-targets -- -D warnings
  bash parity/run.sh     # atılacak PG + Redis + .NET imajıyla karşılaştırma, Docker ister
  ```
- **Sonuç / doğrulama:** 14 birim + 8 vekil testi yeşil. Karşılaştırma testi bilgisayar çöktüğü için yarım kaldı, yeniden koşuluyor. Hiçbir ortama yayılmadı.
- **Commit:** `9be53a627` — feat(backend-rs): Rust sunucusu ilk dilim

#### Bulgular
- `auth` hız sınırı bütün kullanıcılar için tek kova: 5 dakikada 10 giriş/yenileme (`RateLimitingExtensions.cs:71-76`). Tek anonim istemci herkesi durdurabilir. Düzeltilmedi.
- Bilgisayar 20:39'da mavi ekranla yeniden başladı (`0x101 CLOCK_WATCHDOG_TIMEOUT`, i9-14900HX). İki ayda beşinci; üçü aynı kod. O sırada Docker ve ağır derleme birlikte çalışıyordu.

#### Sonraki adım
- Karşılaştırma testini yeşile getirmek; sonra kapı zinciri (üyelik, izin, modül, askıya alma) + `TenantDb` + RLS; ardından okuma uçları.

### Yeni hedef: .NET'siz ve Docker'sız tek exe (dal `rust-backend`)
- **Neden:** Kullanıcı kararı (21:09): bütün .NET kodu Rust olacak, ürün masaüstü programı gibi kurulacak, yanında yalnız PostgreSQL ve Redis olacak.
- **Ne yapıldı:** `vuo-server` exe'si tek başına çalışıyor: boş veritabanına şemayı kurar (`src/backend-rs/schema/`, `parity/baseline.sh` ile .NET'ten üretilir), ilk yöneticiyi ve firmayı açar, web arayüzünü kendi içinden sunar. Giriş, yenileme, çıkış Rust'ta. Karşılaştırma referansı artık canlı imaj değil, aynı commit'in .NET kaynağı.
- **Komutlar:**
  ```bash
  cd src/frontend && npm ci && npx vite build      # arayüz exe'ye gömülür
  cd ../backend-rs && cargo build --release         # target/release/vuo-server.exe (31 MB)
  bash parity/run.sh                                # .NET ile karşılaştırma
  # exe'nin yanına vuo-server.json: VUO_LISTEN, ConnectionStrings.DefaultConnection, Auth.Jwt.SigningKey, Auth.Seed.{AdminEmail,Password,TenantName}
  ```
- **Sonuç / doğrulama:** Karşılaştırma 87/87 aynı (yanıt + veritabanı izi). Boş PostgreSQL'den hazır olma 2,8 sn, 603 tablo, 27 MB bellek; giriş ve arayüz çalıştı. Taşınan uç: 5 / 1.674. Taşınmamış uçlar bu kipte 501 döner; yani ERP ekranları henüz çalışmaz.
- **Sonraki adım:** firma, izin, modül ve askıya alma kapıları; Gridify süzme dili; ardından modül modül okuma uçları. Masaüstünde sunucu adresi seçimi ve kurulum programı.

### Rust'a taşıma: kapılar, liste dili, İnsan Kaynakları; paralel düzen
- **Ne yapıldı:** Firma üyeliği, izin, modül hakkı, askıya alma, bürünme kapıları (`src/gates.rs`, `src/tenant.rs`); Gridify süzme dilinin karşılığı (`src/gridify.rs`); sütun beyanından liste (`src/table.rs`). Taşınan uç: 32 / 1.674 (oturum 6, kabuk 6, İK 20 GET).
- **Paralel düzen:** her modül kendi klasöründe (`src/routes/<modül>`, `parity/modules/<modül>`), `PARITY_SLOT` ile ayrı ortam, `parity/heavy.sh` ile derleme kilidi. Rehber: `src/backend-rs/PORTING.md`.
- **Komutlar:**
  ```bash
  git worktree add -b rs-a X:/GitHub/vuo-app/wt/rs-a rust-backend    # b, c, d de aynı
  PARITY_SLOT=1 bash parity/hold.sh &  ;  bash parity/case.sh hrm
  bash parity/run.sh                                                  # hepsi
  ```
- **Sonuç / doğrulama:** 626/626 karşılaştırma beklendiği gibi (12'si .NET hatası için bilinçli fark), 55 test yeşil.
- **Commit:** `991a4194e`, `ecd27544f`, `c8859c700`
- **Süren iş (dallar):** `rs-a` Demand+Crm+Orders okuma, `rs-b` Quality+Logistics okuma, `rs-c` Tenant+Saas+platform okuma, `rs-d` ortak yazma hattı + İK yazma uçları. Bitince `rust-backend`'e birleşecek.

#### .NET'te bulunan hatalar (düzeltilmedi, canlıda sürüyor)
- `GET hrm/employees?filter=salary>…`: yanıtta olmayan maaş süzgeçle bulunabiliyor; `hrm` modülü açık her üye deneyebilir.
- Altı İK listesi süzgeç ve sıralamada 500 veriyor.
- İşlemci: Windows günlüğünde 82 WHEA kaydı, sonuncusu 21:22 "Internal parity error" (MONSTER TULPAR T6, BIOS N.1.10MON06, 2024-08-21).

### Sorun listesi (22:24 kararı)
- **Neden:** Kullanıcı kararı: bütün proje Rust'a çevrilir, yolda bulunan sorunlar toplanır; .NET ayrıca düzeltilmez.
- **Ne yapıldı:** `src/backend-rs/sorunlar/` açıldı: `README.md` (biçim), `genel.md`, `hrm.md`; öteki modüller taşınırken kendi dosyasını ekler. `origin/dev` (ad4fea17d) `rust-backend`'e alındı.
- **Sonuç:** Kod taraması: projeksiyondan sonra süzen 104 liste dosyası (İK'deki 6'sının 500 verdiği kanıtlı, ötekiler taşınırken denenecek); süzgeci bütün alanlara açan 26 dosya; e-fatura entegratör şifresi düz metin.
- **Commit:** `8f7a9710d`
- **Karar bekleyen:** İK okuma uçlarında `hrm:read` aranması; yerel kurulumda lisans.

### Kalite ve Lojistik okuma uçları Rust'ta (22:48)
- **Ne yapıldı:** `rs-b` dalı `rust-backend`'e birleşti: Quality 29/29, Logistics 32/32 GET. Toplam 93 / 1.674.
- **Komutlar:**
  ```bash
  git merge --no-ff origin/rs-b
  PARITY_SLOT=2 bash parity/hold.sh &  ;  bash parity/case.sh kapi kabuk suzgec hrm quality logistics
  ```
- **Sonuç / doğrulama:** Birleşmiş kodda 1088/1088 aynı, 62 test yeşil.
- **Commit:** `566a7eb90`, `84288f610`
- **Bulgu:** 975 yazma ucunun 259'unda izin denetimi görünmüyor (Pms 58, Finance 45, Ast 41, Hrm 33, Logistics 28 …); Lojistik'te izleyicinin POST/DELETE'te 403 almadığı çalıştırılarak görüldü. Abonelik iptalinde de rol aranmıyor. Liste: `src/backend-rs/sorunlar/`.
- **Süren:** `rs-b` şimdi Finance (84 GET).

### Firma yönetimi, abonelik ve platform okuma uçları Rust'ta (23:04)
- **Ne yapıldı:** `rs-c` birleşti: Tenant, Saas, Notifications, Messaging, Reporting, Webhooks, Workflows, Identity okuma uçları. Toplam 158 / 1.674. Çakışma: `table.rs` (alt liste okuma ortak `Reader`'a taşındı), `refusal.rs`, `input.rs` (yinelenen sorgu yordamları teke indi).
- **Komut:** `PARITY_SLOT=3 bash parity/run.sh`
- **Sonuç / doğrulama:** Birleşmiş kodda 2.186 / 2.186 aynı, 69 test yeşil.
- **Commit:** `d88d0da27`
- **Bulgular (.NET'te duruyor):** `finance:update` izni hiçbir rolde yok → muhasebe fişi düzeltme/onay/iptal ve dönem kilidi yalnız süper yöneticiye açık; İş Akışları modülü satılıyor ama izni hiçbir rolde yok; izleyici denetim kaydını (e-posta, IP) indirebiliyor; webhook kapatma düğmesi imza sırrını siliyor ve abonelik geri açılamıyor.
- **Süren:** `rs-a` Demand+Crm+Orders, `rs-b` Finance, `rs-c` Inventory, `rs-d` yazma hattı.

### Kayıt yapan uçların ortak hattı ve İK kayıt uçları (23:21)
- **Ne yapıldı:** `rs-d` birleşti: `src/work.rs` (istek başına tek işlem; yinelenen istek → temizleme → doğrulama → dönem kilidi → iş → denetim/olay), belge numarası, yabancı kimlik denetimi, olay kutusu. İK'nın 40 kayıt ucu + 6 örnek uç. Toplam 202 / 1.674.
- **Çakışmalar:** `input.rs` (`Checks` → `src/checks.rs`), `refusal.rs`, `app.rs`, `tenants/mod.rs`, `sorunlar/genel.md`.
- **Komut:** `PARITY_SLOT=4 bash parity/run.sh`
- **Sonuç / doğrulama:** 2.766 / 2.766 (okuma 2.157, kayıt 580, oturum 29), 93 test yeşil.
- **Commit:** `edc2549f8`, `e75936f44`, `30d5d79cb`
- **Eksik:** webhook gönderimi Rust'ta yok; kayıt karşılaştırmasında abonelik bu yüzden kapalı (`parity/writes/ortak.mjs`, "EKSİK").
- **Süren:** `rs-a` Demand+Crm+Orders okuma, `rs-b` Finance okuma, `rs-c` Inventory okuma, `rs-d` altyapı (zamanlayıcı, webhook, e-posta, dosya, kimlik); yazma hattının güvenlik ve veritabanı incelemesi.

### Donanım teşhisi
- Çekirdeği kayıtlı 73 WHEA hatasının tamamı tek fiziksel çekirdekte: APIC 16/17 = Windows işlemcisi 4 ve 5. Bu akşam 22:59, 23:05, 23:07'de yeni hata.
- Ağır işler o çekirdekten uzak tutuluyor: `~/.vuo-cpu-mask` = `0xFFFFFFCF`, okuyan `src/backend-rs/parity/cores.sh`. Donanım düzelince dosya silinir.

### Yazma hattı incelemesi, Finans + Talep + CRM okuma uçları (23:58)
- **Ne yapıldı:** Güvenlik ve veritabanı incelemesi şartlı onay verdi, şartlar uygulandı (`b7401c5e4`): işlem içinde tek bağlantı, süre/boyut sınırları, beyansız kimlik sütununa ve firmasız yazma yasağı, kapalı alt modüle yazma yasağı, geciken belge ile iptalinin sırası, şema dosyası özeti (`schema.rs`, `005_indexes.sql`). Havuz kilitlenmesi ve yutulan iptal önce testle üretildi (kırmızı), sonra düzeltildi.
- `rs-b` birleşti (`aa3dcc332`): Finance 82/84, Crm 34/34, Demand 10/11 GET. Toplam **328 / 1.674**.
- **Komut:** `PARITY_SLOT=5 bash parity/run.sh`
- **Sonuç / doğrulama:** 4.976 / 4.976 aynı, 113 test yeşil.
- **Disk:** X: 25 GB'a düşmüştü; derleme çıktıları 42 GB tutuyordu. `Cargo.toml` `[profile.dev] debug = "line-tables-only"` ile kopya başına 12 GB → 1 GB; `cargo clean` ile temizlendi.
- **Karar isteyen Finans bulguları:** nakit akışında para birimi karışıyor, vadesi geçmiş kalemler düşüyor, kursuz dövizli çek raporu çökertiyor, iki mizan ekranı farklı toplam veriyor (`sorunlar/finance.md`).
- **Süren:** `rs-a` Orders okuma, `rs-b` Production okuma (139), `rs-c` Inventory okuma (114), `rs-d` altyapı.
