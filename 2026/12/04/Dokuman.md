# Dokuman — 2026-12-04

## Kart kod önerisi Excel'i (kart-kod-semasi.md §7.2 adım 1)
- **İstek:** Sentez'deki tüm Inventory listesi + önerilen kod (TR/EN) + eski kod + kullanıldığı 3 örnek model.
- **Betik:** `Dokuman/sentez/kart-kod-onerisi.py` (salt okuma; fortilog/.env'deki SENTEZ_SQL_* ile 10.250.1.1).
  - Ad içi anahtar kelime kuralları → TÜR-ALTTÜR; sıra eski koda göre.
  - Mamul kodu aynen kalır; KP- kapları tip 5 → SFG-CUP, tip 4 → TRM-CUP.
- **Örnek modeller:** Erp_WorkOrder.InventoryId boş, Erp_Recipe boş. Model bilgisi `Erp_Requirement → Erp_WorkOrder → Erp_WorkOrderItem.InventoryId` (tip 6) yolundan alındı, en yeni iş emri önce.
- **Çıktı:** `X:\Gitlab\modfex-apparel\Kart-Kod-Onerisi.xlsx`.
  - Sayfalar: Kartlar, Özet, Açıklama.
  - 4.205 kart: 1.694 mamul, 2.511 malzeme/demirbaş. 1.364 malzemede örnek model var. 99 kart eşleşmedi (elle atanacak).
- **Önerilen yeni alt türler (★, onay bekler):** FAB-WVN, TRM-BON çubuk balen, TRM-PAD, PKG-GBX ürün kutusu/kapak (370 kart), PKG-INS insert, CNS-PPR pastal altı kağıdı.
- **Commit:** bu tur.

### Düzenleme turu (11:40, yalnız Excel; kullanıcı: "db'den bir şey değiştirme")
- 99 eşleşmeyen kart `ELLE` sözlüğüyle atandı. Kodsuz kalan 15 kart:
  - Stok kartı olmamalı: iade, fiyat farkı, kalıp bedeli, kira geliri, kazan boyama, para bandı.
  - Test / kullanılmayan kartlar.
  - DFC1/6-21 (ne olduğu belirsiz).
- Yeni önerilen alt türler: PKG-PIN kılçık, PKG-TSU pelür.
- Eski genel ürün kartları (00002…06) → TRD.
- İngilizce ad: alt tür baş kelimesi + özellikler + ölçüler (kural 4). Sözlüğe ~150 kelime eklendi; marka/model adları aynen kalır.
- "SÜS HARİÇ … LASTİK" → TRM-ELS düzeltildi.
- Sonuç: 4.205 kart, 15 kodsuz.
