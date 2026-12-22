# timeart-app — 2026-12-23

## Bağlam
Kullanıcı en son Sentez HRM kodunu (`Y:\defactor\HRMModule`, `HRMRprModule`, `HRMUIModule`) verdi; karşılaştırma istendi. Ardından: KKTC eklensin; Mısır'da vergi 12'ye bölünerek hesaplanıyor, son ayda mahsuplaşma yapılıyor; pusula çıktısı en son Sentez çıktısına göre ayrıntılı olsun.

## Yapılanlar

### 1. defactor karşılaştırması (salt okunur, alt ajan)
- Bulgular: Kıbrıs servisi (655.000 kişisel indirim, günlük 1.819,444; eş %8, engelli %15/30, 65+ %5, sonra %10; 3. çocuktan vergi indirimi %15+%5; sosyal sigorta + ihtiyat sandığı + devlet payı; iş kazası tehlike sınıfına göre; aile/çocuk/yol yardımı kısmi muafiyet) → KKTC; kıdemden ücretsiz izin düşülmüyor; kıdem/ihbar ayrılış nedenine bağlı değil; Şubat/31 günlü ayda SGK günü kontrol edilecek; sendika aidatı ve özel sigorta formülleri. Sentez'de yanlış/eskimiş: Mısır vergisi 0, Mısır sağlık primi 79/1975, TR kısa vade primi tehlike sınıfına göre, BES yaş kontrolü.

### 2. Mısır yıl sonu mahsuplaşması
- **Neden:** Mısır'da her ay yıllığa çevrilip 12'ye bölünerek kesilir; yılın son ayında (ya da çıkış ayında) gerçek yıllık gelir üzerinden vergi bulunur, kesilenler düşülür.
- **Ne yapıldı:** `income_tax.year_end_settlement` (pack.rs), `PayrollInput.prior_income_tax`, `settle_year` (payroll.rs): son ayda vergi = tarife(önceki matrah + bu ay − kişisel indirim, yıllık tutara göre dilim seti) − önceki kesilen; iade olabilir. API: önceki ayların `result->>'income_tax'` toplamı; vergi yılının son ayı ya da çıkış ayı `settle_year`. `EG.json` bayrağı açık. Test: 11 ay 20.000 + Aralık 300.000 → yılın toplam kesintisi yıllık tarifeye eşit.

### 3. Pusula: yasal hesap (Sentez "Aylık Ücret Pusulası" alanlarına göre)
- **Çekirdek bilgi satırları:** `SS_BASE`, `TAX_BASE_CUMULATIVE` (kümülatif yöntemde), `INCOME_TAX_CALCULATED` + `INCOME_TAX_EXEMPTION` (istisna varsa), `STAMP_DUTY_BASE` + `STAMP_DUTY_EXEMPTION`.
- **Pusula (`web/app/src/print/payslip.tsx`):** iki nüshada "Yasal hesap" tablosu yasal sırayla, çıkış tarihi, avans/kredi kesildiyse "Net ücret" kutusu ayrı; API `outputs.rs` `termination_date` gönderir. 11 dil.
- **Doğrulama:** birim testleri, e2e smoke 678 (iki iyzico hariç), migration OK; sahte veriyle pusula görüntüsü kontrol edildi.
- **Commit:** `ff5a9ef`, canlıya alındı.

## Açık kalanlar
- KKTC ülke paketi (güncel oranlar kaynaktan doğrulanacak).
- Kıdem/ihbar ayrılış nedenine bağlama, ücretsiz izni kıdemden düşme, Şubat SGK günü kontrolü, sendika aidatı, özel sigorta.
- Kayıtlı bordrolar yeniden hesaplanınca yeni yasal satırlar görünür.
