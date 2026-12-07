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

### 2. Saat kaynağı düzeltmesi — StartProductionTime
- **Neden:** Canlı (sunucudan, uygulamanın bağlantısıyla salt okunur): `StartProductionDate` hiç saat taşımıyor
  (son 30 gün 70013/70013 = 00:00). Saat `StartProductionTime`'da (3221277 → 2026-11-12 09:07:31 = InsertedAt).
  Uygulama kullanıcısı `sys.columns` göremiyor → `SELECT *` ile datetime alanları listelendi.
- **Ne yapıldı:** `HareketSql` + `StartProductionTime AS SaatZamani`; `HamHareket.SaatZamani`; `Time = Saat(SaatZamani ?? Tarih)`.
  Gün gruplaması yine `StartProductionDate`. 1 yeni test → 57/57.
- **Canlı doğrulama:** Yeni HareketSql sunucuda 95944 için: 58 hareket, 58'i saatli (09:07 …). 95944 `UD_DikimYeri` = Fashion.
  2026 orderlarında dikim yeri dolu: 2647 / 16646 (çoğu boş → boşsa satır görünmez).
- **Commit:** `6c36b99` — fix(order-takip-web): hareket saati StartProductionTime'dan

### 3. IIS güncellemesi (192.168.3.228 KALITEWEBSERVER)
- **Erişim:** WinRM, `UserNamePassword.txt` (çalıştı).
- **Bulgu:** Sunucudaki `appsettings.json`'larda bağlantı + Jwt DOLU (paketteki boş şablon) → `/XF appsettings.json` şart.
  web.config / app pool / makine ortam değişkeni yok. SentezSelvedge `Files` = 3257 yüklenmiş dosya, `LatoFont`, `runtimes` sunucuda.
- **Yöntem (her site):** paket `Copy-Item -ToSession` → `C:\Deploy\<ad>-<sha>`; yedek `robocopy <site> C:\Deploy\<ad>-yedek-20261207-1323 /E /XD Files logs`;
  `app_offline.htm`; OrderTakipWeb `/MIR /XD logs`, SentezSelvedge `/E` (silme yok) `/XD logs Files files`; ikisi de `/XF appsettings.json appsettings.Development.json app_offline.htm`; app_offline silindi.
- **Kurulanlar:** OrderTakipWeb (88) önce `55a4c6e`, sonra `6c36b99` (`C:\Deploy\OrderTakipWeb-6c36b99`); SentezSelvedge (91) `149e53d` (İngilizce PDF hata adı/foto başlığı, 12-02 paketi).
- **Doğrulama:** 88 `/api/ayarlar` 200 {girisGerekli:true, demo:false}, index'te "Dikim yeri"; 91 `/` 200, `/api/hata-katalog` 401 (ayakta);
  appsettings dolu kaldı, Files 3257, app_offline yok.

## Kararlar
- Yıkama yeri: ekran görüntüsünde yok; yıkama adı (`UD_WashName`) zaten rozet olarak gösteriliyor. Ayrı "yıkama yeri" alanı Sentez'de bulunursa eklenecek.
- `OrderTakipWeb/New folder/` (kullanıcının resimleri) commit'lenmedi.

## Açık kalanlar / sonraki adım
- Girişli ekranda (Sentez kullanıcısı) 95944 son kontrolü ve SentezSelvedge İngilizce PDF kontrolü kullanıcıda.
- 192.168.1.22'ye bu makineden doğrudan sqlcmd öğleden sonra zaman aşımı; sunucu (3.228) üzerinden erişildi.
