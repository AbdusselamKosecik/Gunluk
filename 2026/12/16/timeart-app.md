# timeart-app — 2026-12-16

## Bağlam
Kullanıcı GitHub'da TimeArt için ayrı bir kuruluş ve içinde yeni bir proje istedi.

## Yapılanlar

### 1. Kuruluş ve boş proje
- **Kuruluş:** `TimeArt-app` (görünen ad TimeArt.app, ücretsiz plan). Kullanıcı web formundan açtı; GitHub adlarda noktaya izin vermiyor ve `gh` ile kuruluş açılamıyor.
- **Proje:** `TimeArt-app/timeart-app`, private, dal `dev`, yerelde `X:\GitHub\TimeArt-app\timeart-app`. İçinde yalnız README ve `.gitattributes` var.
- **Komut:** `gh repo create TimeArt-app/timeart-app --private --source . --push`

### 2. Dokümanlar klasörü ve logo seçenekleri
- **Neden:** Time Art, Türkiye için sıfırdan bir İK uygulaması olacak; kullanıcı önce doküman klasörü ve logo istedi. 11 dil olacağı için logo evrensel olmalı.
- **Ne yapıldı:** Üç harfsiz, simetrik logo (çember, onu on geçe, kum saati), her biri 4 SVG; 12 Material Symbols Rounded ikonu; karşılaştırma sayfası. Altı kişilik ilk üçüncü fikir, ortasında altı köşeli yıldız oluştuğu için elendi.
- **Dokunulan dosyalar:** `dokumanlar/README.md`, `dokumanlar/logo/`, `dokumanlar/ikonlar/`
- **Komutlar:**
  ```bash
  pip install fonttools
  python dokumanlar/logo/araclar/uret.py "GoogleSans[GRAD,opsz,wght].ttf"   # github.com/google/fonts ofl/googlesans
  ```
- **Sonuç / doğrulama:** Önizleme Chrome'da görüntülendi. Font dosyasında 11 dilin harfleri denetlendi, eksik yok.
- **Commit:** `694521f`

### 3. Logo seçimi ve uygulama ikonları
- **Neden:** Kullanıcı 3 numarayı (kum saati), Google Sans'ı ve mavi-mercan renkleri seçti.
- **Ne yapıldı:** Kum saati `dokumanlar/logo/` köküne alındı, diğer ikisi `elenenler/` altına taşındı. App Store 1024, Google Play 512, apple-touch 180, web 192/512 (normal ve maskable), favicon svg/ico üretildi.
- **Dokunulan dosyalar:** `dokumanlar/README.md`, `dokumanlar/logo/`
- **Komutlar:**
  ```bash
  pip install fonttools resvg_py pillow
  python dokumanlar/logo/araclar/uret.py "GoogleSans[GRAD,opsz,wght].ttf"
  ```
- **Sonuç / doğrulama:** PNG boyutları denetlendi, iOS ikonunda saydamlık yok; sayfa Chrome'da görüntülendi. Mağazalara yükleme ve marka araştırması yapılmadı.
- **Commit:** `cabc984`

