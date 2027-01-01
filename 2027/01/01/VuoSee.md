# VuoSee — 2027-01-01

## Bağlam
Yeni proje. Firmaların kendi fabrikasını 3D kurup üretim, stok ve görevleri canlı izlediği çok firmalı sistem; yayın adresi see.vuotech.com. Görsel referans: https://www.behance.net/gallery/260232865 (TEAM-SI).

## Yapılanlar

### 1. Referans incelemesi, depo ve tasarım dokümanı
- **Neden:** Kod yazmadan önce kapsam ve kararlar yazılı olsun.
- **Ne yapıldı:** Referanstan yalnız "durumu rozetle anlat" fikri alındı. Private depo açıldı, tasarım dokümanı yazıldı, ayrı bir ajan eksik/çelişki kontrolü yaptı (10 soru), altısı dokümana işlendi.
- **Dokunulan dosyalar:** `README.md`, `.gitignore`, `docs/superpowers/specs/2027-01-01-vuosee-design.md`
- **Komutlar:**
  ```bash
  git init -b main VuoSee
  gh repo create vuo-app/VuoSee --private --source . --push
  ```
- **Sonuç / doğrulama:** Push edildi. Kod yok.
- **Commit:** `ddd90a3` — tasarım taslağı; `9b381d8` — kurallar netleşti

### 2. Kullanıcı kararları dokümana işlendi
- **Neden:** Kontrolden kalan dört soru kullanıcının kararıydı.
- **Ne yapıldı:** Görev, departmanlar arasında gezen rotalı iş emri oldu; darboğaz görev sayısı veya stok miktarına bakıyor; çalışan rolü ve sade telefon ekranı eklendi (firma kodu + kullanıcı adı + PIN); TV modu ertelendi.
- **Dokunulan dosyalar:** `docs/superpowers/specs/2027-01-01-vuosee-design.md`
- **Sonuç / doğrulama:** Push edildi, kullanıcı onayı bekleniyor.
- **Commit:** `16016c9`

### 3. Tıklanabilir örnek tasarım
- **Neden:** Kullanıcı dokümanı onayladı, kurula gitmeden önce çocukça olmayan bir örnek görmek istedi.
- **Ne yapıldı:** Three.js 0.180 ile tek sayfa: canlı 3D fabrika (7 bölüm), bölüm paneli, iş emrinin rotasını sahnede çizme, kanban, kuşbakışı düzenleyici (duvar, kapı, 10 nesne, taşı/döndür/sil/geri al, taslak ve yayın ayrı). Modeller kod ile üretildi.
- **Yön:** bina boyasız maket, renk yalnız malda ve işte; çivit #2b3a8c, amber #e39a00, kırmızı #d23a24; Archivo.
- **Dokunulan dosyalar:** `tasarim/README.md`, `tasarim/ornek/` (`index.html`, `style.css`, `data.js`, `scene.js`, `app.js`)
- **Komutlar:**
  ```bash
  python -m http.server 4188 --directory tasarim/ornek
  ```
- **Sonuç / doğrulama:** Chrome'da 1440 ve 390 pikselde denendi, konsol temiz. Intel UHD'de kare süresi 11 ms, ince köşe gölgesiyle (GTAO) 34 ms; yavaş cihazda gölge kendiliğinden kapanır. Dikkat: arka plandaki test penceresi kareyi 2/sn'ye kısıyor, FPS yerine `readPixels` ile süre ölçüldü.
- **Commit:** `f1b5584`

### 4. Makine, bant, kişi ve çok kat
- **Neden:** Kullanıcı örneği beğendi; makine makine ve bant bant görev girmek, hangi makinede kimin ne yaptığını görmek ve birden fazla kat tasarlamak istedi. Düzenleyicide nesnenin sağ tuşla oynamasını istemedi.
- **Ne yapıldı:** Hiyerarşi tesis, kat, bölüm, bant, makine oldu. Görev formu bölüme, banda veya makineye iş verir; makine ve bant aynı anda tek iş çalışır, gerisi sıraya girer. Bölüm, bant ve makine panelleri kişi ve işlemi gösterir. Görev panosuna makineye göre düzen eklendi. Düzenleyiciye kat ekle/sil, bölüm çiz, makine kodu/bant/çalışan geldi. Yalnız sol tuş taşır, sağ tuş görünümü kaydırır. Modeller `models.js`'e ayrıldı.
- **Dokunulan dosyalar:** `tasarim/ornek/*`, `tasarim/README.md`, `docs/superpowers/specs/2027-01-01-vuosee-design.md`
- **Sonuç / doğrulama:** Chrome'da 1440 ve 390 pikselde denendi, konsol temiz: sağ tuş oynatmıyor, sol tuş taşıyor, geri al çalışıyor, dolu makine yeni işi reddediyor, yeni kattaki makineye görev verilebiliyor. İki kat birlikte Intel UHD'de kare 22 ms, ince gölgeyle 59 ms (kendiliğinden kapanır).
- **Commit:** `6f7e841`

