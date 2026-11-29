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
