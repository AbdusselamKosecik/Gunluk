# muftelif — 2026-12-09

## Bağlam
OrderTakipWeb (IIS 192.168.3.228:88, son kurulum 53cbcc2). Kullanıcı isteği:
"2. kaliteye ürün eklendiğinde Ürün Kurtarma'dan düşecek."

## Yapılanlar

### 1. 2. kaliteye geçen ürün Ürün Kurtarma'dan düşer
- **Neden:** Kurtarma havuzundaki ürün 2. kaliteye (Sentez depo 23 Giyilebilir / 24 Giyilemez, ReceiptType 10)
  girince hem 2. Kalite kartında hem Ürün Kurtarma kartında sayılıyor, Kalan'dan iki kez düşüyordu.
- **Kural:** `Ürün Kurtarma = max(0, havuz bakiyesi (giriş − çıkış) − orderın TÜM 2. kalitesi)`.
  Kalan = kesim − 1.K − 2.K − numune − Ürün Kurtarma (yeni değer).
- **Ne yapıldı:**
  - `KurtarmaHesap.IkinciKaliteDus(havuz, ikinci)` ve `KalandanIkinciDus(satirlar, tumIkinci, aralik)` (Kurtarma.cs).
  - `OrderTakip.KaliteHesapla` kurtarmayı bu kuralla hesaplar.
  - `/api/kurtarma/havuz`: 2.K sütunları seçili tarih aralığından; Kalan'dan düşülen 2.K tarihten bağımsız TÜMÜ
    (tarih seçiliyse Sentez'e ikinci sorgu `IkinciKaliteAsync(nolar, null, null)`). Tarih yokken düşümden sonra 0 kalan order listeden çıkar.
  - `/api/kurtarma/order/{no}`: yanıta `second` ve `remaining` eklendi; ekranda "Havuzda kalan" = remaining,
    2.K > 0 ise "2. kaliteye geçen N adet havuzdan düşüldü" notu (.hint). İstemci çıkış kontrolü remaining'e göre.
  - Sunucu tarafı çıkış kontrolü (depo kilidi) ham bakiyeyle kaldı.
- **Dokunulan dosyalar:** `OrderTakipWeb/api/Kurtarma/Kurtarma.cs`, `api/Takip/OrderTakip.cs`, `api/Program.cs`,
  `api/wwwroot/index.html`, `README.md`, `tests/GenelTakipKabulTests.cs`, `tests/KurtarmaTarihTests.cs`
- **Testler:** 67/67 (K5: 95360 havuz 7 − 2K 1 → kurtarma 6, kalan −6; yeni teori + liste testleri).
- **Kurulum:**
  ```powershell
  .\Deploy-IIS.ps1 -Paket   # OrderTakipWeb-IIS-192.168.3.228-88
  # WinRM: $cred = UserNamePassword.txt'ten (Negotiate kimliksiz hata veriyor: 0x8009030e)
  # yedek C:\Deploy\OrderTakipWeb-yedek-<ts>, app_offline, robocopy /MIR /XD logs /XF appsettings.json appsettings.Development.json app_offline.htm
  ```
- **Sonuç / doğrulama:** DLL 2026-12-09 00:50:58, sayfa 200 ve yeni not metni var.
  Canlı: havuzda 103 order, 42'sinin 2. kalitesi var; toplam havuz kalanı 679 → 406, 31 order 0'a iner
  (örn. 95384 4−4=0, 95389 5−4=1, 95402 6−8=0).
- **Commit:** `889e4ed` — feat(order-takip-web): 2. kaliteye gecen urun Urun Kurtarma'dan duser

## Kararlar
- Orderın tüm 2. kalitesi düşülür (kurtarmadan mı geldiği Sentez'de ayırt edilemiyor); negatif olmaz.

## Açık kalanlar / sonraki adım
- Kullanıcı ekranda doğrulamalı; 2. kalite kurtarmadan bağımsız da girilebiliyorsa kural yeniden konuşulmalı.
