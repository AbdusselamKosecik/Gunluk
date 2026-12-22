# timeart-app — 2026-12-22

## Bağlam
Kullanıcı "Modasima 360" adlı bir PRD yapıştırdı: belgeye göre eksiklerin eklenmesi, Görevler'e Kanban panosu, kullanıcı adresi sorusu.
20.12'deki üç ödeme düzeltmesi (`a4672b0`, `2789db0`, `449b3cf`) hâlâ canlıda değil.

## Yapılanlar

### 1. Görevler: Kanban panosu
- **Neden:** Görevler yalnız liste ve `done` kutusuydu; pano istendi.
- **Ne yapıldı:**
  - `016_task_status.sql`: `task.status` (`todo`, `doing`, `waiting`, `done`). Tetikleyici `done` ile `status`'u birbirine bağlı tutar; yalnız `done` yazan eski istemciler ve işe giriş şablonları bozulmaz.
  - `resources.rs`: `tasks` kaynağına `status`; bilinmeyen değer `invalid_value` (400).
  - `ui.tsx` `ResourcePage`: tablo yerine özel görünüm için `render`.
  - `advanced.tsx`: Liste/Pano düğmesi (seçim tarayıcıda hatırlanır), 4 sütun, sürükle-bırak ve kartta "Taşı" menüsü (klavye ve dokunmatik), geciken kart kırmızı, Tamamlandı'da son 30.
  - 11 dilde yeni metinler; `styles.css` `.kanban`.
- **Doğrulama:** smoke'a iki denetim (durum geçişleri, `done` uyumu, geçersiz durum). Başsız Chrome'da örnek verilerle geniş ekran ve telefon görüntüsü; taşma yok.
- **Commit:** `30c8371`. Canlıya alınmadı.

### 2. Zamana bağlı kalan smoke denetimi
- **Neden:** "dashboard: settlements open longer…" bugün kaldı: avanslar sabit 2026-11-20 tarihinde ödeniyor, 30 günlük varsayılan sınır 22.12'de aşıldı. Koddan değil testten.
- **Ne yapıldı:** denetim önce sınırı 365 güne ayarlayıp bakıyor (`server/smoke.sh`).
- **Sonuç:** smoke 648 geçti, yalnız beklenen iki iyzico denetimi kaldı. Not: makbuz numaraları yıla bağlı (`2026-…`); 2027'de başka denetimler de kalabilir.

### 3. İş talepleri (Modasima PRD madde 1: departmanlar arası talep ve SLA)
- **Neden:** Kullanıcı PRD'deki eksikleri sırayla istedi; ilki bölümler arası talep ve SLA.
- **Ne yapıldı:**
  - `server/core/src/sla.rs`: iş takvimi (günler, saatler, resmi tatil, yarım gün) ya da 7/24; `add`, `between`, `standing`. Birim testleri.
  - `017_service_requests.sql`: `service_category` (bölüm, hedefler, 7/24, onay), `service_request` (yıllık sıra no, hedefler kopyalanır, `paused_minutes`, ilk çözüm ve zamanında mı, uyarı damgaları), `service_request_event`, `service_request_counter`.
  - `server/api/src/service.rs`: katalog, liste (gönderdiklerim / bölümüme gelenler / onayımı bekleyenler), özet (uyum oranı; ölçüm yoksa null), ayrıntı (`actions` sunucudan), adımlar (satır kilitli), mesajlar, dakikalık uyarı işi (%80, aşım, atanmadı) ve 5 gün sonra kendiliğinden kapanma.
  - Görünürlük: talep eden, onaylayan, hedef bölüm ve üst bölümlerinin üyeleri, bölüm yöneticileri (müdür, vekil, şef), admin ve İK.
  - `workflow.rs` `Target::Member`; `mail.rs` posta metinleri (yalnız no ve konu); ayar `service_hours`; `resources.rs` `service-categories`.
  - Web: `web/app/src/service/requests.tsx` (liste, ayrıntı, katalog ve iş saatleri), menüde herkese "İş talepleri", bildirim bağlantıları, 11 dil (138 anahtar).
