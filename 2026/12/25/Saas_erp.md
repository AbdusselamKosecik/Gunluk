# Saas_erp — 2026-12-25

## Bağlam
.NET → Rust taşıması sürüyor (dal `rust-backend`, `src/backend-rs`). Güne 328 / 1.674 uç ve 4.976 / 4.976 karşılaştırma ile başlandı.

## Yapılanlar

### 1. Kayıt uçlarında ortak izin kuralı
- **Neden:** .NET'te 975 kayıt ucunun 259'unda izin denetimi yok; izleyici rolü hesap planını, personeli, otel kayıtlarını değiştirebiliyor. Kullanıcı "sorma, direkt yap" dedi; önerilen seçenek uygulandı.
- **Ne yapıldı:** `src/backend-rs/src/stricter.rs`: izin beyan etmeyen her kayıt ucu modülünün `create` / `edit` / `delete` iznini ister. `finance:update` (hiçbir rolde yok) → düzeltme/iptal `finance:edit`, onay/dönem kilidi `finance:approve`. Abonelik iptali `tenant:manage` (yalnız sahip). Uçlar .NET beyanını taşımaya devam eder, sıkılaştırma tek dosyadadır.
- **Sonuç / doğrulama:** kayıt karşılaştırması 587 / 587, 115 test yeşil. İzinsiz yeni uç testte düşer.
- **Commit:** `dafc83ae7`

### 1b. İzin kuralı incelemeden sonra yeniden kuruldu
- **Neden:** Kural incelemeden önce push edilmişti (sıra yanlıştı). CTO, şüpheci ve güvenlik incelemesi şartlı onay verdi: izleyici CRM ve santralde hâlâ yazabiliyordu (`DefaultPermissionSeeder.cs:118,131-134`), müdür kasa/çek silemez olmuştu, resepsiyon ve İK çalışanı günlük işini yapamıyordu.
- **Ne yapıldı:** `stricter.rs` silindi. İzin her kayıt ucunun üzerinde (`Gate.permission`); yazılmayan uç derlenmez (`routes/mod.rs`, `write`). İstisna `Protection::RoleInHandler` / `OwnRecord`. `schema/006_permissions.sql`: `hrm:record`, `pms:operate`, `billing:manage` eklendi; izleyiciden `crm` ve `ast` yazma izinleri alındı. Karar kaydı: `docs/architecture/adr-0009-kayit-uclarinda-zorunlu-izin.md`.
- **Denenip bırakılan:** izni kapı sırasının sonuna almak; .NET'in izin istediği uçlarda da yanıtı değiştiriyordu.
- **Sonuç / doğrulama:** `PARITY_SLOT=5 bash parity/run.sh` → 4.988 / 4.988; 116 test; yeni kurulum, yükseltme ve yeniden açılış denendi.
- **Commit:** `cc02954b4`
- **Kalan:** web düğmeleri izne göre gizlenecek (Pms'te hiç yok, İK'da kısmen); CI'da `cargo test` yok.

### 2. Push edilmemiş eski işlerin yedeği
- **Neden:** `X:\GitHub\vuo-app\wt` altındaki eski çalışma kopyalarında GitHub'a gitmemiş iş vardı.
- **Ne yapıldı:** Klasörlere dokunmadan yedek dallar gönderildi: `yedek/wte35` (mobil depo), `yedek/wte36` (saha satış), `yedek/wte39` (e-fatura E1), `yedek/wte33`, `yedek/wtfix`, `yedek/wtpush` (commit edilmemiş değişiklikler). `wte37`, `wte38` dev'de zaten var. Hiçbir klasör silinmedi.

### 3. Siparişler okuma uçları birleşti (00:58)
- **Ne yapıldı:** `rs-a` → `rust-backend` (`9a13be317`). Orders 25/26, Demand 10/11, Crm 34/34 GET. Toplam **353 / 1.674**.
- **Taşınmayan:** `demand/attachments/{id}/url`, `orders/attachments/{id}/url` (dosya deposu bekliyor).
- **Kaynakta doğrulanan .NET hatası:** yeni konfeksiyon emrine ek yüklenemez; `OrderDocumentAttachment.OrderReceiptId` yalnız `OrderReceipt`'e bağlı (`sorunlar/orders.md`).
- **Doğrulama:** 120 test yeşil; birleşmiş kodda `parity/run.sh` 5.343 / 5.343.
- **Sıradaki:** `rs-a` şimdi Demand + Crm + Orders kayıt uçları (102).

