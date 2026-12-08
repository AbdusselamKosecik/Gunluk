# timecraft — 2026-12-09

## Bağlam
Kullanıcıdan 3 madde: (1) Senteze etüt gönderilince SMV 2 haneye yuvarlanıyor, yuvarlamadan aktarılmalı;
(2) tablet internetsizken etüt ve videolar kaybolmasın, offline arşiv + bağlantı gelince otomatik aktarım;
(3) tablet video ekranındaki silme/kapatma (×) için "Emin misiniz?" onayı.

## Yapılanlar

### 1. Sentez'e SMV yuvarlanmadan yazılıyor
- **Neden:** Sentez kolonu `Erp_InventoryWorkStudy.StandartTime1/StandartTimeActual` = `decimal(28,8)`, yerel `SmvMinutes` = `decimal(18,8)`;
  ama `EtutSentezSync.WriteSmvAsync` `ExecuteSqlAsync($"...{smvMinutes}...")` kullanıyordu. EF Core interpolasyonlu decimal'ı
  varsayılan `decimal(18,2)` tip eşlemesiyle parametreye çevirir → SQL Server 2 haneye yuvarlar (1,23456 → 1,23).
- **Ne yapıldı:** `EtutSentezSync.SmvParameter(name, value)` → `SqlParameter(SqlDbType.Decimal){Precision=28, Scale=8}`.
  UPDATE'te iki ayrı parametre (`@smv1`, `@smvActual`) — aynı SqlParameter örneği bir komuta iki kez eklenemez.
- **Dokunulan dosyalar:** `Etut/Services/EtutSentezSync.cs`, `tests/TimeCraft.Tests/EtutSentezSyncTests.cs` (yeni)
- **Komutlar:** `dotnet test tests/TimeCraft.Tests` → 62/62 (önce yeni test kırmızıydı: SmvParameter yok)
- **Not:** Gerçek SQL Server'a yazma testi yapılmadı; canlıda bir onayla Sentez'deki değerin 8 haneye kadar geldiği kontrol edilmeli.

### 2. Tablet video: veri kaybına karşı onay
- **Neden:** Kayıtlı videonun "Sil"inde onay zaten vardı. Onaysız kayıp noktaları: bekleyen listede "Çıkar", "Vazgeç"
  (kamerayla çekilen dosyayı diskten siliyordu) ve kamera uygulamasında × ile çıkınca dolu kayıt dosyasının sessizce silinmesi.
- **Ne yapıldı:** `VideoTab` içinde `VideoConfirm` durumu + tek `AlertDialog`. Dışarı dokunma/geri = "Hayır" (veri korunur).
  Kamera iptal döndü ama dosya > 0 byte ise "Çekilen video silinsin mi? / Hayır, videoyu tut" — Hayır'da video bekleyen listeye alınır.
- **Dokunulan dosyalar:** `android/app/src/main/java/com/timecraft/etutvision/ui/editor/MediaTabs.kt`
- **Komutlar:**
  ```bash
  cd android && JAVA_HOME="/c/Program Files/Android/openjdk/jdk-21.0.8" ./gradlew :app:testDebugUnitTest :app:assembleDebug
  ```
- **Sonuç:** derleme + birim testleri geçti; emülatörde elle denenmedi.
- **Commit:** `81fa312` — Etut: Sentez'e SMV yuvarlanmadan yazilsin..., tablette video kaybina karsi 'Emin misiniz?' onaylari

## Kararlar
- Onay pencerelerinde güvenli varsayılan "Hayır".

## Açık kalanlar / sonraki adım
- Madde 2 (offline arşiv + otomatik aktarım) tasarım kararları kullanıcıya soruldu; henüz kod yok.
- Yeni IIS paketi + APK sahaya kurulmadı.
