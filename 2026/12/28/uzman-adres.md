# uzman-adres — 2026-12-28

## Bağlam

Uzman Adres (uzmanadres.com) için içerik web sitesi + Rust admin paneli istendi. Spec ve plan
önceden onaylıydı:

- Spec: `X:\Yazilim\generic\uzman-adres\docs\superpowers\specs\2026-12-28-uzman-adres-site-design.md`
- Plan: `X:\Yazilim\generic\uzman-adres\docs\superpowers\plans\2026-12-28-uzman-adres-site.md` (11 task)

Yürütme: superpowers:executing-plans (native, inline), her task TDD ile. Kullanıcı talimatı:
**"bitirene kadar bana birsey sorma, pc neyi kaldiriyorsa onu yap"** — soru sorulmadı, tüm
çelişkiler ledger'a `Ruling:` satırı olarak yazıldı.

## Sonuç

- **11/11 task tamam**, tüm suite **32/32 yeşil** (11 test binary).
- Final review (fresh reviewer, opus): **"Ready to merge? Yes"** — 0 Critical, 1 Important
  (e2e CSRF negatif testi eksikti → düzeltildi), 7 Minor (deferred), 9 "karar vermedim" satırı
  → Ruling'e çevrildi.
- Commit aralığı: `bc4e322` (docs: plan+spec) → `888f480` (HEAD), 14 commit.
- **Repo'da remote YOK** (`git remote -v` boş) → push edilemedi. CLAUDE.md kuralı 1 gereği:
  push edilmemiş iş bitmiş sayılmaz. Kullanıcı remote bağlamalı.

## Yapılanlar

### 1. İskelet (Task 1)
- **Neden:** Axum 0.8.9 + sqlx(SQLite) + Tera ile çalışır temel: config, migration, health.
- **Ne yapıldı:** `src/config.rs`, `src/db.rs` (bootstrap_admin, migration), `src/main.rs`,
  health endpoint. Test helper'ı `test_app()` tempdir yolunda `SqliteConnectOptions` ile kurar
  (Windows'ta `sqlite://` URL ayrıştırma tuzağından kaçmak için — Ruling).
- **Commit:** `a34682f`

### 2. Store katmanı (Task 3)
- **Neden:** Tüm veri erişimi tek katmandan; CRUD imzaları sabitlendi.
- **Ne yapıldı:** `src/store.rs` — mesajlar, blog yazıları, çözümler, hizmetler, sayfalar,
  ayarlar (14 SETTING_KEY), oturumlar. İmza kuralı: `insert_* → Result<i64>`,
  `update_*/delete_* → Result<()>`, listeler `Result<Vec<_>>`, tekil okumalar `Result<Option<_>>`.
- **Not:** `store::insert_message` planın Task 5 brief'inde "Task 3'ten var" deniyordu ama yoktu;
  grep ile doğrulanıp burada eklendi (Ruling).
- **Commit:** `b76c117`

### 3. Public sayfalar (Task 4)
- **Neden:** Ziyaretçiye açık tüm sayfalar: home, hizmetler, çözümler, blog (+detail),
  sayfalar, 404.
- **Ne yapıldı:** `templates/` (base + public şablonlar), `src/handlers/` (home, public,
  solutions, services, blog, pages, not_found), route'lar. axum 0.8 route sözdizimi
  `/blog/{slug}` — planın 0.7 tarzı `/blog/:slug` değildi, RED ile doğrulanıp düzeltildi.
  `/hizmetler` ve `services.html` planda yoktu ama nav link veriyordu → eklendi (Ruling).
  404: `render::not_found()` Html<String> 404 status taşıyamaz → `public::not_found` handler +
  `.fallback` (Ruling).
- **Commit:** `4f72922`

### 4. İletişim formu (Task 5)
- **Neden:** Ziyaretçi iletişim; bot koruması honeypot + zaman damgası (<3s veya >24s → `?error=slow`).
- **Ne yapıldı:** `src/handlers/contact.rs`, DB'ye kayıt, redirect. Testte `now_ts()` yerine
  `ts_ago(10)` kullanıldı (planın kendi <3s kuralı aynı saniyeyi reddederdi — Ruling).
- **Commit:** `954b018` (+`2743db9` dead_code allow, `87209a3` Cargo.lock)

### 5. Admin auth (Task 6)
- **Neden:** Tek admin girişi, oturum cookie, CSRF koruması.
- **Ne yapıldı:** `src/auth.rs` (argon2 parol doğrulama, session uuid4 token, `verify_csrf`),
  login/logout handler'ları, `templates/admin/layout.html` (ayrı admin layout — Ruling),
  dashboard (blog sayacı `WHERE published=1`). Logout hem GET hem POST (Ruling).
  routes.rs'te E0308 (Router<AppState> vs Router<()>) → admin alt-router önce merge,
  `with_state` sonda (Ruling).
- **Commit:** `47efd93`

### 6. Admin ayarlar + mesajlar (Task 7)
- **Neden:** 14 site ayarı tek ekrandan; gelen mesajların okundu işaretleme/silme.
- **Ne yapıldı:** `settings_post` — `verify_csrf` sonra `form.values`'dan SETTING_KEYS yazımı,
  redirect `/admin/ayarlar?ok=1`. Mesaj listesi + sil + okundu.
- **Commit:** `2e5119a`

### 7. Admin CRUD: çözümler/hizmetler/blog (Task 8)
- **Neden:** İçerik yönetimi: ekle/düzenle/sil, yayınlama, slug.
- **Ne yapıldı:** `solution_form.html`/`service_form.html` + GET `/yeni` route'ları (planda yoktu,
  POST tek başına formu erişilemez yapardı — Ruling). Icon macro'da 9 isim + generic fallback
  var ("10 sabit isim" deniyordu — makro kaynak, Ruling). Şablon duplike slug TOCTOU race
  mümkün (UNIQUE constraint veriyi korur, nadir 500 — Ruling).
