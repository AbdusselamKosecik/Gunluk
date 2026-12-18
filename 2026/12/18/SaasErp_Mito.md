# SaasErp_Mito — 2026-12-18

## Bağlam
`Vuo_Devices` sayaç servisi adetleri ERP'ye gönderecek. 14 Aralık'ta eklenen Üretim Paneli (cihaz, bant, kart) tanımları kullanıldı.

## Yapılanlar

### 1. Sayaç ağ geçidi ve Cihaz Üretimi ekranı
- **Neden:** ADR `adr-production-panel.md`'deki "sonraki dilim": canlı veri alımı. Kullanıcı kararıyla kurulsuz.
- **Ne yapıldı:** `ProductionDeviceHourly` tablosu (tekil: tenant, tarih, MAC, saat); `GET/PUT /api/v1/production/device-gateway/{definitions,hourly}`
  (API anahtarı kapsamı `production_device:read/write`); `GET /api/v1/production/devices/output`; Üretim Paneli > Cihaz Üretimi ekranı;
  API anahtarı ekranında "Sayaç Ağ Geçidi"; 11 dil; Yenilikler maddesi.
- **Dokunulan dosyalar:** `Features/ShopFloor/DeviceGateway.cs`, `DeviceOutput.cs`, `Entities/ProductionDeviceHourly.cs`, `PermissionCatalog.cs`,
  `pages/shop_floor/device-output.page.tsx`
- **Komutlar:** `dotnet ef migrations add Production_DeviceHourly --project src/backend/VuoApp.Migrator --context MigratorDbContext`,
  `node tools/strip-migration-designers.mjs`
- **Doğrulama:** yeni testler geçti (birim, 3 API testi gerçek Postgres'te); ekran tarayıcıda görüldü; typecheck ve lint temiz.
- **Commit:** `d172f3f7`

## Kararlar
- MAC'e FK yok: tanımsız cihazın verisi saklanır, tanımlanınca geçmişi görünür.
- Fabrika bilgisayarındaki anahtar dar kapsamlı; personel adı yalnız `hrm:read` ile gider.

## Açık kalanlar (benden önce de kırık)
- `dev`'de 25 entegrasyon testi (stok, örme/dokuma, sipariş, finans) temiz kopyada da kırık. `ModulePaymentConcurrencyTests` kararsız.
- `api-errors.test.ts`: hata kodu listesi güncel değil (`production.device.duplicate_*`, `custom_fields.invalid_value`).
- MQTT: kullanıcı adı boşsa broker herkese açık, `MqttHub` tenant ayırmıyor.

### 2. Cihaz çakışma hatası düzeltmesi (ana ERP'den)
- Saas_erp `96cc8cca` yama olarak taşındı (`git format-patch` + `git apply --3way`), `node scripts/extract-api-errors.mjs --write` çalıştırıldı.
  Yukarıdaki "`api-errors.test.ts`" maddesi kapandı. **Commit:** `f16e6e8e`

### Yayın durumu
- `mito-dev.vuo.app` 404: sunucuda route tanımlı değil görünüyor (`docs/runbooks/customer-dev-environment.md` §4-5 kurulumu). Docker Hub'da
  `mito-api-dev` ve `mito-spa-dev` imajları var.
- Ana ERP'de 15 Kasım'dan beri olup Mito'da aynı başlıkla bulunmayan 71 commit var (restoran, saha satış, mobil depo, e-fatura...). Taşınmadı, karar bekliyor.
- Sayaç ağ geçidi yalnız Mito'da; ana ERP'de (`Saas_erp`) yok.

### 3. Docker imajları 1.0.2.2
- **Sızıntı:** `mito-api-dev:1.0.2.1` içinde yerel `appsettings.Development.json` (dolu şifre alanlarıyla) vardı. `.dockerignore` düzeltildi (`492d9ef2`).
  Şifrelerin değişmesi ve eski etiketin silinmesi kullanıcıda.
- API imajına `curl` eklendi (`bbebccd3`); yoktu, sağlık kontrolü hep "unhealthy" dönüyordu.
- İmajlar `git archive HEAD src` ile çıkarılan temiz kopyadan derlendi, `tekbirsoft/mito-{api,spa}-dev:1.0.2.2` ve `latest` olarak yayınlandı. Deploy tetiklenmedi.
- **Doğrulama:** 1.0.2.1 veritabanı (241 migration) → 1.0.2.2 (258). Üç imaj birlikte: cihaz paketi → `vuo-devices` → SPA nginx → API → 42 adet.
- Adımlar: `docs/runbooks/mito-1.0.2.2-ve-cihaz-sunucusu.md`
