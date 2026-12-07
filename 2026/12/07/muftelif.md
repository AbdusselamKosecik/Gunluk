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

### 4. Ürün Kurtarma kartı = havuzda kalan
- **Neden:** Kullanıcı iki ekran görüntüsü bıraktı (`New folder/Normal Olan.jpeg`, `Hesaplama Hatasi.jpeg`; sesli mesajda "LA" diye duyuldu → "normal olan ile hesaplama hatası olan").
  96064: Tamir/Kurtarma havuzu 10 giriş / 6 çıkış / 4 kalan; Order Takip "Ürün Kurtarma" kartı 10 (yalnız girişler, 11/27 kararı).
- **Ne yapıldı:** `Program.cs` kartı `KurtarmaHesap.Topla(await kurtarma.OrderAsync(no)).Balance` ile besliyor (Tamir/Kurtarma ekranıyla aynı hesap).
  `KaliteHesapla(b, kurtarmaKalan)`. Kullanılmayan `IKurtarmaDeposu.GirisToplamAsync` (bellek + SQL) kaldırıldı. K5 kabul testi 10 → 7.
  Kalan kartı değişmedi (kesim − 1.K − 2.K − numune).
- **Dokunulan dosyalar:** `api/Program.cs`, `api/Takip/OrderTakip.cs`, `api/Kurtarma/Kurtarma.cs`, `api/Kurtarma/SqlKurtarmaDeposu.cs`, `tests/GenelTakipKabulTests.cs`, `tests/SqlKurtarmaDeposuTests.cs`
- **Canlı (salt okunur):** `UZM_ORDERTAKIP_KURTARMA` 96064 = 10/6/4; kurtarma kaydı olan 102 orderın 84'ünde çıkış var → kartları yanlıştı.
- **Sonuç:** 57/57; IIS 88'e kuruldu (`C:\Deploy\OrderTakipWeb-7295958`, aynı yöntem), `/api/ayarlar` 200, appsettings dolu.
- **Commit:** `7295958` — fix(order-takip-web): Urun Kurtarma karti havuzda kalani gosterir

### 5. Kalan kartı havuzda bekleyen kurtarmayı da düşer
- **Neden:** Kullanıcı ("Güncellermisin") önerilen değişikliği onayladı.
- **Ne yapıldı:** `KaliteHesapla`: Kalan = kesim − 1.K − 2.K − numune − havuzda kalan. Kod yorumu ve README kart tablosu (Ürün Kurtarma + Kalan satırları) güncellendi.
  Testler: K5 95360 Remaining 0 → −7; `Kalan_negatif_sifirlanmaz` −3 → −5; 96064 örneği 54.
- **Dokunulan dosyalar:** `api/Takip/OrderTakip.cs`, `tests/GenelTakipKabulTests.cs`, `README.md`
- **Sonuç:** 57/57; IIS 88'e kuruldu (`C:\Deploy\OrderTakipWeb-f35b868`), sunucu DLL 14:04:43 = paket, `/api/ayarlar` 200, appsettings dolu.
- **Commit:** `f35b868` — feat(order-takip-web): Kalan karti havuzda bekleyen kurtarmayi da duser

### 6. SentezSelvedge: geçen ayın orderları listede görünmüyordu
- **Bildirim:** "Sentez Selvedge'de 1 ay önceki orderlar gözükmüyormuş."
- **Kök neden (canlı, salt okunur, sunucudan uygulama bağlantısıyla):** `SentezSql.OrderAra` = `TOP 500 … ORDER BY DeliveryDate DESC`.
  Sentez'de kapatılmamış tip 15 iş emri 18.489 (2000-08-14 … 2027-03-05; `IsClosed` fiilen kullanılmıyor, son 60 günde 514/0 kapalı).
  500. satırın teslimi 2026-12-04 → aramasız listede yalnız son 3 gün + ileri tarihliler. Firma 10317: tüm 8772, son 180 gün 2588.
  İstemciler tarih göndermiyor (mobil `list(supplierId)`, arama mobilde istemci tarafı; web `arama/markaId/sezonId`).
- **Ne yapıldı:** `SentezReader.ListeBaslangici(arama, bas, bugun)`: arama yokken `bas = bugün − 180 gün`; aramada sınır yok. `OrderAra` `TOP 3000`.
  APK/web değişmedi.