- **Doğrulama:** smoke bölüm 23 (19 denetim), e2e uyarı denetimi (dakikalık iş), birim testleri, migration; sahte veriyle başsız Chrome ekran görüntüleri.
- **Commit:** `b8cb39a`.

### 4. Bordro sorusu: 80.000 net yerine 72.586,58
- **İnceleme:** Demo Tekstil, sicil 103, Aralık 2026. Netten brüte doğru (120.954,45). Aralık puantajında 4 gün devamsız; 27/30 gün ödendi. 16, 17, 18 ve 21 Aralık'ta okuma yok (demo veri 18.12'de yüklendi, okumalar 15.12'ye kadar). Hesap hatası değil; ay bitmeden ve okumasız günlerle hesaplanmış.

### 5. Canlıya alma
- `backup/before-014-017.dump` (pg_restore --list 530 satır), `bash deploy/deploy.sh all`; migration 014-017 uygulandı, Caddyfile yeniden yüklendi.
- Canlı `smoke.sh`: 595 denetimin hepsi geçti (ALL OK).

### 6. Bordro uyarısı: okumasız günler ve bitmemiş ay
- **Neden:** 80.000 net sorusu okumasız günlerden çıktı; bordro bunu söylemiyordu.
- **Ne yapıldı:** `server/api/src/payroll.rs` maaş bordrosuna iki uyarı: `absent_days_unpaid` (devamsız gün sayısı) ve `month_not_finished` (çalışan ay). 11 dilde `payroll.warning_*` metinleri; ekran mevcut uyarı gösterimini kullanır.
- **Doğrulama:** smoke'a çalışan ayın bordrosu denetimi; e2e smoke 668 geçti (yalnız beklenen iki iyzico).
- **Commit:** `57d7dde`, canlıya alındı (migration yok). Canlı smoke: 596 denetimin hepsi geçti. Demo şirketin Aralık bordrosunda uyarı yeniden hesaplanınca görünür.

### 7. Görevleri büyütme (PRD madde 2)
- **Ne yapıldı:** `018_tasks.sql` (sorumlu kullanıcı, veren, onaylayan, üst görev, açıklama, öncelik, ilerleme, başlangıç, ilk termin, sonuç onayı, `review` durumu, `task_dependency`, `task_event`; tetikleyici ilk termini ve bitiş anını tutar). Görevler genel kaynaktan çıkarıldı: `server/api/src/tasks.rs` (görünürlük: admin/İK hepsi, müdür ekibini, herkes kendine verileni/verdiğini; adımlar start/wait/submit/approve/revise/reopen; açık alt görev ve bitmemiş bağımlılık kapatmayı engeller; döngüsel bağımlılık reddi; ilerlemeyi sorumlu, diğer alanları veren/müdür/İK değiştirir; termin değişince gerekçe kaydı). Web: `web/app/src/tasks/tasks.tsx` (liste, 5 sütunlu pano, görev sayfası: ilerleme, alt görevler, bağımlılıklar, geçmiş, mesaj), çalışan menüsüne Görevler, 11 dil.
- **Doğrulama:** smoke bölüm 24 (7 denetim), e2e smoke 676 geçti (iki iyzico hariç), billing ve birim testleri; sahte veriyle ekran görüntüleri.
- **Commit:** `a00619d`; `backup/before-018.dump` sonrası canlıya alındı (migration 18).

### 8. Sentez ERP bordro karşılaştırması
- Kullanıcı `D:\Backup\007-Coding\Sentez\SENTEZ-ERP\Core-Sentez\Modules` altındaki HRM modüllerinin bordro hesaplarının kontrol edilip eklenmesini istedi. Salt okunur karşılaştırma bir alt ajana verildi (TrAccrualService, AzAccrualService, SSI parametreleri, kıdem/ihbar ↔ `server/core`, `countries/TR.json`).

