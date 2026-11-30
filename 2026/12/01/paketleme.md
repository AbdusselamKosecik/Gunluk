# paketleme — 2026-12-01

## Bağlam
Kullanıcı (30.11 23:43): "Paketlemeye parametrik tek tek okuma, teraziden sürekli veri çekip farklılıkları uyarma. Parametre pasifse şimdiki gibi, aktifse tek tek ve ağırlık kontrolü."

## Yapılanlar

### 1. Tasarım (brainstorming)
- **Kararlar (kullanıcı):** beklenen ağırlık = koli içinde öğrenme (seçenek 2, stok kartı değil); fark çıkınca "uyar", düzeltilmezse koli (box) açıklamasına ekle.
- **Mevcut durum:** `TartiOkuyucu` (seri port, 9600 8N1, iki satır biçimi) + `KararliAgirlik` (5 okuma, 0,02 kg, ≥0,2 kg) var; terazi yalnız koli kapatmada dinleniyor. Android'de terazi yok.
- **Spec:** `docs/superpowers/specs/2026-12-01-tek-tek-okuma-agirlik-design.md` — commit `2ed3fbb`.

### 2. Plan
- `docs/superpowers/plans/2026-12-01-tek-tek-okuma-agirlik.md`: T1 `TekTekAyari` (UZM_Ayar: TekTekOkuma, OgrenmeSayisi 3, ToleransYuzde 30, ToleransGram 20, BeklemeSn 5), T2 saf `AgirlikDenetimi` (öğrenme/uyarı/kapanma/açıklama, 11 test), T3 `KapatAsync(..., uyarilar)` → `Erp_Box.Explanation`, T4 ekran.
- **Plan kararları:** okutmadan sonra ağırlık değişmediyse 5 sn beklenir (parça konma gecikmesi); ilk kararlı ağırlık taban; `Erp_Box.Explanation` nvarchar(50) (sentezservis'te belgeli) → kısa biçim `AGR 75B+1 14:32; 80B yok 14:35`, 50'de kırpılır.
- **Not:** Canlı DB'ye 00:00 civarı bağlanılamadı (SQL Error 53); kolon uzunluğu sentezservis kodundaki belgeden alındı, uygulamada doğrulanacak.

## Açık kalanlar
- Kullanıcı planı onaylayacak + yürütme yöntemi seçecek.
