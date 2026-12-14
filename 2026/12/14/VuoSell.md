# VuoSell — 2026-12-14

## Bağlam
WhatsApp hattı (wp.vuo.app) mesaj almaya hazırlandıktan sonra kullanıcı, `agy` ile satış yapan bir sohbet botu istedi. `vuo-app/VuoSell` reposu boş duruyordu, açıklaması bu işe uyuyordu.

## Yapılanlar

### 1. Araştırma ve repo iskeleti
- **Ne yapıldı:** Yalnız `README.md` (akış, planlanan yapı, kurallar) ve `.gitignore`; `dev` dalına gönderildi. Bot kodu yok.
- **Ölçüm:** `agy --print "<istem>" --sandbox --disable-slash-commands --model gemini-4-hydrogen-low --output-format json < /dev/null` ~4 sn, medium ~6 sn. Talimatsız denemede komut çalıştırmak istedi, cevap boş döndü. Bilgi verilmeyince fiyat ölçütü uydurdu.

### 2. Tasarım yazıldı (23:20), onay bekliyor
- **Dosya:** `docs/superpowers/specs/2026-12-14-whatsapp-satis-botu-design.md`
- **Bulgu:** VuoApp `POST api/v1/crm/leads` yalnız `RequirePermission` taşıyor, API anahtarına kapalı; `[ApiKeyScope("crm", "create")]` gerekiyor.
- **Bulgu:** WhatsApp hesabında ödeme yöntemi hatası var (141006), işletmenin başlattığı konuşmaları engelliyor.
- **Ön koşul tamam:** İlk gerçek WhatsApp mesajı 23:05'te sunucuya düştü.

### 3. Bot yazıldı ve denendi (23:30), canlıda değil
- **Ne yapıldı:** Go servisi `vuosell` (SQLite kuyruk, kararlar), sırsız `agyrunner`, `bilgi/hizmetler.md` (siteden), Docker imajları, `compose.services.yml`. `whatsapp-webhook` reposuna isteğe bağlı iletim (`FORWARD_URL`, `FORWARD_TOKEN`).
- **Doğrulama:** `docker build --target vuosell .` içinde Go testleri geçti; webhook 7/7; gerçek `agy` ile 20 konuşma, 0 sorun, cevap 5-9 sn (`cmd/senaryo`); webhook ve bot container'ı sahte WhatsApp, model ve CRM ile uçtan uca denendi.
- **Öğrenilen:** `--json-schema` ile cevap `structured_output` alanında gelir. Linux container'da giriş: `agy login --no-browser`.
- WhatsApp'tan deneme cevabı API tarafından kabul edildi; 141006 ödeme hatası gelen mesaja cevabı engellemedi.

### 4. Yalnız log ve PC'de deneme kurulumu (23:35)
- **Neden:** Kullanıcı e-postayı, VuoApp bağlantısını, gizlilik ekini ve prod kurulumunu erteledi; bot PC'de 2-3 kişiyle denenecek.
- **Ne yapıldı:** Talep ve devirler `talepler.jsonl` dosyasına yazılıyor (365 gün sonra silinir). `VuoSell/pc/`: compose, `giris.cmd` (agy girişi), `baslat.cmd`, `kopru.mjs`. Köprü prod'daki webhook dosyasını SSH ile izler; prod'da değişiklik yok, PC internete açılmıyor.
- **Ayar:** `pc/.env` repoda yok; WhatsApp token'ı prod'daki `.env`'den ekrana yazılmadan kopyalandı.
- **Doğrulama:** Go testleri geçti; uçtan uca denemede talep dosyaya yazıldı, CRM'e istek gitmedi.

### 5. Bot PC'de canlı, herkese açık (23:41)
- `agy` girişi container'da yapıldı, ilk gerçek cevap 23:34'te gitti (mesajdan 11 sn sonra).
- Kullanıcı numara kısıtlamasını kaldırttı: `pc/.env` içinde `BOT_OPEN=1`. Yeniden kısıtlamak için `0` yapıp `docker compose --env-file pc/.env -f pc/compose.yml up -d vuosell`.
- Bot cevap vermezse nedenini (listede değil, ekibe devredilmiş) loga yazıyor.
- **Açık:** gizlilik sayfasında Google'a aktarım hâlâ yazmıyor.

### 6. Yazıyor göstergesi, üslup, ucuz çağrı (23:55)
- **Yazıyor:** Cloud API `status: read` + `typing_indicator`; yalnız cevap verilecekse gönderilir. Bekleme 5 sn yerine 2 sn.
- **Üslup (kullanıcı isteği):** bot ürün değil rahatlık, verim ve başarı anlatır; garanti ve rakam vermez. İstem `internal/bot/prompt.go`.
- **Ucuz çağrı (kullanıcı isteği):** `--json-schema` ikinci model turu açıyordu, kaldırıldı; JSON istemde isteniyor. Model en düşük ayar (`gemini-4-hydrogen-low`, `--effort low`).
- **Ölçüm:** cevap başına ~12 bin token, bunun ~9,6 bini `agy`'nin kendi yükü. Haftalık kota gün içinde %100'den %41'e indi; büyük kısmı denemelerden. Örnek konuşmaların tamamını çalıştırmak kotayı bitirebilir, `senaryo "ad"` ile tek tek çalıştır.
- **Doğrulama:** testler geçti, 5 örnek konuşmada 0 sorun.

## Kararlar
- Siparişler VuoApp CRM'e müşteri adayı olarak yazılır; bot fiyat vermez, siparişi kesinleştirmez.
- `agy` araçsız ve sırsız, ayrı container'da çalışacak; model çağrısı tek arayüzün arkasında kalacak.

## Açık kalanlar / sonraki adım
- `agy` kotası herkese açık bot için yetmeyebilir; Gemini API anahtarına geçiş kararı kullanıcıda.
- VuoApp `CreateLead` ucuna API anahtarı izni ve yayını.
- PC denemesi: gerçek konuşmalara göre üslup düzeltmesi.
- Ertelenenler: VuoApp bağlantısı, e-posta, prod kurulumu.
- Gizlilik politikası canlıya çıkmadan güncellenmeli (Google'a aktarım).