### 4. Stok okuma uçları birleşti (01:28)
- **Ne yapıldı:** `rs-c` → `rust-backend` (`693c8269c`). Inventory 112/114 GET. Toplam **465 / 1.674**. Birleşmiş kodda tam karşılaştırma 7.581 / 7.581.
- **Kaynakta doğrulanan .NET açığı:** `InventoryAttachment`'ın `DbSet`'i ve gezinme alanı yok; firma süzgeci (`BaseDbContext.cs:98`) kurulurken modelde değil, süzgeç hiç uygulanmıyor. Kart kimliğini bilen başka firma kullanıcısı ek listesini görür, ek kimliğini bilen kaydı siler (`InventoryAttachmentFeatures.cs:107,128`). Aynı durumdaki öteki 19 varlık tarandı: gezinmeyle modele giriyor ya da hiç sorgulanmıyor. Rust'ta okuma düzeltildi.

### 5. Altyapı dilimi (`rs-d`) incelendi, düzeltme bekliyor
- **Ne var:** zamanlayıcı (`004_jobs.sql`), e-posta kuyruğu, dosya klasörü, webhook gönderimi, kimlik uçları (kayıt, 2FA, OAuth, davet). Karşılaştırma 5.680 / 5.680.
- **Neden birleşmedi:** güvenlik incelemesi: onaysız e-postayla önceden açılmış hesaba dış girişle bağlanınca saldırganın parolası geçerli kalıyor (.NET'te de var). `dba`: iki makinede ayrı anahtar varsa e-posta siliniyor, "yeniden dene" çift gönderiyor. 12 madde `rs-d`'ye geri verildi.
- **Uygulanan kararlar:** CSV'de formül başlatan değer kaçırılır; davet yalnız e-postası eşleşen oturumca kabul edilir; webhook başlık değerleri maskelenir.
- **Kurulum dilimine kalan:** yerleşik TLS (sunucu bugün düz HTTP dinliyor).

### 6. Otel, restoran, santral okuma uçları birleşti (02:11)
- **Ne yapıldı:** `rs-f` → `rust-backend`. Pms 38/38, Restaurant 25/25, Ast 25/27 GET. Toplam **553 / 1.674**. Tam karşılaştırma **8.833 / 8.833**.
- **Taşınmayan:** `supervisor/queue-status`, `supervisor/active-channels` (canlı santral bağlantısı ister).
- **Kaynakta doğrulanan .NET hatası:** otelde doluluk tahmini, günlük özet, pansiyon listesi ve acente satışları her istekte 500 (`GetForecast.cs:31` ve üç benzeri: bölgesiz tarih `timestamptz` ile karşılaştırılıyor). Rust'ta düzeltildi.

### 7. Kalite ve Lojistik kayıt uçları birleşti (02:22)
- **Ne var:** `rs-e` (`5f604f33d`): Quality 45/45, Logistics 60/60; birleşme `8868be948`. Toplam **658 / 1.674**. Tam karşılaştırma **10.402 / 10.402**, 146 test.
- **Taşınmayan:** GİB e-irsaliye gönderimi.
- **Bekleyen olay tüketicileri:** `ApparelBoxClosed/Voided`, `QualityInspectionCompleted` (stok); `Shipment*`, `DespatchAdviceCreated` (webhook).
- **Kaynakta doğrulanan .NET hataları:** satırlı muayene güncellemesi hep 409 (`UpdateInspection.cs:84`); "Kritik" kusur "Minor" kaydediliyor, çünkü `Kritik = 0` ve sütunun varsayılanı `Minor` (`QualityDefectCatalog.cs:38`).

### 8. Finans kasa, banka, çek, ödeme kayıt uçları birleşti (03:16)
- **Ne yapıldı:** `rs-g` → `rust-backend` (`995b457de`), 79/81 uç. Toplam **737 / 1.674**. Tam karşılaştırma **11.721 / 11.721**, 150 test.
- **Taşınmayan:** `daily-forex-rates/fetch` (dış servis), `POST sepa-payments` (dosya; ikinci finans dilimine verildi).
- **Canlı veriyi ilgilendiren .NET hatası (kaynakta ve karşılaştırmada doğrulandı):** kuru boş, carili banka tahsilatı onaylanınca para bankaya girer, cari borcu düşmez. `ApproveBankReceipt.cs:69` kura bakmıyor; `LedgerMath.ToLocal` cari olayında hata fırlatıyor, olay denemelerden sonra kapanıyor. Ekran kuru boş açıyor (`bank_receipt_create.page.tsx:72,167`). Etkilenen fişleri bulan salt okunur sorgu: `src/backend-rs/sorunlar/tarama/banka-tahsilati-cariye-islenmemis.sql` (yalnız deneme verisinde çalıştırıldı, canlıya bağlanılmadı).
- **Uygulanan kararlar:** para birimi ve KDV oranı bütün firmalarda ortak kayıt, yalnız süper yönetici değiştirir; kilitli ayda iptal ve çek hareketi yok; fişi olan banka hesabı silinmez.
- **Test düzeneği:** kapılar 55xxx → 45xxx (Windows geçici bağlantı aralığı 49152+; MQTT kapısı kapılmıştı).

### 9. Altyapı, stok tanımları, üretim okuma, otel ve restoran kayıt birleşti (04:19)
- **Ne yapıldı:** `rs-d` (`2eaca2d71`), `rs-e` (`1d6be6385`), `rs-b` (`63fb5a9bf`), `rs-f` (`357d02696`) → `rust-backend`. Toplam **1.107 / 1.674** uç.
- **Doğrulama:** tek tam karşılaştırma 20.915 / 20.917; kalan iki fark test verisinde aynı anda eklenmiş üyelerin sırasıydı, veri düzeltildi. 255 test yeşil.
- **Altyapı:** 12 inceleme maddesi uygulandı. Birleştirirken eklenen: webhook adresi başka sunucuya değişirse saklı başlıklar yeniden istenir (`webhooks.headers_required`); CSV'de telefon ve eksi tutar olduğu gibi kalır.
- **Kaynakta doğrulanan .NET hataları:** oda girişinde yalnız "boş mu" bakılıyor, odanın başka rezervasyona ayrılmış olduğu denetlenmiyor (`CheckIn.cs:26`); rezervasyon, folyo, grup, şehir hesabı ve abonelik faturası numarası UUIDv7'nin ilk 8 hanesi, yani 65 saniyede bir değişen zaman; ikincisi tekil dizine takılıyor; CRM'de eşzamanlılık denetimi bütün tablolarda kapalı (`CrmDbContext.cs:48-52`), aynı cariye iki işlemden biri kaybolur; ortak birimi silerken yalnız kendi firmasının kartlarına bakılıyor (`DeleteUnit.cs:27`).

### 10. Talep, CRM, Siparişler kayıt uçları birleşti (04:20), 1.203 uç doğrulandı (07:02)
- `rs-a` → `4126c58d6`: Demand 19/21, Crm 42/42, Orders 35/39. Kalan altısı dosya ekleri.

### 11. Disk
- X: 27 GB'a düştü. Derleme klasörleri `C:\vuo-derleme\<kopya>` altına yönlendirildi (`target` bir junction'dır, silinmez). Betik: scratchpad `hedef.sh`.

