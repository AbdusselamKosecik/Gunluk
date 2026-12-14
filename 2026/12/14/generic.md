# generic — 2026-12-14

> Repo herkese açık: telefon numarası, SIP/IP adresi, e-posta ve hesap kimlikleri bilerek yazılmadı.

## Bağlam
Ev telefonu (operatör VoIP hattı) üzerine WhatsApp Cloud API kurmak; ayrıca hattı PC'den SIP ile denemek.

## Yapılanlar

### 1. Modemden VoIP durumu ve PC'den SIP denemesi
- **Neden:** Hattın PC'den kullanılıp kullanılamayacağını görmek.
- **Ne yapıldı:** Zyxel EX3501-T0 arayüzünde VoIP Durumu, Telefon, Yerel Erişim, Uzaktan Erişim ve Uzaktan Yönetim sayfaları okundu. Ayar değiştirilmedi. SIP sunucusuna PC'den ping, TCP 5060/5061 ve kimliksiz UDP `OPTIONS` denendi.
- **Sonuç / doğrulama:** Hat modemde kayıtlı. SSH/Telnet portları kapalı, arayüzde SSH seçeneği yok. SIP sunucusu PC'den cevap vermedi; ses hizmeti ayrı VLAN'da (46).

### 2. Meta uygulaması
- **Neden:** WhatsApp Cloud API için geliştirici uygulaması gerekiyor.
- **Ne yapıldı:** Geliştirici kaydını ve son "Create app" onayını kullanıcı yaptı; form Claude ile dolduruldu. Uygulama: `Uzman Adres Mesaj`, kullanım durumu: "Connect with customers through WhatsApp".
- **Sonuç / doğrulama:** Uygulama panosu açılıyor, durumu "Yayınlanmamış". WhatsApp Yöneticisi'nde açılan hesapta kayıtlı numara yok.

### 3. Ev numarasını ekleme denemesi
- **Neden:** API'nin ev numarası üzerinden çalışması isteniyor.
- **Ne yapıldı:** WhatsApp Yöneticisi > Telefon Numarası Ekle; görünen ad "Uzman Adres", kategori "Profesyonel Hizmetler" ile numara girildi.
- **Sonuç / doğrulama:** Eklenemedi. Meta hatası #2388103: numara başka bir WhatsApp hesabında kullanımda, hesaplar arası taşıma desteklenmiyor. Doğrulama araması yapılmadı. İşletmedeki ikinci WhatsApp hesabında ("Uzman Adres - Vuo") çevrimdışı bir 0850 numarası var; ev numarası orada değil.

### 4. Numaranın kayıtlı olduğu yer bulundu
- **Neden:** Numara "başka hesapta kullanımda" hatası verdi.
- **Ne yapıldı:** Kullanıcının açtığı ekrandan Meta Business ayarları okundu (değişiklik yok).
- **Sonuç / doğrulama:** Numara "Uzmanadres" portföyünde, durumu "Bağlandı", sınır 250 müşteri/24 saat, ortak olarak Manychat tam erişimli. Aynı portföyde WhatsApp kullanım durumu kurulu, yayınlanmamış "WS" uygulaması var.

### 5. Manychat ortaklığı kaldırıldı
- **Neden:** Kullanıcı istedi; numara doğrudan Cloud API ile kullanılacak.
- **Ne yapıldı:** Meta Business Ayarlar > WhatsApp hesapları > Ortaklar > Manychat > Yönet > Erişimi kaldır.
- **Sonuç / doğrulama:** Sayfa yenilendi: 0 ortak, numara hâlâ "Bağlandı". "WS" uygulamasının Send message bölümünde ev numarası gönderen olarak seçili geliyor. Henüz token üretilmedi, mesaj gönderilmedi.

### 6. İşletme doğrulaması ve webhook alıcısı
- **Neden:** Gelen WhatsApp mesajlarını almak.
- **Ne yapıldı:** İşletme doğrulamasını kullanıcı tamamladı; portföy "Doğrulanmış" görünüyor. Bağımlılıksız Node webhook alıcısı yazıldı: GET'te `VERIFY_TOKEN` kontrolü, POST'ta `X-Hub-Signature-256` (App Secret ile HMAC-SHA256) kontrolü, mesaj kimliğine göre tekrar eleme, `data/mesajlar.jsonl` dosyasına kayıt. Yalnızca 127.0.0.1:8787 dinler. Sırlar `.env` içinde, gitignore'da.
- **Dokunulan dosyalar:** `generic/whatsapp-webhook/server.mjs`, `server.test.mjs`, `.gitignore`, `.env`
- **Komutlar:**
  ```bash
  node --test
  node --env-file=.env server.mjs
  ```
- **Sonuç / doğrulama:** 5/5 test geçti. Henüz internete açılmadı, Meta'ya bağlanmadı, gerçek mesaj alınmadı.
- **Commit:** yok — `generic` klasörü git reposu değil, remote yok. Kod yalnızca diskte.

## Kararlar
- Numara silinmeyecek; mevcut "WS" uygulaması kullanılacak. "Uzman Adres Mesaj" uygulamasına gerek kalmadı.
- WhatsApp doğrulaması için SIP gerekmiyor; kod sesli aramayla alınacak.
- Hat PC'den kullanılacaksa öneri: FXO girişli SIP adaptörü (ör. Grandstream HT813).

## Açık kalanlar / sonraki adım
- WS uygulamasında token üretmek (token repoya yazılmayacak) ve ilk mesajı denemek.
- Manychat panelindeki otomasyon ve abonelik ayrıca kapatılacaksa kullanıcı yapacak.
- Ödeme yöntemi, webhook, ilk mesaj testi, uygulamayı yayınlama, işletme doğrulaması.
- Webhook: Tailscale Funnel ile dışarı açmak, Meta'da callback URL tanımlamak, WS uygulamasını yayınlamak (onay bekliyor).
- `whatsapp-webhook` için private repo açmak (onay bekliyor).

