# Saas_erp (VuoApp) — 2026-12-12

## Bağlam
Üretim sahası için "Üretim Paneli" istendi: Android ve UTS-32 cihazları, cihaza çoklu makine ve sensör, 8-12 karakter kodlu kart tanımları (demet, bant, operasyon, personel, hata, tamir). Örnek sistemler: `X:\Gitlab\fredericTr\localserver\TechtsioService` ve `X:\Gitlab\fredericTr\techioMES`.

## Yapılanlar

### 1. Üretim Paneli tanım katmanı
- **Neden:** Canlı sayım ve bant takibi için önce cihaz, sensör ve kartların tanımlı olması gerekiyor.
- **Ne yapıldı:** 5 yeni tablo (`ProductionDevice`, `ProductionDeviceMachine`, `ProductionDeviceSensor`, `ProductionBundle`, `ProductionCard`); Cihazlar, Kart Tanımları, Bantlar ekranları; Konfeksiyon > Kesim'de "Demetler" penceresi.
- **Dokunulan dosyalar:** `src/backend/VuoApp.Modules.Production/Features/ShopFloor/`, `Entities/Production*.cs`, `src/frontend/src/features/production/pages/shop_floor/`, migration `20261212072933_Sprint013_ProductionPanel`, `docs/architecture/adr-production-panel.md`
- **Sonuç / doğrulama:** 9830 birim, 4019 arayüz, 21 Postgres testi geçti. Migration atılacak bir Postgres'te uygulandı ve geri alındı.
- **Commit:** `7ff2f848f`

### 2. Güvenlik son kontrolü
- **Neden:** Kart uçları `production:manage` taşıyor; alt-modül işlem yasağı `manage` eylemini kapsamıyor, yasaklı kullanıcı demet kartı yazabiliyordu.
- **Ne yapıldı:** Demet kartında `production_garment:create/update` yasağı handler'da denetlenir; personel kartı `hrm:read` ister. Testleri eklendi. `7ff2f848f` içinde.

### 3. DEV yayınını durduran üç test
- **Neden:** Dev yayını kırmızı testler yüzünden düşüyordu (2 rtl-guard, 1 dokuma rapor sayısı).
- **Ne yapıldı:** Planlama Raporu yön bağımsız konumlandı, süreç planı zaman çizelgesi gerekçesiyle istisna listesine alındı, rapor sayısı 16 oldu.
- **Sonuç:** Testler yeşil, DEV Deploy `48950216002` imajları üretti (`1.0.2.541`). **DEV yine de güncellenmedi:** sunucuda `docker compose pull` rc=1 verdi, yayın betiği bunu yutup "ok" döndü. DEV 13 Kasım sürümünde.
- **Commit:** `ef3675e92`

### 4. Ekran kontrolü düzeltmeleri
- **Ne bulundu:** Üç listede sütun başlıkları ham anahtardı (`ShopFloor.columns.columns.code`): `ColumnBuilder` `.columns.` ekini kendi koyuyor, testte çeviri taklit edildiği için görülmedi.
- **Ne yapıldı:** Ön ek düzeltildi, gerçek sözlüğe bakan test eklendi; bağlı kayda göre kart arama; kayıt sonrası `generic-table` önbelleği yenilenir; silinen cihaz bandı bırakır. Kesim sayfası 390 px'te taşıyordu: `sr-only` öğeler konumsuz kaydırma kutusundan kaçıyordu, kutuya `relative` verildi.
- **Doğrulama:** Atılacak Postgres + Redis ile yerel ortam: `X:/GitHub/vuo-app/wt/throwaway-up.sh`, deneme verisi `wt/tw_seed.py`. Betikteki `Auth__Jwt__SigningKey` en az 64 bayt olmalı; betikte kısa kalmış, API elle uzun anahtarla açıldı.
- **Commit:** `0c5fabf73`

### 5. DEV yayını tamamlandı (18:11)
- **Neden:** Sunucu imaj çekemiyordu, DEV 13 Kasım sürümündeydi.
- **Ne yapıldı:** Kullanıcı sunucuda `docker login` yaptı; yayın adresi Docker Hub'da hazır olan `1.0.2.542` (`0c5fabf73`) ile yeniden çağrıldı. Yeniden derleme gerekmedi.
- **Komut:** `curl http://217.131.14.57:56806/abdusselam.kosecik/1.0.2.542`
- **Sonuç:** `pull_rc` 0, `up_rc` 0; yeni uçlar 404 yerine 401 dönüyor, arayüz 12 Aralık derlemesi.

