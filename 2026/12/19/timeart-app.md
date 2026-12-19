# timeart-app — 2026-12-19

## Bağlam
Canlı sistem `ec94908` ile aynıydı. Üç istek geldi: (1) personele PDKS kodu, PDKS Excel'inde önce bu kod, yoksa sicil;
(2) ana ekranda "Payroll cost (employer)" tutarı karttan taşıyor; (3) `docs/audit.md` içindeki 12 bulgunun giderilmesi.

## Yapılanlar

### 1. PDKS kodu
- **Neden:** `employee.device_code` alanı vardı ama yeni personel penceresinde, listede, aramada ve CSV'de yoktu. Ayrıca kodu boş olup okuması sicille eşleşen kişinin puantajı okumaları yok sayıyordu.
- **Ne yapıldı:** Eşleştirme `server/core/src/punch_match.rs` içine alındı: o gün çalışanlarda PDKS kodu → sicil → ayrılmış kişiler; iki kişi kalırsa okuma kimseye yazılmaz, `ambiguous` olarak bildirilir. Kodsuz kişi ilk okumasından itibaren okumalarla değerlendirilir (`first_punch`, `EmployeeRow::reads_clock_on`). Aynı kod başka birinde varsa `device_code_in_use` uyarısı.
- **Dokunulan dosyalar:** `server/api/src/{hr,resources,dashboards}.rs`, `web/app/src/pages/employees.tsx`, `web/app/src/time/grid.tsx`, 11 dil dosyası.

### 2. Taşan tutarlar
- **Ne yapıldı:** Uzun tutarlar kuruşsuz (`moneyWhole`) ve kart genişliğine göre küçülür (`.big.long`, `container-type: inline-size`, `cqi`); çizgi grafik sığmazsa alta iner. Ücret sekmesi, bordro, kendi sayfam ve operatör kartları da aynı kurala bağlandı.
- **Doğrulama:** Tarayıcıda 300–1230 px arası 6 genişlikte ölçüldü, taşma yok.

### 3. Denetim bulguları (`docs/audit.md`)
- **1.1** Kilitli aya değen izin onaylanmaz; kilitli aya düşen okumalar atlanır ve sayılır.
- **1.2** `013_audit.sql`: `checkout_attempt` tablosu, `payment.iyzico_id` kısmi tekil indeksi; `extend_paid_period` tek transaction.
- **1.3** Yeniden işe alınan kişi paket sınırına sayılır (kart ve içe aktarma).
- **1.4** Onay kararı tek transaction; `loans::insert_loan` bağlantı alır.
- **2.1–2.4** Kapalı/askıdaki şirketin cihaz anahtarları, parola deneme sınırı ve öteki oturumların kapanması, `accept_terms` zorunlu, iyzico'ya `client_ip`.
- **3.1** `employer_pays_floor_gap` (5510 md. 82) ve ay ay toplanan asgari ücret matrahı (`prior_minimum_wage_base`).
- **3.2** iOS izin metni eklendi; gerçek iPhone denemesi yapılmadı, madde açık.
- **4.1–4.3** `deploy.sh` Caddyfile'ı karşılaştırıp denetler ve yeniden başlatır; yedek `.tmp` + `umask 077` + `pg_restore --list`; izleme durumu posta gidince yazılır; CI'ye `mobile` işi.
- **Komutlar:**
  ```bash
  bash deploy/remote.sh cargo build -p api
  bash deploy/remote.sh cargo test --workspace
  bash deploy/remote.sh bash e2e.sh all      # migration ve smoke ayrı kapsayıcılarda aynı anda da koşar
  cd web && npm run build
  bash deploy/deploy.sh all
  ```

## Kararlar
- Kilitli aya düşen okuma bütün dosyayı reddettirmez, yalnız o satırlar atlanır.
- Şirket askıdayken şoför telefonu anahtarını korur, konum toplamayı durdurur.
- Mobilde `set-state-in-effect` lint kuralı uyarıya indirildi: ekranların yükleme biçimini değiştirmek gerçek telefonda deneme ister.
- `tenant.payment_token` sütunu silinmedi, artık yazılmıyor.

## Sonuç / doğrulama
- **Commit:** `6f3d9dd` (timeart-app, dev), canlıda. `013_audit.sql` uygulandı; öncesinde `backup/before-013.dump` alındı.
- Birim testleri geçti. Uçtan uca: 645 denetim geçti, iki iyzico denetimi test ortamında beklendiği gibi kaldı; üçüncü hata yeni denetimin kendisindeydi (`/me` yerine `/me/tenants`), düzeltildi.
- GitHub Actions: web, server, mobile başarılı. Yeni yedek betiği canlıda denendi; eski yedeklerin izni 600 yapıldı.
- Canlı `smoke.sh`: 575 denetimin hepsi geçti (ALL OK).

## Açık kalanlar / sonraki adım
- iOS arka plan konumu gerçek iPhone'da denenmeli (audit 3.2).
- SGK taban farkı ve istisna hesabını mali müşavir teyit etmeli.
- ~~iyzico abonelik yolunda ilk ayın iki kez sayılması~~ düzeltildi (`a4672b0`, aşağıda).
- Önceden kalanlar: `seller.json`, avukat incelemesi, DMARC, dış izleme, sunucu dışı yedek, TR 2027 dönemi.

## Ek: otomatik ödemede ilk ay iki kez sayılıyordu
- **Neden:** Form dönüşü ilk ayı `sub-<abonelik>` kimliğiyle, iyzico bildirimi aynı tahsilatı sipariş numarasıyla yazıyordu; tekil indeks ikisini eşleştiremiyordu. Ayrıca abonelik numarası ödemeden ayrı işlemde kaydediliyordu, araya giren bildirim de ikinci ay ekliyordu.
- **Ne yapıldı:** Abonelik numarası ve ilk ödeme tek transaction'da yazılır (bildirim ya ikisini görür ya hiçbirini). `record_order`: aboneliğin `sub-` kaydından sonraki 15 gün (`FIRST_ORDER_DAYS`) içinde gelen başarılı sipariş ilk ayın kendisidir, eklenmez; yenileme en erken 28 gün sonra gelir. Migration gerekmedi.
- **Karar:** `sub-` kaydını sipariş numarasıyla değiştirmek seçilmedi: bildirim dönüşten önce gelirse ikinci ayı yutardı.
- **Dokunulan dosyalar:** `server/api/src/billing.rs`, `server/e2e.sh` (yeni `billing` bölümü: sahte iyzico, imzalı bildirimler).
- **Komutlar:** `bash deploy/remote.sh cargo build -p api` ve `bash deploy/remote.sh bash e2e.sh billing`
- **Sonuç:** Düzeltmeden önce 8 denetimin hepsi kaldı, sonra hepsi geçti. Birim testleri ve migration geçti; smoke'ta yalnız beklenen iki iyzico denetimi kaldı.
- **Commit:** `a4672b0`. Canlıya alınmadı (abonelik yolu kapalı).
- **Açık:** Süren aboneliği olan şirket yeni bir plan için form açarsa eski abonelik iyzico'da iptal edilmiyor, kart iki abonelikten çekilebilir. `IYZICO_SUBSCRIPTION=1` yapılmadan önce çözülmeli.
