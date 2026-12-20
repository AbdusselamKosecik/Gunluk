# sentezservis — 2026-12-20

## Bağlam
17.12'de EXPORT 29 (sipariş 00000024, RecId 587028) için 770 koli EXP2900001–770 açılmıştı. Kullanıcı koli numaralarının yanlış olduğunu fark etti.

## Yapılanlar

### 1. EXPORT 29 koli numaraları canlı Sentez'de düzeltildi
- **Neden:** 17.12'de kullanılan Excel'de (14:30 sürümü, WhatsApp "Export 29 (1).xlsx") CTNS SEQ 408'den sonra boştu; boşluklar sorulmadan satır sırasıyla doldurulmuştu. Numaraları tam olan sürüm 14:21'de gelmişti. Esas alınan: 20.12 12:07 "Export 29 (3).xlsx" ("Export 29-yeni.xlsx" ile koli/adet aynı, yalnız 728/755/756 net ağırlığı farklı).
- **Ne yapıldı (tek transaction, MODFEXSRV SentezCore):**
  - 247 koli yalnız yeniden numaralandı (Erp_Box.BoxCode, UZM_PaketKoli.BoxCode/KoliNo): 4428→409–495, 4319-2→496–550, 4296-5→551–612, 4295-5→613–649, PZR 761–766.
  - PZR 85B'li 4 koli (eski 761, 762, 768, 769) listede yok: stok satırları silindi (fiş 799574 / 00000065, 450 adet), kutu kayıtları karışık 767–770 olarak yeniden dolduruldu.
  - Koli 401: 70 → 61 set. Sipariş kalem/varyant adetleri koli toplamlarına eşitlendi; PZR 85B varyantları yumuşak silindi. İş emri 4322 (4378): 2476 → 2488.
- **Dosyalar:** `sentezservis-pl/docs/analiz/export29/` (duzeltme_uret.py betiği SQL'i Excel'lerden üretir; kontrol.sql + kontrol.py DB ile Excel'i karşılaştırır). Excel'ler ve 15 tablonun XML yedeği: `Masaüstü/29.gonderme/` ve `yedek-2026-12-20/`.
- **Sonuç / doğrulama:** Önce ROLLBACK'li deneme, sonra COMMIT; ayrı bağlantıyla 770/770 koli Excel ile aynı, 105.598 parça, sipariş = varyant = koli toplamı.
- **Commit:** `14ca2c3`

### 2. Kalan 746 koli stoğa alındı
- **Ne yapıldı:** `KoliListeDeposu.StogaAlAsync` çağıran küçük konsol aracı (20'şerli, MamulFisId boş olanlar; yeniden çalıştırılabilir). Mamul depo 41, fiş tipi 10, fiş 00000067. Koli başına ~1,4 sn, yaklaşık 17 dk.
- **Kontrol:** her kolide koli içeriği = fiş kalemi = fiş varyantı = Erp_BoxTotal (sonuç aşağıdaki açık kalanlarda sorun yoksa tam).

## Kararlar
- Karışık koli 767 (4286+4428) ve 768 (4251+4378): Erp_Box'ta tek iş emri alanı var; ilk satırınki yazıldı (4428, 4251). Kalemler kendi sipariş kalemine bağlı.
- PZR rengi Excel'de MIX, Sentez'de STD kaldı.
- Ders: koli numarası boşsa doldurma, sor; aynı adlı dosyanın bütün sürümlerine bak.

## Açık kalanlar / sonraki adım
- 409–649 ve 757–770 etiketleri Sentez dışında basıldıysa yeniden basılmalı (Sentez'de basıldı işaretli: 271, 287, 297, numaraları değişmedi).
