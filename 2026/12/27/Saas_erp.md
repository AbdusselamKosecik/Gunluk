# Saas_erp — 2026-12-27

## Bağlam
.NET → Rust taşıması sürüyor. Web dalı `rs-w` (`X:/GitHub/vuo-app/wt/rs-w`, yalnız `src/frontend`); aynı web iki sunucuyla da çalışmalı.

## Yapılanlar

### Web (rs-w): günlük kur izni, CSP, otel ve İK izin kilitleri
- **Neden:** Rust sunucusu kayıt uçlarında izin istiyor (ADR-0009); web düğmeleri açık kalırsa kullanıcı nedeni ancak 403'ten öğreniyor.
- **Kural:** `useRustPermission(kaynak, eylem)` (`common/hooks/use-rust-permission.ts`) .NET'te her zaman açık, Rust'ta `usePermission`. Rust olduğu `/config.js` içindeki `server: "rust"` ile anlaşılır.
- **Günlük kur** (`daily_forex_rates.page.tsx`): giriş `finance:approve`, silme `finance:delete`, TCMB/ECB'den çekme `finance:create`. İzin yoksa formun yerinde nedeni yazar. Sunucu yanıt verdiyse ikinci (ham axios) hata metni gösterilmez (`isAnsweredByServer`).
- **Para birimi seçimi:** `features/finance/components/currency-lookup.tsx` (`GridLookupDialog`), Günlük Döviz Kurları ve Döviz Kurları ekranlarında.
- **Hata metinleri:** Rust'a özel kodlar .NET kataloğuna giremez (yetim anahtar testi); `assets/i18n/<dil>/rsweb.json` içinde `ServerErrors.<kod>` altında, 11 dilde, camelCase (`_one` eki çoğul sanılıyordu). `finance.rate.too_far` kurları kodla göndermediğinden sunucunun Türkçe cümlesindeki iki parantezden okunur; cümle değişirse sunucu metni gösterilir.
- **Otel:** tanımlar, gece denetimi, cari tahsilat, misafir belge/tercihi `pms:manage`; rezervasyon, grup, folyo, kat hizmeti, misafir kartı `pms:operate`; folyo aktarma ve misafir belgeleri ayrıca sahip/yönetici/müdür rolü (`features/pms/hooks/use-pms-supervisor.ts`).
- **İK:** yeni kayıt `hrm:create`, düzeltme `hrm:edit`, silme `hrm:delete`; izin girişi `hrm:record`, izin silme `hrm:edit`.
- **CSP:** `nginx.conf` `$vuo_csp`, şimdilik `Content-Security-Policy-Report-Only`; etiket pencerelerindeki satır içi `onclick` kaldırıldı. Aynı metin `web.rs`'de olacak.
- **Yakalanan hata:** Fiyat Kısıtları'nda form kartı gizlenince listenin oda tipi süzgeci de gidiyordu; yalnız yazma bölümü gizleniyor.
- **Sonuç / doğrulama:** typecheck ve lint temiz, vitest 4294 / 4294 (559 dosya). Tarayıcıda bakılmadı.
- **Commit:** `4b4655ad4`, `e713a824d`, `adf44d0c5`
- **Açık kalan:** ekran denetimi; misafir listesindeki Sil düğmesinin iki sunucuda da ucu yok; `server: "rust"` rs-i'den gelmeden kilitler görünmez.

### Web (rs-w): TCMB/ECB yetkisi ve UX denetim ortamı
- **Kur çekme:** Rust'ta `finance:approve` ister; fiş, banka fişi ve makbuz ekranlarındaki TCMB düğmesi de. .NET izin istemediğinden orada açık. Elle girildiği için atlanan dövizler (`keptManual`) sonuç iletisinde yazar. Commit `6cd18291a`; typecheck, lint temiz, vitest 4295 / 4295.
- **UX ortamı:** `wt/rs-ux`, yerel dal `rs-ux` (`ed5e75eba` + `5a49b1ca1`, uç `b9fe699af`); birleştirilmez, push edilmedi. `parity/ux/start.sh` boş PostgreSQL ve Redis konteyneri açar, şemayı Rust sunucusuna kurdurur, karşılaştırma verisini ve test hesaplarını yükler; `devam` yalnız sunucuyu açar; `stop.sh` hepsini siler. `target` → `C:\vuo-derleme\rs-ux`.
- **Kararlar:** webhooks ve workflows verisi yüklenmez (dışarı istek çıkarırdı), dış servis adresleri 127.0.0.1:9. İstek sınırı (dakikada 100, giriş 10) yalnız bu dalda kaldırıldı.
- **Doğrulama:** altı hesapla API girişi; başsız Chrome'da müdür, üye, izleyici ile altı sayfa.

