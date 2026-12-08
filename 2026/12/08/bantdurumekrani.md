# bantdurumekrani — 2026-12-08

## Bağlam
kontrolpanosu "sekme içerikleri" planının Task 7'si. Task 6'da canlı SentezCore'a
`dbo.UZM_ProductLines.SaatlikHedef decimal(9,2) NULL` eklendi (Id 1..9 = BANT01..BANT09, hepsi NULL).
Hedef: TV panosu bant hedefini bu sütundan okusun, tabletten girilebilsin. Başlangıç HEAD `ef1b904`.

## Yapılanlar

### 1. Bant hedefi sütundan + tabletten hedef girişi
- **Neden:** Hedef şimdiye kadar `UZM_Ayar.BantSaatlikHedef[.N]` anahtarındaydı, ekrandan girilemiyordu.
  Bantlar `Verim` sayacı (kontrolpanosu) da bu sütunu kullanacak.
- **Ne yapıldı:**
  - `TvHesap.SaatlikHedef(bantHedefi, ayar, bant)`: önce sütun (> 0), yoksa eski ayar anahtarları.
  - `TvHesap.HedefGirdisi(metin)`: boş → (true,null) = hedefi sil; `80,5`/`80.5` → 80.5; 0/negatif/sayı değil/9.999.999,99 üstü → (false,null).
  - `TvVeriKaynagi.HedefSql = "SELECT Id, SaatlikHedef FROM dbo.UZM_ProductLines WITH (NOLOCK)"`, okuma batch'ine AyarSql'den sonra eklendi; `TvPanoVerisi.BantHedefleri`.
  - `ITvVeriKaynagi.HedefYazAsync(bant, hedef, kullanici)`: eski değeri oku → `UPDATE dbo.UZM_ProductLines SET SaatlikHedef = @h WHERE Id = @bant` (1 satır değilse hata) → `Gunluk.Yaz("Bant hedefi değişti: bant N, eski → yeni /saat, kullanıcı X")`.
  - `SentezGiris.KullaniciDogrulaAsync(kod, sifre)`: oturum açmadan doğrulama (GirisYapAsync aynı yolu kullanıyor).
  - Yeni `HedefGirisViewModel` + `HedefGirisView`: Sentez kullanıcı + şifre (rol şartı yok, 5 dk hatırlanır: `HedefGirisOturumu`), sonra UZM_ProductLines'taki her bant için büyük sayısal kutu (mevcut değerle dolu, `TextInputOptions.ContentType="Number"`), Kaydet yalnız değişenleri yazar, geçersiz varsa hiçbir şey yazılmaz.
  - TV başlığına "Hedef" düğmesi (⚙ yanında); kaydedince panoya dönüp toast + anında yenileme.
  - Metinler TR/EN/AR (`UygulamaMetinleri.cs`, Hedef* anahtarları).
- **Dokunulan dosyalar:** `BantDurumEkrani/Ekranlar/Veri/TvHesap.cs`, `Ekranlar/Veri/TvVeriKaynagi.cs`, `Ekranlar/TvPanoViewModel.cs`, `Ekranlar/TvPanoView.axaml`, `Ekranlar/UygulamaMetinleri.cs`, `Ortak/Veri/SentezGiris.cs`, yeni `Ekranlar/HedefGirisViewModel.cs`, `Ekranlar/HedefGirisView.axaml(.cs)`; testler `BantDurumEkrani.Tests/TvHesapTestleri.cs`, `TvVeriKaynagiTestleri.cs`, `EkranGoruntusuTestleri.cs`, yeni `HedefGirisTestleri.cs`.
- **Komutlar:**
  ```bash
  dotnet test BantDurumEkrani.Tests                                   # 16 geçti, 3 DB testi atlandı
  MODFEX_DB_TEST=1 MODFEX_TEST_CIKTI=<klasör> dotnet test BantDurumEkrani.Tests   # 19/19 (canlıya salt-okuma + PNG)
  dotnet build BantDurumEkrani.Desktop ; dotnet build BantDurumEkrani.Android
  ```
- **Sonuç / doğrulama:** 19/19 test; ekran görüntüleri (pano başlığında Hedef düğmesi, giriş ve form ekranı) gözle kontrol edildi.
  Canlıya YAZILMADI (kural). Salt-okuma kontrol: `uzman` login'inin UZM_ProductLines üzerinde UPDATE yetkisi var (HAS_PERMS_BY_NAME = 1), tetikleyici yok.
- **Commit:** `a2c5c57` — Bant hedefi: UZM_ProductLines.SaatlikHedef; tabletten hedef girişi

## Kararlar
- Giriş: herhangi geçerli Sentez kullanıcısı, rol şartı yok; 5 dk (girişten itibaren, kaymasız) hatırlanır.
- Formdaki bant listesi brief'teki "1–8" yerine tablodan gelir (canlıda 9 bant).
- Yayın (dagitim/APK + Desktop) yapılmadı; controller yapacak.

## Açık kalanlar / sonraki adım
- Tablette canlı deneme (kullanıcı): Hedef → giriş → bant 2'ye 80 → Kaydet → kartta anlık hedef.
- Yeni APK / Desktop yayını.

### 2. Review düzeltmeleri
- **Neden:** Görev incelemesi: açık form süresiz kalıyordu; 0,001 gibi girdiler sunucuda 0,00'a yuvarlanabiliyordu.
- **Ne yapıldı:**
  - `HedefGirisViewModel.Kaydet` başında `HedefGirisOturumu.Gecerli(now)`: süre dolmuşsa yazmaz, giriş panelini geri açar (girilen değerler korunur), `HedefGirisSuresiDoldu` uyarısı (TR/EN/AR).
  - `TvHesap.HedefGirdisi`: 2'den fazla ondalık geçersiz.
  - Canlı salt-okuma: `UZM_Ayar`'da `BantSaatlikHedef%` satırı **yok** → "boş = hedef silinir" ipucu doğru, değiştirilmedi.
- **Komut:** `MODFEX_DB_TEST=1 dotnet test BantDurumEkrani.Tests` → 20/20.
- **Commit:** `66433e8` — Hedef girişi: açık formda giriş süresi dolunca yeniden giriş; 2'den fazla ondalık reddedilir
