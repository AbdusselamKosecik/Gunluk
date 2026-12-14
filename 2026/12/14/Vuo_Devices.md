# Vuo_Devices — 2026-12-14

## Bağlam
Servis cihazlardan veri alıp VERI-OK dönüyordu (v0.1.0). Kullanıcı istedi: cihaz başına SQLite ve thread, her paketin
kaydı, 5 dakikada bir ana tablolarda toplama (detay, saatlik, günlük, haftalık, aylık), SaaS ERP'ye API key ile bağlantı,
bant bazlı MQTT yayını (Bant Kontrol verisi, cihaz ID'siyle).

## Yapılanlar

### 1. Keşif
- **Bant Kontrol alanları:** `techioMES/sql/2026-12-09-techioMES/08_GetCurrentDeviceList_kodlar.sql`.
- **ERP'de hazır:** `X-Api-Key` (`ApiKeyAuthMiddleware`), gömülü MQTT broker (`VuoApp.Infrastructure.Common/Mqtt`, 1883).
- **ERP'de eksik:** sayaç cihazı/MAC, personel kartı, demet; `ProductionLine` API'si ve makine bağı. Broker'da tenant ayrımı yok.
- **Cihaz davranışı** (TechtsioService `WifiServer`, `Uts23Service`): sağlama = `SND=` dahil gövdenin ASCII toplamının rakamları
  toplamı; uymayan paket atılıyor. Cevabı geç alan cihaz paketi tekrar gönderiyor (günlük 2026-08-31 localserver).
- **SQLite derleme denemesi:** `rusqlite` + `bundled`, `gcc.exe` yok diye derlenmedi. WinLibs (winget) gerekecek; kurulmadı.

### 2. Servis tasarımı (taslak)
- **Dosya:** `docs/superpowers/specs/2026-12-14-cihaz-kayit-ve-toplama-design.md`
- Bağımsız bir ajan inceledi; 5 bulgusu (sağlama doğrulaması, sıfırlama/geç paket ayrımı, duruşun bitişi, ilk paket, bozuk
  dosyadan kurtulma) belgeye işlendi.
- **Commit:** `82a090c` ve ardından gelen düzeltme commit'i. Kod yazılmadı.

## Kararlar (kullanıcı)
- Cihaz, kart ve bant tanımları ERP'de duracak; servis çekip saklayacak.
- Ana tablolar serviste (`ana.db`), ERP'ye kopya gidecek.
- Sıra: 1) servis, 2) ERP tanımları ve bağlantı (kurul), 3) MQTT.

## Açık kalanlar / sonraki adım
- Kullanıcının tasarımı onaylaması, ardından uygulama planı.
- Gerçek cihazdan `/logs` örneği.
- MQTT'den önce broker'da tenant ayrımı.
