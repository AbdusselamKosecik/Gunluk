# kesimhane — 2026-12-09

## Bağlam
Kullanıcı kesimhane masaüstü paketini USB'ye istedi. Kod değişikliği yok, HEAD `30147ff`.

## Yapılanlar

### 1. Windows paketi ve USB kopyası
- **Neden:** Kesimhane PC'sine elle kurulum.
- **Komutlar:**
  ```powershell
  cd X:\Gitlab\modfex-apparel\kesimhane
  $d="kesimhane-masaustu-2026-12-09"
  dotnet publish Kesimhane.Desktop -c Release -r win-x64 --self-contained -o "dagitim\$d"
  Compress-Archive -Path "dagitim\$d\*" -DestinationPath "dagitim\$d.zip" -Force
  Copy-Item "dagitim\$d.zip" E:\
  robocopy "dagitim\$d" "E:\$d" /E
  ```
- **Sonuç / doğrulama:** exe açıldı, başlık "Modfex — Kesimhane". Zip 80 MB. USB (E:, etiket ESD-ISO) üstünde klasör ve zip var, 272/272 dosya.
- Program `Kesimhane.Desktop.exe`; ayarlar `%LOCALAPPDATA%\Modfex\kesimhane\ayarlar.json` (ilk açılışta bağlantı girilir).

## Açık kalanlar
- Kesimhane PC'sine kurulum kullanıcıda.

### 2. Telegram kesim onayı zaman aşımı
- **Belirti:** Kesim onaya gönderilince "timeout".
- **Sebep:** `SentezCore.UZM_Ayar` (CompanyId 2, RecId 1229) `OnayMerkeziAdres` = `http://192.168.0.2:8087`. Sunucu 10.250.1.1'e taşındığından eski IP yanıt vermiyor; istemci 15 sn sonra düşüyor (`OnayMerkeziIstemcisi`, `HttpClient.Timeout`).
- **Doğrulama:** `GET http://10.250.1.1:8087/api/surum` → 200; eski IP → timeout. Mevcut anahtarla `GET /api/olay/0` yeni adreste → 404 (anahtar kabul, 401 değil).
- **Düzeltme (canlı DB, tek satır):**
  ```sql
  UPDATE UZM_Ayar SET Deger='http://10.250.1.1:8087', UpdatedAt=GETDATE()
  WHERE RecId=1229 AND Deger='http://192.168.0.2:8087';
  ```
  Aynı ayar uygulamada Telegram ayarları ekranından da değiştirilebilir. UZM_Ayar'da 192.168.0.2 geçen başka değer kalmadı.
- Kod değişikliği yok.
