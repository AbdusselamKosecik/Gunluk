# Saas_mobile — 2026-12-13

## Bağlam
App Store gönderimi sürüyor (önceki adımlar: 2026/12/12, madde 12-14).

## Yapılanlar

### 1. iOS paketi (00:38-00:43)
- **Ne yapıldı:** Mac kilidi açılınca `~/vuo-build/archive.sh` Terminal'de çalıştı, sonra `export.sh` (yerel IPA, kontrol için) ve `upload.sh` (`destination: upload`). Build 1.0.0 (1), App Store Connect'te sürüme bağlandı.
- **Doğrulama:** Apple Distribution imzası, `aps-environment: production`, yalnız iPhone, bundle içinde yalnız `https://app.vuo.app`. Yüklemede React, ReactNativeDependencies ve hermesvm için dSYM uyarısı var (hazır çerçeveler, engel değil).
- **Ders:** Ekran kilitliyken gönderilen `do script` komutları kuyrukta bekliyor ve kilit açılınca hepsi birden çalışıyor (4 çakışan derleme oldu; hepsi durdurulup tek arşiv alındı).

### 2. App Store Connect
- Gizlilik etiketi yayınlandı (sahibinin onayıyla). İnceleme şifresini sahibi girdi.

### 3. Örnek veri ve gerçek push akışı
- `app_test` oturumuyla test firmasına örnek veri girildi: stok tipi `IPL`, tür `PAMUK`, birim seti Ağırlık (KG), kart `IP-30-1`, depo `01`, 4 onaysız Mal Alım İrsaliyesi (`INV-2026-3001-000001..4`).
- Her fiş için `NotificationPushJob.SendAsync` başarıyla tamamlandı ve makbuz kontrolü planlandı. Telefonda göründüğünü sahibi teyit edecek.

### 4. Bildirimler ekranı hatası (00:59)
- **Belirti:** Sahibi: telefonda fişler geliyor, Bildirimler ekranı hata veriyor. Bildirime dokununca da fiş açılmıyordu (tek bildirim aynı uçtan filtreyle çekiliyor).
- **Kök neden:** `GetNotifications.cs` önce `NotificationResult`'a projeksiyon yapıp sonra Gridify uyguluyordu; `orderBy=createdAt desc` ve `filter=id=` SQL'e çevrilemiyor, 500. Web bu parametreleri göndermediği için fark edilmemiş.
- **Çözüm:** filtre ve sıralama entity üzerinde, projeksiyon en sonda (`GetCurrentAccounts` deseni). `GetNotificationsPostgresTests` (gerçek PostgreSQL): önce 3/4 kırmızı, sonra 4/4 yeşil. Uygulama paketi değişmiyor, yalnız sunucu.
- **Commit:** `Saas_erp` dev, "fix(notifications): bildirim listesi sıralama ve filtreyle 500 vermiyor". Canlıya alınması bekliyor.

## Açık kalanlar
- Simülatörde (iPhone 17 Pro Max, iOS 26.3) girişi sahibi yapacak → ekran görüntüleri → son onayla incelemeye gönderim.
- APK dağıtım yeri.
