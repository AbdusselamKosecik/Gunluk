# WarehouseMobil — 2026-12-26

## Bağlam
İstek: girişin Sentez olup olmadığını kontrol et, toplama listesinde renk/beden göster, toplama bitince Sentez'e fatura kaydet,
Zebra'ya etiket bas. İlk ikisi yapıldı; fatura ve etiket karar bekliyor.

## Yapılanlar

### 1. Giriş kontrolü + harfli parola
- **Neden:** Giriş zaten Sentez `Meta_User` + MD5(UTF-16LE); ama tuş takımı yalnız rakam verdiği için harfli parola girilemiyordu.
- **Ne yapıldı:** `LoginActivity`: "HARFLİ PAROLA GİR" → sistem klavyesiyle parola penceresi. `SentezRepo.login` artık rol ve pasif kullanıcıyı da eler.
- **Doğrulama:** Test DB'de 32 etkin kullanıcının parolası 32 haneli hex (MD5 biçimi). Emülatörde (Terminal_API23) kullanıcı listesi Sentez'den geldi,
  yanlış parola reddedildi. Doğru parolayla giriş DENENMEDİ (parola bilinmiyor).

### 2. Toplama listesinde renk/beden
- **Ne yapıldı:** `PICK_SQL`: `Erp_InventoryVariant.Variant1Id/Variant2Id` → `Erp_VariantItem.ItemName` (1 = Renk, 2 = Beden). `PickLine.color/size`,
  `PickAdapter`, `item_pick_line.xml`.
- **Doğrulama:** `SentezCore2026Test`, Dep-6 (RecId 55): 100 satır, 100'ünde renk ve beden dolu; emülatörde ekranda görüldü.
- **Derleme:** `JAVA_HOME="C:/Program Files/Android/openjdk/jdk-21.0.13.1" ./gradlew :app:assembleDebug`
- **Commit:** `2ef7539` (0.2.0, versionCode 2)

## Fatura/etiket için bulgular (salt okuma)
- Canlıda satış faturasını (tip 121) bugün `Ter-1/2/5/6` kullanıcıları kesiyor; her tip 121 irsaliye bir `Erp_Invoice`'a bağlı, satırlar `OrderReceiptItemId` taşıyor.
- sentezservis 12/21 günlüğü: Terminal 5 ve 6 sipariş indirimini faturaya taşımıyor (2026'da ~4.360 irsaliye, ~590 bin TL).
- `UZM_CreateReceipt*` yalnız irsaliye yazar, tutarları 0 bırakır; fatura için uygun değil.
- Siparişte `UD_ZPLField` ZPL değil, kargo numarası. Etiketi biz çizeceğiz. Planlı 100 siparişin hepsinde `UD_CargoBarcode` dolu.
- Zebra USB/paylaşımlıysa `modfex-apparel/yaziciaktarici` (TCP 9100 → Windows kuyruğu) kullanılabilir.

## Açık kalanlar / sonraki adım
- Mevcut terminal akışının yerine mi geçilecek, etiketin içeriği ve yazıcının bağlantısı: kullanıcı yanıtı bekleniyor.
- `local.properties` DB kullanıcısı `sa`; APK'ya gömülüyor. Sahaya çıkmadan kısıtlı kullanıcı şart.
