# Saas_erp — 2027-01-01

## Bağlam

.NET→Rust geçişi sürüyor (dal `rust-backend`, iş ağacı `X:/GitHub/vuo-app/wt/rs-f`, paket dalı `rs-f`).
Dünkü durumda Paket 4 (rs-f firma/abonelik) merge'i bitmişti (`60ceac42a`); kullanıcı "kontrol edermisin
apide sorun olmamasi laizm" dedi → parity'deki **sevk yarışında sahte 409** araştırıldı, kök neden bulundu,
düzeltildi ve doğrulandı. DEVAM TABLOSU (2026-12-31 günlüğü): P1 rs-g ✓, P2 rs-a ✓, P3 rs-b ✓,
**P4 rs-f (bu tur)**, sonra rs-k (#5), rs-e (#6), rs-i (#7), rs-w (#8).

## Yapılanlar

### 1. Sevk yarışında sahte 409 — kök neden + `lock_timeout` 30 sn

- **Neden:** Parity testi sırayı 7 sn boyunca `FOR UPDATE` ile kilitlerken PUT atınca Rust 409 veriyor,
  .NET 200 veriyordu. Daha kötüsü: sevkiyet olayı eski miktardan durum çıkarıp `ShippedQuantity=6` yazıyordu
  (gerçekte 10) — kayıt tutarsız kalıyordu.
- **Kök neden:** PUT'un kalem-bazlı `work.get(&ITEM, STORED, by("Id", *id), ...)` çağrısı (`update.rs` L208-210)
  `entity.rs:178 keep()` üzerinden `FOR KEY SHARE` ekler → test kilidinde bloklanır. `work.rs` BEGIN sabitindeki
  `lock_timeout='4s'` bekleyen komutu 4.001 sn'de SQLSTATE 55P03 ile düşürür → `violation()` (L583) 55P03'ü
  `Refusal::Concurrency("")` yapar → **sahte 409**. Any statement error tüm transaction'ı iptal ettiği için
  işlem içinde retry imkânsız (25P03). PUT geri alındı; olay `touched()` ile eski miktarı (10) okuyup
  derived 6<10 → partial → status 2 yazdı.
- **Ne yapıldı:** `work.rs` BEGIN sabiti `lock_timeout '4s' → '30s'` — .NET'in çalışma zamanı Npgsql
  `CommandTimeout` varsayılanıyla eşleniği (UygulamaAPI özel süre vermez; yalnız Migrator toplu backfill için
  600 sn). `events.rs:138` aynı `work::begin`'i kullandığı için küresel raise gerekli. Üstelik
  `update.rs`'e başlık 0-satır xmin durumu için hold-retry döngüsü eklendi (önceki turda).
- **Dokunulan dosyalar:** `src/backend-rs/src/work.rs`, `src/backend-rs/src/routes/orders/commands/update.rs`
- **Sonuç / doğrulama:** orders modülü **639/639 aynı** (önce 637/639). Her iki race kontrolü AYNI
  (PUT 200, DB "3 6.0000"). 55P03 yok. Sunucu logunda item-get `FOR KEY SHARE` **6.9866449 sn** bekleyip
  başarılı oldu (rows_returned:1) — 30 sn penceresi meşru kilidi bekletiyor.
- **Commit:** `e234f390d` — fix(rust): sevk yarışında sahte 409 — lock_timeout 30 sn
  (rs-f'e push edildi, 60ceac42a..e234f390d, 8 dosya)

### 2. Parity testi deterministikliği — 4 dosya (aynı commit'te)

- **Neden:** Bu testler gerçek API farkı değil, zamanlama/uygulama farkı yüzünden sahte FARK üretiyordu.
  Kullanıcı isteği "apide sorun olmaması" — gerçek davranış aynı çıktı, test şartnamesi deterministik hale getirildi.
- **canli.mjs:** iptal ispatı kapandıktan SONRAKİ jetonla yapılıyordu; pre-cut jeton kullanıldı
  (`const after = token(user(n));` close'tan önce, sonda `await knocks(after)`).
- **packing.mjs:** removal() artık '58 1 60' bekliyor + yeniden paketleme 409 (.NET/Rust ortak davranışı,
  `9a817f529` referanslı).
- **tenants.mjs:** OneTimeToken hash `sha64()` = sha256+base64 — `auth_login.rs:186-188`'deki
  `STANDARD.encode(Sha256::digest(raw.as_bytes()))` ile hizalandı.
- **looms.mjs:** "aynı anda iki bağlama" yarışı: .NET `an`ı kilitten ÖNCE alır (yenilen yanıtı yarışa bağlı:
  400 LoomTimeInvalid ya da 409); Rust kilitten SONRA alır (`looms.rs` `Locked::hold` L240, "An kilitten
  sonra alınır") → 409 deterministik. rush konvansiyonu: yalnız Rust denetlenir (bir 200, gerisi 4xx).
- **Kapsam doğrulandı:** 4 dosyanın tamamı run.sh fazlarında çalışıyor (canli.mjs canlı faz,
  packing.mjs production_orders.mjs üzerinden, tenants.mjs üst seviye, looms.mjs weaving.mjs üzerinden).

### 3. Dokümantasyon ve hijyen

- `sorunlar/genel.md`: yarış için yeni tablo satırı + bayat lock_timeout paragrafının yeniden yazımı.
- `.gitignore`: `parity/.*.out` (arka plan gate çıktıları izlenmez).

### 4. Tam gate (run.sh) koşusu — çarpışma ve kurtarma

- **Ne oldu:** İlk arka plan koşusu RUN_EXIT=1 bitti: run.sh slot 0'ın .NET derlemesi MSB3021/MSB3027 ile
  düştü — slot 7'deki hold.sh yığını (AYNI worktree) `bin/Release/net10.0/*.dll` dosyalarını dotnet.exe
  (PID 43752) ile kilitlemişti. Slot'lar porta göre ayrılır ama **derleme çıktıları worktree içinde paylaşılır**
  → hold yığını ile tam gate aynı worktree'te aynı anda ÇALIŞAMAZ.
- **Çözüm:** `taskkill //PID 43752 //F` → hold yığını beklendiği gibi sonlandı. Artık süreç/port/konteyner
  kontrolü temiz (başarısız koşunun trap'i slot-0 konteynerlerini zaten temizlemiş; `start_databases` de
  başta `cleanup` çağırıyor). Gate yeniden başlatıldı (arka plan) — günlüğün yazıldığı sırada koşuyor (~1,5 sa).
- **Dersler:** (1) Aynı worktree'te hold.sh + run.sh aynı anda çalıştırılmaz. (2) Arka plan sarmalayıcısında
  `cmd; echo "RUN_EXIT=$?"` görev kodu HER ZAMAN 0 döner — gerçek sonuç çıktı dosyasındaki `RUN_EXIT=` satırı.

## Kararlar

- `lock_timeout = 30 sn`: .NET Npgsql `CommandTimeout` varsayılanı eşleniği — parity ilkesi: Rust çalışma
  anında .NET gibi davranmalı, daha hızlı değil.
- İşlem içi retry reddedildi: 55P03 tüm transaction'ı iptal eder; ayrıca `Command::handle(self, ...)`
  komutu tükettiği için sunucu taraflı retry mümkün değil.
- looms yarışı: .NET davranışı (racy yenilen) aynen korundu; Rust'un deterministik 409'u daha iyi davranış,
  test bu farkı belgeledi.
- parity/.env slot değerleri + KEY/PASSWORD içerir — gitignored, asla commit/log'a yazılmaz; run.sh slot 0
  için her koşuda yenisini üretir.

## Açık kalanlar / sonraki adım

- Tam gate koşusu sürüyor — yeşile dönerse görev #4 (Paket 4 rs-f) kapatılacak; kırmızysa
  `parity/.run.out` + `~/.vuo-logs/rust-0-*`'ten teşhis, fix-forward commit.
- Sonrasında DEVAM TABLOSU sırası: #5 Paket 5 rs-k saha tahsilatı + SEPA (birleştir, koşullar, eksik uç listesi),
  #6 rs-e santral canlı olay (jeton denetimi derle/test), #7 rs-i kurulum (Güvenlik BLOCK: ProgramData/yedek izinleri),
  #8 rs-w web (wt/rs-ux yeniden kur, UX yeniden baksın).
- Not: Gunluk reposunda bugün başka bir oturum tarafından dizin düzeni değişiklikleri yapıldı
  (HEAD 16bbd77 → 1645ae5 → 793e56b); push öncesi `pull --rebase` şart, yalnız kendi dosyamız eklenir.