### 5. Gerçek sistem ve yayın
- **Neden:** Kullanıcı "kurula sormana gerek yok, başla, sabaha yayınlayalım" dedi; kumaş, aksesuar, mamul deposu ve bilgi işlem istedi.
- **Ne yapıldı:**
  - `backend/`: Go + PostgreSQL 17. Firma ayrımı RLS ile (`vuosee_app` rolü). Yerleşim taslak/yayın, iş emri rotası, makine ve bant kuyruğu, hareket/geçiş/sayım, tekrar güvenliği, API anahtarı, SSE, roller, çalışan PIN girişi. `vuosee firma-ac`, `vuosee ornek`.
  - `web/`: React + TypeScript + Vite; canlı fabrika, görev panosu, düzenleyici (şablonlu), yönetim, çalışan telefon ekranı. 3D motor örnekten `src/scene` altına taşındı; yeni modeller: kumaş topu rafı, aksesuar kutuluğu, koli rafı, ürün askısı, hazırlama masası, ofis masası, sunucu dolabı.
  - `Dockerfile`, `deploy/` (compose, gonder, kur, yedekle, test).
- **Komutlar:**
  ```bash
  sh deploy/test.sh
  sh deploy/gonder.sh
  ssh vuo@217.131.14.57 'docker exec vuosee-app-1 vuosee ornek > ~/vuosee/ilk-giris.txt'
  ```
- **Sonuç / doğrulama:** 15 test gerçek PostgreSQL'de üç kez geçti. Güvenlik denetimi 10 ana bulgu verdi, hepsi düzeltildi (PIN kilidi aşılıyordu, oturum silme iki havuzu kilitleyebiliyordu, silinen bölüme iş taşınıyordu). Toplu gönderim + geçiş kilitlenmesi testte yakalandı; stok yazmaları firma başına sıraya alındı. https://see.vuo.app açık, sertifika geçerli, komşu siteler 200. Yedek boş veritabanına geri yüklenerek denendi.
- **Commit:** `619de33` (son)
- **Ek düzeltme:** çalışan kartında köşe (`0b0c252`), yeniden yayınlandı.
- **Giriş bilgileri:** yalnız sunucuda `~/vuosee/ilk-giris.txt` (600).

### 6. Sistem yönetimi, firma ve depo bilgileri
- **Neden:** Kullanıcı "admin ekranları lazım, bir de depo, firma bilgileri" dedi. Firma açmak yalnız sunucu komutuyla mümkündü.
- **Ne yapıldı:**
  - `/sistem`: bütün firmaların listesi; firma açma, künye, durdurma/açma, yönetici parolası sıfırlama. Hesap ve oturum tabloları ayrı (`system_admins`, `system_sessions`), `vuosee_app` rolüne kapalı.
  - Yönetim > Firma (unvan, vergi, iletişim, adres) ve Yönetim > Depolar (stok, doluluk, giren/çıkan, sorumlu, telefon, saat, alan, adres, not). Künye fabrika ekranında depo panelinde de görünür.
  - Depo ayrı kayıt değil, `depot` işaretli bölüm; adında "depo" geçen kendiliğinden işaretlenir.
- **Dokunulan dosyalar:** `backend/internal/app/{system,firm,auth,http,seed,layout}.go`, `migrations/0002_sistem_firma_depo.sql`, `backend/cmd/vuosee/main.go`, `web/src/{System,Firma,Admin,Factory,App,main}.tsx`
- **Komutlar:**
  ```bash
  sh deploy/test.sh -v
  sh deploy/gonder.sh
  ssh vuo@217.131.14.57 'docker exec vuosee-app-1 vuosee sistem-yoneticisi sistem > ~/vuosee/sistem-giris.txt'
  ```