- **Dokunulan dosyalar:** `SentezSelvedge/api/Sentez/SentezSql.cs`, `api/Sentez/SentezReader.cs`, `tests/SentezSelvedge.Tests/OrderListePenceresiTests.cs`
- **Doğrulama:** 566/566. Canlıda yeni SQL: tümü 2596 satır / firma 10317 2589, en eski teslim 2026-06-10, 96064 listede, ~0,2 sn.
- **Kurulum:** temiz worktree (HEAD 49b7b9b; `YetkiController.cs` commit'siz değişikliği hariç) → `Deploy-IIS.ps1 -SkipWebBuild` →
  `C:\Deploy\SentezSelvedge-49b7b9b` → `robocopy /E /XD logs Files files /XF appsettings*.json app_offline.htm`; `:91/` 200, `/api/sentez/order` 401, appsettings dolu, Files 3257.
  Not: PowerShell'de `Unicode.GetString(dll) -match` UTF-16 hizası yüzünden yanlış "yok" dedi; python `utf-16-le` bayt araması doğru.
- **Commit:** `49b7b9b` — fix(sentez-selvedge): order listesinde gecen ayin orderlari gorunmuyordu

### 7. Yetki ekranı değişikliği — eklendi, sonra kullanıcı kararıyla geri alındı
- Kullanıcı "onu da ekle" dedi → commit'siz `SentezSelvedge/api/Auth/YetkiController.cs` (yetki ekranında TOP 50/rol filtresi kaldırılmış) ele alındı.
  Bulgu: değişiklik arama kutusunu bozuyordu (sunucu `q`'yu yok sayıyordu); `@Q IS NULL OR … LIKE @Desen` eklendi. Canlı: boş 295, "uzm" 5 kullanıcı. 566/566. Commit `b7e0912`.
- Kullanıcı: "kullanıcı değil order mı?" → "yetkiyi değiştirmeden at. order'de 3000 sınırı iyi".
- **Ne yapıldı:** `b7e0912` revert → `02e6d67` (push). Dosya `git cat-file -p 8d4c23d` ile kullanıcının orijinal commit'siz hâline geri yazıldı (2+/9−, önceki gibi).
- **Canlı:** SentezSelvedge DLL 14:35:55 (`49b7b9b`): `SELECT TOP 3000` var, yetki `SELECT TOP 50 u.RecId` duruyor → yeniden kurulum gerekmedi.

### 8. SentezSelvedge paket + IIS (02e6d67)
- Kullanıcı isteğiyle temiz worktree (HEAD `02e6d67`, yetki eski hâli) → `Deploy-IIS.ps1 -SkipWebBuild` → zip `SentezSelvedge-IIS-192.168.3.228-91-02e6d67.zip` (25 MB).
- Yedek `C:\Deploy\SentezSelvedge-yedek-20261207-1458`; `C:\Deploy\SentezSelvedge-02e6d67` → `robocopy /E /XD logs Files files /XF appsettings*.json app_offline.htm`.
- Doğrulama: DLL 14:52:24; pakette `SELECT TOP 3000` var, yetki `SELECT TOP 50 u.RecId` duruyor; `:91/` 200, `/api/sentez/order` 401; appsettings dolu; Files 3257.

### 9. Kurtarma ekranı: tarih aralığı + 2. kalite (giyilebilir/giyilemez)
- **İstek:** "Kurtarma ekranına başlangıç–bitiş tarihi, bir de 2. kaliteleri hesaplamak istiyorlar." Netleştirme (AskUserQuestion):
  tarih **yalnız order listesine** (Havuzdaki Siparişler); 2. kalite = "2. Kalite Giyilebilir ve Giyilemez depolarına bakılacak".
- **Canlı:** `Erp_Warehouse` 23 = Sevkiyat Depo (2. Kalite Giyilebilir), 24 = (2. Kalite Giyilemez). Kurtarma tarih kolonu `KayitZamani`
  (2026-11-24 … bugün, 1322 kayıt, 103 order). Fiş tarihi `Erp_InventoryReceipt.ReceiptDate`.
- **Ne yapıldı:**
  - `KurtarmaHesap.Havuz(h, bas, bit)`: tarih yoksa eskisi (bakiye > 0); varsa [bas, bit] günlerinde (dahil, tek uç olabilir) hareketi olan orderlar, Giren/Çıkan/Kalan o aralıktan; model/yıkama tüm kayıtlardan.
  - `HavuzSatir` + `SecondWearable`, `SecondNonWearable`; `KurtarmaHesap.IkinciKaliteEkle`.
  - `IKurtarmaDeposu.HavuzAsync(bas, bit, ct)` (bellek + SQL; SQL: aralıkta hareketi olan orderların tüm hareketleri).
  - `IOrderKaynak.IkinciKaliteAsync(nolar, bas, bit)`: ReceiptType 10, iptal hariç, depo 23/24 ayrı SUM, fiş tarihi aralığı, `IN @nolar` 1000'erli parça. Demo: başlık 2.K'yı böler.
  - `GET /api/kurtarma/havuz?bas=&bit=`: bas > bit → 400; 2.K okunamazsa liste + `uyari`.
  - `index.html`: Başlangıç/Bitiş date + Temizle; 2.K Giyilebilir / 2.K Giyilemez sütunları; tfoot Toplam; tablo min-width 760, order no tek satır; Kalan kalın (td:last-child kuralı geçersiz kılındı).
- **Dokunulan dosyalar:** `api/Kurtarma/Kurtarma.cs`, `api/Kurtarma/SqlKurtarmaDeposu.cs`, `api/Takip/OrderKaynak.cs`, `api/Program.cs`, `api/wwwroot/index.html`,
  `tests/KurtarmaTarihTests.cs` (yeni, 4), `tests/GenelTakipKabulTests.cs`, `tests/SqlKurtarmaDeposuTests.cs`
- **Doğrulama:** 61/61. Demo API: tarihsiz/bugün/boş aralık/ters tarih (400). Chrome 390 px: filtre, sütunlar, toplam.
  Canlı SQL (sunucudan): tarihsiz havuz 92 order, 1–3 Aralık 53; 2.K tarihsiz 36 order 139/92, 1–3 Aralık 11 order 50/26; ~150 ms.
- **Kurulum:** IIS 88, yedek `C:\Deploy\OrderTakipWeb-yedek-20261207-1518`, `C:\Deploy\OrderTakipWeb-e65aa9a`; `/` 200 (index'te stock-bas), `/api/kurtarma/havuz?…` 401 (ayakta).
- **Commit:** `e65aa9a` — feat(order-takip-web): kurtarma havuzunda tarih araligi ve 2. kalite (giyilebilir/giyilemez)

### 10. Tarih seçili havuz listesinde Kalan = güncel havuz bakiyesi
- **Neden:** Kullanıcı ("güncellermisin") önerilen değişikliği onayladı: aralıkta yalnız çıkış olan order Kalan'da −6 gibi görünüyordu.
- **Ne yapıldı:** `KurtarmaHesap.Havuz`: Giren/Çıkan aralıktan, Kalan `Topla(g).Balance` (tüm hareketler). SQL değişmedi (aralıkta hareketi olan orderların tüm hareketleri zaten okunuyor). Test 96064: (0, 6, 4).
- **Sonuç:** 61/61; IIS 88 (`C:\Deploy\OrderTakipWeb-53cbcc2`), DLL 15:28:27, `/api/ayarlar` 200, appsettings dolu.
- **Commit:** `53cbcc2` — fix(order-takip-web): tarih secili havuz listesinde Kalan guncel havuz bakiyesi

## Kararlar
- Kurtarma tarih filtresi yalnız Havuzdaki Siparişler'e; tarihliyken Giren/Çıkan aralıktan, Kalan güncel havuz bakiyesi; 2.K sütunları aynı aralıkla fiş tarihine göre (tarihsizken order toplamı).
- Yetki ekranı değişmeyecek (kullanıcı). Commit'siz YetkiController değişikliği diskte duruyor; pakete girmemeli (temiz worktree ile derle).
- SentezSelvedge order listesi: aramasız pencere 180 gün, üst sınır 3000 (büyürse pencere/limit yeniden bakılmalı).
- Kalan = kesim − 1.K − 2.K − numune − havuzda kalan kurtarma (96064: 58 → 54).
- Ürün Kurtarma kartı artık havuzda kalanı gösterir (11/27'deki "yalnız girişler" kararı kullanıcı geri bildirimiyle değişti).
- Yıkama yeri: ekran görüntüsünde yok; yıkama adı (`UD_WashName`) zaten rozet olarak gösteriliyor. Ayrı "yıkama yeri" alanı Sentez'de bulunursa eklenecek.
- `OrderTakipWeb/New folder/` (kullanıcının resimleri) commit'lenmedi.

## Açık kalanlar / sonraki adım
- Girişli ekranda (Sentez kullanıcısı) 95944 son kontrolü ve SentezSelvedge İngilizce PDF kontrolü kullanıcıda.
- 192.168.1.22'ye bu makineden doğrudan sqlcmd öğleden sonra zaman aşımı; sunucu (3.228) üzerinden erişildi.
