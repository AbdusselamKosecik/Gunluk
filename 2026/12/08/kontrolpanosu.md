# kontrolpanosu — 2026-12-08

## Task 4: API ve ekran (sekme içerikleri)
- **Neden:** sayaç/liste kontrolleri, etiketler, notlar ve ek sütunlar ekranda görünmeliydi; bölüm bazlı ana sayfa.
- **Ne yapıldı:** `PanoJson.cs` (bolumler+sekmeAd, KontrolJson: tur/not/ozet/ayrinti/ekSutunlar/ek, etiket yoksa sütun adı), `app.js` (9 kart nötr renk, bölüm tablosu `#sekme/<kod>/<kontrol>`, sayaç kartları + ayrıntı tablosu, ek sütunlar, CSV BOM+`;`), `site.css`, testler `PanoJsonTestleri`.
- **Komutlar:** `dotnet test tests/KontrolPanosu.Tests` (RED: 4 yeni test düştü; GREEN 51/51).
- **Sonuç:** giriş yapılamadığı için tarayıcı doğrulaması yok, yalnız `node --check` ve /api/saglik.
- **Commit:** `b6033de` — Ekran: sayaç kartları, ayrıntı tablosu, ek sütunlar, bölüm bazlı ana sayfa
