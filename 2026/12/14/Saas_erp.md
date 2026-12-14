# Saas_erp — 2026-12-14

## Bağlam
DEV 1.0.2.547'de kaldı (PROD 1.0.2.550). İstek: "Devi de güncellermisin."

## Yapılanlar

### 1. DEV neden güncellenmiyor
- **Neden 1 (sunucu):** 217.131.14.57'deki `vuoapp-deploy` (port 56806, tek iş parçacıklı Python) 13 Aralık'tan beri açık kalan bir tarayıcı bağlantısında takılı. 1.0.2.552 imajları hazır, "Deploy DEV" adımı zaman aşımına düşüyor.
- **Çözüm:** `ssh -t vuo@217.131.14.57 "sudo systemctl restart vuoapp-deploy"` (şifreyi yalnız kullanıcı girebilir), sonra `curl http://217.131.14.57:56806/abdusselam.kosecik/<sürüm>`; `pull_rc` 0 olmalı.
- **Neden 2 (kod):** 553 ve 554 koşuları `Fixtures_MatchBackendExtraction` testinde durdu, imaj üretilmedi.

### 2. Hata kataloğu testi düzeltildi
- **Neden:** `ProductionDevices.cs` `SaveAsync` hata kodunu değişkene atıp `Error.Conflict(code, ...)` dönüyordu. `extract-api-errors.mjs` yalnız sabit kodlu çağrıyı okur; iki kod kapsam dışına düşüyordu.
- **Karar:** Listeyi `--write` ile yenilemek yerine kod iki ayrı `return` yapıldı. Yenilemek iki hatanın çevirilerini silmeyi gerektirirdi. Davranış aynı.
- **Dokunulan dosya:** `src/backend/VuoApp.Modules.Production/Features/ShopFloor/ProductionDevices.cs`
- **Doğrulama:** `bash tools/verify.sh all` rc=0; birim 10.273 geçti / 1 atlandı, web 539 dosya / 4.112 test geçti.
- **Commit:** `96cc8ccad` (`dev`), DEV Deploy koşusu 555.

## Açık kalanlar / sonraki adım
- Servis yeniden başlatılınca 1.0.2.555 DEV'e alınacak ve kontrol edilecek (`/api/v1/restaurant/departments` → 401).
- 56806 portu internete açık; kısıtlanmazsa servis yine kilitlenir.
- PROD'a dokunulmadı.
