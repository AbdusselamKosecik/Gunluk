# sentezservis — 2026-12-21

## Bağlam
Canlıda fiyat takibi "Tarayıcı açılamadı (msedge) … bulunamadı" hatası veriyordu: 192.168.1.4'te Edge yok.
Ayrıca e-fatura gece kontrolünde eed86f79-… faturası soruldu; sipariş↔irsaliye tutar farkı kontrolü istendi.

## Yapılanlar

### 1. eed86f79-4df2-41b4-a266-8775506d9d20 incelemesi (yalnız okuma)
- **Neden:** Kullanıcı tutarları farklı görüyordu, gece mailinde yoktu.
- **Ne yapıldı:** ERP `Erp_Invoice` (RecId 1353381, şirket 03, tip 121, fiş 00333816) ve CRS giden listesi (17.12, scratch konsol + `CrsIstemcisi.ListeleAsync`) sorgulandı.
- **Sonuç:** CRS 4.049,60 / KDV 368,15 = Sentez GrandTotal 4.049,60 / VatAmount 368,1455. Fark yok; mail doğru davranmış. Kullanıcıdan farkı gördüğü ekran istendi.

### 2. Chromium otomatik kurulum
- **Neden:** Sunucuda Edge/Chrome yok; kullanıcı Chromium + otomatik kurulum istedi.
- **Ne yapıldı:** `ChromiumKurucu` — Chrome for Testing `last-known-good-versions-with-downloads.json` → Stable win64 zip → `%ProgramData%\SentezServis\chromium\chrome-win64\chrome.exe`; geçici klasöre açıp taşır, SemaphoreSlim ile tek indirme. `TarayiciKanali: "chromium"`, `ChromiumOtomatikKur` (varsayılan true), Edge adaylarına Chromium yolu eklendi.
- **Dokunulan dosyalar:** `src/SentezServis.Core/FiyatTakibi/ChromiumKurucu.cs`, `TarayiciKaziyici.cs`, `FiyatTakipJob.cs`, `docs/fiyat-takibi.md`
- **Sonuç / doğrulama:** Yerelde gerçek indirme + CDP açılışı başarılı; .NET testleri 927/927.
- **Commit:** `a9d7a60` — Fiyat takibi: Edge/Chrome yoksa Chromium otomatik indirilip kurulur

## Kararlar
- Sipariş↔irsaliye kontrolü: **sipariş genel toplamı vs bağlı irsaliyeler toplamı**, **sipariş tarihi son 15 gün**, tolerans **0,01 TL**; gece maili + uygulama.

## Açık kalanlar / sonraki adım
- Sipariş↔irsaliye kontrolü yazılmadı: ERP (192.168.1.3) erişilemedi (VPN), şema doğrulanamadı. Bağ: `Erp_InventoryReceiptItem.OrderReceiptItemId` → `Erp_OrderReceiptItem`.
- Chromium değişikliği canlıya kurulmadı; sunucunun internete çıkabildiği doğrulanmadı.

### 3. Sipariş ↔ irsaliye tutar kontrolü (VPN açıldıktan sonra)
- **Neden:** Sipariş doğru ama irsaliyeye indirim gelmiyor; gece maili ve uygulamada görülmesi istendi.
- **Şema (canlı doğrulandı):** `Erp_InventoryReceiptItem.OrderReceiptItemId` → `Erp_OrderReceiptItem.OrderReceiptId` → `Erp_OrderReceipt`. Kalem `NetItemTotal + VatAmount` toplamı başlık `GrandTotal` ile tutuyor (15.477 siparişte 0 fark; irsaliyede 16.216'nın 20'si). Siparişe bağlı irsaliye tipleri 121 (ve az 120).
- **Ne yapıldı:** `SiparisIrsaliyeKontrolu` (sipariş tarihi aralığı, yalnız irsaliyeli siparişler, ±0,01, kısmi sevk = adet farkı; indirim = DiscountsTotal + DistributedDiscount). Gece işi `fatura-mutabakat` aynı şirket ve aralıkta çalıştırıp maile "4. Sipariş tutarı ile irsaliye toplamı farklı olanlar" bölümünü ekliyor; hata olursa konuya "sipariş/irsaliye kontrolü EKSİK". `GET /api/siparis-irsaliye`, ekran `/siparis-irsaliye` (Operasyon menüsü).
- **Dokunulan dosyalar:** `src/SentezServis.Core/Fatura/SiparisIrsaliyeKontrolu.cs`, `FaturaMutabakatMaili.cs`, `FaturaMutabakatJob.cs`, `src/SentezServis.Host/Api/SiparisIrsaliyeUclari.cs`, `Program.cs`, `tests/.../SiparisIrsaliyeKontroluTestleri.cs`, `web/src/api/siparisIrsaliye.ts`, `web/src/pages/SiparisIrsaliyeSayfasi(.test).tsx`, `App.tsx`, `Layout.tsx`
- **Sonuç / doğrulama:** Canlı ERP'de gerçek kodla: 03 → 1.628 sipariş, 447 fark, 0 kısmi, 6,5 sn (örn. 00337106: sipariş 4.294,74, irsaliye 7.598,80, sipariş indirimi 3.003,69, irsaliye indirimi 0). 01 → 3 fark, 04 → 0. .NET 931, UI 115 yeşil.
- **Commit:** `9068512` — Siparis/irsaliye tutar kontrolu: gece mailinde 4. bolum + uygulama ekrani

## Açık kalanlar (güncel)
- 9068512 ve a9d7a60 canlıya (192.168.1.4) kurulmadı; ekran tarayıcıda gerçek veriyle denenmedi.
- 03'teki 447 indirimsiz irsaliyenin kök nedeni (hangi süreç irsaliyeyi indirimsiz kesiyor) araştırılmadı.
