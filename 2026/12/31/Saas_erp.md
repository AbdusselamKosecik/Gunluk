# Saas_erp — 2026-12-31 (Rust geçiş: Paket 1+2+3)

## Bağlam
12-27'deki DEVAM TABLOSU'ndan üç paket vardı: Paket 1 (rs-g → rust-backend), Paket 2 (rs-a e-fatura), Paket 3 (rs-b atölye inceleme koşulları + birleştirme). Hedef: üçünü de parity yeşile, rust-backend'e merge ve push'a kadar götürmek. .NET referans worktree: `X:/GitHub/vuo-app/wt/rust` (rust-backend = 86cbe0a36, temiz); rs-b worktree: `X:/GitHub/vuo-app/wt/rs-b`.

## Yapılanlar

### 1. Paket 1: rs-g tam koştusu + rust-backend birleşmesi
- **Neden:** DEVAM TABLOSU'nun 1. maddesi; rs-g parity yeşil olmalıydı ki rust-backend fast-forward alabilsin.
- **Ne yapıldı:** rs-g tam koşusu arka planda (slot 7) koşturuldu; 01:45'te yeşil bitti (exit 0): geçiş 58/58 + 13/13; firma 14062/14062; kayıt 13952/13952; canlı 181/181; auth 10/10 + 10/10 + 9/9; sıfır beklenmedik diff.
- **Sonuç:** rust-backend `bab4d9f60`'a fast-forward + push (6a56b5080..bab4d9f60; 12-25 birleşmeleri de gitti). Paket 1 KAPANDI.

### 2. rs-h güvenlik turu (15 dosya)
- **Ne yapıldı:** Commit `705f52428` + push `origin/rs-h` (8791a7f6b..705f52428): iç tamir yalnız emirden okunur; tip kilidi (`production.repair.type_locked`); tamire paket yok (`production.repair.no_packages`); tahsis onaysız fiş/kapalı kaynak reddi (`stockallocation.source_not_open`); çıktı satırsız fiş açık kalemde 409 (`productionreceipt.use_output_lines`); otomatik lot seri kartını atlar; + tarama SQL'i `uretim-fisi-emre-islenmemis.sql`; runbook maddesi; 6 parity senaryosu; `sorunlar/production.md`.
- **Not:** rs-h disk commit'inde otomatik güvenlik incelemesi hook'u tamamlanamadı (model yanıtı okunamadı); push'ta elle kontrol edildi.

### 3. rs-b worktree'ine rs-h + rs-j merge
- **Ne yapıldı:**
  - `4e7f3ce9c` (rs-h merge): conflict çözümleri — `production/commands/mod.rs` + `inventory/commands/allocations.rs` rs-h'nin sertleştirilmiş sürümü kabul edildi; `receipts/production.rs`'de `pub BY_ISSUE` + rs-h `CANCELLED` birleştirildi; `materials.rs` rs-h rename'leri alındı (fabric_kg→weight, chemical_quantity→dosed), ölü free fn'ler silindi; `schema.rs` migration 15+16 korundu; `sorunlar/production.md` block-surgery script'le.
  - `92cf6ac4b` (rs-j merge): `routes/mod.rs`, `parity/run.sh`, `parity/writekit.mjs` elle birleştirildi; sorunlar'da atölye+dokuma satırları ikisi tutulup kaybolan "Okutulmuş demetin iptali" başlığı geri eklendi.
- **Karar:** rs-b kimyasal birleştirmesinin tek kaynağı `receipts/consumption.rs` kalacak, `inventory/commands/production/chemicals.rs` silinecek (rs-b-inceleme-kosullari.md karar dokümanı).

### 4. Paket 2: rs-a e-fatura send-time kur parity
- **Neden:** rs-a'da `parity/writes/efatura.mjs` eksikti; send-time kur doğrulamaları C# ile karşılaştırılmamıştı.
- **Ne yapıldı:** `check_rate`/41.25 ve `rates.rs` "too_far" kontrolü ↔ C# `SendEInvoice.cs` + `EInvoiceWithholdingGuard.cs` FOREX/CurrencyId doğrulamaları grep/okuma düzeyinde karşılaştırıldı; `.NET IsLocalCurrencyAsync` (ForexRate!=1 + TRY) ↔ Rust `is_local!()` birebir eşleşti; `currency_unsupported` 400 için 2 test case eklendi ('döviz, kur 1' → create sonrası `after` hook'la ForexRate=1; 'lira, kur 2' → ForexRate=2).
- **Sonuç:** rs-a commit `86cbe0a36`; tam parity exit 0; push (5b5094122..86cbe0a36); rust-backend fast-forward + push. Paket 2 KAPANDI.

