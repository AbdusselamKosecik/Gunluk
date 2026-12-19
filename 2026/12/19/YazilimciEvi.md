# YazilimciEvi — 2026-12-19

## Bağlam
`X:\GitHub\vuo-app\YazilimciEvi` klasöründe bu akşam (21:37–22:03) yazılmış, hiç commit edilmemiş bir **Rust (Axum) + Vite/React** demo vardı. Kullanıcı isteği: projeyi kontrol et, `217.131.14.57` sunucusuna kur. Alan adı `yazilimcievi.com` (`@` ve `www`), SSL Cloudflare'den.

Önemli bulgu: `origin/dev` dalında **bambaşka** bir proje duruyor (Go + Next.js, 79 commit, son commit 2026-08-06, `yonetim/` sprint belgeleri, Jenkinsfile). Yerel klasörün `.git`'i boştu (commit yok), yani yerel Rust projesi o geçmişten bağımsız.

## Yapılanlar

### 1. Durum tespiti
- **DNS:** `yazilimcievi.com` ve `www` Cloudflare proxy arkasında (104.21.x / 172.67.x). Kullanıcının yazdığı `yazilicievi.com` yazım hatası, çözülmüyor.
- **SSL modu:** `curl https://yazilimcievi.com` → Traefik'in `404 page not found` cevabı geldi. Yani Cloudflare sunucuya 443'ten gidiyor ve Traefik'in `*.vuo.app` sertifikasını kabul ediyor → mod **Full** (strict değil). Sunucuya ayrı sertifika gerekmedi.
- **Sunucu:** `ssh vuo@217.131.14.57` (anahtar `~/.ssh/id_ed25519`). Traefik `~/dev/docker-compose.yml` içinde, konteyner adı `traefik`, giriş noktaları `web`(80, https'e yönlendirir) ve `websecure`(443). `vuo` kullanıcısının Docker yetkisi yok, sudo şifre istiyor (Sosyal ile aynı engel).

### 2. Proje kontrolü
- **Frontend:** `npm run build` temiz, `npm audit --omit=dev` 0 açık.
- **Backend:** Yerelde `cargo build` çalışmıyor: `dlltool.exe program not found` (Windows gnu araç zinciri eksik; kod hatası değil). Linux imajında (`rust:1-alpine`) sorunsuz derlendi. Test yok (`cargo test` çalıştırılamadı, projede test dosyası da yok).
- **Uçtan uca deneme (yerel Docker, gerçek PostgreSQL):** health, ana sayfa, derin bağlantı (SPA fallback), asset, 3 demo rolüyle giriş, proje listesi, çalışma alanı, dosya yükleme/indirme — hepsi geçti.
- **Bulunan açıklar (düzeltilmedi, kullanıcıya bildirildi):**
  - Demo hesapları (`Demo1234!`) giriş ekranında tek tıkla açık; yönetici dahil. Kayıt herkese açık.
  - Proje bazlı yetki denetimi eksik: sözleşme onayı, dosya yükleme, analiz, QA uçları yalnız role bakıyor, projenin sahibine/atanan yazılımcıya bakmıyor. `POST /api/projects/{id}/files` hiç rol denetimi yapmıyor.
  - `GET /api/developers` her giriş yapmış kullanıcıya (müşteri dahil) tüm yazılımcıların ad, e-posta ve puanlarını veriyor; "müşteri yalnız gün ve fiyat görür" kuralıyla çelişiyor.
  - `/uploads` dosyaları oturumsuz, adresi bilen herkese açık.
  - CORS `permissive`; JWT 7 gün, iptal yok.
  - Stack kuralıyla (Go) çelişiyor: backend Rust.

### 3. Üretim paketi
- **Neden:** Backend yalnız `/api` ve `/uploads` sunuyordu; arayüzü sunan yoktu (yerelde Vite proxy). Sunucuda derleme yapılamıyor (Docker yetkisi yok, araç zinciri yok).
- **Ne yapıldı:**
  - `backend/src/config.rs`: `STATIC_DIR` (opsiyonel) eklendi.
  - `backend/src/main.rs`: `STATIC_DIR` doluysa `ServeDir` + `index.html` fallback; `/api/{*rest}` için JSON 404; `/uploads` cevaplarına `Content-Disposition: attachment` + `X-Content-Type-Options: nosniff` (yüklenen `.html` site adresinde sayfa olarak açılmasın).
  - `backend/Cargo.toml`: `tower-http` özelliğine `set-header` eklendi.
  - `Dockerfile` (kökte, 3 aşama): `node:24-alpine` (arayüz) → `rust:1-alpine` + `musl-dev` (API, bağımlılık katmanı ayrı) → `alpine:3` (root olmayan `app` kullanıcısı, `wget` ile healthcheck). İmaj 31,7 MB.
  - `deploy/compose.yml`: `app` + `db` (postgres:16-alpine, port yayınlamaz), volume'lar `pgdata`, `uploads`; Traefik etiketleri `Host(yazilimcievi.com) || Host(www.yazilimcievi.com)`, `websecure`, `tls=true`, port 8080.
  - `deploy/gonder.sh`: derle → `docker save | gzip` → `scp` → sunucuda `.env` yoksa üret (`openssl rand -hex`).
  - `deploy/kur.sh`: `docker load`, Traefik ağını bul (`public_net` varsa o), `.env`'e `TRAEFIK_NETWORK` yaz, `docker compose up -d --wait`.
  - `.gitattributes`: `*.sh`, `Dockerfile`, `deploy/**` LF (autocrlf betikleri bozmasın).
- **Komutlar:**
  ```bash
  sh deploy/gonder.sh
  ssh -t vuo@217.131.14.57 "sudo sh ~/yazilimcievi/kur.sh"
  ```
- **Sonuç / doğrulama:** Sunucuda `~/yazilimcievi/` içinde `yazilimcievi.tar.gz` (sha256 yerelle aynı), `compose.yml`, `kur.sh`, `.env` (600; `POSTGRES_PASSWORD` 48, `JWT_SECRET` 96 karakter, sunucuda üretildi). `docker compose config --quiet` geçerli. **Site henüz açık değil:** `kur.sh` sudo ister, yalnız kullanıcı çalıştırabilir.
- **Commit:** `f2068be` — Rust/Axum + React demo ve yazilimcievi.com sunucu kurulumu (dal: `rust-demo`)

### 4. Yayına alma (23:05)
- **Ne yapıldı:** Kullanıcı sudo şifresini verdi; `kur.sh` sunucuda çalıştırıldı (şifre stdin'den `sudo -S` ile, hiçbir dosyaya yazılmadı).
- **Komut:** `ssh vuo@217.131.14.57 'sudo -S sh ~/yazilimcievi/kur.sh'`
- **Sonuç / doğrulama:** `yazilimcievi-app-1` ve `yazilimcievi-db-1` healthy; Traefik ağı `dev_default` (`public_net` sunucudaki konteynerde bağlı değil, `kur.sh` ilk ağı seçti). Cloudflare üzerinden `https://yazilimcievi.com` ve `https://www.yazilimcievi.com`: `/api/health` 200, ana sayfa 200, asset 200, derin bağlantı 200, http → https 301, üç demo rolüyle giriş + proje listesi + özet 200. Komşu siteler (`www.vuo.app`, `app-dev.vuo.app`) 200, etkilenmedi.

### 5. Yazılımcı ekranı: girilen sınavlar ve süreli uzmanlıklar
- **Neden:** Kullanıcı isteği: çalışan girdiği sınavları detaysız, bizim verdiğimiz uzmanlıkları geçerlilik süresiyle görsün.
- **Ne yapıldı:**
  - `0002_developer_credentials.sql`: `developer_exams` (ad, tarih, puan, not) ve `developer_expertises` (ad, veriliş, `expires_at` zorunlu). Eski `exam_score` değerleri "Teknik Sinav" kaydına taşınır; gerçek sınav tarihi tutulmadığı için tarih = profilin son güncellemesi.
  - `routes/credentials.rs`: `GET /api/developers/me/credentials` (puan/not yok); yönetici için `GET /{id}/credentials`, `POST|DELETE /{id}/exams`, `POST|DELETE /{id}/expertises`. Aynı uzmanlık tekrar verilirse süre bugünden yenilenir (1-60 ay).
  - Durum: `VALID`, `EXPIRING` (30 gün veya az), `EXPIRED`.
  - Puan sızıntıları kapatıldı: `/developers/me`, yazılımcının kendi teklif detayı; `GET /api/developers` artık yalnız yönetici (2. maddedeki liste açığı kapandı).
  - Arayüz: `DeveloperCredentials.tsx`; yazılımcıda "Sinav & Uzmanliklarim" sekmesi, yöneticide "Degerlendir" penceresi.
  - `.gitattributes`: migration dosyaları LF (satır sonu değişirse SQLx sağlama toplamı bozulur).
- **Sonuç / doğrulama:** Yerel Docker'da yayındaki sürümün verisi üzerine geçiş ve sıfırdan kurulum denendi; yetki (403) ve hatalı girdi (400) denetimleri geçti; iki ekran tarayıcıda denendi. Canlıya 7. maddede alındı.
- **Commit:** `f049bc9` (`rust-demo`)

### 6. Sınav randevusu, eksik takibi ve başvuru engeli
- **Neden:** Kullanıcı isteği: sınav için randevu takibi, çalışanın eksiklerini görmek, eksiği olan ilana başvuramasın.
- **Ne yapıldı:**
  - `0003_exam_appointments.sql` + `routes/appointments.rs`: `GET /api/developers/appointments`, `POST /{id}/appointments`, `PATCH /appointments/{id}` (`action`: `RESCHEDULE`, `COMPLETE`, `NO_SHOW`, `CANCEL`), `GET /me/appointments`. Sonuç randevu saatinden önce işlenemez; `COMPLETE` sınav kaydı oluşturur (satır kilidiyle, çift kayıt olmaz).
  - `developers.rs` `missing_sql!`: eksik kuralının tek tanımı (sınav, mülakat, firma onayı, geçerli uzmanlık). Havuz listesi, yazılımcı ekranı ve `submit_bid` bunu kullanır.
  - Arayüz: `ExamAppointments.tsx`; yöneticide "Sinav Randevulari" sekmesi ve havuzda "Eksik: ..." satırı, yazılımcıda randevular ve eksik uyarısı.
- **Sonuç / doğrulama:** Yerel Docker'da yayındaki sürümden geçiş ve sıfırdan kurulum; eksik ve süresi dolmuş uzmanlıkla teklif 403, yenilenince 200; randevu kuralları ve iki ekran denendi. Canlıya 7. maddede alındı.
- **Dikkat:** Canlıda uzmanlıklar boş başlayacağı için, yönetici uzmanlık verene kadar hiçbir yazılımcı başvuramaz.
- **Commit:** `1abd653` (`rust-demo`)

### 7. Sınav/uzmanlık/randevu sürümü canlıya alındı (23:43)
- **Ne yapıldı:** `pg_dump` yedeği `~/yazilimcievi/yedek-20261219-oncesi.sql` (root, 600); eski imaj `yazilimcievi:onceki` etiketiyle saklandı; `deploy/gonder.sh` + `kur.sh`. Migration 0002 ve 0003 açılışta uygulandı (commit `1abd653`).
- **Geri dönüş:** Yalnız eski imaja dönmek yetmez: SQLx, veritabanında bilmediği migration görünce açılmaz. Yedeği de geri yüklemek gerekir.

## Kararlar
- Geçerlilik süresi uzmanlıklara uygulandı, sınavlara değil. Geçerli uzmanlığı kalmayan yazılımcı teklif veremez (6. madde).
- Yerel Rust projesi `dev`'e değil yeni `rust-demo` dalına push edildi; `origin/dev` (Go + Next.js) ile geçmişi ortak değil, `dev`'e dokunulmadı. Hangisinin asıl ürün olacağı kullanıcı kararı.
- Sunucuda derleme yok; imaj yerelde derlenip dosya olarak kopyalanır (Docker Hub kullanılmadı).
- Veritabanı sunucudaki paylaşımlı PostgreSQL değil, compose içindeki kendi konteyneri (demo; diğer servislere dokunmaz).
- `www` → apex yönlendirmesi eklenmedi; iki adres de aynı siteyi sunar.

## Açık kalanlar / sonraki adım
- Site yayında. Sudo şifresi sohbete düz metin yazıldı; değiştirilmesi önerildi.
- `origin/dev`'deki `Jenkinsfile` içinde düz metin Docker Hub erişim anahtarı var (`tekbirsoft`); iptal edilip Jenkins kimlik bilgisine taşınmalı.
- Gerçek kullanıcı alınacaksa: demo hesapları ve tek tık giriş kapatılmalı, proje bazlı yetki denetimi eklenmeli, `/uploads` oturuma bağlanmalı.
- Cloudflare "Full (strict)" yapılırsa Traefik'e Cloudflare Origin sertifikası eklenmeli (şimdiki sertifika `*.vuo.app`, 27 Ocak 2027'de bitiyor).
- `rust-demo` ile `dev` arasında karar: hangisi devam edecek.
- Canlıda onaylı yazılımcılara uzmanlık verilmeli; verilene kadar kimse ilana başvuramaz.
