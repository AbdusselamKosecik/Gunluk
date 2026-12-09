
### Vardiya dönemleri: son inceleme düzeltmeleri
- **Bulgular ve kararlar:**
  - I1/I2: GUNDUZ eski kural 60 dk mola düşüyordu (canlı `Vardiya.MolaDk = 60`), dönemle 45 dk → tam gün 490 → 505 dk. Telafi izni dakikası her okunuşta dönemden hesaplandığı için kilitli ayların telafi bakiyeleri de değişti. **Kullanıcı kararı: her yerde yeni kural** (kod değişmedi). Kilitsiz ayların (Aralık dahil) puantajı İK'dan yeniden hesaplatılmalı — kayıtlı satırlar eski kuralla.
  - I3: tüm GUNDUZ dönemleri silinirse açılışta tohum yeniden ekleniyordu → `dbo.Ayar 'Tohum020VardiyaDonem'` işaretiyle yalnız bir kez (işaret yok + dönem yok → tohum + işaret; dönem var → yalnız işaret). Tek işlem, XACT_ABORT.
  - I4: dönemi olan vardiyada Vardiya sekmesindeki Başlangıç/Bitiş/MolaDk etkisizdi → formda salt-okunur + bilgi notu (TR/EN/AR), sunucu değişikliği `IsKuraliHatasi` ile reddeder (`VardiyaSaatleriDegisti`).
  - I5: molasız dönem İK ekranında net 550, puantajda −60 → `MolaliMi => Molalar is not null`: dönem uygulandıysa boş mola listesi = mola yok.
- **Dokunulan dosyalar:** `db/tablolar/020_vardiya_donem.sql`, `src/IKManager/Api/TanimUclari.cs`, `src/IKManager/Hesap/PuantajMotoru.cs`, `src/IKManager/wwwroot/js/tanimlar.js`, `tests/IKManager.Tests/HesapTests.cs`
- **Doğrulama:** `dotnet test` 152/152; tohum bloğu canlıda `BEGIN TRAN … ROLLBACK` içinde denendi (yalnız işaret eklendi, dönem eklenmedi). Yayın sonrası canlı: işaret 1, dönem 1, mola 2.
- **Yayın:** `deploy\guncelle.ps1`; önceki sürüm `C:\Server\_yedek\IKManager-20261210-0013`; TAMAM.
- **Commit:** `a5f62ad`

## Açık kalanlar
- Kilitsiz ayların puantajını yeniden hesaplat (İK ekranından).
- Küçük inceleme notları: `kontrolpanosu/.superpowers/sdd/2026-12-09-vardiya-donem-gunluk-hedef/final-review.md` (olmayan VardiyaId → 500, bordro kilidi yalnız başlangıç ayı, denetim metninde molalar yok).