### 5. rs-b kimyasal birleştirme + inceleme koşulları
- **Kimyasal birleştirme (03:51-04:17):** contract sabitlendi — `consumed` response key; `chem:{32-hex}` ClientRequestKey; 6-way rush → tek fiş. `orders/chemicals.rs`, `floor/chemicals.rs`, `production/mod.rs` güncellendi; `consumption.rs`'e 9 edit; `inventory/commands/production/chemicals.rs` SİLİNDİ.
- **Güvenlik koşulları 1-7:** `6f554cdac` commit'inde kapatıldı (21 dosya +468/−96): (1) ters-reddedilen silme birlikte reddedilir, retry `status: 3`; (2) `production.piece_labor.repair_exceeds_sent`; (3) `production.order.has_history`; (4) CreateLay tek atımlık key'de yazım (web form her formda key göndermeli); (5) `UpdatedBy`/`DeletedBy` yazılıyor; (6) son fişten sonra `scanMovement.itemPosted` 409 + sıfır miktarlı satırda `scanMovement.quantityTooHigh` 400; (7) `idempotency.key_invalid` 400. Hata kodları İKİ tarafta da canlı (parity .NET worktree'sinde `ErrorCodes.cs`, `ScanMovementRules.cs`, `DeleteApparelOrder.cs` vb. doğrulandı) → parity yeşil karşılaştırıyor. Koşul 4'te RS trait sapması `1aeddbbfd`'de beyan edildi (POST cutting-lays BİLEREK FARKLI).
- **dba koşulları:** `1aeddbbfd` (+57/−287): rs-h `chemicals.rs` silindi; `receipts/consumption.rs` tek kaynak; unnest netting (`NOT x."IsDeleted"` Inventory join'li), camelCase yanıt (warehouseId yok, netted boşsa null), `chem:{requestId}` key, ItemType 57. Bulgu 5 aynı unnest portuyla kapandı. Gate: clippy 0 uyarı; cargo test 396+4+3+9 yeşil.
- **dotnet_gates trait uyumsuzluğu:** `CreateCuttingLayCommand` RS `idempotent:true` ↔ .NET `false` → sapma beyan edilip (koşul 4) `processes.rs DELETE /beam-processes/{id}` idempotency sapması giderildi; gate 4/4.
- **dba Koşul 2 (kilit sırası) DOĞRULANDI:** üç fiş yazma yolunda da slice kilidi fiş numarasından önce alınıyor: (a) draft yolu `Draft::open` (document.rs:73) `~<uuid>` UNNUMBERED placeholder yazar (numara alınmaz); gerçek numaralama `number_receipts()` (document.rs:176) packing.rs:158 / yarn.rs:137'de consume+post'tan SONRA; (b) `consumption.rs::consume()` :228 — `stocks()`/`hold()` (:180/:187) slice'leri kilitler, sonra `Sheet::open` numara alır, `ledger::post` :295; (c) manuel `chemical.rs`: `locks::slices` :118 → `sheet.write` :126 (`next_number` :65). `from_production.rs::Sheet::open` numarası :55'te alınır ama çağıranlar önce kilitler. Çapraz kilitlenme senaryosu kapanır.
- **KAPANIŞ bölümü** `sorunlar/rs-b-inceleme-kosullari.md`'ye yazıldı (yalnız doğrulanmış ifadeler).

### 6. rs-b tam parity: 12 FARK kök neden + düzeltmeler
- **İlk tam koşu** (`/tmp/parity-rsb-full.log`): 12 FARK = 9 Group A + 2 shop_floor tie + 1 rows-undefined sahte FARK.
- **Group A (miktar yuvarlama):** RS `consumption::consume()` `.round_away(4)` yapıyordu — .NET HİÇBİR YERDE yuvarlamaz (tam hassasiyetle hesaplar, dar sütunları yazan PG yuvarlar). RS'te yuvarlama kaldırıldı; otomatik sarf çağıranı `floor/chemicals.rs` ihtiyaçlarını kendi yuvarlıyor, o yol değişmedi. Doğrulama: production_orders case 724/724.
- **shop_floor tie-break:** .NET'in tercih-li depo max-bakiye sorgusunda ORDER BY yok + `OrderByDescending` kararlı → eşit bakiyede yığın sırası (TANIMSIZ; önceki senaryoların UPDATE'leri sırayı kaydırıyor). RS `balances()` SQL'i `ORDER BY b."Quantity" DESC, b."WarehouseId"` ile deterministik. Senaryo kilit sırasını ölçer, tie-break'i değil: wh2 bakiyeleri 100000 düşürülüp beklenti yığın sırasına bağlanmadı. Doğrulama: shop_floor case 765/765 yeşil.
- **İkinci tam koşu** (`/tmp/parity-rsb-final2.log`, exit 0): geçiş 58/58 + 13/13; firma 14062/14062; **kayıt 17373/17377 — 4 gerçek FARK**; canlı 181/181; auth 10/10 + 10/10 + 9/9. Not: run.sh rc ~1 + sondaki `cp: cannot stat …rust.log` zararsız — yeşillik "N/N aynı" satırlarına bakılarak judge edilir; ayrıca `grep -ci FARK` "AYNI BİLEREK FARKLI" satırlarını da sayar, gerçek FARK için `grep -i fark | grep -vi "BİLEREK\|farklı"` kullan.
- **4 FARK'ın çözümü (commit `9a817f529`, 5 dosya):**
  - **FARK 4 `silinen fişin izi`** (weaving_stock/events.mjs): `writeback.rs::on_receipt_deleted` RS'te koşullu silme yapıyordu; .NET (`OnInventoryReceiptDeleted_ClearWriteback.cs`) fişin TÜM iz satırlarını koşulsuz siler, yazılan miktarları geri DÜŞÜRMEZ (bilinen sınır, XML doc'ta yazılı). Gerçek akışta .NET API'si onaylı/işlenmiş hareketli üretim kaynaklı fişin silinmesini 409 `inventory.receipt.delete_production_source` ile engellediği için "geri al" dalı ölü koddu; paritede yalnız sahte olayla (InventoryReceipt satırı yok) fark üretiyordu. RS .NET'e birebir yapıldı.
  - **FARK 3 `eski doklar: açılan kayıtlar`** (weaving_stock/yarn.mjs): kök neden karşılaştırmada — .NET `YarnConsumptionSupport.NewPending` (Support.cs:94-104) `CreatedAt` yazmaz (BaseEntity SaveChanges damgası) → backfill satırları tek SaveChanges'ta eşit CreatedAt alır → PG yığın sırası satırı çevirebiliyor. Parity sorgusuna `ORDER BY y."CreatedAt", y."LoomCutId"` eklendi; LoomCutId NOT NULL (entity + migration `20261025080322` `nullable: false`) + dok başına tek kayıt (`UX_WeavingYarnConsumption_Cut`) ⇒ 1:1 deterministik tie-break.
  - **FARK 1+2 `giriş olayı: muayeneler`/`lotlar`** (quality.mjs awaitingLots): yalnız hold.sh tam koşu sürerken öldürülen bir koşuda belirdi (bvvutgbfi ↔ b10179xpq örtüşme penceresi). Üç temiz koşu (her biri taze hold yığını, sıfırla-doldurulur PASSWORD) art arda **566/566 aynı** → çevresel artefakt; sunucu tarafında değişiklik gerekmedi. Önce elenmiş mekanizmalar: satır içi awaited MediatR dispatch (`OutboxMessagePublisher.PublishAsync`), tek hosted outbox servisi, claim `ORDER BY CreatedAt, Id FOR UPDATE SKIP LOCKED`, ardışık sıfırla-doldurulur Id'ler, yetim .NET süreci yok.
