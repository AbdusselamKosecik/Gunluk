# kamerakontrol — 2026-12-03

## Yapılanlar

### Giriş çalışmıyordu — Sentez bağlantısı eski sunucu IP'sindeydi
- **Kullanıcı:** "login bile olamıyorum".
- **Neden:** Canlı `C:\Server$p\appsettings.Production.json` içindeki `SentezBaglantiCumlesi` hâlâ `Data Source=192.168.0.2` (sunucu 10.250.1.1'e taşındı; diğer bağlantılar zaten localhost). Sentez kullanıcı doğrulaması doğru DB'ye gidemiyor, herkese "kod/parola hatalı".
- **Ne yapıldı:** Dosya `.yedek-20261203` ile yedeklendi; yalnız bu değer `localhost` yapıldı; servis yeniden başlatıldı. Depoda değişiklik yok (canlı ayar dosyası elle yönetiliyor).
- **Doğrulama:** Giriş ucu yanlış parolayla 400 "hatalı" döndü (sorgu yeni Sentez'e ulaşıyor); gerçek parolayla denemeyi kullanıcı yapacak.
- **Açık kalan:** Aynı sorun ServisPlanlama (SentezBaglantiCumlesi) ve Selvedge (kendi DB + PublicBaseUrl) ayarlarında da var.
