# malkabul — 2026-11-29

## Bağlam
28.11 muhasebe çalışmasının devamı (Sentez 2025-MODFEX).

## Yapılanlar

### 1. Üç dilli muhasebe rehberi (TDHP 7/A + Sentez işlemleri)
- **Neden:** Kullanıcı (/goal): hesap kodlarımızın tek tek açıklaması (özellikle 6/7), aylık sıfırlama, hangi hesabın nereye taşındığı, elle girilen üretim giderleri, Mısır farkları; ayrıca SentezLive yardımından muhasebe, alış/satış faturası, rapor, banka/çek, cari, banka hesabı, genel muhasebe, demirbaş analizi — HTML, TR/EN/AR; yeni başlayan + Mısırlı uzman ortak anlayacak.
- **Ne yapıldı:**
  - `C:\Users\abdus\OneDrive\Masaüstü\SentezLiveHelp\content` (1.022 html, cp1254) → metin korpusu (`scratchpad/help/corpus.json`), konu dosyaları A–E (kopyala/iptal/kod değiştir sayfaları çıkarıldı). 4 paralel ajan konu notları yazdı (`notes_A..E.md`).
  - İçerik: `icerik_hesap.py` (sınıflar, ~100 hesap açıklaması, örnek ay/yansıtma/7 kapama/yıl sonu fişleri), `icerik_anlatim.py` (anlatım, elle masraf tablosu, Mısır karşılaştırma, eksikler, sözlük), `icerik_sentez.py` (Sentez bölümleri), `rehber.py` (üreteç; hesap adları `sqldene/planfull.tsv`), `stil.css`, `dil.js` (TR/EN/AR/hepsi düğmesi, AR rtl).
  - Doğrulama (assert): her fiş borç=alacak; tüm kodlar planda (yalnız önerilen 730.06.001, 257.01.001 işaretli); ay sonu 7 sınıfı=0, 151=3.000, 152=8.000, ay kârı 17.300; yıl sonu 6 sınıfı=0.
