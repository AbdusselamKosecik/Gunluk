# FredericMaliyet — 2026-12-13

## Bağlam
Program patrona sunulacak; ekranlar dağınık (iki pencere, 28 sekme), bölüm maliyeti yalnızca Excel'de görünüyor.

## Yapılanlar

### 1. Maliyet panosu tasarımı
- **Neden:** Solda menü, tek Hesapla, sekme sekme gezilen pano istendi.
- **Ne yapıldı:** Üç ekranın görüntüsü alındı, kod okundu, kısa tasarım yazıldı. Kod değişmedi.
- **Bulgular:** 720 toplamları Excel yazılırken hesaplanıyor (`ExportGroupToSheet`), ayrılmalı. 700'ler ekranında Borç/Alacak
  başlıkları ters (Excel'de doğru).
- **Dokunulan dosyalar:** `docs/superpowers/specs/2026-12-13-maliyet-dashboard-design.md`
- **Commit:** `f8d196f` — docs(maliyet): tek pencere maliyet panosu tasarimi

## Kararlar
- Kullanıcı mevcut WPF programının yenilenmesini seçti (web değil).
- Öneri olarak tasarıma kondu, onay bekliyor: kişi bazlı ücret diske yazılmaz; sunum ayı Ekim 2026 (Kasım sarf tutarı 0).

## Açık kalanlar / sonraki adım
- Tasarım onayı, ardından uygulama planı ve yapım.
