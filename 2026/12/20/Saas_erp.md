# Saas_erp — 2026-12-20

## Bağlam
İstek: demet ve varyant kullanmayan müşteriler için kart tanımında emir + model ya da emir + model + varyant seçilebilsin; okutunca güncel
emir/model bilgisi ve ona göre etüt bulunsun. DEV 14 Aralık kaydına göre 1.0.2.547'deydi, `vuoapp-deploy` servisi takılıydı.

## Yapılanlar

### 1. Model (10) ve Model + varyant (11) kartı, okutmada etüt
- **Neden:** kart bugüne kadar emre yalnız demetle bağlanıyordu, demet de kesim kaydı istiyordu.
- **Ne yapıldı:** `ProductionCard`'a `ProductionOrderItemId` (FK, SET NULL) ve `InventoryVariantId`; `cards/resolve` cevabına `order` ve `workStudy`;
  Kart Tanımları ekranına iki tür, seçici ve "Kart okut" kutusu; 11 dil; Yenilikler maddesi.
- **Dokunulan dosyalar:** `Features/ShopFloor/{OrderCards,CardWorkStudies,ProductionCards,CardTargetOptions,ProductionBundles}.cs`, `Entities/ProductionCard.cs`,
  `ApparelOrders/{Update,Delete}ApparelOrder.cs`, `ProductionOrders/{Update,Delete}ProductionOrder.cs`, `pages/shop_floor/{cards.page,card-scan,card-summary,target-picker}.tsx`,
  migration `20261220165857_Production_OrderModelCards`, `docs/architecture/adr-production-panel.md` (karar 9-11).
- **Komutlar:**
  ```bash
  git worktree add -b kart-model-varyant ../wt/wtkart origin/dev
  dotnet ef migrations add Production_OrderModelCards --project src/backend/VuoApp.Migrator --context MigratorDbContext
  node tools/strip-migration-designers.mjs && (cd src/frontend && node scripts/extract-api-errors.mjs --write)
  TW_DIR=wtkart TW_PASSWORD='<parola>' bash X:/GitHub/vuo-app/wt/throwaway-up.sh   # atılacak ortam
  py -3 -X utf8 X:/GitHub/vuo-app/wt/tw_seed_order_cards.py                        # uçtan uca senaryo
  ```
- **Sonuç / doğrulama:** 10.305 birim (1 atlandı), 33 gerçek Postgres testi, web testleri, HTTP senaryosu, 390 px ekran kontrolü. Tam web koşusunda 4 çeviri
  testi yük altında 5 sn sınırına takıldı, tek başına geçti.
- **Commit:** `8877202eb` (`dev`)

## Kararlar
- Emir varyant satırının Id'si karta yazılmaz: `UpdateApparelOrder` o satırları her kayıtta silip yeniden açar. (satır, varyant) ile okutmada bulunur.
- Kartı olan satır silinemez, modeli ve kartlı varyantı değişmez (409). Canlı kartta CHECK, silinmiş kartta SET NULL. Emir kaydı/silme ile kart açma aynı kilidi alır.
- Etüt sırası: emrin rotası (genel ya da bu modele ait) → modelin geçerli aktif rotası → yok. Adımda süre yoksa operasyonun standart süresi.
- Kurul: cto, skeptic, dba, product-owner, security, ux şartlı onay; koşullar uygulandı. Koyu temada kırmızı uyarı kontrastı (ortak renk) bırakıldı.

## Tuzaklar
- Deneme API'si Debug klasöründen çalışırken Debug derleme kilitlenir ve `--no-build` test eski kodla "geçer"; Release ile derle.
- `python3` bu makinede takılır, `py -3` kullan. `throwaway-up.sh` Seq/OpenTelemetry adresi ister (eklendi).

## Açık kalanlar / sonraki adım
- Okutmadan üretim hareketi yazan uç yok (personel + operasyon + adet).
- DEV Deploy koşusu 50657517019 izlenecek; son iki koşu (12-14, 12-15) başarısızdı, `vuoapp-deploy` yeniden başlatılmalı.
- `SaasErp_Mito`'ya taşınmadı; taşınırsa ağ geçidinin kart listesi model kartlarını da gönderir, ayrıca bakılmalı.

### Ek: Kart/cihaz hedef seçimi standart lookup'a çevrildi
- **Neden:** Kullanıcı müşteri sunumunda kart tanımındaki seçimin açılır kutu (Popover/Command) olduğunu gördü; fiş standardı (`.claude/docs/receipt-screen-standard.md` §4-5) kayıt seçimlerinde `GridLookupDialog` istiyor.
- **Ne yapıldı:** `TargetPicker` → `GridLookupCell` + `GridLookupDialog`, içinde arama kutusu + `GenericTable` (Kod/Ad/Adet). Kart formu ve cihaz formu (bant, makine) aynı bileşeni kullanıyor; bant temizleme `onClear` ile. Seçilen kaydın altta tekrar yazılması kaldırıldı. Değişiklik listesine madde eklendi.
- **Dokunulan dosyalar:** `shop_floor/target-picker.tsx`, `cards.page.tsx`, `device-form.tsx`, `__tests__/order-cards.test.tsx` (GenericTable mock), `changelog.data.ts`
- **Sonuç / doğrulama:** tsc 0; shop_floor + changelog testleri 37/37. Deneme ortamında (TW_PASSWORD verilmeli; admin'i demo firmaya üyelik ekleyerek) Model + varyant penceresi açıldı, satır seçimi forma geldi.
- **Commit:** `bee40d403`
- **Not:** Kart türü ve liste filtresindeki tür seçimi sabit liste (enum) olduğu için Select bırakıldı.