- **Sonuç / doğrulama:** 17 test geçti. Göç önce canlı verinin yerel kopyasında denendi. https://see.vuo.app/sistem canlıda denendi, komşu siteler 200.
- **Commit:** `3a7b05d`
- **Giriş bilgileri:** yalnız sunucuda `~/vuosee/sistem-giris.txt` (600).

### 7. see.vuotech.com açıldı
- **Neden:** Adres açılmıyordu: önce DNS kaydı yoktu, sonra Cloudflare Flexible SSL yüzünden sonsuz 301 oluştu.
- **Ne yapıldı (kullanıcı, Cloudflare):** A kaydı `see` -> 217.131.14.57 (proxy açık); Configuration Rule: Hostname equals see.vuotech.com, SSL = Full.
- **Sonuç / doğrulama:** Cloudflare üzerinden sağlık, ana sayfa, /sistem ve dosyalar 200; http -> https 301. Ofis DNS'i (OPNsense) eski "yok" cevabını bir süre saklıyordu.
- **Commit:** `8068334` (README)

### 8. Canlı makine verisi: MQTT ve API
- **Neden:** Kullanıcı verinin MQTT veya API ile sürekli gelmesini ve ekranın buna göre sürekli güncellenmesini istedi.
- **Ne yapıldı:**
  - Program içinde MQTT aracısı (mochi-mqtt v2.7.9), `wss://see.vuotech.com/mqtt`, yeni port yok. Kullanıcı adı firma kodu, parola API anahtarı; yeni yetki `machines`. API karşılığı `POST /api/v1/machine-states`.
  - Kütüphane açıkları kapatıldı: istemci adı firma kodu ile ayrıldı (oturum devralma), will konusu bağlanırken denetleniyor.
  - Ekran: yarım saniyede bir yalnız değişen makineler; 3D sahne yeniden kurulmuyor, etiketler yerinde güncelleniyor. Tam okuma en çok 1,5 saniyede bir.
  - Yönetim > API ve MQTT: konu listesi, Python örneği, bağlı cihazlar ve son hataları. Örnek firmanın makineleri canlı veri üretiyor.
- **Dokunulan dosyalar:** `backend/internal/app/{live,mqtt,events,http,auth,seed}.go`, `migrations/0003_canli_makine.sql`, `web/src/{model,Factory,Admin,App}`, `web/src/scene/engine.ts`
- **Komutlar:**
  ```bash
  sh deploy/test.sh -v
  docker run ... golang:1.26 go test -race -run 'MQTT|Live|MachineStates|ConcurrentStart' ./internal/app
  sh deploy/gonder.sh
  ```
- **Sonuç / doğrulama:** 20 test ve race denetimi geçti. Canlı güncelleme yaklaşık 1 KB, tam okuma 258 KB. paho-mqtt ile Cloudflare üzerinden saniyede ~80 mesaj: 632/632 onaylandı, gidiş-dönüş ortanca 86 ms.
- **Commit:** `cc6b58c`

## Kararlar
- MQTT için 8883 portu açılmadı; WebSocket desteklemeyen cihaz gerekirse ayrıca karar verilecek (sunucuda yeni port ve see.vuotech.com sertifikası ister). Makine verisinin geçmişi tutulmuyor.
- Sistem yöneticisinde hesap kilidi yok (dışarıda bırakma saldırısına karşı); adres başına sıkı sınır ve en az 14 karakter parola var. Firma silme bilerek eklenmedi.
- Kurul kullanıcı isteğiyle atlandı.
- Sunucu 217.131.14.57, Traefik arkasında, kendi PostgreSQL konteyneri; imaj `docker save | ssh` ile gider.
- Kullanıcı: ayrı depo; ana kullanıcı müdür/şef; çalışan da girer; TV modu sonraya kaldı; tarayıcıda gerçek 3D (Three.js).
- Öneri (onay bekliyor): Go + PostgreSQL (RLS) + React SPA, SSE, ERP'den bağımsız API, üç aşama.

## Açık kalanlar / sonraki adım
- Yedek aynı sunucuda; başka yere kopyalanmalı.
- Yapılmayanlar: özel kanban kolonları, e-posta ile davet/parola sıfırlama, ERP bağlayıcısı, TV modu, OpenAPI dosyası. Ayrıntı tasarım dokümanı 12a.
- `*.vuo.app` sertifikası 27 Ocak 2027'de bitiyor.
