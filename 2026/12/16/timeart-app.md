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

### 7. Ülke paketlerinde "yok" yazan kurallar: motor genişletildi, 12 paket dolduruldu
- **Neden:** Kullanıcı kapsam tablosundaki "yok"ları (SGDP, teşvik, BES, vergi sınıfı, dayanışma zammı, kilise vergisi, yıllık prim sınırı, eyalet primi…) sordu ve "olmayanları ekleyelim parametrik" dedi.
- **Ne yapıldı (motor, `sunucu/cekirdek`):** `kisi_alanlari` (personel kartında sorulan alanlar; `personel.bordro_ozel` jsonb), satırlarda `kosul`, `kisi_kurallari` (koşula göre değer yaması; `kod`lu diziler koda göre birleşir), `kisi_varsayilan` (şirket geneli), sigortada `yillik_tavan` + `tavan_ustu_*`, vergide `oran_alani`, `indirim_alani`, `indirim_azalma`, `kademeli_dilimler`, `mahsup`, `bolen`, `yil_basi_ay`; ek vergide `matrah: gelir_vergisi | sigorta_matrahi`, `esik` + `gecis_oran`, `tavan`, `oran_alani`; `isveren_indirimleri` (asgari ücrete göre azalan indirim, üslü). Biçim: `dokumanlar/ulke-paketi.md` son iki bölüm.
- **Paketler (iki araştırma ajanı, kaynak adresleri paketlerde):** TR emekli/SGDP, teşvik (5510 2 puan / imalat 5 puan / 6111), BES %3; GB kişisel indirim alanı, 100 bin £ azalması, İskoçya dilimleri, öğrenim kredisi; RU yıllık sınır 2.979.000 + %15,1; EG gelire göre dilim takımları; SA GOSI matrahı alanı ve yeni sistem oranları; PK eyalet primleri; DE vergi sınıfları, Soli, kilise vergisi, PV çocuk; FR taux neutre ızgarası, kişisel stopaj oranı, RGDU; IT detrazioni, bölge/belediye ek vergisi; GE/AM emeklilik seçimi; AZ sektör. SY değişmedi (kaynak bulunamadı). İngiltere `yillik` yöntemde kaldı (motorun kümülatifi dilimleri n/12 bölmüyor).
- **Düzeltme:** asgari ücret istisnası kişiden bağımsız hesaplanır (emeklide %7,5 ile fazla istisna çıkıyordu).
- **Sonuç / doğrulama:** `bash yayin/uzak.sh cargo test -p cekirdek` → 16 test; ajanların elle hesapladığı örnekler (`tests/ulke_ozel.rs`) gerçek motorda tuttu (RU'da iş kazası primi 1.000 eklendi).
- **Commit:** `61393d4` (motor), `34c6144` (paketler + API)

### 8. İleri özellikler: onay zinciri, toplu zam, eğitim planlama ve diğerleri
- **Neden:** Kullanıcı "şef–müdür onay zinciri, toplu zam, eğitim planlama ve örnek projelerdeki ileri özellikler" istedi. Örnek projeler bir ajanla tarandı: asıl kaynak `Modasima/ik` (onay zinciri, zam, eğitim planlayıcı, hatırlatma); `IKManager` bordro/PDKS ağırlıklı; `modfex-apparel/ik` boş iskelet.
- **Ne yapıldı (sunucu, `sunucu/api/src/ileri.rs`, `migrations/003_ileri.sql`):**
  - Onay zinciri: `onay_adim` tablosu; talep türü başına sıra (`kiraci.ayar.onay`, varsayılan izin/mesai şef→müdür, avans/masraf müdür→İK). Şef/müdür/vekil departmanda tutulur, boşsa üst departmandan devralınır. Kişisi olmayan, talep sahibinin kendisi olan ya da art arda aynı kişiye düşen adım atlanır; hiç kalmazsa İK. Yönetimin onayı sondur. Ret nedeni zorunlu. Onaycı izindeyse ya da `onay_gun` (2) aşılırsa vekil/müdür karar verebilir. Adım tek `update … where durum = 'bekliyor'` ile sahiplenilir.
  - Talepler (`talep`): fazla mesai, avans, masraf. Onaylanan avans N taksit `girdi` kesintisi, masraf vergisiz kazanç olarak ilk kilitsiz aya yazılır (`ayar.bordroya_yaz`).
  - Bildirim (`bildirim`), `GET /bildirim` bekleyen onay sayısını da verir.
  - Toplu zam: `/zam/onizle`, `/zam`, `/zam/{id}/geri-al`; `ucret_gecmisi`. Bordro, dönemin son gününde yürürlükteki ücreti kullanır; ileri tarihli zam saatlik görevle karta işlenir.
  - Eğitim: `egitim`, `egitim_oturum`, `egitim_katilim`; ihtiyacı olanları ekleme, kontenjan, yoklama, geçerlilik, durum matrisi.
  - Vardiya planı (`vardiya_plan`, haftalık dönüşüm), görev şablonu (`gorev`), hatırlatma listesi, rapor.
  - Defterlerden `egitim`, `avans`, `masraf` çıkarıldı (yerlerine gerçek modüller geldi).
- **Arayüz (`web/uygulama`):** üst bar (logo, sol üstte kullanıcı bilgisi ve menüsü, zil, bayraklı dil menüsü), açık renk yan menü; yeni sayfalar `sayfalar/onay.tsx`, `sayfalar/ileri.tsx`; her listede CSV dışa aktarma; personel kartında paketin kişi alanları ve ücret geçmişi; Ayarlar'da onay zinciri ve görev şablonu.
- **Sonuç / doğrulama:** `bash sunucu/duman.sh` → 84 denetim "HEPSİ TAMAM" (yeni 39: zincir sırası, yetkisiz karar 403, çift karar 409, nedensiz ret 400, avans 3 taksit, zam öncesi ay eski ücret, geri alma, kontenjan, matris, plan, kiracı yalıtımı). Tarayıcıda 14 sayfa hatasız, ham anahtar ve taşma yok.
- **Tuzak:** `to_jsonb(i)` left join boşken null yerine nesne dönebilir → `case when konu = 'izin'`. Serbest metinli jsonb tarihini `::date` yapmadan önce CASE ile biçim denetlenir (planlayıcı AND sırasını değiştirebilir).
- **Commit:** `34c6144`, `61a0a65`

### 9. İngilizce adlandırma (çekirdek, paketler, API, veritabanı, web, mobil) ve API anahtarları
- **Neden:** Kullanıcı: "Veri tabanı alanlarını Türkçe değil İngilizce yapalım, isimlendirmeler ve sayfa isimleri de İngilizce olsun; bir de API kaydı alabilsin arkadaşlar."
- **Ne yapıldı:** Sözlük `docs/naming.md` (bağlayıcı; terimler, sabit değerler, klasörler) yazıldı, sonra sırayla dört ajan:
  1. `sunucu/cekirdek` → `server/core` (crate `timeart_core`: `pack`, `payroll`, `timesheet`), `ulkeler` → `countries` (13 paketin bütün anahtarları ve kodları İngilizce; sayılar birebir), `dokumanlar` → `docs`.
  2. `server/api` (`accounts`, `hr`, `resources`, `workflow`, `billing`; `registers.json`), tek migration `001_init.sql`, İngilizce yollar/alanlar/hata kodları (`{"error": kod}`), `yayin` → `deploy` (`deploy.sh [server|web|all]`, `remote.sh`, `backup.sh`), `server/smoke.sh`. Sözleşme: `docs/api.md` (eski → yeni yol tablosu sonunda).
  3. `web/uygulama|tanitim|ortak` → `web/app|landing|shared`; tarayıcı yolları `/login /signup /me /approvals /requests /employees /organization /org-chart /tasks /timesheet /shift-plan /leave /training /payroll /raises /registers/:code /reports /legal-values /users /billing /audit-log /settings`; dil anahtarları İngilizce (788 × 11), `ta_lang`, `?lang=`.
  4. `mobil` → `mobile`; onay sekmesi onay zincirine bağlandı (`GET /approvals`, `POST /approvals/{id}/decision`, ret nedeni), izin geri çekme.
- **API anahtarı:** tablo `api_key` (SHA-256 özeti saklanır); `GET/POST/DELETE /api/api-keys` (yalnız yönetici), anahtar `tak_` + 48 hex, bir kez gösterilir, rol admin|hr, `Authorization: Bearer tak_…`. Anahtar; anahtar üretemez/iptal edemez, parola ve ödeme uçlarına giremez. Ekran: Ayarlar → API keys.
- **Canlı geçiş (elle, çünkü çalışma ağacında başka ajanın yarım sunucu işi vardı):**
  ```bash
  bash deploy/remote.sh cargo build --release -p api      # ikili sunucuda /opt/timeart/next/bin'e alındı
  # sunucuda: pg_dump → backup/before-english-rename.sql.gz; api durdur;
  # psql: drop schema public cascade; create schema public;   (yalnız 16 duman-% deneme hesabı vardı)
  # .env: DB_PAROLA→DB_PASSWORD, IYZICO_UYE_NO→IYZICO_MERCHANT_ID, IYZICO_ABONELIK→IYZICO_SUBSCRIPTION
  # yeni docker-compose.yml, Caddyfile, backup.sh, countries/, bin/timeart, web/app, web/landing
  # crontab: yedek.sh → backup.sh ; docker compose up -d ; docker compose restart caddy
  BASE=https://app.timeart.app bash server/smoke.sh
  ```
- **Tuzaklar:** `bin/timeart` root'a ait olduğu için `cp` üzerine yazamadı → önce `rm -f`. Caddyfile tek dosya olarak bağlandığından dosya değişince `caddy reload` eski içeriği gördü → `docker compose restart caddy` gerekti. Tablo adı `record` PostgreSQL sözde türüyle çakıştığı için `register_record`.
- **Sonuç / doğrulama:** `cargo test` çekirdek 16, iyzico 10; canlıda `smoke.sh` 98/98 "ALL OK" (15'i API anahtarı); tarayıcıda 23 sayfa hatasız, ham anahtar ve taşma yok; web `tsc` ve `build` temiz; mobil `tsc`, `expo-doctor` 20/20, `expo export` temiz (cihazda denenmedi).
- **Commit:** `2b53053`, `2abadbd`, `69b2d99`, `ca95896`

### 10. IKManager özellikleri 1. ve 2. grup, e-posta, yeni giriş ekranı, yasal değer düzenleyici
- **Neden:** Kullanıcı: "IKManager'daki özellikler ve güzellikleri istiyorum, PDKS hariç"; "ayarlardaki JSON'lar için düzenleme ekranı (GUI)"; giriş/kayıt ekranı Metronic tarzı bölünmüş; her rol profilini görsün ve şifresini değiştirsin; Mailjet ile posta.
- **Ne yapıldı (hepsi parametrik: yasal sınırlar ülke paketinde isteğe bağlı anahtar, şirket tercihi kiracı ayarında):**
  - Döküm `docs/reference/ikmanager-inventory.md` (18 bölüm; ajanlar buradan okuyor).
  - **Sunucu 1. grup** (`002_people.sql`; `people.rs`, `files.rs`, `history.rs`; çekirdekte `national_id.rs`): personel kartı alanları, fotoğraf, kimlik no çözme (`GET /national-id/decode`, paket `national_id.decode`), sigorta giriş akışı none→applied→active|exempt (paket `enrolment`; EG'de işçi payı yalnız aktifken kesilir), sözleşmeler (`/contracts`, her sözleşme `salary_history` satırı yazar; ay içi ücret değişiminde takvim gününe göre bölme), belge türleri + personel belgeleri, sürümlü dosya deposu (bytea, 20 MB, içerikten tür, SHA-256 tekilleştirme, sandbox başlıkları), alan bazlı değişiklik geçmişi ve "şu tarihteki hâli", pano `alerts` (10 grup) + `stats`. Paket anahtarları: `age_limits`, `enrolment`, `annual_raise`, `absence`, `disabled_quota` (EG; TR'de yalnız yaş ve engelli kotası).
  - **Sunucu 2. grup** (`004_time.sql`; `shifts.rs`, `time_bank.rs`, `leave.rs`): tarihli vardiya dönemleri ve saatli molalar, vardiya atama ve 0–6 çözümleme sırası (`GET /shifts/resolve`), puantaj kuralları (okuma penceresi, tek okuma, mesai eşiği/yuvarlama, engelli kısaltması, elle puantaj), zaman bankası defteri, izin türü öznitelikleri ve uyarılar, aylık hakediş (saatlik görev), açılış bakiyeleri, saatlik izin, silinen izin arşivi, ikame tatil, ızgara için `GET /timesheet/day`.
  - **E-posta** (`003_password_reset.sql`, `mail.rs`): `POST /api/password-reset`, `/confirm`; kullanıcı açılınca davet bağlantısı. `MAILJET_API_KEY`, `MAILJET_SECRET_KEY`, `MAIL_FROM` sunucu `.env`'inde yoksa posta gitmez (henüz yok; gönderen/alan adı Mailjet'te doğrulanmalı).
  - **Web:** bölünmüş giriş/kayıt (`pages/auth.tsx`), `/forgot-password`, `/reset-password`, `/profile`; yasal değerler şema tabanlı düzenleyici (`legal/schema.ts`, `legal/editor.tsx`, `pages/legal.tsx`); personel listesi (`pages/employees.tsx`), sekmeli kart `/employees/:id/:tab` (`employee/*.tsx`), `files.tsx` (FileBox), pano (`pages/dashboard.tsx`), Ayarlar → belge türleri. Dil dosyaları 1248 anahtar × 11.
- **Komutlar:**
  ```bash
  bash deploy/deploy.sh server     # her sunucu grubundan sonra
  bash deploy/deploy.sh web
  BASE=https://app.timeart.app bash server/smoke.sh    # 287 denetim, ALL OK
  ```
- **Sonuç / doğrulama:** çekirdek 38 test; canlıda smoke 287/287; ekranlar canlıda ekran görüntüsüyle görüldü (giriş, yasal değerler, personel kartı). Doğrulanmayan: 9 dildeki yeni çeviriler (makine çevirisi), gerçek posta gönderimi, mobil cihazda deneme.
- **Tuzak:** canlıda Caddy `X-Content-Type-Options` başlığını ikinci kez ekliyor; smoke denetimi tekil saymalı.
- **Commit:** `e3202e6`, `54de7fc`, `0d25108`, `bf22da5`, `58b45b2`, `2f9458a`

### 11. IKManager özellikleri 3. ve 4. grup, baskı sistemi, puantaj ve izin ekranları
- **Neden:** IKManager'daki özelliklerin kalanı; kullanıcı ayrıca baskıların (pusula, personel kartı, yaka kartı) yetersiz olduğunu söyledi.
- **Ne yapıldı:**
  - **Sunucu 3. grup** (`005_pay.sql`; `payroll.rs`, `pay_items.rs`, `loans.rs`, `discipline.rs`, `outputs.rs`; çekirdekte `pay.rs`, `discipline.rs`): ücret kalemi kataloğu (`pay_item_type`, hazır 27 tür), kişiye özel sabit kalem (0 = ödeme), aylık kalemleri toplu yazma (`/pay-items/bulk`, satır bazlı hata), devamsızlık ölçeği, avans/borç (`loan`, taksit tavanı paketten, devir), disiplin (ihlal cetveli, dosya durum makinesi, paketten süre/tavan denetimleri, öneri, dönemlik kesinti defteri), maaş + prim bordrosu (`payroll.kind`; prim bordrosundaki her yasal satır = hesap(maaş+prim) − hesap(maaş)), net yuvarlama satırı, imza takibi, sigorta geriye dönük prim taksitleri, sekiz çıktı ucu + `/me/payslip`. Paket: `currency_denominations`, `loans`, `discipline` (EG).
  - **Sunucu 4. grup** (`006_gate_transport.sql`; `gate.rs`, `transport.rs`, `import_export.rs`, `drivers.rs`): `security` rolü (yalnız `/gate/*`), kapı defteri ve imzalı webhook, ev konumu + durak/hat + en yakın 5 durak, personel xlsx dışa/içe aktarma (şablon, kuru çalıştırma farkı, tek işlemde uygulama), şoför cihazı/görev/konum (saklama süresi, saatlik silme). Bağımlılık: `rust_xlsxwriter`, `hmac`.
  - **Web:** `time/` (ızgara, gün penceresi, vardiya dönemleri, zaman bankası, izin sekmeleri), `pay/` (bordro, kalemler, borçlar, sabit kalemler), `discipline/`, `print/` (`/print/:document`: pusula 1–2/A4 ve toplu, imza föyü, banka listesi, kupür dökümü, özetler, beş disiplin belgesi, personel özeti, CR80 yaka kartı Code128 ile, kimlik kartı), `export/xlsx.ts` (kendi yazıcımız), `gate/`, `transport/`, `drivers/`, `map/` (Leaflet + OSM, tembel yüklenir), `employee/import.tsx`. Dil dosyaları 2287 anahtar × 11. Ana paket 443 kB.
- **Kararlar:** kayıt dışı/yasal kesintiyi atlayan bordro seçeneği yok; işverenin işçi sigorta payını üstlenmesi (paket izin vermediği için) yok; disiplin günleri vergiden sonra düşülür.
- **Komutlar:** her sunucu grubundan önce `pg_dump` (`/opt/timeart/backup/before-005.sql.gz`, `before-006.sql.gz`), sonra `bash deploy/deploy.sh server`, `bash deploy/deploy.sh web`, `BASE=https://app.timeart.app bash server/smoke.sh`.
- **Sonuç / doğrulama:** çekirdek 63 test; canlıda smoke 401/402 (düşen: 2001 noktalı konum paketi denetimi, Windows'ta uzun gövde komut satırında kırpılıyor gibi; Linux kabında geçiyor). Ekranlar ajanlarca tarayıcıda gerçek veriyle denendi (baskılar PDF'e alınıp incelendi). Doğrulanmayan: xlsx'in gerçek Excel'de açılması, 9 dildeki çeviriler, webhook'un başarılı teslimi.
- **Tuzaklar:** kayıt ucu saatte 10 hesapla sınırlı; art arda smoke koşuları 429'a düşer ve yüzlerce ilgisiz hata gösterir. `npm run build` bir kez segfault verdi, yeniden çalıştırınca geçti.
- **Commit:** `17b1a04`, `ac82938`, `903dedc`, `3e08369`, `b69a465`

### 12. Sunucu düzeltmeleri, web/mobil uyumu, mobil yeni özellikler ve şoför modu
- **Neden:** web ajanlarının bulduğu sözleşme eksikleri; şoför etkinleştirmesinin şirketler arası kilitlenebilmesi; mobilin yeni özelliklere uyarlanması.
- **Ne yapıldı:**
  - **Sunucu** (`007_fixes.sql`): konum noktası içinde kaldığı göreve yazılır (±5 dk payı yalnız görev dışı noktada); `tenant.company_code` (6 karakter) ve `POST /driver/activate {company_code, employee_no, code}`, kilit (şirket, sicil) + IP başına; `has_photo`; `/me` → `tenant.gate_webhook_secret_set`; `created_by` vb. artık `{id, name}`; çıktılarda `disabled` süzgeci; `company.payslips_per_page`; paket metinlerinde dil (`laws`, `national_id.names`; sıra `?lang=`, `Accept-Language`, kullanıcı, kiracı); `SIGNUP_RATE_LIMIT` ortam değişkeni; smoke gövdeleri dosyadan (`--data-binary @dosya`), ilk kayıtta 429 görürse net mesajla durur.
  - **Web:** `userName()` yardımcı işlevi, her istekte `Accept-Language`, şirket kodu ekranı, yaka/kimlik kartında QR (`print/qr.tsx`, kendi kodlayıcımız), pusula ayarı şirket ayarından.
  - **Mobil** (`mobile/`): pusula (`/me/payslip`, paylaş/yazdır), izin ayrıntıları, talepler, profil, parolamı unuttum, bildirimler, şoför modu (`src/driver.ts`: etkinleştirme, görev, arka plan konumu, çevrimdışı kuyruk, bilgilendirme ekranı). Bağımlılıklar: expo-location, expo-task-manager, expo-print, expo-sharing, expo-file-system.
- **Komutlar:** `pg_dump` → `backup/before-007.sql.gz`; `bash deploy/deploy.sh all`; `BASE=https://app.timeart.app bash server/smoke.sh`.
- **Sonuç / doğrulama:** canlıda smoke 416/416 "ALL OK". Pusula ve QR'lı yaka kartı baskısı canlıda ekran görüntüsüyle görüldü. Mobil: `tsc`, `expo-doctor` 20/20, web dışa aktarma temiz; cihazda denenmedi (izin istemleri, Android ön plan servisi, arka plan konumu, kuyruk, PDF paylaşma doğrulanmadı).
- **Commit:** `d7a3844`, `bdfe414`

### 13. Bordro dışı ödemeler, platform yönetimi, çoklu şirket üyeliği, ana sayfa panoları, demo şirket
- **Neden:** Kullanıcı: elden verilen yol parası ve yurt dışı harcırahı kayıt altına alınsın, "ödemelerde parametrik olsun: bordroya dahil et, prim bordrosuna dahil et"; pbxtr'deki gibi şirket listesi, kullanıcıları düzenleme ve kullanıcıya bürünme; danışman olarak birden çok şirkette çalışabilme; ana sayfaya daha fazla pano; demo şirket.
- **Ne yapıldı:**
  - **Bordro dışı ödemeler** (`008_allowances.sql`, `allowances.rs`, çekirdek `allowance.rs`; web `allowances/`, `print/allowances.tsx`): tür (`destination`: `off_payroll` | `salary_payroll` | `bonus_payroll`, vergili/sigortalı/orantılı kutuları, `show_on_payslip`), atama (kişi bazında hedef ezme), dönem için hazırla → taslak → ödendi (makbuz no yıllık sıra), mahsup (fiş, bakiye, kapatma; kalan için isteğe bağlı borç kaydı), `/me/allowances`, makbuz/dönem listesi/ekstre/mahsup formu baskıları. Paket: `allowances.notes` (TR, EG; yalnız "mali müşavire teyit ettirin" hatırlatması, rakam yok).
  - **Kimlik ayrımı** (`009_identity.sql`, `identity.rs`): `user_account` → `membership` olarak yeniden adlandırıldı (kimlikler korunur), e-posta/şifre `login_account`'a taşındı, `user_account` salt-okunur görünüm olarak kaldı. `GET/POST /me/tenants`, `POST /session/tenant`, `GET /me/overview`; var olan e-posta başka şirkete eklenince üyelik oluşur; web'de şirket seçici, değiştirici, `/companies`.
  - **Platform konsolu** (`platform.rs`, web `platform/`): `/api/platform/*` (yetkisize 404): pano, şirketler (askıya alma, yumuşak silme, 30 gün sonra kalıcı silme), kullanıcılar, bürünme (neden zorunlu, 60 dk, ayrı `ta_as` çerezi, şirketin işlem kaydına düşer, şifre/e-posta/API anahtarı/ödeme değiştirilemez, 2FA şart, şirket `allow_support_access` ile kapatabilir), platform işlem kaydı. Yönetici yalnız `PLATFORM_ADMIN_EMAILS`'teki ve postayla doğrulanmış adres. TOTP (`core/totp.rs`), sır `APP_SECRET_KEY` ile AES-256-GCM.
  - **Panolar** (`dashboards.rs`, web `charts.tsx`, `pages/dashboard.tsx`): `/dashboard/{overview,attendance,people,pay,leave}`, 60 sn önbellek; ana sayfa sekmeli, dönem ve departman süzgeci adreste; elle çizilmiş SVG grafikler ve "veriyi göster" tablosu.
  - **Düzeltme:** `social_security_base` artık tavan sonrası matrah (300.000 brütte 297.270); tavansız tutar `social_security_earnings`.
  - **Demo şirket** (canlı): "Demo Tekstil A.S." (TR), 3 departman, 08:30–18:30 vardiya, 6 personel (asgari ücret brüt; 60/80/100/180/300 bin net anlaşmalı), 1 Ocak–15 Aralık 2026 giriş-çıkış (2.832 okuma, tatiller hariç), Ocak–Kasım bordroları hesaplı (taslak). Betikler: scratchpad `demo/seed.py`, `demo/net.py`.
- **Komutlar:** sunucu `.env`'ine `PLATFORM_ADMIN_EMAILS` ve `APP_SECRET_KEY=$(openssl rand -base64 32)` eklendi; `pg_dump` → `backup/before-009.sql.gz`, `before-dashboards.sql.gz`; `bash deploy/deploy.sh all`; `bash server/e2e.sh` (001–007 üstüne göç sınaması, derleme kabında).
- **Sonuç / doğrulama:** göç canlıda sorunsuz (demo girişi çalışıyor); çekirdek 84 test; derleme kabında 533 denetim; canlıda bordro dışı ödemeler ve ücret panosu ekran görüntüsüyle görüldü. Platform konsolu canlıda görülmedi (henüz yönetici hesabı yok).
- **Tuzaklar:** 009'dan sonra eski ikili çalışmaz (geri dönüş yalnız yedekten). Bir smoke koşusu 10 şirket açar = saatlik kayıt sınırı. Windows'ta python çıktısında Türkçe harf bozulur; karşılaştırma `ascii()` ile.
- **Commit:** `c6837ff`, `aa9bb57`

## Kararlar
- "İki bordro" = aynı kayıtlı ücretin maaş ve prim bordrosu olarak iki belgesi; yasal kesintiyi atlayan ya da kayıt dışı tutar tutan bordro yapılmaz (benim kararım; kullanıcıya soruldu, yanıt bekleniyor).
- Onay zincirinde şef/müdür/vekil kişide değil departmanda tutulur (Modasima/ik'teki gibi); benim seçimim.
- Kullanıcı kararı (16.12, sabah): veritabanı alanları, adlandırmalar ve sayfa adları İngilizce olacak. Sözlük: `docs/naming.md`.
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
- Platform yöneticisi: kullanıcı `PLATFORM_ADMIN_EMAILS`'teki adresle kayıt olacak; posta çalışmadığı için hesabı veritabanında elle doğrulanmış işaretlemem gerekecek; sonra 12+ karakter şifre ve 2FA.
- `APP_SECRET_KEY` yalnız sunucu `.env`'inde; kullanıcı bir kopyasını saklamalı (kaybolursa 2FA sırları okunamaz).
- Mobil şoför modu gerçek telefonda denenmeli (özellikle Android arka plan konumu); iOS izin metni yalnız İngilizce.
- Mailjet: anahtarlar sunucu `.env`'ine konmadı, gönderen/alan adı doğrulanmadı; posta gitmiyor.
- 9 dildeki yeni çeviriler (yaklaşık 1500 anahtar) makine çevirisi; anadili biri okumalı.
- `docs/scope.md` ve README yeni özelliklere göre güncellenmeli.
- Çalışanın kendi saatlik izni / zaman bankası / borcu için `/me` uçları yok; `/me` içinde şoför bayrağı yok.
- Kullanıcı isteği (16.12): IKManager'daki özellikler ve arayüz incelikleri, PDKS cihaz tarafı hariç. Döküm: `docs/reference/ikmanager-inventory.md`. Sıra: 1) personel kartı, sigorta akışı, sözleşme, belge/dosya, geçmiş, pano uyarıları 2) vardiya dönemleri, zaman bankası, ikame tatil, izin hakedişi 3) kalem kataloğu, borç, disiplin, çift bordro, çıktılar 4) kapı defteri, servis haritası, Excel aktarımı, şoför takibi.
- Kullanıcı isteği: Ayarlar/yasal değerlerdeki JSON kutuları yerine form/tablo düzenleyici; giriş ve kayıt ekranı bölünmüş (Metronic tarzı) düzen.
- Tam liste: `docs/scope.md` bölüm 6. En önemlileri: ülke paketlerinin yerel uzmanla teyidi, e-posta servisi (parola sıfırlama yok), iyzico canlı anahtarları ve abonelik eklentisi, mobil mağaza yayını, yerel PDKS aktarıcısı, KVKK metinleri.
- Bu konuşmada geçen Cloudflare token'ı, `vuo` şifresi ve iyzico sandbox anahtarları döndürülmeli.
- TÜRKPATENT'te ad ve logo benzerlik araması yapılmalı.
- Hedef kullanıcı ve kapsam henüz konuşulmadı.
- iyzico: sandbox işyerinde abonelik eklentisinin açılması istenmeli (entegrasyon@iyzico.com'a kayıtlı e-posta ile); açılınca `examples/dene.rs` yeniden koşulup ürün + plan + token doğrulanmalı. Webhook imza başlığı (`X-IYZ-SIGNATURE-V3`) da ayrıca açtırılmalı; hesapta 3DS zorunluluğu varsa kaldırılmalı.
- `sunucu/iyzico/Cargo.toml` içindeki boş `[workspace]` silinip crate `sunucu/Cargo.toml` üyelerine eklenecek.
- iyzico standart form yinelenen tahsilat yapmaz: her ay yeni form/ödeme gerekir (ya da kart saklama eklentisi). `odendi` dolandırıcılık denetimini içermez; `ham.fraudStatus` (1 onaylı, 0 incelemede, -1 ret) ayrıca bakılmalı.

### 14. Platform yöneticisi hesabının etkinleştirilmesi
- **Neden:** Kullanıcı `abdusselam@timeart.app` ile kayıt oldu; e-posta gönderimi (Mailjet) henüz kurulu olmadığı için adres doğrulama bağlantısı gidemiyor, dolayısıyla `platform_admin` bayrağı kendiliğinden verilmiyordu.
- **Ne yapıldı:** Canlı veritabanında hesabın `email_verified_at` alanı dolduruldu ve `platform_admin = true` yapıldı. Adres sunucudaki `.env` içinde `PLATFORM_ADMIN_EMAILS` listesinde zaten vardı, bu yüzden sunucunun açılıştaki eşitlemesi bayrağı geri almaz.
- **Dokunulan dosyalar:** yok (yalnız canlı veri).
- **Komutlar:**
  ```bash
  ssh vuo@217.131.14.60 "cd /opt/timeart && docker compose exec -T db psql -U timeart -d timeart -c \"update login_account set email_verified_at = now(), platform_admin = true where email = 'abdusselam@timeart.app'\""
  ```
- **Sonuç / doğrulama:** Sorgu 1 satır döndürdü: `platform_admin = t`, `password_strong = t`; sistemde toplam 1 yönetici. İki adımlı doğrulama henüz açık değil (bürünme için şart). `/platform` ekranı tarayıcıda tarafımdan görülmedi.
- **Commit:** yok (kod değişmedi).

### 15. Demo veri, kalıcı silme, Servis kategorisi, yasal değerlerde sekmeler, rakip araştırması
- **Neden:** Kullanıcı yeni açılan şirkete ülkesine göre demo veri yüklemek, şirketi fiziksel silmek, ServisPlanlama ekranlarını "Servis" başlığı altında görmek, yasal değerleri sekme sekme açmak ve rakiplerle karşılaştırma istedi.
- **Ne yapıldı:**
  - `POST /platform/tenants/{id}/demo-data`: şirketin adı yazılır; kullanıcı, anahtar, ödeme ve işlem günlüğü dışındaki her şey silinir. 13 kişi (asgari ücretin 1, 1,5, 2, 2,5, 3–10, 20 katı), giriş çıkışlar, izin, 2 servis, biten ayların bordrosu yazılır. İlk kişi brüt, diğerleri onun netinin katı (net anlaşmalı). IT, SA, GE'de temsilî tutar (1500, 4000, 1000). Yarım gün tatillerde 13:00'e kadar çalışılır; yoksa devamsızlık sayılıyordu.
  - `purge` artık `immediate` ve `delete_accounts` alıyor; önce abonelik iptal edilir.
  - Servis: göç `010_transport.sql`, pano, harita ve hesap (OSRM'ye yalnız durak ve işyeri konumu gider, ev konumu gitmez), servis personeli, günlük geliş, geç gelme raporu (Excel), otomatik öneri.
  - Yasal değerler: 10 sekme, dar sayı kutuları.
  - timeart.app: rakip adı geçmeyen "ayrı dosyalar yerine tek program" bölümü; "yerel aktarıcı" ve "her satırda kanun maddesi" iddiaları düzeltildi.
  - Rakip adlı satış notu: özel sayfa https://claude.ai/artifact/22EQx31S3vDN4bidjn6PHj
- **Dokunulan dosyalar:** `server/api/src/demo.rs`, `platform.rs`, `transport.rs`, `transport/`, `server/core/src/transport.rs`, `server/api/migrations/010_transport.sql`, `web/app/src/transport/`, `platform/index.tsx`, `pages/legal.tsx`, `legal/editor.tsx`, `web/landing/src/`, `docs/api.md`, `server/e2e.sh`, `server/smoke.sh`
- **Komutlar:**
  ```bash
  bash deploy/remote.sh cargo build -p api && bash deploy/remote.sh bash e2e.sh all
  bash deploy/deploy.sh all
  BASE=https://app.timeart.app bash server/smoke.sh
  ```
- **Sonuç / doğrulama:** Derleme ortamında 551 denetim geçti, yalnız beklenen 2 iyzico hatası kaldı; demo veri 13 ülkede denendi. Yedek `backup/before-010.sql.gz`. Canlıda Yasal değerler ve Servisler ekranlarına bakıldı. Platform konsolundaki düğmeler ve OSRM süreleri tarayıcıda görülmedi.
- **Commit:** `8479255` ve ardından gelen yasal değerler düzeltmesi.

## Kararlar (ek)
- Sitede ve yazılı teklifte rakip adı geçmez (Ticari Reklam Yönetmeliği md. 8/1-a).
