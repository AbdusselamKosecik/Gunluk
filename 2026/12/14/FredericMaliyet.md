# FredericMaliyet — 2026-12-14

## Bağlam
Yeni pano 13 Aralık'ta `main`'e alındı (`82c36b8`). Kullanıcı, Eylül 2026'nın muhasebe dosyasıyla kıyaslanıp kıyaslanmadığını sordu.

## Yapılanlar

### 1. Eylül 2026: yeni program ile muhasebe dosyası
- **Neden:** Önceki kıyaslar Ekim genel gider ve Kasım işçilikti; Eylül yeni sürümle denenmemişti.
- **Ne yapıldı:** Eylül yeni hesap koduyla üretildi, `Overheads Report-NEW-30092026.xlsx` (muhasebe) ve `Overheads Report-APP-30092026.xlsx` (eski program) ile bölüm, iş emri ve satır bazında karşılaştırıldı.
- **Sonuç:**
  - Genel toplam aynı: 87.669.683,65 TL.
  - Eski program ile yeni program: hesap ve iş emri sayfaları aynı.
  - Muhasebede 85 iş emri yok. Çıkış farkı 2.843 adet: Finishing 2.571, Dikim Fashion 227, Yıkama 45. Ortak iş emirlerinin adetleri aynı.
  - 730'da 6.051,86 TL muhasebede ortak, programda doğrudan bölüme yazılı (Kesim 5.836,64, Yıkama 215,21). Hesaplar (10 Aralık fark raporuna göre): 730.05.006, 730.05.008, 730.05.009.
- **Commit:** Kod değişikliği yok.

### 2. Yeni paket: FredericMaliyet-20261214.zip
- **Neden:** Kullanıcı paket istedi; dal değişiminden sonra kaynak tarihleri eski exe'den yeni göründüğü için `main` (`82c36b8`) üzerinden yeniden çıkarıldı.
- **Komut:** `dotnet publish FredericMaliyet/FredericMaliyet.csproj -p:PublishProfile=FolderProfile -p:PublishDir=<geçici klasör>/`, sonra exe + `Microsoft.Data.SqlClient.SNI.dll` zip'lendi.
- **Sonuç:** 50/50 test. Zip'ten çıkan exe ilk açılışta 10 sn içinde kapanmış bulundu (aynı anda kullanıcının açık penceresi de kapanmıştı; elle kapatılmış olabilir, doğrulanmadı). Sonraki 8 açılışın 8'i sorunsuz, Windows'ta çökme kaydı yok.
- **Yer:** `FredericMaliyet/bin/Release/net9.0-windows/publish/win-x64/FredericMaliyet-20261214.zip` (.NET 9 Desktop Runtime gerekir).

## Açık kalanlar / sonraki adım
- `Overheads-Fark-Raporu-EYLUL-2026.xlsx` içindeki "Sorular" sayfası muhasebede cevapsız: 85 iş emri neden çıkarıldı, 730 farkı kural mı elle düzeltme mi.