### 4. `sunucu/iyzico` — iyzico Abonelik API istemcisi (Rust)
- **Neden:** Aylık yinelenen ödeme iyzico Abonelik ürünüyle alınacak; sunucunun ürün/plan/ödeme formu/webhook için bir istemciye ihtiyacı var.
- **Ne yapıldı:** docs.iyzico.com okundu (sayfaların sonuna `.md` eklenince ham markdown + OpenAPI gelir). Yeni crate `iyzico` yazıldı:
  - Kimlik doğrulama IYZWSv2: `imza = hex(HMAC-SHA256(secret, randomKey + uriPath + gövde))`, `Authorization: IYZWSv2 base64("apiKey:K&randomKey:R&signature:imza")`, `x-iyzi-rnd: R`. Sandbox'ta denendi: `uriPath` sorgu dizgisini içermez (içerirse 401 kod 8), GET'te gövde boş dizgidir.
  - Uçlar: `GET/POST /v2/subscription/products`, `GET/POST /v2/subscription/products/{ref}/pricing-plans` (MONTHLY, 1, RECURRING), `POST /v2/subscription/checkoutform/initialize` (`subscriptionInitialStatus=ACTIVE`), `GET /v2/subscription/checkoutform/{token}`, `GET /v2/subscription/subscriptions/{ref}`, `POST …/{ref}/cancel`.
  - Webhook: `X-IYZ-SIGNATURE-V3 = hex(HMAC-SHA256(secret, merchantId + secret + iyziEventType + subscriptionReferenceCode + orderReferenceCode + customerReferenceCode))`. Olaylar: `subscription.order.success`, `subscription.order.failure`.
  - Aynı adlı plan farklı fiyat/para/periyotla varsa sessizce kullanılmaz, `Hata::Bicim` döner (iyzico'da plan fiyatı değişmez).
- **Dokunulan dosyalar:** `sunucu/iyzico/Cargo.toml` (geçici boş `[workspace]` tablosu var), `sunucu/iyzico/src/lib.rs`, `sunucu/iyzico/examples/dene.rs`, `sunucu/iyzico/.gitignore`, `sunucu/iyzico/Cargo.lock`
- **Komutlar:** Yerel Windows (windows-gnu) derleyemiyor (`dlltool.exe` yok); Linux sunucuda Docker ile derlenir:
  ```bash
  tar -czf - --exclude=iyzico/target -C sunucu iyzico | ssh vuo@<sunucu> 'mkdir -p /opt/timeart/iyzico-src && cd /opt/timeart/iyzico-src && rm -rf iyzico && tar -xzf -'
  ssh vuo@<sunucu> "docker run --rm -e IYZICO_API_KEY=... -e IYZICO_SECRET=... -e IYZICO_URL=https://sandbox-api.iyzipay.com -v /opt/timeart/iyzico-src:/src -v timeart_cargo:/usr/local/cargo/registry -v timeart_iyzico_target:/hedef -e CARGO_TARGET_DIR=/hedef -w /src/iyzico rust:1-bookworm cargo run --example dene"
  # testler: aynı komut, sonu `cargo test`
  ```
  Anahtarlar yalnızca ortam değişkeni olarak verilir, dosyaya yazılmaz.
- **Sonuç / doğrulama:** `cargo test` 8/8 geçti. Sandbox'ta kimlik doğrulama çalışıyor (`/payment/bin/check` 200 success). Ancak bütün `/v2/subscription/*` uçları, girdi ne olursa olsun, HTTP 422 `{"status":"failure","errorCode":"100001","errorMessage":"Sistem hatası"}` dönüyor; örnek "ürün" adımında bu hatayla duruyor. Ürün/plan/form uçtan uca DOĞRULANAMADI. Büyük olasılıkla sandbox işyerinde (3431151) abonelik eklentisi açık değil (iyzico SSS: sandbox'ta kayıtlı e-posta iletilince açılır) — bu bir çıkarım, iyzico 100001'in anlamını belgelemiyor.
- **Commit:** `96a8b3c` — sunucu/iyzico: iyzico Abonelik API istemcisi

### 5. `sunucu/iyzico` — standart ödeme formu (abonelik eklentisi gerektirmez)
- **Neden:** Sandbox işyerinde abonelik uçları 100001 ile kapalı; aylık ödeme, eklenti olmadan standart ödeme formuyla da alınabilsin.
- **Ne yapıldı:** `Sepet`, `TekForm`, `TekSonuc` ile `tek_odeme_formu` ve `tek_odeme_sonucu` eklendi (var olan hiçbir öğe değişmedi).
  - Başlatma: `POST /payment/iyzipos/checkoutform/initialize/auth/ecom`; `conversationId = basketId = sepet_id`, `price = paidPrice`, tek `basketItems` kalemi (`itemType VIRTUAL`, `category1 "Abonelik"`), `enabledInstallments [1]`, `paymentGroup SUBSCRIPTION` (sandbox kabul etti), `buyer.id = e-posta`. Yanıt: `token`, `checkoutFormContent`, `paymentPageUrl`, `tokenExpireTime 1800`.
  - Sonuç: `POST /payment/iyzipos/checkoutform/auth/ecom/detail` gövde `{"token": …}`. Ödenmemiş token `status failure, errorCode 5122` döner → hata değil, `odendi=false`.
  - Yanıt imzası: `hex(HMAC-SHA256(secret, alanlar ":" ile birleşik))`. Başlatma: `conversationId:token`. Sonuç: `paymentStatus:paymentId:currency:basketId:conversationId:paidPrice:price:token`; fiyatlarda sondaki sıfırlar atılır (`990.00000000` → `990`), istekte conversationId yoksa o parça boş dizgidir. İkisi de sandbox'ta gerçek yanıtlarla doğrulandı.
  - `examples/dene.rs` iki akışı bağımsız koşar; `IYZICO_TOKEN=<token>` verilirse yalnızca o tokenın sonucunu sorgular.