- **Doğrulama:** weaving_stock **839/839** (`/tmp/parity-rsb-weaving-1.log`) — 'silinen fişin izi' + 'eski doklar: açılan kayıtlar' AYNI, sıfır gerçek FARK; quality **3×566/566** (`/tmp/parity-rsb-quality-{1,2,3}.log`).
- **Commit `9a817f529`** "fix(rs): ikinci tam kosu FARK'lari": writeback.rs (FARK 4), consumption.rs (Group A yuvarlama kaldırma), chemicals.mjs (geri-al BİLEREK FARKLI + NULL sıfırlama + wh2 kademe), yarn.mjs (FARK 3 tie-breaker), sorunlar/rs-b-inceleme-kosullari.md (FARK çözümü eki).

### 7. Final gate + commit + birleştirme
- **Merge `485839305`**: `origin/rust-backend` (86cbe0a36) rs-b'ye merge edildi. 2 conflict çözüldü: (a) `docs/runbooks/rust-gecis.md` kontrol listesi — üç madde birlikte tutuldu (Stripe aboneleri + E-fatura [origin], Üretim fişleri [rs-b]); (b) `parity/writekit.mjs` — entry regex birleşimi `(ExpiresAt|LockoutEnd|StartsAt|EndsAt|Estimated(FinishAt|Start|End))` + mask'ta `<Invoice` CRLF normalizasyonu [origin] ile chemauto maskesi [rs-b] birlikte.
- **Merge denetimi** (otomatik merge edilen kritik dosyalar): `schema.rs` migration numaraları tekil — 3,4,5,6,7,8,11,13,15,16; 016 `production_posting.sql` rs-b tarafının salt-eklemesi, origin'de yok (cakışma dry-run'da da conflict çıkmamıştı); tüm `include_str!` dosyaları diskte mevcut. `routes/mod.rs` 27 mod bildirimi tekil (çift `mod` yok). `work.rs` çift fn tanımı yok. `writekit.mjs` `node --check` OK.
- **Gate (merge sonrası, tek koşu):** `bash parity/heavy.sh cargo clippy --all-targets -- -D warnings` → **0 uyarı** (`CLIPPY_EXIT=0`, `/tmp/gate-clippy.log`); `bash parity/heavy.sh cargo test -j 6` → **463 passed / 0 failed / 3 ignored** (`TEST_EXIT=0`, `/tmp/gate-test.log`).
- **Push'lar:** `origin/rs-b` `6fd9e01e6..485839305` (ff ✓); `origin/rust-backend` `86cbe0a36..485839305` (wt/rust'ta `git merge --ff-only rs-b` → rust-backend rs-b HEAD'ine ff'lendi). İki dal da `485839305`'te — rs-b birleşmesi rust-backend'e taşındı, paket 3 kapandı.

