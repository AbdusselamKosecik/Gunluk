# SaasErp_Mito — 2026-12-25

## Yapılanlar

### Kart türleri Model/Order/Variant + ağ geçidi tek kart sorgusu
- **Neden:** Vuo_Devices (Rust) sayaç sunucusu okuttuğu kartı (demet dahil) tek tek sorabilmeli; model/emir/varyant kartları gerekiyordu.
- **Ne yapıldı:** `ProductionCardType` Model=10, Order=11, Variant=12. Yeni kolonlar `ModelInventoryId`, `InventoryVariantId` (FK yok, Inventory portlarıyla doğrulama); Order kartı mevcut `ProductionOrderId`'yi kullanır (BundleId null) — CK_ProductionCard_Target buna göre yeniden yazıldı. `CardSupport.LoadTargetsAsync` yeni türler; target-options araması (model: emirlerdeki modeller, varyant: emir varyantları, en çok 2000 aday bellekte süzülür). `GET /api/v1/production/device-gateway/cards/{code}` (production_device:read): önce tam kod, yoksa RFID ilk 8; aktif değilse 404; yanıt `{succeeded,data:{code,cardType(sayı),targetCode,targetName}}`.
- **Dokunulan dosyalar:** `Entities/ProductionCard.cs`, `Features/ShopFloor/{ProductionCards,CardTargetOptions,DeviceGateway}.cs`, migration `20261225141359_Production_CardModelOrderVariant`, frontend `shop-floor.api.ts`, 11 dil `shopfloor.json`, `changelog.data.ts`, testler.
- **Komutlar:** `ConnectionStrings__DefaultConnection='Host=localhost;Database=design;Username=x;Password=x' dotnet ef migrations add Production_CardModelOrderVariant --context MigratorDbContext --project src/backend/VuoApp.Migrator --startup-project src/backend/VuoApp.Migrator` (çalıştırılmadı)
- **Sonuç:** unit ShopFloor+DeviceGateway 88/88, integration DeviceGateway+ShopFloorPostgres 30/30, tsc+eslint temiz; `api-errors.test.ts` önceden de kırmızı.
- **Commit:** `7d2a4810` (dev)