- **Dokunulan dosyalar:** `sunucu/iyzico/src/lib.rs`, `sunucu/iyzico/examples/dene.rs`
- **Komutlar:** bir önceki maddedeki tar + ssh + docker komutları (`cargo test`, `cargo run --example dene`).
- **Sonuç / doğrulama:** `cargo test` 10/10. Sandbox: token ve `https://sandbox-cpp.iyzipay.com?token=…&lang=tr` alındı; ödenmemiş sorgu `odendi=false` (5122). Ödeme sayfasında test kartı 5528790000000008 (12/30, 123) ile ödendi; iyzico tarayıcıyı geri çağrı adresine `POST application/x-www-form-urlencoded`, gövde `token=<token>` ile yönlendirdi; ardından `tek_odeme_sonucu` → `odendi=true, odeme_id=39406362, tutar=990, sepet_id=ta-deneme-1`. Başarısız kartla dönen yanıt biçimi denenmedi.
- **Commit:** `df7a166` — sunucu/iyzico: standart ödeme formu

### 6. Uygulamanın tamamı: Rust sunucu, 13 ülke paketi, React arayüz, tanıtım, yayın
- **Neden:** Kullanıcı sormadan, yayınlanacak şekilde yapılmasını istedi: Rust, React, React Native, çok kiracılı, 13 ülkenin kanunları parametrik, iyzico ile aylık ödeme, tanıtım + `app.` alan adı, PDKS Excel/yerel aktarıcı. Örnek alınan projeler: `Modasima/ik`, `modfex-apparel/IKManager`, `modfex-apparel/ik`.
- **Sunucu:** Kullanıcı hedefi 217.131.14.59'dan **217.131.14.60**'a çevirdi (.59 canlı vuo, dokunulmadı). `vuo` şifresiyle bir kez girilip SSH anahtarı eklendi, `vuo` docker grubuna alındı. Her şey `/opt/timeart`.
- **DNS (Cloudflare API):** `timeart.app`, `www`, `app` → A 217.131.14.60, proxy kapalı (sertifikayı Caddy alıyor).
- **Ne yapıldı:**
  - `ulkeler/*.json`: TR, EG, SY, SA, GB, FR, DE, RU, IT, GE, AZ, AM, PK. Biçim `dokumanlar/ulke-paketi.md`. Değerler web kaynaklarından derlendi, kaynak adresleri pakette; 8 ülke `teyit_gerekli`.
  - `sunucu/cekirdek`: paket okuma ve birleştirme, parametrik bordro (kümülatif / yıllık / aylık vergi, eşik-taban-tavanlı primler, sabit tutarlı kesinti, netten brüte), tazminat, puantaj (vardiya, çalışma günleri, haftalık/günlük mesai eşiği).
  - `sunucu/api`: axum + sqlx + PostgreSQL. Oturum (Argon2, çerez ya da Bearer), kiracı ayrımı, tek tanımdan kaynak uçları, PDKS dosyası (xlsx/xls/csv) ve cihaz ucu, izin, bordro, kilit, yasal değer ezme, pano, iyzico ödeme.
  - `web/uygulama` (yönetim + çalışan sayfası), `web/tanitim`, `web/ortak` (11 dil, RTL).
  - `yayin/`: docker-compose (postgres, api, caddy), Caddyfile, `uzak.sh` (sunucuda derleme), `yayinla.sh`, `yedek.sh` (cron 03.15, 14 gün).