- **Commit:** `7f31263` (çözümler+hizmetler), `775f245` (blog)

### 8. Admin sayfalar + şifre (Task 9-10)
- **Neden:** Statik sayfa CRUD + admin şifre değiştirme.
- **Ne yapıldı:** GET `/admin/sifre` + `templates/admin/sifre.html` eklendi (planda sadece POST
  vardı; hata redirect'leri görünür form ister — Ruling). Nav'a "Şifre" linki (planda yoktu — Ruling).
  Şifre değişimi diğer oturumları iptal etmez (spec "basit tut" diyor, tek admin — Ruling).
- **Commit:** `9c33369`

### 9. Cila (Task 11)
- **Neden:** 404 sayfası, meta etiketleri, favicon, README.
- **Ne yapıldı:** Favicon testi URI'si `/static/favicon.svg` (ServeDir "/static" altında;
  `/favicon.svg` değildi — yanlış yüzden kırmızıydı, düzeltildi — Ruling). 404 tasarımı önceki
  tasklardan vardı, Task 11 testleriyle sabitlendi.
- **Commit:** `63e54b8`

### 10. Final review + fix pass
- **Neden:** executing-plans kuralı: tek fresh reviewer, tüm branch.
- **Ne yapıldı:** Reviewer (opus) raporu: 0 Critical / 1 Important / 7 Minor / 9 declined.
  Important: e2e CSRF negatif testi yoktu (kapak boşluğu, kusur değil) →
  `tests/auth_test.rs`'ye `bogus_csrf_rejected_on_authenticated_post` eklendi: geçerli oturum +
  yanlış token → 403 + ayar yazılmamalı. **Mutation-RED kontrolü auto-mode tarafından
  bloke edildi** (CSRF guard'ını geçici devre dışı bırakmak = güvenlik zayıflatma, kullanıcı
  izin vermemişti); edit anında geri alındı (`git diff --stat src/` boş), test değiştirilmemiş
  kod üzerinde çalıştırıldı → geçti (bulgu zaten coverage boşluğu; reviewer her handler'daki
  guard'ı okuyarak doğrulamıştı).
- **Commit:** `888f480`
- **Sonraki:** sdd workspace silindi (`.superpowers/sdd/2026-12-28-uzman-adres-site/`),
  finishing-a-development-branch: normal repo, main üzerinde, remote yok → "keep as-is"
  (tek mümkün seçenek; soru sorma yasağı menü beklemeyi de geçersiz kıldı).

## Kararlar

- **Lokal-only mimari:** adresler görsel-URL olarak ayarlanır, e-posta gönderimi yok, TLS/i18n/
  sitemap/pagination/görsel-yükleme kapsam dışı (spec'te de yok).
- **main üzerinde doğrudan çalışma:** remote yok + "sorma" talimatı + yeni proje → worktree/branch
  açılmadı. Maliyeti yok (hiçbir şey pushlanmadı).
- **CSRF başarısızlığı 403** (plan 400 demişti): geçerli oturum için yasak eylem = 403semantik
  olarak doğru. Maliyeti: gelecek reviewer'lar yeniden bayraklayabilir (bu journal'da kayıtlı).
- **Markdown raw-HTML geçişi** (blog/page): sadece admin yazar; stored XSS ancak admin
  kimliği çalinırsa. Maliyeti: kimlik çalinırsa XSS.
- **GET /admin/logout CSRF-dışı:** yanıtı sadece oturum düşürme; saldırgan kazanç elde edemez.
  Maliyeti: zorla-çıkarma rahatsızlığı.
- **verify_csrf sabit-zamanlı değil:** token oturum başına rastgele uuid4; timing attack pratik
  değil. Maliyeti: ihmal edilebilir.
- **Per-request DB sorgusu, cache yok:** içerik sitesi ölçeğinde doğru. Maliyeti: yüksek yükte
  gecikme, şimdi değil.
- **Seed icon 'cog' macro fallback'e düşüyor:** kasıtlı. Maliyeti: kozmetik.
- **Süresi dolmuş session satırları temizlenmiyor:** startup'ta `DELETE FROM sessions WHERE
  expires_at < now` eklenebilir (deferred).

## Açık kalanlar / sonraki adım

1. **REMOTE BAĞLA + PUSH (EN ÖNEMLİ):** `X:\Yazilim\generic\uzman-adres` reposunda remote yok.
   `git remote add origin <url> && git push -u origin main`. Push edilmemiş iş = bitmiş iş değil.
2. 7 deferred minor (final review'dan, hiçbiri shipping'i bloklamıyor):
   - Session cookie'de `Secure` flag yok → TLS'a geçmeden önce `SESSION_SECURE` env toggle ekle
     (`src/auth.rs` login_handler format string).
   - CSRF hatası 403 dönüyor, plan 400 diyordu → 403 korundu (yukarıdaki karar).
   - `?error=slug` redirect'i yazılmış form değerlerini düşürüyor → admin yeniden yazıyor.
   - İletişim formu >24s açık kalınca da `?error=slow` alıyor (`src/handlers/contact.rs`
     `|elapsed| > 86400`).
   - Expired session satırları hiç silinmiyor → startup'ta DELETE.
   - Login rate-limit/kilit yok → tek admin için kabul edilebilir.
   - İletişim formunda e-posta format doğrulaması yok → sadece boş-değil kontrolü.
3. Çalıştırma: `cargo run` → `http://localhost:3000`, admin `/admin` (parola ilk açılışta
   bootstrap Admin panel ayarlarından değişir; `bootstrap_admin` seed parolası README'de).

## Komutlar

```bash
cd X:/Yazilim/generic/uzman-adres
cargo test          # 32/32 yeşil
cargo run           # http://localhost:3000
git log --oneline bc4e322..HEAD   # 14 commit
```
## Admin sayfaları tarayıcıda kaynak kod olarak görünüyordu
- **Neden:** `src/auth.rs` (2 yer) ve `src/handlers/admin.rs` (3 yer) şablonu `(StatusCode::OK, html)` ile döndürüyordu; axum `String` için `text/plain` yazar.
- **Ne yapıldı:** Hepsi `Html(html).into_response()` oldu. Yeni test `tests/content_type_test.rs` 8 admin sayfasında `text/html` arıyor (düzeltmeden önce 8'i de kaldı).
- **Doğrulama:** `cargo test` → 30 test geçti; `curl` ile çalışan sunucu kontrol edildi.
- **Commit:** `af809c3` (yalnızca yerel; projenin remote'u YOK, push edilemedi).
- **İlgili:** Yerel Qwen oturumundaki "image input is not supported" hatası, modelin kendi aldığı Chrome ekran görüntüsünden; llama.cpp'de mmproj yüklü değil.

## Uzak depo
- Özel repo açıldı ve push edildi: https://github.com/AbdusselamKosecik/uzman-adres (`main`). Önceki "remote yok" notu geçersiz.
