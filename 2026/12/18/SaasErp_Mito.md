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