### 12. 1.203 ucun doğrulanması
- Tam karşılaştırma 22.300 / 22.312. Kalan 12 fark test tarafındaydı: koşu 02:00 UTC'yi geçince abonelik kapatma işi süresi geçmiş iki test aboneliğini kapattı; .NET artık İstanbul saatini bulduğu için sahada açılan sipariş doğrudan karşılaştırılıyor; RFQ yarışı kilitle kuruldu. Gruplar yeniden: abonelik 245/245, sipariş 632/632.
- 04:35-06:42 arası kullanım sınırı yüzünden iş durdu, 06:42'de yedi iş kaldığı yerden sürdü.

### 13. Birleşmiş kayıt uçlarının güvenlik ve veritabanı incelemesi (`3969ff576`, `e1fa4081b`)
- **Neden:** kalite, lojistik, finans, otel, restoran, talep, CRM ve sipariş kayıt uçları incelenmeden birleşmişti. Güvenlik: BLOCK (iki yüksek bulgu). Veritabanı: koşullu onay.
- **Düzeltilen (hepsi .NET'te de var):** risk limiti ve kara liste `risk:manage` olmadan kaldırılabiliyordu; kullanıcı rolü açılış bakiyesiyle cari deftere onaysız tutar yazabiliyordu; onaylı sipariş risk sorulmadan büyüyordu; kesilmiş irsaliyenin carisi ve tarihi değişiyordu; yasaklı alt modülün emri koliye okutulabiliyordu.
- **Veritabanı:** barkod okutma ve gece denetimi dizinleri, şema güncellemesinde 30 sn kilit sınırı, toplu sevk düzeltmesi istek başına 1.000 sipariş, sayı taşınca bağlantı kapanmak yerine 500.
- **Doğrulama:** CRM 506, sipariş 639, lojistik 1.022, finans 1.319, kalite 552, ortak 115; hepsi aynı ya da bilerek farklı. Bakılmayan yerler: stok kartları, lojistiğin bir kısmı, finans tanımları, otel/restoran kartları.

### 14. Finans fatura ve muhasebe kayıt uçları (`rs-g`, 08:02, birleştirilmeyi bekliyor)
- **Neden:** Finance modülünün kalan kayıt uçları (.NET → Rust).
- **Ne yapıldı:** 33 uç: fatura (elle, siparişten, irsaliyeden, fason), alacak ve borç dekontu, hesap planı, muhasebe fişi ve bağlantısı, vade farkı, kur değerleme önerisi, ödeme planı uygulama, geriye dönük doldurma, fatura yerleşimi, e-fatura seri öneki, SEPA dosyası. Olay tüketicisi: `CityLedgerSettledEvent`, `CityLedgerPaidEvent`.
- **Taşınmayan:** `send-einvoice` (entegratör), fatura ekleri (dosya deposu).
- **Dokunulan dosyalar:** `src/backend-rs/src/routes/finance/commands/`, `parity/cari.mjs`, `parity/writes/finance_invoices.mjs`, `sorunlar/finance.md`. Ortak: `audit.rs` (`audit_amounts`), `bind.rs` (listeyle gelen gövdede hata yolu), `crm/ledger.rs`, `crm/risk.rs`, `orders/commands/status.rs`.
- **Doğrulama:** `cargo test` 294 yeşil, `clippy -D warnings` temiz. `PARITY_SLOT=8 bash parity/run.sh`: 23.277 / 23.278; fatura bölümü 941 / 941. Kalan tek fark webhook senaryosunun zamanlaması (deneme kaydı yazıldıktan hemen sonra işin kapandığına bakıyor); bölüm tek başına üç kez 63 / 63.
- **Karar:** faturanın ters muhasebe kaydı dönem kilidinden muaf kaldı (.NET'teki kurul kararı K-10). Dövizli fatura fişi yerel parayla yazılır. İptal edilen faturanın ödeme planı da kapanır.
- **Karşılaştırmada görülen .NET hataları:** dövizli faturanın fişi döviz tutarıyla yazılıyor (`InvoiceGLPostingService.cs:139-148`); iptal edilen faturanın taksitleri açık kalıyor (`UpdateInvoiceStatus.cs:127`); iadesi olan fatura iptal edilebiliyor; vade farkı dövizli kesilince kur 1 yazılıyor (`CreateTermDifferenceInvoice.cs:167`).
- **Commit:** `cc1527051` (`rs-g`)

### 14. Kural değişti: önce inceleme, sonra birleştirme (08:01'den beri)
- **Neden:** 13. maddedeki incelemede ciddi bulgular birleşmiş koddan çıktı. Artık her dilim güvenlik (gerekiyorsa veritabanı) incelemesinden geçmeden `rust-backend`'e girmiyor.
- **Sonuçlar:** fatura/muhasebe (`rs-g`) BLOCK, stok fişleri (`rs-h`) BLOCK, santral (`rs-e`), canlı bağlantı + MQTT (`rs-d`), ekler + ödeme (`rs-a`) koşullu onay. Bulgular yazan ajana gönderildi; ayrıntı ilgili `sorunlar/*.md`.
- **Ortak desen (.NET'te de var):** risk limiti yalnız ilk onayda soruluyor; siparişte, faturada ve irsaliyede sonraki değişiklik limiti aşabiliyor.
- **Yeni belgeler:** `docs/runbooks/rust-gecis.md` (geçiş ve geri dönüş).
- **Yeni dilimler:** `rs-c` e-fatura, `rs-i` kurulum (Windows hizmeti, setup, TLS, yedek, MinIO taşıma, NSIS).
- `.NET dev` dalında backend'e dokunan yeni commit yok; taşınan kod eskimedi.

### 15. Üretim tanım, reçete, maliyet ve planlama kayıt uçları (`rs-b`, 08:41, incelemeyi ve birleştirilmeyi bekliyor)
- **Neden:** Production modülünün emirsiz kayıt uçları (.NET → Rust).
- **Ne yapıldı:** 89 kayıt ucu ve iki ek indirme adresi: makine, istasyon, operasyon, rota, ürün ve işletme reçetesi, renk kartı ve sürümleri, laboratuvar, program kartı, maliyet kartı ve hesabı, ön maliyet ve ekleri, konfeksiyon süreç planı, makine kuyruğu, planlama, verimlilik, cihaz, bant, üretim kartı, emir bilgisi. Bu uçların hiçbiri olay yaymaz.
- **Taşınmayan (sonraki dilim, stok hareketi yapanlar):** `apparel-orders`, `orders`, `dyeing-orders`, `barcoded-movements`, `cutting-lays`, `fabric-inspections`, `finishing-processes`, `job-transactions`, `piece-labor`, `warp-beams`, `weaving/*`.
- **Dokunulan dosyalar:** `src/backend-rs/src/routes/production/commands/`, `parity/writes/production_cards.mjs` ve `parity/writes/production_cards/`, `sorunlar/production.md`. Ortak: `table.rs` (`Reader::all`, `Reader::opens`), `sight.rs`, `entity.rs`, `work.rs`, `decimal.rs`, `parity/{suite,writekit}.mjs`, `tests/permissions.rs` (yalnız okuyan `POST` listesi), `PORTING.md`. Belge eki yardımcısı `rs-a`'dan `60c76e071` ile alındı.
- **Komutlar:**
  ```bash
  PARITY_SLOT=2 bash parity/hold.sh                                      # ortam
  PARITY_SLOT=2 bash parity/case.sh yazma production_cards               # tek grup: PRODUCTION=recipes,lab
  bash parity/heavy.sh bash -c 'cargo clippy -j 6 --all-targets -- -D warnings && cargo test -j 6'
  PARITY_SLOT=2 bash parity/run.sh
  ```
- **Doğrulama:** clippy ve testler temiz. Üretim senaryoları arka arkaya üç koşuda 1.644 / 1.644. Tam koşu 24.161 / 24.186: 24 fark `ekler.mjs`'in `60c76e071`'deki eski halindendi (son hali alınınca 207 / 207), biri üretim senaryosunun belirsiz sırasıydı, düzeltildi. Tam koşu bu düzeltmelerden sonra yinelenmedi.
- **Kararlar:** kapalı alt modülün tipiyle kayıt 403 olur. Güncel sürüm silinince önceki sürüm yeniden günceldir. Renk kartının arşiv sürümüne doz tipi de yazılır; eski arşivlerde bu bilgi yoktur, dönülünce 0 kalır. Kullanılan tanımın silinmesi .NET'teki gibi bırakıldı (öneri: pasife alınsın).
- **Karşılaştırmada görülen .NET hataları:** laboratuvar reçetesi düzenlenirken atış ya da kimyasal eklenemiyor, hep 409 (`UpdateLabRecipe.cs:79-93`); renk kartı eski sürüme dönünce doz tipi sıfırlanıyor (`RestoreDyeingRecipeRevision.cs:115`); kapalı alt modüle tanım yazılabiliyor (`CreateOperation.cs:85` ve benzerleri); kapanan emri olan makine kuyruğu sıralanamıyor (`MachineQueueCommands.cs:225`).
- **Commit:** `0b0509228` (`rs-b`)

### 15b. Üretim tanım diliminin inceleme bulguları (`rs-b`, 10:03, yeniden incelemeyi ve birleştirilmeyi bekliyor)
- **Neden:** Güvenlik incelemesi BLOCK, veritabanı incelemesi koşullu onay verdi: iki bulgu Rust'a özgüydü (kuyruk sıralaması işlem yasağını aşıyordu, onaylı atışın dozu onaydan sonra değişiyordu), kalanı .NET'te de var.
- **Ne yapıldı:**
  1. Makine kuyruğu: yeri değişen her satırın alt modülünde işlem izni aranır (`Work::guard_kind`), kullanıcının görmediği satır yerinde kalır ve numarası atlanır. Miktar önce dört basamağa yuvarlanır, sonra denetlenir; bölmede toplam korunur.
  2. Laboratuvar: onaylı ya da kart türetilmiş atış değişmez ve silinmez (409 `production.lab_shot.locked`). Atış ekranı değişmeyen atışı da kendi biçimiyle geri yolladığı için içerik karşılaştırılır (`unchanged`); aynıysa atlanır, yeni atış eklenir. Onay denetim kaydına düşer (`lab_shot.approve`).
  3. Üretime gönderme: reçetenin tipi ne olursa olsun Boyahane açık ve yasaksız olmalı; yerine yenisi açılmış reçete gönderilmez.
  4. Ön maliyet: onay ve modele bağlama `production:cost-read` ister; oranlar ve verilen fiyat eksi olamaz; döviz fiyatı × kur tutmuyorsa (yuvarlama payı hariç) sunucu hesaplar; harf farkıyla aynı numara yarışı firma kilidiyle kapandı.
  5. Yeni bağlanan rota ve operasyon görünür olmalı (`check_visible`); eski bağ düzenlemeyi kilitlemez.
  6. Personel kartının kodunu değiştirmek de `hrm:read` ister. Kilitli renk kartının laboratuvar bağı değişmez.
  7. Satır listelerine 2.000 sınırı; toplu süreç planı adımları `unnest` ile; `SourceSampleOrderId` dizini.
- **Dokunulan dosyalar:** `src/backend-rs/src/routes/production/commands/*.rs`, `src/module_actions.rs`, `schema/005_indexes.sql`, `parity/writes/production_cards/*.mjs`, `sorunlar/production.md` (13 satır)
- **Komutlar:**
  ```bash
  cd X:/GitHub/vuo-app/wt/rs-b/src/backend-rs
  PARITY_SLOT=2 bash parity/heavy.sh bash -c 'cargo clippy -j 6 --all-targets -- -D warnings && cargo test -j 6'
  PARITY_SLOT=2 PARITY_DOTNET=X:/GitHub/vuo-app/wt/rust/src/backend/VuoApp.Api/bin/Release/net10.0 bash parity/run.sh
  ```
- **Karar:** Maliyet kartının toplamı .NET gibi yuvarlanmamış kalemlerden hesaplanır (saklanan kalemlerin toplamından 0,0001 ayrılabilir).
- **Sonuç / doğrulama:** clippy ve testler yeşil. Tam karşılaştırma farksız: okuma 14.062/14.062, kayıt 10.118/10.118, canlı bağlantı 177/177, kalan bölümler tam. `production_cards` art arda iki kez 1.736/1.736.
- **Commit:** `50e5cf233` … `b0450fdfb`, birleştirme `145a7d8af`

### 16. Finans fatura dilimi: inceleme bulgularının düzeltilmesi (`rs-g`, 12:17, yeniden incelemeyi bekliyor)
- **Neden:** 14. maddedeki dilim güvenlik ve veritabanı incelemesinden BLOCK aldı (12 bulgu). On ikisi de kodda doğrulandı.
- **Ne yapıldı:**
  1. Risk ve kara liste muafiyeti yalnız siparişi gerçekten faturalayan faturada (`invoices.rs` `is_covered_by_order`: bütün satırlar siparişe bağlı, cari aynı, sipariş onaylı, tutar faturalanmamış tutar içinde).
  2. Eksi ödenecek tutar 400 `finance.invoice.negative_payable`.
  3. Alacak dekontu açma ve düzeltme `finance:approve`; silme ve fatura iptali kendi izninin yanında onu da ister.
  4. Raporlarda iptal edilen fiş ve ters kaydı birlikte sayılır (`finance/reports.rs` `counted!`); ters kayıt, çevirdiği fişin onayını alır.
  5. Taslak dışındaki her iptal ters kayıt yazar (reddedilen fatura dahil).
  6. Dekontta önce fatura satırı kilitlenir, sonra durum, dağıtım ve kalan miktar; iptal edilmiş faturaya dekont yok.
  7. Fason girişi gelenden fazla faturalanamaz (409).
  8. Aynı belgenin cari olayları sırayla işlenir (`crm/movements.rs`).
  9. İşlenmemiş cari hareketleri risk bakiyesine katılır (`crm/risk.rs` `ACCOUNT`, tek sorgu).
  10. `PaymentPlan(TenantId, InvoiceId)` ve `CreditNote(TenantId, OriginalInvoiceId)` dizinleri; cari hareket sorguları `IsOpening = false` koşulunu yazar.
  11. Hesap planı ve muhasebe ayarı denetim izi bırakır.
  12. Taslak dekont faturanın açık tutarından düşer.
- **Dokunulan dosyalar:** `src/backend-rs/src/routes/{crm,finance}/`, `schema/005_indexes.sql`, `tests/dotnet_gates.rs`, `parity/writes/finance_guards.mjs` (yeni), `parity/writekit.mjs` (`rustAudits`), `sorunlar/finance.md`.
- **Komutlar:**
  ```bash
  cd X:/GitHub/vuo-app/wt/rs-g/src/backend-rs
  bash parity/heavy.sh cargo clippy -j 6 --all-targets -- -D warnings && bash parity/heavy.sh cargo test -j 6
  PARITY_SLOT=9 PARITY_DOTNET=X:/GitHub/vuo-app/wt/rust/src/backend/VuoApp.Api/bin/Release/net10.0 bash parity/run.sh
  ```
- **Sonuç / doğrulama:** `cargo test` 294 yeşil, `clippy` temiz. `run.sh`: 23.569 / 23.569 aynı (okuma 14.062, kayıt 9.230, canlı bağlantı 177); `finance_guards` 114 / 114. Koşu, `rust-backend`'in canlı bağlantı birleşimini (`58804d2bb`) içerir.
- **Karar bekleyen:** 7. madde .NET'teki yazılı kararla çelişiyor (`CreateSubcontractInvoice.cs:31`: "Fazla faturalama ENGELLENMEZ"). 3. madde ile kullanıcı rolü alacak dekontu açamaz oldu. İkisi de `sorunlar/finance.md`'de **KARAR**.
- **Bilinen sınır:** elle dekontun kaynağı yazılmamış satırı faturayla kart, varyant ve ada göre eşlenir; adı değiştirilen satır sınırlanmaz.
- **Commit:** `5c913c665` (`rs-g`)

### 17. Canlı bağlantılar ve santral birleşti, 1.277 uç (`58804d2bb` 09:08, `d06e62f94` 12:17)
- **Neden:** İnceleme koşulları kapanan ilk iki dilim. İkisinde de birleşen ağaç, ajanın test ettiği ağaçla birebir aynıydı (`git diff --quiet HEAD origin/rs-X`), bu yüzden uzun karşılaştırma yinelenmedi.
- **Ne yapıldı:** `rs-d` (SignalR hub'ları, MQTT; imzalı Redis iletisi, numara maskesi, abonelik sınırları, nginx jeton günlüğü kapalı) ve `rs-e` (santral 74 uç, AMI istemcisi; sunucunun adresi değişince parola silinir, dinleme tam kanal adıyla, aranmayacaklar listesi elle aramada da geçerli).
- **Sonuç:** okuma 14063/14063, kayıt 9517/9517, canlı 177/177. Doğrulanmış uç: **1.277 / 1.674 (%76)**.
- **Eksik çıkan:** santrali dinleyip `live::calls::publish` çağıran arka plan işi yoktu; `rs-e`'de yazılıyor.

### 18. İkinci güvenlik turu: iki ciddi .NET açığı (08:50)
- **Bulgu:** (1) Cari fişinde `totalAmount` satırlarla karşılaştırılmıyor, 1 TL'lik satırla 100.000 TL'lik fatura kapanıyor (`ApproveReceipt.cs`, `CreateReceipt.cs:92`). (2) Puantaj kaydı hiç izin istemiyor (`HrmController.cs:426`), çalışan kendi kartına ek ödeme ve mesai çarpanı yazabiliyor, kesinleşmemiş kart bordroya giriyor. İkisi .NET kaynağında görüldü.
- **Ne yapıldı:** 11 maddelik düzeltme `rs-k`'da (yeni şema dosyası `013_cheque_installments.sql`: çekle kapanan taksit, çek iptal olunca yeniden açılır). Eski uyumsuz fişleri bulan salt okunur sorgu: `sorunlar/tarama/cari-fisi-satirla-uyusmuyor.sql`.
- **.NET'e dokunulmadı;** kullanıcıya ".NET'te de kapatılsın mı" diye bildirildi.

### 19. "Dur" kararlarının yeniden incelenmesi ve üretimin son bölümü (12:16-12:23)
- **Neden:** Kullanım sınırı işleri 09:35-12:16 arasında durdurdu; diskteki işler `yedek/rs-*-disk` dallarına kopyalandı (`yedekle.sh`: `git commit-tree`, çalışma kopyasına dokunmaz).
- **Sonuç:** Üretim tanımları (`rs-b`) PASS. Fatura (`rs-g`) veritabanı PASS, güvenlik koşullu. Stok (`rs-h`) hâlâ BLOCK: uydurma kurla risk limiti atlanıyor.
- **Karar:** Kur denetimi tek yerde, `src/rates.rs`; risk hesabı istemcinin kuruyla değil kayıtlı günlük kurla yapılır. Kaydı hiç olmayan dövizde, risk denetimi açık carinin belgesi onaylanmaz.
- **Birleştirme:** `rs-h` + `rs-b` = `372b28e75` (`origin/rs-h`); `rust-backend`'e stok düzeltmesinden sonra girecek.
- **Üretimin kalanı üçe bölündü:** `rs-h` emirler/boya/terbiye (test öneki ebxx), `rs-b` barkod/iş hareketi/parça başı/kesim/konfeksiyon (ecxx), `rs-j` dokuma top/iplik/levent (edxx).

### 20. İkinci tur düzeltmeleri birleşti (`6a56b5080`, 13:38) ve sahipsiz uç sayımı
- **Ne yapıldı:** `rs-k` birleşti: cari fişi toplamı, puantaj yetkisi, çek-taksit bağı (şema 013), kapanmış belge kilitleri, `routes/order_links.rs` (kapalı alt modülün emrine bağlanma; kalite belgeleri dahil), Rust'a özgü `DELETE hrm/time-cards/{id}`.
- **Doğrulama:** birleşmeden önce tam koşu 0 fark; son düzeltmelerden sonra kalite, lojistik, İK, otel, restoran 3861/3861.
- **Sayım (`kalanlar.mjs`):** 1.674 .NET ucundan yalnız 5'inin hiçbir dalda karşılığı yoktu: kesim bağları (3, `rs-b`), saha tahsilatı ve SEPA XML (`rs-k`).
- **Karar:** günlük kur yazmak ve silmek Rust'ta `finance:approve` ister (risk hesabı kayıtlı kura dayanıyor, kuru kullanıcı rolü değiştirebiliyordu). E-faturada canlı gönderim `EInvoice__Live` ile, varsayılan kapalı; belge toplamı kuruşa yuvarlanan satırlardan, sınır yuvarlanan tutar başına yarım kuruş.

### 21. Kullanıcı isteğiyle durduruldu (14:01)
Bütün ajanlar, derlemeler ve `vuo-parity*` konteynerleri kapalı. Bütün commit'ler uzakta; commit edilmemiş iş `yedek/rs-*-disk` dallarında, geçici klasördeki betikler `yedek/gecici-klasor-1225` dalında.

Doğrulanmış: **1.277 / 1.674**. `rust-backend` = `6a56b5080`; birleşik taban `rust-toplu` = `6e05226ab` (stok + üretim tanımları + kur denetimi; henüz derlenmedi).

| Dal | Son commit | Nerede kaldı | Devamında |
|---|---|---|---|
| `rs-g` fatura | `ed5e75eba` | `rust-toplu`'nun ilk halini aldı; otel, restoran, finans temiz, tam koşu yarıda | Tam koşu yeşilse `rust-backend`'e ileri sar: stok, üretim tanımları ve fatura birlikte girer |
| `rs-k` kur/tahsis | `6e05226ab` + 11 dosya diskte | Dört düzeltmenin kodu yazıldı, derlenmedi; saha tahsilatı taslağı geçici klasör yedeğinde | Derle, grupları koştur; stok incelemecisi son kez baksın (BLOCK buna bağlı) |
| `rs-c` e-fatura | `692189dce` | Bitti, 1479/1479 | `rs-g`'den sonra birleşir |
| `rs-e` santral canlı olay | `37267c064` | Yazıldı, santral 89/89; son koşuda canlı bölüm 204/205 | Kalan farka bak, birleştir |
| `rs-a` ek/ödeme | `170ab9965` | Test ve clippy temiz, tam koşu yarıda | Tam koşu, birleştir |
| `rs-f` firma/abonelik | `4076cbe97` + birleştirme yarıda (60 dosya) | İnceleme maddeleri kodlandı; "13 kurulu veritabanı 9'u atlar mı" sorusuna bakıyordu | Birleştirmeyi bitir, tam koşu, yeniden inceleme (BLOCK) |
| `rs-h` üretim emirleri | `1d670f146` + 3 dosya | Uçlar yazıldı, senaryolar koşuluyordu | Yeşil → güvenlik ve veritabanı incelemesi |
| `rs-b` atölye kayıtları | `29cbaa57b` | 656/656; kesim bağları yazıldı, koşulmadı | Yeşil → inceleme |
| `rs-j` dokuma | `fc9aa6952` + 1 dosya | İlk bölüm 1026/1026 ve koşullu onaylı; top/iplik/levent yazıldı, ilk koşu yarıda | Yeşil → yeni uçların incelemesi |
| `rs-i` kurulum | `4ab33ad4e` | Kurulum denemesi çalışıyor; tam koşudaki farklar oturum jetonunun 15 dakikada dolmasından | `rs-f`'deki 4 saatlik test oturumunu al, inceleme |
| `rs-w` web | `fc36cf465` | Oturum, e-fatura iptali, ödendi işareti, yedek durumu, cari kartı bitti | Puantaj, laboratuvar, ön maliyet, dekont, renk kartı uyarısı, CSP; sonra ekran denetimi |

Şema numaraları: 7 santral, 8 ödeme, 9 firma, 11 e-fatura, 12 kurulum, 13 çek, 14 santral canlı olay. Test öneki sıradaki: eexx.

## Kararlar
- Kullanıcı komut ve sonraki adım için soru istemiyor: önerilen, geri alınabilir seçenek doğrudan uygulanır ve yazılır.

## Açık kalanlar / sonraki adım
- Süren: `rs-a` dosya ekleri + Stripe/iyzico + kur, `rs-b` Production tanım/reçete/maliyet kayıt, `rs-d` SignalR uyumlu canlı bağlantı + MQTT, `rs-e` Ast kayıt + AMI, `rs-f` Tenant/Saas/Notifications/Messaging/Reporting/Workflows kayıt, `rs-g` Finance fatura + muhasebe kayıt, `rs-h` Inventory fiş/lot/transfer kayıt.
- Sonra: Production stok hareketi yapan kayıtlar, e-fatura ve e-irsaliye, olay tüketicilerinin bağlanması, web düğmelerinin izne göre gizlenmesi, kurulum programı (Windows hizmeti, TLS), masaüstüyle uçtan uca deneme.