### Platform kayıt uçları: inceleme bulgularının düzeltilmesi (`rs-f`, 02:42, yeniden incelemeyi ve birleştirilmeyi bekliyor)
- **Neden:** Kiracı, abonelik, bildirim, mesajlaşma, iş akışı ve rapor kayıt uçlarının (`303dceb5e`) güvenlik incelemesi "dur", veritabanı incelemesi koşullu onay verdi. Bulguların çoğu .NET'te de var; .NET düzeltilmedi, `sorunlar/tenants.md`'ye dosya:satır ile yazıldı.
- **Ne yapıldı** (`src/backend-rs/src/routes/tenants/commands/`):
  1. Davet: adres küçük harfle saklanır ve aranır. Üyelik kapatılınca, kişi çıkarılınca ya da başka yoldan katılınca bekleyen davetleri aynı işlemde düşer (`roster::withdraw_invitations`). Kapatılmış üyelik davetle açılmaz (409). Kabulde `roster::lock`, askı denetimi ve "gönderen o rolü hâlâ verebiliyor mu" denetimi vardır.
  2. Askı: tek ölçü `gates::suspension`: etkin üyesi kalmamış ya da `public.tenants.IsSuspended` işaretli firma. İşareti yazmak yerine bu seçildi, çünkü `public.tenants` satırı olmayan firma var, .NET'in önceden askıya aldıkları da kapsanıyor ve geri dönüşte iz kalmıyor. API anahtarı, cihaz (MQTT) ve davet kabulü bunu sorar.
  3. Yönetici başka yöneticinin rolüne, modül, ekran ve işlem yetkisine, üyesi olduğu gruba dokunamaz (`roster::manages`).
  4. Yasaklı yöneticinin açtığı, davet ettiği ya da yükselttiği kişiye yasakları da yazılır (`access::inherit`). `lacks` yasağın iki yazılışını da sayar (modül kapalı ya da işlem yasak). Yasaklı yönetici, yasaksız üyenin parolasını belirleyemez.
  5. Hesabı olan kişi doğrudan eklenmez, davet edilir (409 `tenant.member.account_exists`).
  6. `Invite` bekleyen daveti kilit altında arar. 7. Mesaj gönderme önce sohbet satırını `FOR KEY SHARE` ile tutar, sonra üyeliği okur.
  8. `docs/runbooks/rust-gecis.md` geri dönüş tablosu: bekleyen davetler yeniden gönderilir, askıdaki firmanın anahtarı .NET'te çalışır.
  - Kendi taramamdan: rapor formunda çok büyük ölçü 500 yerine 400, tabloda 1900 öncesi tarih bütün dosyayı düşürmez.
- **Karşılaştırma araçları:** `suite.behind` yarışın tek bir sırasını zorlar (kilit tutulur, istek gelir, değişiklik kesinleşir). `reset()` artık `vuo_session_cut` tablosunu da siler; izlenmediği için bir dakika içindeki ikinci koşuda sahte 401 çıkıyordu. `canli.mjs` sabit süre yerine olayı bekler; "ileti yağmuru" senaryosu kendi `stop()` çağrısını sunucunun kapatması sanıyordu.
- **Sonuç / doğrulama:** clippy temiz, 356 test geçti. Tam koşu 25.103/25.104: geçiş 58/58 ve 13/13, okuma 14.061/14.062, kayıt 10.743/10.743, canlı 199/199, giriş 10/10, 10/10, 9/9. Tek fark `hrm/shifts?filter=startTime=08:00`: Rust 500, "pool timed out"; aynı dakikalarda düz COMMIT 4,4 sn sürmüştü. `hrm` ayrıca üç kez koştu, 162/162, yinelenmedi; kök neden kanıtlanmadı, bilgisayar duraklaması sanılıyor. 25 Aralık'taki ilk tam koşu yarıda durduruldu: test oturumu 15 dakikada doluyordu, 4 saate çıkarıldı.
- **Komutlar:**
  ```bash
  cd X:/GitHub/vuo-app/wt/rs-f/src/backend-rs
  export PARITY_SLOT=7 PARITY_DOTNET=X:/GitHub/vuo-app/wt/rust/src/backend/VuoApp.Api/bin/Release/net10.0
  bash parity/heavy.sh cargo test -j 6 --no-fail-fast
  bash parity/run.sh
  ```