### 6. Canlı yayın: app.vuo.app 1.0.2.542 (20:40)
- **Neden:** Kullanıcı istedi. Canlı 14 Ağustos sürümündeydi, 219 migration bekliyordu.
- **Prova:** Canlı `vuo` veritabanının kopyası yerelde, dışa kapalı docker ağında (`--internal`) postgis 18 + redis ile açıldı; imaj canlıdaki ayar dosyasının yapısıyla (sırlar sahte) başlatıldı. 219 migration geçti, açılış 10 sn, satır kaybı yok, kaldırılan tek tablo boştu (`inventory.InventoryReceiptSerialCard`). `OpenTelemetry:Endpoint` boşsa API açılışta düşüyor; canlıda dolu.
- **Yedek:** servis sunucusu (100.109.159.58) `~/prod-backups/vuo-20261212-pre-1.0.2.542.dump` ve `vuoapp_hangfire-20261212.dump`.
- **Sunucu ayarı (.59 `~/prod`, yedekleri `*.bak-20261212`):** `appsettings.json` içine `ConnectionStrings:Migrations` (doğrudan primary, 15433) eklendi; compose'taki eski `nginx.conf` bağlaması kaldırıldı, imajdaki ayar geçerli (SignalR WebSocket, robots).
- **Komutlar:**
  ```bash
  docker buildx imagetools create -t tekbirsoft/vuoapp-api:1.0.2.542 -t tekbirsoft/vuoapp-api:latest tekbirsoft/vuoapp-api-dev:1.0.2.542
  docker buildx imagetools create -t tekbirsoft/vuoapp-spa:1.0.2.542 -t tekbirsoft/vuoapp-spa:latest tekbirsoft/vuoapp-spa-dev:1.0.2.542
  curl http://217.131.14.59:56806/abdusselam.kosecik/1.0.2.542
  ```
- **Sonuç:** `pull_rc` 0, `up_rc` 0; 257 migration uygulanmış, stok 10904 / kullanıcı 8 / emir 2 aynı; giriş ekranı tarayıcıda hatasız. Canlıda oturum açılarak deneme yapılmadı.
- **Geri dönüş:** yedeği geri yükle + eski imaj (büyük olasılıkla `1.0.1.245`). Yalnız imajı geri almak yetmez.

### 7. Eski sayfa sorunu ve canlı 1.0.2.545 (22:20)
- **Neden:** Kullanıcı canlıyı eski görüyordu. Sunucu günceldi (20:50'de `1.0.2.544` çıkmıştı); `index.html` `Cache-Control` olmadan sunulduğu için tarayıcı ağustostaki sayfayı önbellekten gösteriyordu.
- **Ne yapıldı:** `src/frontend/nginx.conf` kök konumuna `Cache-Control: no-cache`; testi `nginx-conf.test.ts`; Yenilikler maddesi. Actions `49011579023` yeşil, DEV `pull_rc` 0.
- **Yayın:** `git push origin 9f7df86af:refs/heads/prod` (ileri sarma, 12e673be8'den), DEV imajı canlı etikete taşındı, yedek `~/prod-backups/vuo-20261212-pre-1.0.2.545.dump`, webhook `1.0.2.545`.
- **Sonuç:** `pull_rc` 0; canlı ve DEV aynı derlemeyi sunuyor, 258 migration, stok 10904.
- **Commit:** `9f7df86af`

## Kararlar
- Kart kodu 8-12 karakter: eski 8 karakterli RFID kartlar çalışmaya devam eder. RFID'de ilk 8 karakter, barkodda tamamı.
- Tek kart tablosu, tipli hedef sütunları ve CHECK kısıtları. Tür ve hedef sonradan değişmez.
- Demet üretimi emir başına `pg_advisory_xact_lock` ile; demet numarası yeniden kullanılmaz.

## Açık kalanlar / sonraki adım
- `api.vuo.app` 404 dönüyor (`api-dev` de öyle); muhtemel neden imajda `curl` olmadığı için sağlık kontrolünün düşmesi.
- GitHub Actions limiti doldu (kullanıcı bildirdi): sonraki DEV yayını bu bilgisayardan elle derlenip gönderilecek, sürüm 542'den büyük olmalı.
- Canlı veri alımı (kiracı cihazın API anahtarından), sayım, Android uygulaması, etiket basımı, bant kapatma ve arıza kartları.
- 9 dilde ekran metinleri İngilizce.
- Ortak DEV veritabanında deneme bandı `UXT-BANT1` kaldı.
- ClickUp: https://app.clickup.com/t/z8v9xnnpxh
