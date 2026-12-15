# kontrolpanosu (Modasima) — 2026-12-15

## Bağlam
Modfex kontrol panosunun Modasima uyarlaması (İK'dan sonra ikinci adım).

## Yapılanlar

### 1. Pano ve 22 kontrol
- **Neden:** Hangi bölümde bekleyen iş var, tek ekranda görülsün.
- **Ne yapıldı:** Kod `git archive` ile Modfex deposundan alındı (.env alınmadı). Tek SQL sunucusu yerine veritabanı başına bağlantı: `SENTEZ_`, `IK_`, `PDKS_`, `SENTEZSERVIS_BAGLANTI`. Sekmeler: İK, Finans, E-ticaret, Satınalma, Depo, Bilgi İşlem. Port 8098, yalnız Sentez rolü 01.
- **Dokunulan dosyalar:** `X:\Gitlab\Modasima\kontrolpanosu`
- **Komutlar:** `dotnet test` · `KontrolPanosu.exe --deneme` · `deploy\yayinla.ps1`
- **Sonuç / doğrulama:** 57 test; 22 kontrol sahte verilerde beklenen sayıları verdi; rolü olmayan kullanıcı giremedi.
- **Commit:** `6590c64`

## Açık kalanlar / sonraki adım
- Finans, e-ticaret, satınalma sorguları Modasima'nın canlı Sentez'inde denenmedi: önce `--deneme`.
- Salt okunur SQL kullanıcıları açılmalı, `.env` doldurulmalı.