### 9. Sentez karşılaştırmasının sonucu ve ilk iki düzeltme
- **Bulgular (öncelik sırasıyla):** (1) asgari ücret vergi/damga istisnası eksik günlü ayda tam ay uygulanıyordu — bizde hata; (2) kıdem/ihbar çıplak ücretle hesaplanıyordu, giydirilmiş ücret gerekir; (3) işten çıkış kesintileri yoktu; orta: net kararlaştırılmış ek ödeme brütlemesi, kısmi istisnalı ekler (yemek/aile/çocuk yardımı SGK sınırları), engelli indirimi, sendika aidatı, özel sağlık/hayat sigortası; AZ: ikinci işte 200 AZN muafiyeti olmamalı. Sentez'deki AGİ, eski teşvikler, BES vergi indirimi, 506 kalıntıları eskimiş; taşınmadı.
- **Düzeltme 1:** `server/core/src/payroll.rs` — asgari ücret matrahı ve damga istisnası `ratio` (ödenen gün / 30) ile çarpılıyor (GVK 23/18). Önce hatayı gösteren test yazıldı (`tr.rs` a_partial_month_gets_the_exemptions_of_its_days_only): 15 günde vergi 2.163,67 çıkıyordu, doğrusu 4.269,34. Commit `165bfae`, canlıya alındı.
- **Düzeltme 2:** `termination_pay(..., extras, ...)` kıdem/ihbarı (ücret + düzenli ekler) ile, izni çıplak ücretle hesaplar; yeni `termination_deductions`: kıdemden `severance.levies` (damga), ihbardan yılın kümülatif dilimiyle gelir vergisi + damga (SGK yok), izinden SGK+işsizlik+gelir vergisi+damga. Paket alanları `severance.levies`, `notice_taxation` (`countries/TR.json`, `docs/country-pack.md`). API: net ücretin brütü, personelin sabit ek kazançları varsayılan ekler, `?extras=` ile değiştirilir, yılın matrahı bordrolardan. Ekran: ekler alanı, kesintiler ve net toplam, 11 dil. Testler: birim testi + 2 smoke denetimi; e2e 678 ok. Commit `35c25e6`, canlıya alındı.
- **Ders:** canlı smoke çalışırken `smoke.sh` düzenlenirse bash yarıda bozulur (satır 425/976 sözdizimi hatası); iki smoke aynı hesapta paralel koşarsa dil denetimi çakışır. Artık betiğin kopyası (`scratchpad/smoke-copy.sh` + yanında `api/tests/cv`) tek başına koşuluyor.

### 10. Canlı denetim ve iki ek düzeltme
- Canlı smoke (görevler + işten çıkış sonrası, kopya betikle tek başına): 606 ok, ALL OK.
- **AZ ikinci iş** (`c03c372`): `countries/AZ.json` `main_job` alanı (varsayılan evet), hayırsa `income_tax.personal_allowance` 0 (Vergi Məcəlləsi 102.1.6). Test: petrol-gaz/kamu 2.000 AZN'de vergi 252 → 280.
- **TR engellilik indirimi** (`1bc9631`): yeni paket alanı `income_tax.monthly_deduction` (matrahın kendisinden düşer, kümülatif matrah taşır, asgari ücret istisnasını değiştirmez); `TR.json` `disability` alanı ve kurallar: 1. derece 12.000, 2. derece 7.000, 3. derece 3.000 TL/ay (332 seri no. GVGT, 2026; alomaliye, PwC kaynakları). Test: 100.000 brütte matrah 12.000, vergi 1.800 azalır. İşten çıkış hesabı artık `values_for_employee` ile kişinin kurallarını kullanıyor. Canlıya alındı.

## Açık kalanlar
- Modasima PRD'sine göre eksikler için öncelik kullanıcıdan bekleniyor.
- Sıradaki PRD maddeleri: görevleri büyütme, projeler, hedef/KPI, performans, pozisyon ve görev tanımı, yasal takvim, küçükler.
