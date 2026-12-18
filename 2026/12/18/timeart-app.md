# timeart-app — 2026-12-18

## Bağlam
Son commit `f87b56d` (tanıtım sayfası, telefondan kullanım kartı); çalışma ağacı temiz, `dev` dalı.
Kullanıcı "eksik bir şey var mı, olsa iyi olur dediğin" diye genel denetim istedi. Kod değişikliği yapılmadı; yalnız okuma.

## Yapılanlar

### 1. Genel eksik denetimi (depo + yayın ayarı + canlı site)
- **Neden:** Satışa çıkmadan önce neyin eksik olduğunu tek listede görmek.
- **Ne yapıldı:** `docs/scope.md`, `README.md`, `deploy/` (Caddyfile, docker-compose.yml, backup.sh), `server/api/src/main.rs` yol listesi (245 yol),
  `accounts.rs`, `billing.rs`, `mail.rs` kullanımı, `countries/*.json` dönem tarihleri, `web/landing/index.html` ve alt bilgi, kayıt ekranı okundu.
  Canlıda yanıt başlıkları ve DNS kayıtları sorgulandı; web ve mobil bağımlılık denetimi çalıştırıldı.
- **Dokunulan dosyalar:** yok.
- **Komutlar:**
  ```bash
  node -e "for(const f of require('fs').readdirSync('countries')){const p=require('./countries/'+f);console.log(f,p.periods.map(x=>x.effective_from).join(' '))}"
  curl -sS -o /dev/null -D - https://timeart.app/privacy          # 200, tanıtım sayfasının kendisi döner (ayrı sayfa yok)
  curl -sS -o /dev/null -D - https://timeart.app/sitemap.xml      # 200, text/html (site haritası yok)
  nslookup -type=TXT _dmarc.timeart.app                           # kayıt yok
  cd web && npm audit --omit=dev                                  # 0 açık
  cd mobile && npm audit --omit=dev                               # 3 orta (minimatch, expo zinciri)
  ```
- **Sonuç / doğrulama (bulgular):**
  1. `countries/TR.json` dönemleri: `2026-01-01`, `2026-07-01` (yalnız kıdem tavanı). 2027 ücret/vergi dönemi yok; 1 Ocak'tan sonra eski değerle hesaplar (uyarı verir). 2027 tatilleri pakette var.
     2027 dönemi olmayan diğerleri: AM, GE (PK Temmuz, GB Nisan mali yılı).
  2. Yasal metin yok: `timeart.app` alt bilgisinde yalnız © satırı; gizlilik, kullanım koşulları, mesafeli satış, iade, KVKK aydınlatma sayfası yok.
     Kayıt formunda (`web/app/src/pages/auth.tsx`) koşulları kabul kutusu yok. iyzico canlı anahtar başvurusu bu sayfaları ister.
  3. Yedek yalnız aynı sunucuda (`/opt/timeart/backup`, 14 gün). Dosyalar (CV, özlük, fotoğraf) veritabanında `file_blob.content` içinde, yani döküm kişisel veriyi şifresiz taşır.
     Sunucu dışı kopya yok. Geri yükleme denemesinin kaydı yok.
  4. İzleme yok: `/api/health` var ama onu yoklayan bir servis, hata bildirimi yok.
  5. E-posta yalnız şifre sıfırlama, davet ve aday postasında kullanılıyor. Deneme süresi bitiyor / ödeme günü geldi postası yok
     (`IYZICO_SUBSCRIPTION=0` iken kendiliğinden çekim de yok: müşteri habersiz salt okunura düşer). İzin/onay postası yok; mobilde anlık bildirim (push) yok. DMARC kaydı yok.
  6. Saatlik işlerde (`main.rs` 416–425) yalnız zam, izin hakedişi, konum temizliği, oturum kapama ve kapı olayları var; hatırlatma gönderen iş yok.
  7. Güvenlik ince ayarı: Content-Security-Policy başlığı yok; hatalı giriş sınırı yalnız e-postaya göre (adrese göre değil); sunucu yalnız Ctrl+C dinliyor,
     SIGTERM dinlemiyor (`docker compose up -d api` 10 sn bekleyip keser, süren istekler yarıda kalır).
  8. Şirket kendi verisini toptan indiremez, hesabını kendisi kapatamaz (silme yalnız `/platform/tenants/{id}`).
  9. Tanıtım sayfası: `sitemap.xml` yok, `og:image` yok, bilinmeyen her adres 200 döner.
  10. Kendiliğinden deneme yok (`.github/` yok); 647 denetimlik `e2e.sh` elle çalıştırılıyor.
  11. `docs/scope.md` ve `README.md` eski: "e-posta yok", "onay zinciri yok", `web/uygulama`, `mobil/`, "98 denetim" yazıyor.
  12. 16–17 Aralık günlüklerinden hâlâ açık: `/me` altında saatlik izin, zaman bankası, borç uçları yok; LinkedIn tam akış ve gerçek CV denemesi; sohbette geçen anahtarların yenilenmesi.
