# sentezservis — 2026-12-24

## Yapılanlar

### 1. 01 şirketi ürün/renk/beden/barkod/stok Excel'i
- **Neden:** Kullanıcı 01 (CompanyId=2) ürünlerinin renk, beden, barkod ve stok listesini istedi.
- **Ne yapıldı:** `Erp_InventoryVariant` + `Erp_Inventory` (CompanyId=2), renk=`Variant1Id`, beden=`Variant2Id` → `Erp_VariantItem.ItemCode`; barkod `Erp_InventoryBarcode` (IsDeleted=0, STRING_AGG). Stok = `Erp_InventoryReceiptItemVariant` ReceiptType<100 giriş (InWarehouseId), 100<ReceiptType<199 çıkış (OutWarehouseId); şirket 2 depolarına göre pivot + toplam. Barkodsuz ve stoksuz varyantlar atıldı (180.236 → 20.260 satır).
- **Betik:** `2026/12/24/sentezservis-urun-stok-excel.py` (bağlantıyı `src/SentezServis.Host/appsettings.json` ERP-Okuma dizesinden okur).
- **Komut:** `python urun.py src/SentezServis.Host/appsettings.json <çıktı.xlsx>`
- **Sonuç:** Masaüstü `01_Urun_Renk_Beden_Barkod_Stok_2026-12-24.xlsx`; 2.547 artı, 4.143 eksi stoklu varyant, 235 barkodsuz, toplam 242.357 adet, 8 depo.

## Açık kalanlar
- Eksi stoklu 4.143 varyant incelenmedi.

### 2. Tüm varyantlar eklendi
- **Neden:** Kullanıcı barkodsuz/stoksuz varyantların da listede olmasını istedi.
- **Ne yapıldı:** Filtre kaldırıldı; Excel yeniden üretildi (180.236 satır, `01_Urun_Renk_Beden_Barkod_Stok_TUMU_2026-12-24.xlsx`; eski dosya Excel’de açıktı).

### 3. MLYT ve KONS fiyatları eklendi
- **Ne yapıldı:** `Erp_InventoryPriceList` PriceCode MLYT/KONS (ürün bazlı, varyant yok, hepsi USD `Meta_Forex`). Aynı kodda birden çok satırda PriceType DESC, InsertedAt DESC ilk satır (KONS alış=satış aynı değer). MLYT 356, KONS 615 üründe var.
- **Sonuç:** `01_Urun_Renk_Beden_Barkod_Stok_Fiyat_2026-12-24.xlsx`