- **Komutlar:**
  ```bash
  bash yayin/uzak.sh cargo test -p cekirdek     # yerel Rust (windows-gnu) derleyemiyor: dlltool/as yok
  bash yayin/yayinla.sh                         # sunucu + web
  bash sunucu/duman.sh                          # canlıda 45 denetim
  ```
- **Sonuç / doğrulama:** 6 birim testi; 13 paket yüklenip bordro hesaplıyor; duman testi 45/45 (kiracı yalıtımı dahil); tarayıcıda kayıt, puantaj, pusula, yasal değer düzenleme, Arapça görünüm; iyzico sandbox'ta test kartıyla 990 TL ödeme → abonelik aktif. Deneme şirketleri (`duman-…@example.com`) veritabanında durabilir; silme komutu `sunucu/duman.sh` başında.
- **Tuzaklar:** Caddy `./web` klasörüne bağlı; klasörü yeniden adlandırınca eski içerik sunulur (betik alt klasörleri yerinde değiştiriyor). Windows curl Türkçe harfli gövdeyi bozuyor (duman testinde ASCII). iyzico `.test` uzantılı e-postayı reddediyor. calamine 0.26 güncel zip ile derlenmiyor (0.40).
- **Commit:** `280f1d6` ve öncesi (`71f1f9c`, `cfce83c`, `c8eb9e8`, `75883cd`)

## Kararlar
- Sunucu .60; .59 canlı vuo sunucusudur, dokunulmaz (kullanıcı).
- Paketler (benim belirlediğim): Başlangıç 990 TL / 25 kişi, İşletme 2.490 / 100, Kurumsal 5.990 / 300; 14 gün deneme.
- iyzico: abonelik eklentisi kapalı olduğu için standart ödeme formuyla aylık ödeme (`IYZICO_ABONELIK=0`); eklenti açılınca 1 yapılır.
- Kiracı ayrımı: tek veritabanı, her tabloda `kiraci_id`.
- Logo: kum saati. Renkler: mavi `#2456D6`, mercan `#FF7A59`, lacivert `#14233F`. Font: Google Sans (kullanıcı onayladı).
- Time Art, `ik` ve `vuo-app/TimeArt` projelerinden bağımsız; onlardan marka ya da kod taşınmaz (kullanıcı).
- Diller: tr, en, fr, bg, ar, de, it, ka, az, hy, ur (kullanıcı).
- İkonlar Google'dan (kullanıcı): Material Symbols Rounded. Font önerisi: Google Sans, 11 dilin alfabelerini tek başına içeren tek Google Fonts ailesi.
- Mevcut mobil uygulama reposu `vuo-app/TimeArt` taşınmadı, yerinde duruyor (kullanıcı yeni boş proje seçti).

## Açık kalanlar / sonraki adım
- Tam liste: `dokumanlar/kapsam.md` bölüm 6. En önemlileri: ülke paketlerinin yerel uzmanla teyidi, e-posta servisi (parola sıfırlama yok), iyzico canlı anahtarları ve abonelik eklentisi, mobil mağaza yayını, yerel PDKS aktarıcısı, KVKK metinleri.
- Bu konuşmada geçen Cloudflare token'ı, `vuo` şifresi ve iyzico sandbox anahtarları döndürülmeli.
- TÜRKPATENT'te ad ve logo benzerlik araması yapılmalı.
- Hedef kullanıcı ve kapsam henüz konuşulmadı.
- iyzico: sandbox işyerinde abonelik eklentisinin açılması istenmeli (entegrasyon@iyzico.com'a kayıtlı e-posta ile); açılınca `examples/dene.rs` yeniden koşulup ürün + plan + token doğrulanmalı. Webhook imza başlığı (`X-IYZ-SIGNATURE-V3`) da ayrıca açtırılmalı; hesapta 3DS zorunluluğu varsa kaldırılmalı.
- `sunucu/iyzico/Cargo.toml` içindeki boş `[workspace]` silinip crate `sunucu/Cargo.toml` üyelerine eklenecek.
- iyzico standart form yinelenen tahsilat yapmaz: her ay yeni form/ödeme gerekir (ya da kart saklama eklentisi). `odendi` dolandırıcılık denetimini içermez; `ham.fraudStatus` (1 onaylı, 0 incelemede, -1 ret) ayrıca bakılmalı.