- **Commit:** yok (kod değişmedi).

### 2. Yasal sayfalar, hatırlatma ve bildirim postaları, SEO ve yapay zekâ dosyaları, "olsa iyi olur" listesi (fatura hariç)
- **Neden:** Kullanıcı denetimdeki 3. maddeyi (yasal sayfalar), 4. maddeyi (hatırlatma; kendiliğinden ödeme hariç), SEO ve yapay zekâ
  açıklamalarını ve "olsa iyi olur" listesini fatura hariç istedi.
- **Ne yapıldı:**
  - **Tanıtım sitesi artık hazır HTML.** Her dilin kendi adresi var (`/` Türkçe, `/en/`, `/de/` …). `web/landing/src/server.tsx` sayfayı
    metne çevirir (`vite build --ssr`), `web/landing/prerender.mjs` her dil için `index.html` yazar: dile özel başlık, açıklama, canonical,
    hreflang (x-default = `/en/`), paylaşım etiketleri, JSON-LD (Organization, WebSite, SoftwareApplication + 3 fiyat, FAQPage). Aynı betik
    `sitemap.xml`, `llms.txt` (yapay zekâ asistanları için ürün özeti; sayfadaki metin ve fiyatlardan), `404.html` ve yasal sayfaları üretir.
    Dil adrese göre belirlenir; tarayıcı dili farklıysa üstte "View this page in English" önerisi çıkar (kendiliğinden yönlendirme yok ki her
    dil kendi adresiyle dizine girsin). `?lang=xx` ve daha önce seçilen dil ilgili adrese yönlendirir.
  - **`robots.txt`** arama motorlarına ve adı sayılan yapay zekâ tarayıcılarına (GPTBot, ClaudeBot, PerplexityBot, Google-Extended …) açık,
    site haritasını gösterir. Paylaşım görselleri `og-tr.png`, `og-en.png` (Chrome headless ile 1200×630 üretildi).
  - **Yasal metinler** `web/landing/legal/tr/*.md` (bağlayıcı) ve `en/*.md` (çeviri): kullanım koşulları, gizlilik, KVKK aydınlatma,
    mesafeli satış, iptal ve iade. Satıcı kimliği `legal/seller.json` (şu an BOŞ: unvan, adres, vergi, MERSIS, telefon, KEP).
    Kayıt formunda kabul kutusu; kabul anı ve `TERMS_VERSION` şirkete yazılır (`tenant.terms_accepted_at`, `terms_version`).
    Ödeme penceresinde mesafeli satış ve iade bağlantıları.
  - **Hatırlatma postaları** (`server/api/src/reminders.rs`, saatlik iş): deneme bitmeden 3 ve 1 gün, ödenen dönem bitmeden 7, 3 ve 1 gün
    önce ve bittikten sonra bir kez (en çok 2 gün sonrasına kadar), şirketin ülke saatine göre 09–18 arasında, yöneticilere. Her posta bir kez
    gider (`billing_notice` tablosu). Kart saklamalı abonelik açıkken gitmez. `@example.com` adreslerine hiç posta gitmez.
  - **Bildirim postaları:** `workflow::notify` artık uygulama içi bildirimi alan kişilere posta da atar (onay bekleyen talep, talep sonucu,
    görüşme, eğitim daveti, yeni başvuru). Kişi Profil'den kapatır (`PUT /me/preferences`, `login_account.mail_notifications`).
  - **Şirketin kendi verisi:** `GET /tenant/export` (bütün tablolar tek JSON; özet, sır, token ve dosya içerikleri hariç) ve
    `POST /tenant/close` (parola + şirket adı; 30 gün geri açılabilir, operatörün silmesiyle aynı yol: `platform::soft_delete`).
    Silme günü gelen şirket için operatöre bir kez posta (`run_purge_notices`); kalıcı silme elle kalır.
  - **Güvenlik:** Content-Security-Policy (iki site; `/api` yanıtlarına konmaz), ağ adresine göre 15 dakikada 50 hatalı giriş sınırı,
    SIGTERM ile düzgün kapanış, tanıtım sitesinde bilinmeyen adrese gerçek 404.
  - **İşletme:** `deploy/watch.sh` (5 dakikada bir: iki site, disk, yedek; durum değişince operatöre posta), `.github/workflows/ci.yml`
    (web derlemesi + `cargo test --workspace`), `docs/scope.md`, `README.md`, `docs/api.md` güncellendi.
- **Dokunulan dosyalar:** `server/api/migrations/012_notices.sql`, `server/api/src/{reminders,tenant_data,mail,accounts,billing,main,platform,workflow}.rs`,
  `server/smoke.sh` (bölüm 21), `web/landing/{index.html,prerender.mjs,legal/,public/,src/}`, `web/shared/legal.ts`, `web/shared/locales/*.json`,
  `web/app/src/pages/{auth,admin,profile}.tsx`, `web/app/src/{main.tsx,styles.css}`, `web/package.json`, `deploy/{Caddyfile,deploy.sh,watch.sh}`,
  `.github/workflows/ci.yml`, `docs/`, `README.md`