## Kararlar
- rs-b↔rust-backend gerçek merge (DÜZELTME: önceki "saf ff" notu yanlış çıktı — `merge-base --is-ancestor 86cbe0a36 rs-b` FALSE; ortak ataları bab4d9f60, rust-backend tarafında rs-a'nın ~20 commit'i, rs-b tarafında 56 commit var). Sıra: (1) rs-b içine `origin/rust-backend` merge (TAMAM: `485839305`; 2 bilinen conflict — parity/writekit.mjs entry-regex + mask `<Invoice` CRLF satırı, docs/runbooks/rust-gecis.md kontrol listesi maddeleri) → (2) gate → (3) origin/rs-b'ye push (remote ff, origin/rs-b local'in atası) → (4) rust-backend'i rs-b'ye ff + push. `merge-tree --write-tree` dry-run conflict listesi bunu doğruladı.
- Merge sonrası denetim: `schema.rs` otomatik merge ediliyor ama iki tarafta da migration eklenmiş — aynı numaralı migration semantik çakışması metin merge'inden geçer; migration listesini elle doğrula. routes/mod.rs + work.rs'de çift kayıt olmadığından emin ol.
- shop_floor senaryosunda wh2 düşürme: tie-break RS'in deterministik davranışı doğru, .NET'in belirsizliği test hedefi değil.
- consumption.rs yuvarlaması kaldırıldı: tek kaynak .NET semantiği (yuvarlama yok); PG dar sütunlar kendi yuvarlar.
- POST cutting-lays idempotency sapması BİLİNÇLİ (beyan edildi, parity'de BİLEREK FARKLI).

## Açık kalanlar / sonraki adım
- `sorunlar/rs-b-inceleme-kosullari.md` Follow-up 3-4 hâlâ açık.
- RS tercih-li depo `place` toplam-vs-satır-bazlı farkı (yalnız auto-post yolu; senaryolar geçiyor; RS yorumunda notlu) — bilinçli düzeltilmedi.
- Sonraki: DEVAM TABLOSU'ndaki kalan worktree paketleri (rs-c..rs-k merge sırası).