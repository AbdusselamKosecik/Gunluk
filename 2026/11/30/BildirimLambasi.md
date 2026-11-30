# BildirimLambasi — 2026-11-30

## Bağlam
Yeni proje. Hedef: Windows'ta 9998 portunu dinleyen, ekranda her zaman üstte duran küçük bir
"lamba". Bildirim gelince yanıp sönsün, başlığı göstersin, tıklayınca sönsün, sürüklenebilsin.
Çalışma sırasında ek istekler geldi: JSON ile bildirim, sessize alma, aktif/pasif yapılabilen
Pomodoro sayacı.

Repo: <https://github.com/AbdusselamKosecik/BildirimLambasi> (private) — yerel: `X:\GitHub\Abdusselam\BildirimLambasi`

## Yapılanlar

### 1. Proje iskeleti (.NET 10 WinForms)
- **Neden:** Tek exe, ek bağımlılık yok; top-most/borderless pencere ve tepsi simgesi WinForms'ta kolay.
- **Ne yapıldı:** `net10.0-windows`, `UseWindowsForms`, `ApplicationHighDpiMode=PerMonitorV2`, Nullable açık.
- **Dokunulan dosyalar:** `BildirimLambasi.csproj`, `.gitignore` (bin/ obj/ publish/ .vs/ *.user)

### 2. Sunucu — `NotificationServer.cs`
- **Neden:** `HttpListener` tüm arayüzlerde (`http://+:9998/`) dinlemek için yönetici/`netsh http add urlacl` ister.
  `TcpListener(IPAddress.Any, 9998)` istemez ve HTTP olmayan düz TCP metnini de alabilir.
- **Ne yapıldı:** Accept döngüsü; her istemci için 5 sn zaman aşımı, en fazla 64 KB okuma.
  HTTP ise başlık sonundaki `\r\n\r\n` + `Content-Length` kadar okur; düz TCP ise bağlantı kapanana kadar.
  Yanıt: `200 ok`, başlık yoksa `400` + kullanım metni, `OPTIONS` → `204`, CORS `*`.
  Olay: `NotificationReceived(string title, bool? sound)`.

### 3. Ayrıştırıcı — `RequestParser.cs`
- **Sıra:** sorgu dizesi (`?title=`) → JSON (`{"title":..,"sound":false}`) → form (`title=..`) → düz metin.
- Başlık anahtarları: `title, baslik, başlık, message, text`. Ses: `sound, ses` (true/false, 1/0, evet/hayır).
- Başlık tek satıra indirilir, 300 karakterle sınırlanır.
- **Hata/ders:** PowerShell `Invoke-WebRequest -Body "metin"` Content-Type'ı varsayılan
  `application/x-www-form-urlencoded` gönderiyor → form'da `title` yok diye 400 dönüyordu.
  Düzeltme: form'da anahtar yoksa gövdeyi URL-decode edip düz metin say.

