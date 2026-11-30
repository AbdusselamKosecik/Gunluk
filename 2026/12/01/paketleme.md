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

### 3. Uygulama (plan yürütme, main üzerinde)
- **T1** `6c030bd` — `TekTekAyari` (PaketAyar.cs): UZM_Ayar TekTekOkuma / OgrenmeSayisi 3 / ToleransYuzde 30 / ToleransGram 20 / BeklemeSn 5; yoksa `Kapali`. Test `TekTek_ayari_UZM_Ayar_dan_okunur_yoksa_kapali` (DbFact, ROLLBACK).
- **T2** `2079145` — `Ekranlar/Veri/AgirlikDenetimi.cs` (saf): beden başına parça ağırlığı öğrenme (ilk 3 tek parçalık artışın ortancası), uyarı türleri, `Aciklama` (≤50).
- **T3** `18c7b08` — `KoliDeposu.KapatAsync(..., uyarilar)` → `Erp_Box.Explanation`.
- **T4** `20e641b` — ekran: TekTek'te adet sorulmaz (`OkutIsleAsync`), terazi sürekli (`TartiBaslat` YenileAsync'ten), `Okutuldu` PaketleAsync sonrası, uyarı şeridi + "Doğru" (`UyariSatiri.cs`, `KoliOkutmaView.axaml`), metinler TR/EN/AR.
- **Gözden geçirme (opus) → `bfca3f0`:** C1 önce koy/sonra okut yanlış uyarı, C2 kapanan koli terazideyken taban, I1 Sil/tek tek koyma sıraları, I2 toplam kontrolü parça uyarısını yutuyordu, I3 düşen terazi dinleyicisi, I4 uzun açıklama. Çözüm: tam tutan değişim hemen kabul, tutmayan → `BeklemeSn` sessizlik sonrası karar; okutmasız kolide taban kayar; toplam kontrolü yalnız açık uyarıyı kapatır; yeni tür `Cikarilmadi`; açıklamada uyarı kısmı korunur. Her bulgu için kırmızı→yeşil test.
- **Sonuç:** `MODFEX_DB_TEST=1 dotnet test Paketleme.Tests` → 263/263; Desktop + Android Release 0 hata.
- **Ertelenen küçükler:** terazi çözünürlüğü 10 g; çalışırken TekTek 1→0 dinleyiciyi açık bırakır; her terazi satırında ekran yenileme; ayar değişince eski uyarı satırları.

## Açık kalanlar
- Elle deneme yapılmadı (terazili masaüstü + test şirketinde `UZM_Ayar` TekTekOkuma=1). Kullanıcı deneyecek.
- Canlıda `Erp_Box.Explanation` uzunluğu (50) doğrulanmadı (DB testleri yazıp okudu: kapatma testi geçti).
