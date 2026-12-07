# muftelif — 2026-12-07

## Bağlam
Kullanıcı Order Takip Web'de bekleyen isteği sordu. İstek `OrderTakipWeb/New folder/` içindeki iki ekran görüntüsünün ADINDA
("resim isimleri komutlar"): "Bu alana dikim yeri gelsin order uzerindeki.jpeg", "Bu alana Saat gelsin.jpeg" (95944 ekranı).
Günlükte kaydı yoktu → yapılmamıştı.

## Yapılanlar

### 1. Sipariş bilgisinde dikim yeri, hareket detayında saat
- **Neden:** 1) Yükleme tarihinin altına order üzerindeki dikim yeri. 2) Açılan kayıt detayında "Kayıt 3221277" yerine saat.
- **Ne yapıldı:**
  - `OrderKaynak.BaslikSql`: `wo.UD_DikimYeri AS SewingPlace` (SentezPlaning'in hat eşleşmesinde kullandığı alan: Classic, Fashion, Non Denim, Shirt…).
  - `OrderBaslik.SewingPlace`, `OrderYanit.SewingPlace` (kırpılır, boşsa null).
  - `Hareket` record'una `Time` (HH:mm, `StartProductionDate`'ten). `OrderTakip.Saat`: zaman 00:00:00 ise null (tarih-only kayıt).
  - `index.html`: `Dikim yeri: …` satırı; detayda `i.time` varsa saat, yoksa eski `Kayıt <id>`.
  - Demo: 95360 SewingPlace=Classic, `Bol` kayıtlarına 08:00 + k·17 dk.
- **Dokunulan dosyalar:** `OrderTakipWeb/api/Takip/OrderTakip.cs`, `OrderKaynak.cs`, `api/wwwroot/index.html`, `tests/OrderTakipTests.cs`
- **Komutlar:**
  ```bash
  cd OrderTakipWeb && dotnet test OrderTakipWeb.slnx      # 56/56 (3 yeni)
  cd api && OrderTakip__DemoVeri=true OrderTakip__GirisGerekli=false ASPNETCORE_URLS=http://localhost:5187 dotnet run --no-launch-profile
  powershell -File .\Deploy-IIS.ps1 -Paket                 # OrderTakipWeb-IIS-192.168.3.228-88.zip (2.8 MB)
  ```
- **Sonuç / doğrulama:** API `sewingPlace=Classic`, movements `time` dolu. Chrome 390 px: "Dikim yeri: Classic", 21.10 Yıkama 3 kayıt → 08:00/08:17/08:34.
  Paket DLL'inde `UD_DikimYeri` (UTF-16) var, index'te "Dikim yeri" var.
- **Canlı doğrulanamadı:** 192.168.1.22 sqlcmd TCP zaman aşımı (öğlen önce 1 kez bağlandı, sonra ağdan düştü). Sentez'de
  `StartProductionDate` saat taşıyor mu, 95944 `UD_DikimYeri` dolu mu — bakılamadı. Saat yoksa ekran eski "Kayıt no"yu gösterir.
- **Commit:** `55a4c6e` — feat(order-takip-web): siparis bilgisinde dikim yeri, hareket detayinda saat

## Kararlar
- Yıkama yeri: ekran görüntüsünde yok; yıkama adı (`UD_WashName`) zaten rozet olarak gösteriliyor. Ayrı "yıkama yeri" alanı Sentez'de bulunursa eklenecek.
- `OrderTakipWeb/New folder/` (kullanıcının resimleri) commit'lenmedi.

## Açık kalanlar / sonraki adım
- Paket sunucuya (192.168.3.228:88, C:\inetpub\OrderTakipWeb) kurulmadı — kullanıcı onayı bekleniyor.
- Ağ dönünce: 95944 için `UD_DikimYeri` ve `StartProductionDate` saatlerini canlıda kontrol.
