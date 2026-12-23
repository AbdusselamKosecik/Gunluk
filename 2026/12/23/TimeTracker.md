# TimeTracker — 2026-12-23

## Bağlam
Yeni proje: Windows'ta her zaman üstte duran, aynı anda birden fazla işin süresini tutan küçük kutu; yerel SQLite.
Güne yalnızca tasarım ve plan belgeleri commit'li olarak başlandı (`573f0db`). Kök: `X:\GitHub\Abdusselam\TimeTracker`,
tasarım: `docs/superpowers/specs/2026-12-23-timetracker-design.md`.

## Yapılanlar

### Görev 1: Çözüm iskeleti, TimeTracker.Core ve testler
- **Neden:** Arayüz (Görev 2) yalnızca bu kitaplığın genel API'sine dayanacak; kurallar arayüzsüz test edilebilsin.
- **Ne yapıldı:**
  - `Directory.Build.props` (Nullable, ImplicitUsings, TreatWarningsAsErrors, LangVersion latest), `TimeTracker.slnx`
    (SDK 11'de `dotnet sln add` slnx'i boş bıraktı, elle yazıldı).
  - Core (`net10.0`, yalnızca `Microsoft.Data.Sqlite` 11.0.1): `IClock/SystemClock`, `Database` (tek uzun ömürlü
    bağlantı, `user_version=1`, `foreign_keys`, WAL, havuz kapalı), `Catalog`, `Tracker`, `Reports`, `CsvExporter`,
    `SettingsStore`, `DurationFormat`.
  - Tablolar: customers, projects (`name_key` ile benzersizlik), entries, settings; proje başına tek açık kayıt için
    kısmi benzersiz indeks (`WHERE end_utc IS NULL`). Zamanlar `yyyy-MM-ddTHH:mm:ss.fffZ` UTC metni.
  - Testler (`net10.0-windows`, xunit 2.9.3, Test.Sdk 18.13.0, runner 3.1.5): `FakeClock` + geçici dosya DB.
    Önce `NotImplementedException` iskeletiyle kırmızı (54 kaldı, 1 geçti), sonra uygulama.
- **Dokunulan dosyalar:** `Directory.Build.props`, `TimeTracker.slnx`, `README.md`, `src/TimeTracker.Core/*`,
  `tests/TimeTracker.Tests/*`
- **Komutlar:**
  ```bash
  dotnet build -warnaserror
  dotnet test
  ```
- **Sonuç / doğrulama:** 0 uyarı, 55/55 test geçti, atlanan yok; güvenlik açığı olan paket yok; gerçek
  `%APPDATA%\TimeTracker` klasörüne dokunulmadı.
- **Commit:** `1cc7b71` — feat: TimeTracker çekirdek kitaplığı ve testleri

### Görev 2: WinForms uygulaması (`src/TimeTracker.App`), kurulum betiği, README
- **Neden:** Çekirdeğin üstüne asıl ürün: her zaman üstte duran kutu ve çevresindeki pencereler.
- **Ne yapıldı:**
  - Formsuz, testli mantık: `PickerFilter`, `IdleDetector`, `WidgetPlacement`, `DateRangePreset`, `EntryTimes`, `TrayText`,
    `CommandLine`, `AppSession` (Core hizmetleri + "veri değişti" haberi + 30 sn nabız).
  - Pencereler: `WidgetForm` (elle çizilir, `WS_EX_NOACTIVATE`), `ProjectPickerForm`, `ManageForm`, `ReportForm`,
    `EntryEditForm`, `IdlePromptForm` (kipli), `MessageForm`. Ortak görünüm `Theme.cs` ve `Controls.cs`.
  - `AppController`: tepsi, menü (`AppMenu`), tek zamanlayıcı, kapanış. `SingleInstance`: veritabanı başına mutex + olay.
  - `--db <yol>` ve `--render-previews <klasör>`; örnek ekranlar `docs/previews/`.
  - `install.ps1` (`-Uninstall` ile kaldırır). **Çalıştırılmadı.**
  - Core düzeltmeleri (Görev 1 incelemesinden): hata iletilerinden "(Parameter 'x')" kalktı, gelecekteki bitiş reddedilir,
    CSV'de `= + - @` ile başlayan metnin başına `'` gelir, bozuk `last_seen_utc`/devam listesi hata vermez.
- **Dokunulan dosyalar:** `src/TimeTracker.App/*`, `src/TimeTracker.Core/{Catalog,CsvExporter,Database,Names,Reports,Tracker}.cs`,
  `tests/TimeTracker.Tests/*`, `TimeTracker.slnx`, `install.ps1`, `README.md`, `docs/previews/*`
- **Komutlar:**
  ```bash
  dotnet build -warnaserror
  dotnet test
  dotnet run --project src/TimeTracker.App -- --render-previews previews
  dotnet run --project src/TimeTracker.App -- --db <geçici dosya>
  dotnet publish src/TimeTracker.App/TimeTracker.App.csproj -c Release -r win-x64 --self-contained false -p:PublishSingleFile=true -o <geçici klasör>
  ```
- **Sonuç / doğrulama:** Kırmızı 23/82, son durum 88/88 test, atlanan yok, 0 uyarı. Önizlemelere dört tur bakılıp düzeltildi.
  Geçici veritabanıyla gerçek uygulama denendi: çökme sonrası toparlama, "Devam et", ikinci açılış, oturum sonu, bozuk dosya.
  Bu deneme iki hata yakaladı, ikisi de düzeltildi: `SetUnhandledExceptionMode` `SetColorMode`'dan önce çağrılmalı (ikinci
  açılış çöküyordu); oturum sonunda kutu kapanınca `Tracker.Shutdown()` çağrılmıyordu.
- **Commit:** `fd22cec` — feat: TimeTracker uygulaması (kutu, seçici, yönetim, döküm, tepsi, kurulum)

## Kararlar
- Ad benzerliği: NFC + İ/I/ı/i tek harf sayılır + invariant küçük harf (SQLite NOCASE yalnız ASCII; makine kültüründen bağımsız).
- `GetOrCreate` arşivdeki müşteri/projeyi arşivden çıkarır (yoksa "oluştur ve başlat" hata verirdi).
- Açık kayıt çakışmasıyla yeniden açma `InvalidOperationException`, geçersiz zaman `ArgumentException`.
- `Shutdown` iki kez çağrılırsa "Devam et" listesi silinmez.
- Kutunun yeri çapa noktasıyla saklanır: ekranın üst yarısında sol üst, alt yarısında sol alt köşe (satır sayısı değişince kaymaz).
- Kutu 300 px (tasarımda ~280): olağan adlar sığmıyordu. Dar kalınca önce müşteri adı kısalır.
- Önizleme `PrintWindow` ile alınır; `DrawToBitmap` ipucu metinlerini ve üst üste binen denetimleri yanlış çiziyor.
- `DateTimePicker` koyu temaya uymadığı için tarih kutusu ve takvim elle yazıldı.
- Seçiciden yeni iş başlatmak eski "Devam et" önerisini siler.

## Açık kalanlar / sonraki adım
- Kurulum sahibinin kararı: `X:\GitHub\Abdusselam\TimeTracker\install.ps1`.
- Karar bekliyor: kullanıcı uzaktayken Windows kapanırsa kayıt kapanış anına kadar sayılır, soru sorulmaz.
- Gerçek kullanımda bakılacak: boşta kalma ve uyku dönüşü, tepsi, sürükleme, farklı DPI'lı ekranlar, odağın geri dönmesi.
