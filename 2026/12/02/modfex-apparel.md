# modfex-apparel — 2026-12-02

## Stok/hizmet/demirbaş kod şeması (Sentez kartları)
- **Doğrulandı (salt okuma, 10.250.1.1):** InventoryType 1 Ticari, 2 Demirbaş, 3 Sarf, 4 Hammadde, 5 Yarı mamul, 6 Mamul (iş emri kalemleri 592/597 tip 6; reçete ihtiyaçları ağırlıkla tip 4). InventorySubType 1 mamul, 2 kumaş, 3 aksesuar, 4 iplik. 1 Aralık'taki "kumaş = tip 6" ifadem yanlıştı, kullanıcıya düzeltildi.
- Hizmet kartları (360) kodu = GL hesap kodu, içinde bilanço kalemleri var; ayrı demirbaş kartı yok (demirbaş = stok tip 2, 64 kart).
- Her alt tür için canlıdan örnek kart: `sqldene/ornek.cs`, `ornek2.cs` (ad içinde anahtar kelime). Powernet, iplik, iğne kartı yok; biye 36 kart (alt tür önerisi TRM-BND, kullanıcıya soruldu).
- **Karar (kullanıcı):** klips için `TRM-CLP`. `X:\Gitlab\modfex-apparel\Kod-Semasi.xlsx` Stok sayfasına LBL'den sonra eklendi (yedek `yedek\Kod-Semasi-2026-12-02-once.xlsx`).
- **Açık:** şema yalnız yeni kartlara mı, tüm kartlara mı.
- Şema md olarak yazıldı: `Dokuman/sentez/kart-kod-semasi.md` (commit 7e81580, push).