## WhatsApp webhook alıcısı prod'da: wp.vuo.app (20:45)
- **Neden:** Alıcıyı ev PC'sinden tünelle açmak yerine sürekli açık prod sunucusunda yayınlamak (kullanıcı istedi, DNS kaydını kendisi açtı).
- **Ne yapıldı:**
  - Private repo `vuo-app/whatsapp-webhook` açıldı. `vuo-app/hook` ve `whatsapp-responder` repolarında yalnız README vardı, kod tekrarı yok.
  - `server.mjs`: `GET /health` ve `HOST` ayarı eklendi (varsayılan yine 127.0.0.1).
  - Prod `~/prod/wp/`: `server.mjs`, `.env` (600), `data/`. Compose'a `wp-webhook` servisi eklendi (`node:24-alpine`, kod bağlama ile; registry imajı gerekmiyor). Yedek: `~/prod/docker-compose.yml.bak-20261214`.
  - Prod'un mevcut deploy webhook'u çağrıldı. Webhook bütün yığını çektiği için önce `vuoapp-*:latest` imajlarının son canlı yayından (1.0.2.550) yeni olmadığı kontrol edildi.
- **Sonuç / doğrulama:** 5/5 test; `/health` 200, doğru token challenge döndü, yanlış token 403, imzasız POST 401, TLS geçerli; app.vuo.app 200 ve container'ları yeniden başlamadı.
- **Güncelleme:** `server.mjs`'i `~/prod/wp/`'ye kopyala, compose'ta `WP_VERSION` artır, deploy webhook'unu çağır.
- **Geri dönüş:** compose yedeğini geri koy, ardından sunucuda `docker rm -f wp-webhook` (webhook `--remove-orphans` kullanmıyor).
- **Açık:** `APP_SECRET` boş, o yüzden henüz hiçbir mesaj kabul edilmiyor. Meta'da webhook adresi, uygulamanın yayınlanması ve gerçek mesaj denemesi yapılmadı.

## Webhook Meta'ya bağlandı, test olayı alındı (22:20)
- **Ne yapıldı:** App Secret ve token'ı kullanıcı prod'daki `~/prod/wp/.env` dosyasına girdi, webhook'u Meta panelinde kullanıcı kaydetti. Servis deploy webhook'u ile yeniden oluşturuldu; VuoApp container'ları yeniden başlamadı.
- **Sonuç / doğrulama:** Meta panelindeki `messages` > Test > Send to server olayı `data/mesajlar.jsonl` dosyasına düştü. Gerçek mesaj henüz denenmedi.
- **Öğrenilen:**
  - Panelde webhook'un kayıtlı olması yetmiyor. WhatsApp hesabının uygulamaya aboneliği boştu; `POST /{WABA_ID}/subscribed_apps` gerekiyor, `GET` aynı adresle kontrol edilir.
  - Önceden not alınan WABA kimliği bu API'de çalışmıyor ("not supported for this WhatsApp Business Account"). Doğru kimlik Business ayarlarındaki WhatsApp hesabı adresinde `selected_asset_id`.
  - Sunucuda `.env` düzenlemek gerçek terminal ister. Yarım kalan nano'ya `kill -HUP` gönderilince yazılanlar `.env.save` dosyasına kaydedildi.
- **Açık:** Uygulama yayınlanmadan gerçek mesaj gelmez. Yayın için gizlilik politikası adresi gerekiyor; sitedeki sayfada yalnız başlık var, metin yok.

## Otomatik silme ve gizlilik politikası taslağı (22:30)
- **Neden:** WS uygulamasını yayınlamak gizlilik politikası istiyor. Metindeki "en fazla 1 yıl saklanır" ifadesinin gerçekten doğru olması gerekiyordu.
- **Ne yapıldı:** `server.mjs` açılışta ve günde bir kez `RETENTION_DAYS` (365) gününü aşan mesajları siliyor; kayıtlara `received` (alınma zamanı) eklendi. `WP_VERSION` 2 ile prod'a alındı. Taslak: `whatsapp-webhook` reposunda `docs/gizlilik-politikasi.html`.
- **Sonuç / doğrulama:** 6/6 test; `/health` 200, app.vuo.app 200. Meta'nın 2017 tarihli örnek mesajı ilk açılışta silindi (beklenen).
- **Açık:** Unvan, açık adres ve e-postayı kullanıcı tamamlayıp metni siteye koyacak; sonra WS yayınlanacak ve gerçek mesaj denenecek. Sitede `/cerez-politikasi/` ve `/kullanim-sartlari/` 404, `/kvkk/` bir blog yazısına gidiyor.

## Gizlilik politikası sitede, WS uygulaması yayında (22:55)
- **Ne yapıldı:** Kullanıcının isteğiyle metin WordPress'teki Gizlilik Politikası sayfasına (önceden boştu) eklendi. Unvan Meta'daki doğrulanmış addan, adres sitenin iletişim sayfasından alındı. WS ayarlarına gizlilik adresi yazıldı ve uygulama yayınlandı.
- **Sonuç / doğrulama:** Sayfa ziyaretçiye 200 ve tam metinle geliyor; Meta panelinde durum "Published", "switched to live mode".
- **Metnin aslı:** `whatsapp-webhook` reposunda `docs/gizlilik-politikasi.html`.
- **Açık:** Gerçek telefondan mesaj denemesi. Metin hukukçu kontrolünden geçmedi, adreste kapı numarası yok.
