# muftelif — 2026-12-23

## Bağlam
SentezPlaning yıkama planı: planlamadan (Asiye Aydın) 22 ve 23 Aralık'ta istek listeleri ve `Frederic Template v85 week12 PLAN.xlsm` geldi.
Kapsam yazışması sürüyor. Bu tur kod yok: cevap maili taslağı ve şablonun teknik incelemesi.

## Yapılanlar

### 1. v85 şablonunun incelenmesi
- **Neden:** "Dosyada ne eksik?" sorusuna somut cevap vermek.
- **Ne yapıldı:** 23.12 mailindeki ek zip/XML olarak okundu, 05.10'daki kopyayla (`muftelif/Output-Frederic Template v85 week12 PLAn.xlsm`) karşılaştırıldı.
- **Bulgular:**
  - `Data`: 24.760 formülün 11.754'ü (31 kolon) harici `Yeni Sip List.xlsm`'e bakıyor (`formulas orj`, `fit template`). Operasyon "X" işaretleri buradan geliyor.
    SMV kolonları (V, Y, AD, AG, AX, AZ örneklendi) dosyada sabit değer.
  - 5 pivot önbelleğinin kaynağı da aynı dosyanın `sip list` sayfası. Bu dosya bizde yok.
  - `Weekly Capacity` 84 ve 85: `SUMIF(Data!AU$10:AU$647,"X",Data!BW$11:BW$647)`, toplam aralığı 1 satır kaymış. Kayıtlı değerler kaymış hesapla birebir tutuyor.
    13:23 haftası: 84. satır 8,21 sa (doğrusu 39,76), 85. satır 27,02 sa (doğrusu 46,26).
  - `H55` (DYE & WHITE) = `F55*7.5*6`; kişi bazlı diğer vardiyalı satırlar `$F$5` = 7,25.
  - `WSH-DRYING` (95) yükü `*2*1.4`; nedeni dosyada yok.
  - DYE (53) ve WHITE (54) adet satırları ayrı, saat/kişi satırı (55) ortak. Ozon ve Sıkma dosyada yok.
  - Ekim ile Aralık kopyası: Orders aynı, Data'da yalnız TODAY/NOW, Weekly Capacity'ye bir kolon eklenmiş.
- **Sonuç:** "Sayfa silinmiş" iddiasını dosya desteklemiyor; eksik olan bağlı dosya.

### 2. Cevap maili taslağı
- **Dosya:** `C:\Users\abdus\Downloads\Yikama-Plani-Cevap-Maili-2.txt` (gönderilmedi, kullanıcı gönderecek).

### 3. TimeCraft'ta girilen GSD hareket kodu sayısı (salt okunur)
- **Neden:** Maildeki "şu ana kadar kaç kod girildi" sorusunu sayıyla desteklemek.
- **Sorgu:** SentezLive `Erp_Process` `SpecialCode='GSD'`; bağlantılar `UZM_GSD_ProcessItems`.
- **Sonuç:** 2 kayıt. `C` (RecId 2935, ad "aaaa", süre boş, 10.12.2025) ve `R` (4815, adsız, süre 4, 09.09.2026). `InsertedBy`=0, giren belli değil.
  Ekranda seçilebilen kod 16. `ProcessItems`: 9 satır, 4 operasyon, hepsi `C` kodu.

## Açık kalanlar / sonraki adım
- Kapsam onayı (önceki maildeki B ve D) ve 8 sorunun cevabı bekleniyor; onaydan önce geliştirmeye başlanmayacak.
- `Yeni Sip List.xlsm` istendi.
- Program 84 ve 85. satırların karşılığını Excel'le karşılaştırırken kayma hesaba katılmalı.
