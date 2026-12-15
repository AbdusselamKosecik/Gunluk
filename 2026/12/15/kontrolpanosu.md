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

### 2. Canlı kurulum ve ilk bulgular
- Kurulum ayrıntısı `ik.md` madde 2. f2 canlıda zaman aşımına düştü; bağlı fişler önce #bagli'da toplanıyor: 4,5 sn, 19 satır.
- Son 60 gün: tip 121 faturanın 18.261 / 94.888'i, tip 2'nin 783 / 6.795'i muhasebe fişsiz; 7xx gider satırlarının 840 / 840'ında masraf yeri boş (masraf yeri kullanılmıyor olabilir). f1, f4, d1 500 satır sınırına dayanıyor.
- **Commit:** `2076691`
