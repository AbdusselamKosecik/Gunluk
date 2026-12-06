# IKManager — 2026-12-06

## Bağlam
Kullanıcı iki yeni proje istedi: (1) şoförler için Android PDKS + konum takibi, günlük harita; (2) güvenlik giriş kaydı (misafir/çalışan, içeriye bildirim). Sorulara girmeden "devam et" dedi; önce 1. proje yapıldı.

## Yapılanlar

### 1. Şoför takibi — sunucu (IKManager)
- **Neden:** Kart okuyucudan geçemeyen şoförlerin mesai başla/bitir'i puantaja girsin; mesai boyunca konum günlük haritada görülsün.
- **Karar:** Ayrı proje değil, IKManager'a eklendi: personel, puantaj, Leaflet ve dış adres (mf-ik.uzmanadres.com) orada. Tasarım: `docs/superpowers/specs/2026-12-06-sofor-takip-design.md`.
- **Ne yapıldı:**
  - `db/tablolar/010_sofor_takip.sql`: SoforErisim (kod/cihaz anahtarı SHA-256 özeti), SoforMesai (tek açık mesai unique index), SoforKonum ((PersonelId, Zaman) IGNORE_DUP_KEY); Ayar SoforKonumAraligiDk=5.
  - `Hesap/SoforHesap.cs`: kod/anahtar üretimi, özet, epoch→yerel saat, haversine km (doğruluk >100 m atlanır), puantaj okumaları.
  - `Api/SoforUclari.cs`:
    - `/api/mobil/*` (Bearer cihaz anahtarı; etkinleştirme sicil+6 haneli kod, 24 saat geçerli, 15 dk'da 5 hatalı deneme sınırı).
    - Saat penceresi +10 dk / −3 gün; konumlar yalnız mesai içinde ±5 dk.
    - `/api/sofor/*` İK uçları: liste, kod üret, kapat, gün, mesaiyi İK kapatır.
  - `Is/PuantajIsi.cs`: SoforMesai başlangıç/bitişi BioTime okumalarına eklenir.
  - `Oturum.cs`: YetkisizCihaz → 401.
  - `wwwroot/js/sofor.js` + css: "Şoför takibi" sayfası. Tarih + şoför seçimi, mesai listesi (süre/km/nokta), harita (çizgi, 🟢/🔴, nokta ipucu), şoför/cihaz tablosu, kod penceresi, unutulan mesaiyi kapatma.
- **Doğrulama:**
  - 84/84 test geçti.
  - Yerelde dev sunucu (canlı IKManager DB) ile uçtan uca curl: yanlış kod 400, yanlış anahtar 401, başla/konum/bitir/tekrar bitir, ileri saat reddi, km 9.7, ekran ekran görüntüsüyle kontrol edildi.
  - Test satırları silindi (commit ile; q.py autocommit değil, dikkat).
  - Tablolar canlı IKManager DB'de oluştu (açılış betiği).
- **Commit:** `7ab32f7`.

### 2. Şoför takibi — Android uygulaması
- `mobil/SoforTakip.Android` (.NET for Android, Avalonia yok, minSdk 26, RootNamespace SoforTakip — yoksa `Android.*` ad alanı çakışır).
- Depo (SharedPreferences + kuyruk.jsonl), Sunucu (HttpClient), KonumServisi (foreground service type=location, GPS+ağ, aralığın %80'i, dakikalık gönderim, wake lock), MainActivity (etkinleştirme / büyük Başla-Bitir, durum eşitleme, pil optimizasyonu muafiyeti), TR/EN/AR.
- Derleme: `dotnet build -c Release` → `bin/Release/net10.0-android/com.modfex.sofortakip-Signed.apk` (13 MB, debug imzalı).
- IK sitesi `/indir/modfex-sofor.apk` sunar (.apk MIME eşlemesi; APK git'e girmez, `wwwroot/indir`'e kopyalanır).
- **Commit:** `d1d51c7`.

## Açık kalanlar
- Canlıya yayın (IKManager servis güncelleme + APK'nın sunucuda wwwroot/indir'e konması) kullanıcı onayı bekliyor.
- Gerçek telefonda deneme yapılmadı (adb cihazı yok).
- 2. proje (güvenlik giriş kaydı) tasarımı başlamadı.
