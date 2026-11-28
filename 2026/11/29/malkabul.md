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