- **Çıktılar:** `X:\Gitlab\modfex-apparel\Muhasebe-Rehberi.html`; kaynaklar `X:\Gitlab\modfex-apparel\yedek\rehber\`; Artifact https://claude.ai/artifact/DJ1ykaTV3AUkkGj2JafiGw (özel).
- **Komut:** `cd scratchpad/rehber && python -X utf8 rehber.py`
- **Bulgular:** Yardımda demirbaş/amortisman sayfası yok (DB'de Erp_FixedAsset* tabloları var); KDV entegrasyon satır adları, cari/banka kartı muhasebe alanı, satış iade/ihracat, alım iade yardımda yok. Planda: 102 alt hesap TR adları eski (AKBANK TL/USD/EUR, EN doğru: Emirates NBD vb.); amortisman gider/birikmiş detay hesabı yok; 360.01.008 TR adsız; 700/701, 790–799 (7/B) kullanılmamalı.

## Açık kalanlar
- 102 TR adlarını düzelt, 730.06.001 / 257.01.001 / 770 amortisman hesaplarını aç (kullanıcı onayıyla).
- %14/%5 KDV kartı satırları → 191.01.001 / 391.01.001.
- Mısır vergi oranları (serbest bölge harcı, amortisman) yerel danışmanla teyit.

### 2. Fark hesapları (712–734) ve boş kapasite (680) — kararlar
- **Neden:** Kullanıcı: fark hesapları gerçek maliyette boş kalıyor, ne yapmalıyız; sonra "dokümana detaylı yaz, muhasebeye karar bırakma, böyle olacak de" ve "muhasebe rehberine ekle".
- **Kararlar (kullanıcı adına kesin kural olarak yazıldı):** defter gerçek maliyet; 712–734 kullanılmaz/alt hesap açılmaz; Aralık 2026'dan her ay boş kapasite → 680.01.001 (sabit GÜG × (1 − kullanım), kullanım = fiili dikim dk (SAM×adet) ÷ normal kapasite dk; normal = operatör × iş günü × 480 × 0,85; kullanım ≥ %90 ise kayıt yok); 730 alt hesapları sabit/değişken tablosu; Ocak 2027'den 713/723 mantığıyla aylık yönetim raporu; 6 ay üst üste ±%5 tutarsa sonraki 1 Ocak'ta (en erken 2028) standart maliyete geçiş; geçişte fark ≤%5 → 620, üstü 151/152/620 oranlı, 734 hiç stoka dağıtılmaz.
- **Ne yapıldı:**
  - Claude Docs çalışma dokümanı: https://claude.ai/artifact/GcDArTbrKCuPRTLCNV8USU (kararlar tablosu, bugünkü durum, 680 kuralı + 730 sınıf tablosu + örnek fişler, 712–734 formülleri, standart kaynakları (Markers/RecipeItem, SAM), sayısal örnek (toplam fark 5.580 USD, sağlamalı), kapatma kuralları, yol haritası şeması, sorumluluklar). 733 formülü toplam GÜG oranıyla (değişken+sabit) düzeltildi ki 732+733+734 toplam GÜG farkını versin.
  - Rehber: yeni içerik `icerik_fark.py`, uygulayıcı `yama_fark.py` (rehber.py'ye "Fark hesapları ve boş kapasite" bölümü, icerik_sentez ay sonu listesine 680 adımı; H['680'] açıklaması). Assert: B1–B3 fişleri dengeli, 731 sıfır, 680=3.600, 151=16.400.
  - Artifact v2 yayınlandı (aynı URL), `Muhasebe-Rehberi.html` ve `yedek/rehber/` güncellendi.
- **Komut:** `cd scratchpad/rehber && python -I -X utf8 yama_fark.py && python -I -X utf8 rehber.py`

## Açık kalanlar (ek)
- Normal kapasite rakamı (Ocak 2027) ve SAM'lerin tamamlanması (Mart 2027) — üretim planlama.
- Ocak 2027 fark raporu için Sentez sorgusu (pastal tüketimi vs kesim, SAM vs dakika).
- 680 vergi etkisi dış denetçiye bildirilecek.
## Tur 2 — Demirbaş kabulü, canlı test onarımı, serisiz denetimi

### Bağlam
Kullanıcının iki isteği vardı: (1) Mal kabulde demirbaş seçilip eklenebilsin. (2) Serisiz ürünler kontrol edilsin. Sorularla netleşen kararlar: siparişteki demirbaş satırı alınacak; demirbaş **ve ticari mal** karantinasız olacak, siparişin deposuna gidecek, deponun yeri varsa yer sorulacak. Serisiz kontrolü hem kart verisi hem akış için yapılacak.

### Yapılanlar

#### 1. Keşif: Sentez'de demirbaş
- Demirbaş, `Erp_Inventory.InventoryType = 2` olan stok kartı (64 kart, ör. 255.01 SALON TIPI KLIMA, 253-xx KALIP). Hepsi serisiz, ana birimi Pcs, varyantsız. Türler: 1 Ticari Mal, 2 Demirbaş, 3 Yarı Mamul, 4 Hammadde, 5 (serili aksesuar), 6 Mamul.
- Mal kabul kodunda türe göre süzme yoktu. Asıl engel karantinaydı: her kabul 175 WI01'e giriyor, karantinadan çıkış ise yalnız Pass kumaş inspection raporuyla mümkün (`KarantinaKurali.OnayDurumu`). Demirbaş orada sıkışıyordu.
- Siparişte depo `Erp_OrderReceiptItem.WarehouseId` alanında, yoksa başlıkta. Açık sipariş 00000001 → 1175 A (yeri yok). Demirbaş deposu yok.

#### 2. Canlı test takımı onarıldı (`34c8fd4`)
- **Neden:** `MODFEX_DB_TEST=1` ile 313 testin 87'si kırıktı. 86'sının sebebi 26.11 temizliğinde silinen test siparişi `T-00000001`. 1'inin sebebi TEST01'e 25.11'de eklenen yeni onaylı kesim kaydı (test yalnız ilk kaydı işaretliyordu).
- **Ne yapıldı:** `MalKabul.Tests/TestSiparisi.cs` eklendi. Sipariş `DbTestOrtami.AcAsync` içinde, testin transaction'ında kuruluyor ve ROLLBACK ile gidiyor. Satırlar: 1 T-KMS-001 BORDO+WHITE, 2 T-IPL-001 BORDO, 3 T-AKS-001 BORDO+WHITE, 4 demirbaş 255.01 (depo 1175), 5 ticari EXP-001 (depo 177, yerli). Cari 16549.
- T-IPL-001 kartı canlıda tip 1 (ticari) açılmış. Test ipliği hammadde olsun diye transaction içinde tip 4 yapılıyor.
- Pastal testi artık TEST01'in bütün kesim kayıtlarını işaretliyor.
- **Sonuç:** 313/313.

#### 3. Demirbaş + ticari mal karantinasız kabul (`813abb6`)
- **Ne yapıldı:**
  - `MalKabulKurallari.Karantinasiz(tür)`: tür 1 ya da 2 ise karantinasız.
  - `SiparisSatiri`'na `InventoryType`, `SiparisDepoId/Kodu`, `DepoYeriVar` alanları ve `Karantinasiz` eklendi.
  - `MalKabulFisDeposu.SerisizEkleAsync`: karantinasız satırda depo = `ISNULL(oi.WarehouseId, o.WarehouseId)`. Depo yoksa `SiparisDeposuYok`. Deponun yeri varsa ve yer seçilmediyse `SiparisDepoYeriSecin`. Karantina varsayılan yeri (`varsayilanYer` = UZM_Ayar MalKabulYerId) yalnız karantina satırına uygulanıyor. Yer kontrolü artık hedef depoya karşı yapılıyor.
  - Terminal `SerisizEkleView`: satır seçilince "Karantinasız → depo X" yazıyor. Yer gerekiyorsa raf etiketi okutuluyor (`OkutKutusu`) ya da yer listeden seçiliyor.
  - Metinler TR/EN/AR.
- **Dokunulan dosyalar:** `MalKabul/Ekranlar/Veri/{MalKabulKurallari,MalKabulModelleri,MalKabulDeposu,MalKabulFisDeposu}.cs`, `MalKabul/Ekranlar/{SerisizEkleViewModel.cs,SerisizEkleView.axaml,UygulamaMetinleri.cs}`, `MalKabul.Tests/DemirbasKabulTestleri.cs`
- **Testler (canlı, ROLLBACK):** satır türü/depo bilgisi; demirbaş A'ya yersiz giriyor ve karantina yeri uygulanmıyor; yerli depoda yer zorunlu; seçilen yerle WH01'e giriyor; başka deponun yeri reddediliyor; siparişte depo yoksa reddediliyor; hammadde eskisi gibi karantina + varsayılan yer; demirbaş karantina listesine düşmüyor. Toplam 327/327.
- **Komutlar:**
  ```bash
  MODFEX_DB_TEST=1 dotnet test MalKabul.Tests
  dotnet publish MalKabul.Android -c Release -o <dir>   # → dagitim/malkabul-2026-11-29.apk (terminal bağlı değildi, kurulmadı)
  ```

#### 4. Serisiz kart denetimi (yalnız rapor, veri değiştirilmedi)
- **Hammadde (tip 4) ama serisiz, serili olması beklenen kartlar:** 0021 MIKRO KUMAS, 0029 SEFFAF KUMAS, 0030 TÜL, 0035 DANTEL, 156872 ASTARLIK KUMAS, 158873/158874 KUMAS, 0009 BALEN TELI, IADE METAL AYAR. Kullanıcının 15.11 kuralı: "aksesuarlar da serili, sadece iplikte yok".
- **Türü yanlış görünenler:** 255.011 YORK 48000 BTU KLIMA hammadde (4) açılmış, demirbaş olmalı; bu haliyle karantinaya gider. 004 ZEBRA ZM400 termal kafa, 649.01.001 Gümüşova Kira Geliri, 001 IADE, 002 FIYAT FARKI, 0010 KALITE BEDELI, 003 STOK hammadde olarak açılmış ama hizmet ya da finans kartı.
- **Ana birimi olmayan serisiz kartlar (12):** mal kabulde "AnaBirimYok" verir. Liste: ?4, 8500, CAKIR (Suleyman Cakir: kişi adı stok kartı), ALES LOTUS, MILAN GT-01, ROME H&M-02, LYON H&M-03, HIPSTER-2622, BRAZILIAN-2659, HERA BRIEF, 1211, TEST-001, artı kodsuz/türsüz 1 kart.
- **Ticari mal (tip 1):** 20 kart, çoğu sütyen/külot mamulü (6826-2, KHML…) ve EXP-001 Paper Clip. Yeni kuralla bunlar da karantinasız alınır.
- **Akış:** serisiz kabul → karantina → onay/red → tahsis → üretime verme/iade → sayım canlı testlerle uçtan uca yeşil.

### Kararlar
- Karantinasız türler 1 ve 2 (kullanıcı). Hedef depo siparişin deposu; yerliyse yer zorunlu (kullanıcı).
- Test siparişi canlıya kalıcı yazılmadı, her test kendi transaction'ında kuruyor (iz yok).
- Serili ticari mal/demirbaş kartı canlıda yok. Seri okutma yolu eskisi gibi karantinaya gidiyor.

### Açık kalanlar / sonraki adım
- APK `dagitim/malkabul-2026-11-29.apk` terminallere kurulmalı (PM66 `1ed69882`, `39916cf0`).
- Kart verisi düzeltmeleri kullanıcı kararını bekliyor: kumaş/tül/dantel serili yapılsın mı, KLIMA tipi 2 yapılsın mı, ana birimsiz 12 kart, hizmet kartları.

## Tur 3 — Amortisman hesapları açıldı, rehberden "Yardımda yok" notları kaldırıldı

### 1. Amortisman detay hesapları (canlı Sentez, 2025-MODFEX)
- **Neden:** Kullanıcı: "730.06.001, 770 altında amortisman ve 257.01.001 açar mısın, Arapça Türkçe de olarak".
- **Ne yapıldı:** `scratchpad/sqldene/amorhesap.cs` (kopya `yedek/rehber/amorhesap.cs`) — `Erp_GLAccount`'a 6 satır INSERT (CompanyId 2; AccountType/CDType ana hesaptan kopya; InUse=1, IsApproved=1; NOT EXISTS ile tekrar güvenli). 191.01 açılışıyla aynı kalıp.
  - 257.01 / 257.01.001 BİRİKMİŞ AMORTİSMANLAR (-) · ACCUMULATED DEPREC(-) · مجمع الإهلاك(-)
  - 730.06 / 770.07 AMORTİSMAN VE TÜKENME PAYLARI · DEPRECIATION & AMORTISATION · الإهلاك والاستهلاك
  - 730.06.001 / 770.07.001 AMORTİSMAN GİDERLERİ · DEPRECIATION EXPENSES · مصاريف الإهلاك (770.06 vergiler için dolu olduğundan yönetim tarafı 770.07)
- **Komutlar:** `dotnet run amorhesap.cs` (deneme → eklenen 6, ROLLBACK) → `dotnet run amorhesap.cs -- --onayla` (COMMIT) → tekrar deneme: eklenen 0 (kalıcı doğrulandı).

### 2. Rehber güncellemesi
- `yama_amor.py`: icerik_sentez'den üç gap notu silindi (banka hesap kartı muhasebe alanı, 101/103/121/321 çek hesapları, demirbaş modülü yardımda yok); demirbaş "hesap yok" uyarısı → "29.11.2026'da açıldı" notu; 770 amortisman satırı 770.07.001; MANUEL_TABLO ve MANUEL_NOT güncellendi; EKSIKLER'den amortisman maddesi çıktı; ONERILEN boşaltıldı; `sqldene/planfull.tsv`'ye 6 hesap eklendi.
- Artifact v3 (aynı URL), `Muhasebe-Rehberi.html`, `yedek/rehber/` güncellendi. Claude Docs çalışma dokümanında hesap tablosu "Açıldı 29.11.2026" yapıldı.

### 3. Hesap planı düzeltmeleri (canlı) ve rehberin tamamlanması
- **Neden:** Kullanıcı: "düzeltilecekler" maddeleri düzelmedi mi, düzelt; tüm "Yardımda yok" notlarını kaldır; çalışma dokümanını link yerine rehberin içine koy.
- **Canlı kontrol (`eksikkontrol.cs`, salt okuma):** 102 EN adları 28.11'de düzeltilmişti ama TR ve AR adlar hâlâ AKBANK/أكبنك; 102.01 TR "TL BANKA HESAPLARI"; 360.01.008 TR/AR boş; 7/B (700, 701, 79, 790–799) InUse=1 ve hiç fiş satırı yok (Erp_GLReceiptItem.AccountId); %14 ve %5 KDV kartları 28.11'de 191.01.001/391.01.001'e bağlanmış (TypeNo 23/24 iki kartta ters: %14 23→391 24→191, %5 23→191 24→391 — dokunulmadı, kullanıcıya bildirildi).
- **Düzeltme (`planduzelt.cs`, deneme ROLLBACK → `--onayla` COMMIT → tekrar deneme 0):** 11 hesabın UD_Turkce/UD_Arabic'i (102.01 + 9 banka + 360.01.008 ÖDENECEK STOPAJ VERGİSİ / ضريبة الخصم المستحقة); 360.01.009 VAT PAYABLE / ÖDENECEK KATMA DEĞER VERGİSİ / ضريبة القيمة المضافة المستحقة eklendi; 13 adet 7/B hesabı InUse=0. Eski değerler betiğin başında yorum olarak duruyor.
- **Rehber (`icerik_fark2.py`, `yama_tam.py`):** fark bölümüne çalışma dokümanının tamamı üç dilde gömüldü (hesaplama, aylık adımlar, sayısal örnek + sağlama, standart kaynakları, kapatma kuralları, yol haritası + kapı, sorumluluklar, mevzuat); link kaldırıldı. Tüm `gap` notları ve 102 uyarısı silindi. "Düzeltilecekler" → "Hesap planı düzeltmeleri (29.11.2026)". `planfull.tsv` yeni adlarla güncellendi. Artifact v4.
