# FredericMaliyet — 2026-12-10

## Bağlam
Kullanıcı: "Maliyette September-2026 maliyetinin örnek hesaplanması; uygulamayı `Overheads Report-NEW-30092026.xlsx`
referans alarak düzelt." NEW dosyası muhasebeci tarafından güncellenmiş (2026-12-10 00:47). Önceki tur (2026-11-06)
toplamları eşitlemişti ama iş emri başına dağıtım muhasebeciden farklıydı.

## Yapılanlar

### 1. Muhasebecinin dağıtım modelinin çıkarılması
- **Neden:** APP ve NEW toplamları aynı (87.669.683,65) ama satır bazında farklı (örn. Teknik 730.01.001 birim:
  APP 9,74 her bölümde; NEW Kesim 1,90 / Gömlek 96,58 / Yıkama 11,12).
- **Bulgu (NEW "Overheads Cost" + "Overheads Cost-730#" L15:U59):**
  1. 720 direkt işçilik → bölüm çıkış adedine (uygulama zaten böyle).
  2. Her 730 kovası önce bölümlere: üretim masraf merkezindeki tutar doğrudan o bölüme
     (30 CUTTING, 40 Classic, 42+43 Fashion, 46 Shirt, 50+51 WASHING, 60 FINISHING), kalan (destek/idari cc)
     bölümlere **720 işçilik payına** göre (Overheads Cost C18:C24). İstisna: 730.05.026 Kazan kimyasal → tamamı WASHING.
  3. Sarf malzeme de 720 payına göre (eskiden toplam çıkışa düz).
  4. Bölüm tutarı / bölüm çıkışı = birim; satır = Exit × birim.
  - Uygulamanın 730 kovaları (SGK/İşsizlik ilgili cc'nin işçilik kovasına) muhasebeciyle aynı.
- **Doğrulama:** Canlı Mizan (SentezLive, 2026-09) ile Python modeli: 43 hesaptan 40'ı kuruşu kuruşuna; 730.05.006/008/009'da
  toplam ~6 bin TL'lik bölüm farkı (muhasebeci elle yeniden sınıflandırmış, kesimden endirekte ~5,8 bin; alacak kaydı yok).
- **Komutlar:** Mizan/Overheads SQL'leri `Query/*.cs` içinden regex ile alınıp PowerShell SqlClient ile çalıştırıldı (CSV);
  `python -I model.py mizan_live.csv NEW.xlsx`.

### 2. Kod değişikliği
- **Dokunulan dosyalar:** `FredericMaliyet/OverheadAllocation.cs` (yeni), `FredericMaliyet/700Ler.xaml.cs`
- **Ne yapıldı:**
  - `OverheadAllocation`: kova tanımları (başlık + OverHeads property + mizan eşleşmesi) tek yerde; `Allocate(m, o, main)`
    bölüm tutarlarını (direkt/endirekt işçilik, direkt/endirekt diğer, sarf) hesaplar ve satırlara yazar; `Sum()` iş emri toplamı.
  - Eski `Calculate`/`CalculateAnother` (düz dağıtım) ve ~1000 satırlık elle kolon yazımı kaldırıldı; başlık/değer yazımı kovalardan döngüyle.
  - PO Department Overheads: K Unit Price (bölüm toplam birim) dolu, satır 2 X (Direct toplam) ve BV kontrol (= dağıtılan − muhasebe toplamı),
    N1 ("Customs E+L1+N1..." çöpü) ve AK1 (730.05.015 → 730.05.013) başlık hataları düzeldi, veri 4. satırdan, sıralama tarih/bölüm kodu/iş emri.
  - PO Overheads: NEW düzeni (A Order No, B Model No, C Model Name, D Total, F.. kolonlar = PO Dept kolonları 8 sola kaymış), iş emri sırası.
  - Yeni sayfalar: "Overheads Cost" (bölüm özeti + kontrol + "kovaya girmeyen 730" uyarısı), "Overheads Cost-730#" (birim fiyat + tutar matrisi).
  - Sayfa sırası: Mizan, 720..780, Overheads Cost, Overheads Cost-730#, Department Overheads, PO Department Overheads (2), PO Department Overheads, PO Overheads.
  - Hata: 730.04.002 navlun `A73005002SERBESTBÖLGE` alanına yazılıyordu → `A73004002NAVLUN`.
- **Sonuç / doğrulama:** `dotnet build` 0 hata. Ekransız çalıştırma (scratchpad kopyası: App.OnStartup `FM_MONTH`, 700Ler `FM_OUT`; repoya girmedi):
  - 720, direkt/endirekt işçilik, sarf bölüm bazında NEW ile eşit; genel toplam 87.669.683,65 = NEW; satır 2 kontrol 0.
  - Birim fiyat (K): Classic 439,66/439,69, Gömlek 2.721,96/2.722,15, Kesim 69,44/69,35, Yıkama 362,38/362,60,
    Fashion 624,99/629,35, Finishing 143,71/147,51 — kalan farklar çıkış adedi (aşağıda) + 3 hesaptaki elle sınıflandırma.
  - Çıktı: `FredericMaliyet/Overheads Report-APP-30092026.xlsx` (untracked, mali veri; üzerine yazıldı).
- **Commit:** `3a4ead3` — Overheads: 730 ve sarf dagitimi muhasebeci modeline (bolum bazli birim fiyat) cevrildi

### 3. Çıkış adedi farkı tekrar incelendi
- NEW'de 85 iş emri yok (446 vs 361; Finishing 100.155 vs 97.584, Fashion 33.182 vs 32.955, Yıkama 81.281 vs 81.236).
- Erp_WorkOrder alanları (Status, UD_DikimYeri, UD_ModelTipi, ...) ve üretim satırı alanları (InOut, ProductionType, InsertedAt)
  ayırt edici değil. 2026-11-06 kararı ("tüm iş emirleri hesaplanacak") korundu.

## Kararlar
- Dağıtım modeli: masraf merkezi → bölüm doğrudan, kalan 720 payı ile; sarf 720 payı ile; kazan kimyasal Yıkama.
- 730.05.006/008/009'daki ~6 bin TL'lik elle sınıflandırma koda alınmadı (kural değil, tek seferlik düzeltme görünümünde).

## Açık kalanlar / sonraki adım
- Muhasebeciye: 85 iş emri neden dışarıda (kural varsa koda alınır); 730.05.006/008/009 kesim cc satırlarının neden endirekte alındığı.
- "PO Overheads (2)" hâlâ ertelendi (önceki ay maliyeti, End Date, kümülatif adet kaynakları).

---

## Ek iş (aynı gün): Muhasebeye gönderilecek fark raporu

### 1. APP ↔ NEW fark Excel'i
- **Neden:** Kalan iki farkın (çıkış adetleri, 730.05.006/008/009 bölüm kayması) nedeni muhasebeden öğrenilmeli; muhasebe Excel ile çalışıyor.
- **Ne yapıldı:** `FredericMaliyet/Tools/overheads_fark_raporu.py` yazıldı (openpyxl). Girdi: APP çıktısı, NEW dosyası, Eylül Mizan CSV'si (SentezLive Mizan sorgusu, kolonlar AccountCode/AccountName/CostCenterCode/CostCenterName/Debit). Çıktı 4 sayfa:
  - **Özet:** bölüm bazında çıkış APP/NEW, maliyet APP/NEW, birim fiyat; farklar formül. "İş emri listesinden fark" sütunu SUMIF ile ikinci sayfadan gelir ve çıkış farkına eşit olmalı.
  - **Çıkış Farkı İş Emirleri:** NEW'de olmayan 85 iş emri (106 bölüm satırı); sarı "Muhasebe Açıklaması" sütunu.
  - **730 Dağılım Farkı:** üç hesap için kural tutarı (direkt + endirekt × 720 payı) ↔ muhasebe tutarı (NEW birim × NEW çıkış), altında mizan masraf merkezi detayı.
  - **Sorular:** 4 soru, sarı cevap hücreleri.
- **Komutlar:**
  ```bash
  python FredericMaliyet/Tools/overheads_fark_raporu.py "Overheads Report-APP-30092026.xlsx" "Overheads Report-NEW-30092026.xlsx" mizan_eylul.csv "Overheads-Fark-Raporu-EYLUL-2026.xlsx"
  ```
- **Sonuç / doğrulama:** Çıkış farkı Fashion 227, Washing 45, Finishing 2.571 (toplam 2.843 = 311.814 − 308.971), tamamı listelenen iş emirlerinden. Bölüm maliyet farkları toplamı 0. Kesim +5.612 TL = üç 730 hesabındaki Kesim farkı (1.013 − 6 + 4.604). Formüller Python'da yeniden hesaplanıp doğrulandı; makinede LibreOffice yok, dosya `fullCalcOnLoad` ile kaydedildi (Excel açılışta hesaplar).
- **Commit:** `614c2f2` — Overheads: APP-muhasebe fark raporu ureten betik

## Kararlar
- Rapor dosyası (`FredericMaliyet/Overheads-Fark-Raporu-EYLUL-2026.xlsx`) mali veri olduğu için repoya eklenmedi; sadece üreten betik push edildi.

---

## Ek iş (aynı gün): Exe çıkarıldı
- **Neden:** Yeni dağıtım modeli (commit `3a4ead3`) kullanıcılara verilecek.
- **Ne yapıldı:** Yerel `Properties/PublishProfiles/FolderProfile.pubxml` (Release, win-x64, SelfContained=false, PublishSingleFile=true) ile yayınlandı. Bu profildeki `PublishSingleFile=true` değişikliği kullanıcının yerel değişikliği; commit edilmedi.
- **Komutlar:**
  ```bash
  cd FredericMaliyet && dotnet publish FredericMaliyet.csproj -p:PublishProfile=FolderProfile
  # dagitim paketi: exe + SNI dll
  Compress-Archive FredericMaliyet.exe, Microsoft.Data.SqlClient.SNI.dll -> FredericMaliyet-20261210.zip
  ```
- **Sonuç:** `bin/Release/net9.0-windows/publish/win-x64/FredericMaliyet.exe` (~35 MB), yanında `Microsoft.Data.SqlClient.SNI.dll` gerekli. Zip: `FredericMaliyet-20261210.zip` (~12.6 MB). Hedef makinede .NET 9 Desktop Runtime kurulu olmalı. Derleme 0 hata; exe bu makinede GUI ile açılıp denenmedi.
