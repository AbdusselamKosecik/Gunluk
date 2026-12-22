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

## Kararlar
- Ad benzerliği: NFC + İ/I/ı/i tek harf sayılır + invariant küçük harf (SQLite NOCASE yalnız ASCII; makine kültüründen bağımsız).
- `GetOrCreate` arşivdeki müşteri/projeyi arşivden çıkarır (yoksa "oluştur ve başlat" hata verirdi).
- Açık kayıt çakışmasıyla yeniden açma `InvalidOperationException`, geçersiz zaman `ArgumentException`.
- `Shutdown` iki kez çağrılırsa "Devam et" listesi silinmez.

## Açık kalanlar / sonraki adım
- Görev 2: WinForms uygulaması (kutu, seçici, yönetim, döküm, tepsi, `install.ps1`).
- Uygulama açılışta `RecoverAfterRestart()`'ı ilk `Heartbeat()`'ten önce çağırmalı; döküm/yönetim değişiklikleri
  `Tracker.Changed` tetiklemez, kutu ayrıca yenilenmeli.