### 4. Lamba penceresi — `LampForm.cs`
- Borderless, `TopMost`, `ShowInTaskbar=false`, `WS_EX_TOOLWINDOW` (Alt+Tab'da görünmez), `ShowWithoutActivation` (odak çalmaz).
- Konum "lamba merkezi" (ekran koordinatı) olarak tutulur; lamba ekranın sağ yarısındaysa başlık sola açılır.
  Şekil: hap biçimli `Region` (GraphicsPath yuvarlak dikdörtgen).
- Fare: sürükleme eşiği `SystemInformation.DragSize`; eşiği geçmezse tıklama sayılır.
  Tık: bildirim varsa söndür; yoksa ve Pomodoro aktifse başlat/duraklat. Sürükleme bitince konum kaydedilir.
- Renkler: yeşil = dinliyor, kırmızı yanıp sönen (500 ms) = bildirim, turuncu = Pomodoro çalışma,
  camgöbeği = mola, lamba üstünde çapraz çizgi = sessiz. Birikmiş bildirim: son başlık + `(+N)`.
- Ses: `Settings.SoundFile` (.wav) varsa `SoundPlayer`, yoksa `SystemSounds.Exclamation`.

### 5. Pomodoro — `PomodoroTimer.cs`
- UI'dan bağımsız. Kalan süreyi saymak yerine **bitiş anını** (`DateTime.UtcNow + Remaining`) tutar → timer kayması/uyku sayacı bozmaz.
- 25/5/15 dk, her 4 çalışmada uzun mola (ayarlanabilir). Aşama bitince `PhaseCompleted` → lamba bildirim gibi yanar.
- `Skip()` atlanan çalışmayı saymaz. `PomodoroAutoStart=false` iken sonraki aşama lambaya tıklayınca başlar.

### 6. Program/menü — `Program.cs`, `Settings.cs`
- Tek örnek: `Mutex(@"Local\BildirimLambasi")`. Port açılamazsa MessageBox ile çıkar.
- Sunucu olayı `form.BeginInvoke` ile UI iş parçacığına aktarılır.
- Menü (lamba sağ tık + tepsi aynı `ContextMenuStrip`): Test, Söndür, Sessiz, Pomodoro ▸ (Aktif, Başlat/Duraklat,
  Sonraki aşama, Sıfırla, Otomatik başlat), Konumu sıfırla, Windows ile başlat (`HKCU\...\Run`), Ayar dosyasını aç, Çıkış.
- Ayarlar: `%APPDATA%\BildirimLambasi\settings.json`.
- Tepsi simgesi çalışma anında çiziliyor (`Bitmap.GetHicon` → Clone → `DestroyIcon`).

- **Komutlar:**
  ```powershell
  dotnet build -c Release
  .\bin\Release\net10.0-windows\BildirimLambasi.exe
  Invoke-RestMethod -Method Post -Uri http://localhost:9998/ -ContentType 'application/json' -Body '{"title":"JSON testi"}'
  Invoke-WebRequest -UseBasicParsing "http://localhost:9998/?title=Test&sound=0"
  ```
- **Sonuç / doğrulama:** Build 0 uyarı/0 hata. JSON, sorgu, form, düz metin (PS ve text/plain) → 200;
  boş istek → 400; OPTIONS → 204; ham TCP kabul edildi. Ekran görüntüsünde lamba sağ üstte, başlık sola açılmış hâlde görüldü.
  Not: DPI-unaware PowerShell ile `CopyFromScreen` yanlış bölgeyi yakalıyor → önce `SetProcessDPIAware()`.
- **Commit:** `ef5f26b` — Bildirim Lambasi: 9998 portunu dinleyen top-most bildirim lambasi

### 7. Claude Code hook'ları — lamba Claude'u haber versin
- **Neden:** Claude bitirdiğinde, soru sorduğunda veya izin beklediğinde terminale bakmadan fark etmek.
- **Ne yapıldı:** `claude/lamba-hook.ps1` (repoda, disk uçarsa kaybolmasın). stdin'deki hook JSON'undan
  `cwd` → proje adı. `stop` → `✓ <proje> - Claude bitirdi`; `question` → `tool_input.questions[0].question`;
  `notification` → `message` (`notification_type=idle_prompt` atlanır, Stop zaten bildirdi).
  Lamba kapalıysa sessiz çıkış, her zaman `exit 0`.
- **Global ayar** `C:\Users\abdus\.claude\settings.json` → `hooks`: `Stop`, `Notification`,
  `PreToolUse` (matcher `AskUserQuestion`), hepsi `"async": true, "timeout": 10`, komut:
  `powershell -NoProfile -ExecutionPolicy Bypass -File "X:/GitHub/Abdusselam/BildirimLambasi/claude/lamba-hook.ps1" <olay>`
  (tam JSON README'de).
- **Doğrulama:** Örnek JSON'larla pipe-test (PowerShell ve Git Bash) → exit 0, lambada `✓ BildirimLambasi - Claude bitirdi (+2)` göründü.

### 8. HATA: POST'lar 2 sn zaman aşımına uğruyordu (IPv6)
- **Belirti:** Hook betiği (`-TimeoutSec 2`) sessizce başarısız; GET çalışıyor, POST "operation has timed out".
- **Kök neden:** `localhost` önce `::1`'e çözülüyor; sunucu yalnız `IPAddress.Any` (IPv4) dinliyordu.
  Windows PowerShell 5.1 (HttpWebRequest) IPv6 reddinden sonra IPv4'e ~2 sn'de düşüyor → `127.0.0.1` ile 2 ms, `localhost` ile 2415 ms.
- **Düzeltme:** `TcpListener.Create(port)` (dual-stack, `::` dinler) + hook `http://127.0.0.1:9998/`.
  Sonrası: `localhost` 391 ms (ilk çağrı), hook toplam ~660 ms (çoğu PowerShell açılışı).

### 9. Kurulum / Windows ile başlat / konum
- `install.ps1`: çalışanı kapat → `dotnet publish -c Release -r win-x64 --self-contained false -p:PublishSingleFile=true -o %LOCALAPPDATA%\Programs\BildirimLambasi`
  → `HKCU\Software\Microsoft\Windows\CurrentVersion\Run\BildirimLambasi = "<exe>"` → başlat.
  Neden sabit yol: `bin\Release` her derlemede kilitlenir/değişir, başlangıç kaydı oraya bağlanmamalı.
- Konum zaten sürükleme bitince `settings.json`'a yazılıyordu; ek olarak `OnFormClosing`'de de kaydediliyor.
  Yeniden kurulumdan sonra lamba aynı yerde açıldı (doğrulandı).
- **Commit:** `e5f6ea3` — Claude Code hook'lari, kurulum betigi, IPv6 duzeltmesi

## Kararlar
- Hook'lar `async`: Claude'u bekletmesin. Hook betiği repoda, ayar global (tüm projelerde çalışsın).
- HTTP için `TcpListener` (yönetici izni gerekmesin diye), `IPAddress.Any` (ağdan da bildirim gelebilsin; Firewall sorabilir).
- Repo private açıldı.
- Tık söndürünce başlık gizleniyor, son başlık ipucunda (tooltip) kalıyor.

## Açık kalanlar / sonraki adım
- Pomodoro'yu HTTP/JSON ile kontrol etme (`{"pomodoro":"start"}`) — istenirse.
- Ayar değişince yeniden başlatma gerekiyor (dosya izleme yok).
- Bölge (Region) kenarları kenar yumuşatmasız; daha pürüzsüz görünüm için katmanlı pencere (UpdateLayeredWindow) düşünülebilir.
- Tek dosya publish + kurulum/otomatik başlatma testi yapılmadı.
