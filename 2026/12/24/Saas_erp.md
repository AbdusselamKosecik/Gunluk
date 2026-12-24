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
