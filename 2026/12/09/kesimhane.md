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
