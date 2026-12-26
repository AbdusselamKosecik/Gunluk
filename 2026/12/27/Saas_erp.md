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