- **Karar bekleyenler:** ayrılan yöneticinin oluşturduğu API anahtarı çalışmayı sürdürür; süper yönetici var olan hesabı doğrudan üye yapabilir (ikisi de `sorunlar/tenants.md`, **KARAR**).
- **Commit:** `2253e711c`, `abce2a5d4`, `41b3dd2cf`, `cd951c1ec`, `4076cbe97`, birleştirme `030207ed2`
- **Birleştirme notu (`rs-a`, `7f32f00f8`):** orada `send_to_tenant` başka tür döndürür; `usage.rs:91` şu olmalı: `notify_tenant(work, "usage_limit_exceeded", &data).await`.
- **Şema:** `apply_own` eksik numaraları sıraya bakmadan uygular (birim testi; gerçek veritabanında 13 varken 9 silinip açılışta geri geldi). `rs-k`nin 15. adımı da aynı listeden geçer.

### Web (`rs-w`): UX incelemesi bulguları, küçük kurlar, ayrılan kişinin anahtarları, yeni sunucu kodları
- **Neden:** `6cd18291a` UX incelemesi koşullu geçti; ayrıca Rust sunucusu yeni ret kodları veriyor.
- **Ne yapıldı:**
  1. A grubu `6518498d1`: misafir, fatura, kur tanımı düğmeleri Rust iznine bağlı; misafirde Sil yok (uç hiç yok); denetim kaydında ret nedeni ve işlem adları; 4xx yanıt yinelenmez (`shouldRetry`); cari kartında kilitli kutular.
  2. `c8088e0cf`: kur 8 ondalığa kadar (`formatExchangeRate`), ayrılan kişinin API anahtarları penceresi, davette yönetici parolası iletisi.
  3. B grubu `8ba9a3bd5`: ortak `RecordPicker` (otel/İK), `Label` ardındaki alana kendisi bağlanır, `DialogContent` yalnız açıklama varsa `aria-describedby` verir, `AlertDialog` düğmeleri, 65 simge düğmesine ad, 390 px düzenleri. NaN nedeni: sunucu `revPAR` yazar, web `revPar` okuyordu; rezervasyon listesinde `dailyRate` yok, toplam/gece gösterilir.
  4. `baf304143`: kur/dekont/ServerBusy metinleri 11 dilde; yoğun sunucuda GET `Retry-After` kadar bekleyip bir kez yinelenir; faturalı dekontta döviz ve kur kilitli.
