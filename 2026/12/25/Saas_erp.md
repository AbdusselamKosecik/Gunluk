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

## Kararlar
- Kullanıcı komut ve sonraki adım için soru istemiyor: önerilen, geri alınabilir seçenek doğrudan uygulanır ve yazılır.

## Açık kalanlar / sonraki adım
- `rs-a` Orders okuma, `rs-b` Production okuma, `rs-c` Inventory okuma, `rs-d` altyapı, `rs-e` Quality + Logistics kayıt.
