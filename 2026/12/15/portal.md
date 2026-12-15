# portal (Modasima) — 2026-12-15

## Bağlam
Modfex portalının Modasima uyarlaması (üçüncü adım).

## Yapılanlar

### 1. Uygulama portalı
- **Neden:** Şirket içi web uygulamalarına tek giriş.
- **Ne yapıldı:** Statik sayfa + küçük .NET servisi (nginx gerekmesin diye), port 8099. Kartlar `site/uygulamalar.json`: SentezServis, Sipariş planlama, Kontrol Panosu, İK, PDKS (192.168.1.3).
- **Dokunulan dosyalar:** `X:\Gitlab\Modasima\portal`
- **Komutlar:** `dotnet run` · `deploy\yayinla.ps1` · sunucuda `servis-kur.ps1`
- **Sonuç / doğrulama:** Tarayıcıda kartlar ve durum noktaları doğru.
- **Commit:** `8f066e4`

## Açık kalanlar / sonraki adım
- Sunucuya kurulmadı; uygulamaların 192.168.1.4'te olacağı varsayıldı.
- 192.168.1.4'teki PDKS'nin web portu bilinmediği için kartı yok.