- **Karar:** Rust'a özgü kodlar `api-errors` kataloğuna değil `rsweb.json` → `ServerErrors`'a yazılır (katalog testi .NET'te olmayan kodu reddeder).
- **Ders:** ortak tablo `onEdit` yoksa çift tıkı düzenleme sayıyordu; birim testi geçti, tarayıcı yakaladı.
- **Sonuç / doğrulama:** tür denetimi ve lint temiz, vitest 4346/4346 (565 dosya). Yeni derleme yerel yığına karşı Playwright ile denendi (yığın değiştirilmedi).
- **Komut:** `npx vitest run --testTimeout=30000` (makine yüklüyken 5 sn sınırı sahte kırmızı veriyor)
- **Ek:** AMI/ARI formunda sunucu seçimi de `RecordPicker` ile (`88c9bafd0`); UX yığını `stop.sh` ile kapatıldı, `rs-g` → `rust-backend` birleşince `wt/rs-ux` yeniden kurulacak.

### Üretim takip kayıtları (rs-b)
- **Neden:** .NET → Rust taşımasının atölye dilimi; demet senaryosu yazılmış ama koşulmamıştı.
- **Ne yapıldı:** 26 kayıt ucu (okutma 6, iş hareketi 3, kimyasal yeniden dene 1, kumaş kontrolü 2, kesim 3, demet 3, parça işçiliği 5, konfeksiyon emri 3). `rust-backend` birleştirildi (şema 008 ve 013 yan yana). `parity/run.sh` artık her bölümün sunucu kaydını `parity/.out-rust-N.log` olarak tutar.
- **Dosyalar:** `src/backend-rs/src/routes/production/commands/floor/`, `apparel_orders.rs`, `parity/writes/shop_floor/`, `sorunlar/production.md`.
- **Komut:** `FLOOR=bundles bash parity/case.sh yazma shop_floor`
- **Sonuç:** demet 53/53; testler 359/359; clippy hatasız, 28 uyarı (hepsi rs-h'nin henüz çağrılmayan `commands/orders` işlevleri). Tam koşu: okuma 14059/14060, kayıt 13445/13456, canlı 176/177. Farklı çıkan kayıt grupları boş makinede yeniden: 4061/4061.
- **Tek seferlik 500'ler:** kayıtta `pool timed out while waiting for an open connection`; makine yüklüyken bağlantı havuzu 5 saniyede zaman aşımına uğruyor.
- **Commit:** `193515a0c`. Güvenlik ve veritabanı incelemesi bekliyor; `rust-backend`'e birleşmedi.


### Kullanıcı isteğiyle durduruldu (05:07) — DEVAM TABLOSU
Ajanlar, derlemeler ve `vuo-parity*` konteynerleri kapalı (konteynerler durduruldu, silinmedi). Commit'lerin hepsi uzakta; commit edilmemiş iş `yedek/rs-{e,f,h,i,k}-disk` dallarında. **`rust-backend` bugün ilerlemedi: `6a56b5080`.** Doğrulanmış uç sayısı birleşmeye kadar 1.277 / 1.674 kalır.

Üç paket halinde birleşecek; her paket için bir tam karşılaştırma:

| Paket / dal | Son commit | Nerede kaldı | Devamında |
|---|---|---|---|
| **1** `rs-g` stok + üretim tanımları + fatura (`rs-k` `560993026` içinde) | `bab4d9f60` | Stok güvenlik PASS, fatura güvenlik PASS; ilgili gruplar yeşil. Tam koşu **yarıda kesildi, sonucu yok** | Tam koşu; yeşilse `rust-backend`'i ileri sar |
| **2** `rs-a` ödeme + ek + e-fatura (`rs-c` ve `rs-g` içinde) | `5b5094122` | Güvenlik PASS, dba koşulları kapandı; birleşme **derlenmedi** | Clippy, test, gruplar, tam koşu |
| **3** `rs-b` atölye | `6f554cdac` | Güvenlik (7 madde) ve dba (3 madde) koşulları gönderildi, bitmedi | Maddeleri kapat; `rs-h` ve `rs-j`'yi al (`consumption.rs` kalır, `chemicals.rs` silinir, `number_receipts` çağrılır); tek tam koşu |
| **3** `rs-h` üretim emirleri | `8791a7f6b` + 15 dosya | dba PASS; güvenlik: iç tamir örme/iplik yoluyla stok üretiyor (A), `Revise` (B), taslak partisi (C) + 4 dba notu yazılıyordu | Bitir, yarım kalan 14 kayıt grubu + canlı |
| **3** `rs-j` dokuma | `7c1c5a088` | Stok grupları yeşil; ilk dilimin bütününde 2 fark | Farklar, sonra güvenlik + dba incelemesi |
| `rs-f` firma/abonelik | `47ed01583` + birleştirme yarıda (6 dosya) | BLOCK kalktı; koşullar yazıldı; test havuzunun bekleme süresi uzatılıyordu | Birleştirmeyi bitir, tam koşu, kısa yeniden bakış |
| `rs-k` saha tahsilatı + SEPA | `c26366a2d` + birleştirme yarıda (66 dosya) | `rs-g` alınıyordu; inceleme koşulları sürüyor; SEPA **oluşturma** ucu eksik olabilir | Birleştir, koşullar, hiçbir dalda olmayan uçların listesi |
| `rs-e` santral canlı olay | `bf55dd74c` + 2 dosya | `rs-g` alındı; dolu gelen kutusunda jeton süresi denetimi yazıldı, derlenmedi | Derle, gruplar, tam koşu, inceleme |
| `rs-i` kurulum | `4520b3dc2` + 3 dosya | Güvenlik **BLOCK** (ProgramData klasörü, yedek izinleri); düzeltmeler yazıldı | Bitir, yeniden inceleme; temiz Windows denemesi |
| `rs-w` web | `88c9bafd0` | Bitti, 4348/4348; UX koşulları kapandı | Paket 1 girince `wt/rs-ux`'i yeniden kur, UX yeniden baksın; `rs-b`'nin anahtar/kod istekleri |

- **Tek seferlik 500'ler:** kaydı saklananların hepsi `pool timed out`; makine yüklüyken veritabanı saniyelerce duruyor. Aynı anda az koşu çalıştır.
- **Kullanıcı kararı bekleyen .NET açıkları:** 1 TL tahsilat 100.000 TL faturayı kapatıyor; puantaj ucu izin sormuyor; askıdaki firmanın API anahtarı çalışıyor; bağsız alacak dekontu limiti açıyor; SEPA alıcı IBAN'ı denetlenmiyor; üretim fişi/tamir/bölme ile stok bozulabiliyor (`sorunlar/`).
