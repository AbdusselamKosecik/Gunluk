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

## KKTC ülke paketi (devam turu)

### 1. Kuzey Kıbrıs paketi — `countries/CT.json`
- **Neden:** Kullanıcı "Koda KKTC de ekleyelim" dedi. Sentez `AccrualServiceCy.cs` oranları DB'den okuyor; kurallar oradan, rakamlar güncel kaynaklardan alındı.
- **Kod CT:** KKTC'nin ISO kodu yok, CY Güney Kıbrıs (EUR) için; karışmasın diye CT.
- **Vergi:** yöntem `annual` (aylık matrah × 12, tarife, ÷ 12). Dilimler 45.000 %10 / 90.000 %20 / 210.000 %25 / 400.000 %30 / üstü %37. Kişisel indirim 655.000; eş %8 (52.400), nafaka %4 (26.200), çocuk 39.300/52.400/72.050 (sayı alanları children_a/b/c), engelli 98.250/196.500, 65 yaş 32.750; sonra kalanın %10'u özel indirim; 3. çocuk vergi indirimi yüzde alanı (large_family_reduction).
- **Primler:** SS işçi %8,25 işveren %9,75 (üçüncü ülke işçi %12,25 kural ile), işsizlik işçi %0,75 (işveren bulunamadı → 0), İhtiyat Sandığı %4+%4, alt sınır asgari ücret, tavan 7 katı. Dönemler: 2026-01 (60.618 / 424.326), 2026-07 (70.893 / 496.251). İş kazası extra_levy, varsayılan %1, alan accident_rate.
- **İş yasası:** 40 saat/hafta, fazla mesai ×1,1, tatil ×1,5, yıllık 90 gün × 4 saat; izin 14/18/22/25 iş günü, 6 ay şart; ihbar 1/3/4/5/6 hafta; kıdem ve deneme doğrulanamadı → boş. 2026 tatilleri (dini günler TR takviminden), 2027 sabit günler.
- **Kaynaklar:** kktcsoftware.com/kktc-maas-hesaplama, dkdeniz.com/vergiler.html, calisma.gov.ct.tr SSS. verification = needs_review.
- **Motor (genel):** `IncomeTax.allowances [{code,name,amount,count_field}]` kişisel indirime eklenir (kurallar koda göre ekler), `special_deduction_rate` (annual/monthly yöntemde), `reduction_field` (verginin yüzdesi kadar indirim). Belge: docs/country-pack.md.
- **Diğer:** main.rs saat farkı CT=2, recruiting.rs telefon +90, packs.rs kod listesi.
- **Test:** `northern_cyprus_allowances_special_deduction_and_child_reduction`: 100.000 brüt → vergi 7.127,50, net 79.872,50, maliyet 114.750; eş+2 çocuk+%15 → vergi 3.553; üçüncü ülke SS 12.250. `cargo test --workspace` hepsi geçti.
- **Commit:** `cdbe160` — Ülke paketi: Kuzey Kıbrıs (KKTC, kod CT)

## Açık kalanlar
- KKTC: resmî Gelir ve Vergi Dairesi ile teyit, işveren işsizlik payı, kıdem fonu, Mevlit/arife, 31 yaş 6. basamak kuralı.
- Canlı smoke (ff5a9ef sonrası) çalışıyor; bitince cdbe160 yayına alınacak.

### 2. Canlı smoke ve yayın
- **Canlı smoke (ff5a9ef sonrası, kopya betikle):** 601 ok, 5 FAIL — hepsi görüşme bölümü. Neden: smoke görüşmeyi sabit 2026-12-20'ye kuruyordu, tarih geçmişte kaldı, sunucu doğru olarak reddetti (ürün hatası değil).
- **Düzeltme:** `server/smoke.sh` 1109: `IVD=$(date -d "+7 days" +%F)`, görüşme tarihi ve liste aralığı IVD; satır 49 ülke sayısı 13 → 14 (CT).
- **e2e smoke:** yalnız 2 beklenen iyzico hatası. **Commit:** `0392822`.
- **Yayın:** `bash deploy/deploy.sh server` → /api/countries 14 ülke, CT canlıda.