- **Komutlar:**
  ```bash
  bash deploy/remote.sh cargo build -p api && bash deploy/remote.sh cargo test --workspace
  bash deploy/remote.sh bash e2e.sh all                      # yalnız beklenen 2 iyzico hatası
  cd web && npm run build                                    # tsc + landing + ssr + prerender + app
  ssh vuo@217.131.14.60 'cd /opt/timeart && docker compose exec -T db pg_dump -U timeart -Fc timeart > backup/before-012.dump'
  bash deploy/deploy.sh all
  ssh vuo@217.131.14.60 'cd /opt/timeart && docker compose restart caddy'      # Caddyfile değişti
  ssh vuo@217.131.14.60 "(crontab -l | grep -v watch.sh; echo '*/5 * * * * /opt/timeart/watch.sh') | crontab -"
  BASE=https://app.timeart.app bash server/smoke.sh          # ALL OK (10 dakikadan uzun sürer)
  # paylaşım görseli: chrome --headless=new --window-size=1200,630 --screenshot=og-tr.png og-tr.html
  ```
- **Sonuç / doğrulama:** Birim testleri ve e2e geçti; canlıda `smoke.sh` ALL OK (yeni 3 denetim dahil). Canlıda görüldü: `/`, `/en/`,
  `/terms`, `/en/refund` 200; bilinmeyen adres 404; `sitemap.xml`, `llms.txt`, `robots.txt`, `og-tr.png` 200; CSP başlığı iki sitede var,
  `/api` yanıtında yok. Tarayıcıda (canlı, deneme şirketiyle): kayıt formundaki kutu, Ayarlar'daki "Veriler ve şirket hesabı" kartı,
  Profil'deki e-posta tercihi, servis haritası (OpenStreetMap karoları CSP altında yüklendi); konsolda hata yok. GitHub Actions ilk
  koşuda başarılı. **Denenmeyenler:** hatırlatma postasının gerçekten gitmesi (canlıda süresi yaklaşan gerçek şirket yok), bildirim
  postası (gerçek adresli kullanıcıyla), `watch.sh` posta gönderimi (yalnız sorunsuz koşu görüldü), iyzico ödeme penceresi.
- **Commit:** `1ac3cfb` (asıl iş), `ec94908` (EN metinde paket adı).

## Kararlar
- Tanıtım sitesinde dil adrese göre belirlenir; tarayıcı diline göre kendiliğinden geçiş yok, yalnız öneri var (her dil kendi adresiyle dizine girsin diye).
- Yasal metinlerde Türkçe bağlayıcı; diğer 9 dil İngilizce metni okur.
- Kayıtta kabul sunucuda zorunlu değil, kaydediliyor: zorunlu yapmak API ile açılan şirketleri ve smoke kayıtlarını kırardı; web formu kutusuz göndermez.
- Kalıcı silme kendiliğinden yapılmıyor (geri dönüşsüz); operatöre posta gidiyor.
- Anlık bildirim (push) yapılmadı: uygulama mağazada değil, FCM/APNs anahtarları yok, cihazda denenemez.
- Mobildeki 3 orta düzey `npm audit` uyarısı bırakıldı: düzeltme `--force` (kırıcı) istiyor ve uyarı derleme aracında (`minimatch`), uygulamada değil.
- Yapay zekâ tarayıcılarına izin açık bırakıldı (eğitim amaçlılar dahil); istenirse `web/landing/public/robots.txt` içinden kapatılır.

## Açık kalanlar / sonraki adım
- **`web/landing/legal/seller.json` doldurulmalı** (unvan, adres, vergi dairesi/no, MERSIS, ticaret sicil, telefon, KEP), sonra `bash deploy/deploy.sh web`.
- Yasal metinleri hukukçu okumalı. Benim varsayımlarım: başlamış ay iade edilmez, hatalı/mükerrer tahsilat 14 günde iade; ücret değişikliği
  30 gün, koşul değişikliği 15 gün önce duyurulur; sorumluluk son 12 ayın ücretiyle sınırlı; yurt dışı aktarım (Mailjet, Google Fonts) için KVKK md. 9 yolu.
- DMARC kaydı: `_dmarc.timeart.app TXT "v=DMARC1; p=none; rua=mailto:info@timeart.app; fo=1"` (DNS'e erişimim yok).
- Dışarıdan izleme servisi (`https://app.timeart.app/api/health`); sunucu dışı şifreli yedek ve geri yükleme denemesi (denetimdeki 2. madde, istenmedi).
- TR 2027 dönemi (asgari ücret açıklanınca).
- Kendiliğinden çekim açılırsa: yasal metinlerdeki "kendiliğinden çekim yapılmaz" cümleleri ve Caddyfile'daki politika (iyzico formu) değişmeli.
- Verileri indirme dosyasına yüklenen dosyalar da (ZIP) eklenebilir; `/me` altında saatlik izin, zaman bankası, borç uçları hâlâ yok.
