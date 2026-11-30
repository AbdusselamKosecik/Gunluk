# ModfexModule — 2026-11-30

## Bağlam
Önceki gün stopaj raporları ve test DB taşıması tamamlandı (`834a588`). Kullanıcı iki şey istedi:
- 10 ile depoya girmiş kolilerin sevk edilip edilmediğini gösteren rapor;
- stopaj fişlerine yazılan açıklamaların İngilizce olması.

## Yapılanlar

### 1. Koli Sevk Durumu raporu
- **Neden:** Depodaki kolilerden hangilerinin sevk edildiğini, hangilerinin beklediğini görmek.
- **Bulgular (SentezCore, sadece SELECT):**
  - `Erp_Box` üzerindeki `InventoryReceiptShipmentId` hiç dolu değil, bu yüzden sevk bilgisi oradan alınamıyor.
  - Koli hareketleri `Erp_InventoryReceiptItem.BoxId` ile tutuluyor. Tip dağılımı:
    - 10 Üretim Fişi: 2250 satır, giriş, koli başına tek satır.
    - 120 Toptan Satış İrsaliyesi: 431, çıkış.
    - 130 Sarf: 437 satır / 282 koli, çıkış.
    - 17 Depo Transfer: 96, giriş+çıkış.
    - 29 Üretimden İade: 1.
  - Tip adları `InventoryReceiptType.cs`'den alındı.
- **Ne yapıldı:** `Reports/BoxShipmentStatusRpr.cs` yazıldı.
  - Base: tip 10, `BoxId` dolu, silinmemiş ve iptal olmayan giriş satırları.
  - Durum:
    - "Sevk Edildi": koliye ait silinmemiş satış/konsinye çıkış irsaliyesi satırı varsa (120, 121, 123, 127, 128).
    - "Diğer Çıkış": giriş deposu olmayan, çıkış deposu dolu başka bir çıkış varsa (sarf vb.).
    - "Depoda": hiçbiri yoksa.
  - Kolonlar:
    - koli, malzeme, miktar, giriş depo/fiş/tarih;
    - son sevk fiş no/tarih/cari;
    - diğer çıkış fiş tipi/no;
    - depoda geçen gün.
  - `RegisterRpr` ve `ModuleMenu.xml` → Raporlar > "Koli Sevk Durumu".
- **Sonuç / doğrulama:** Build succeeded. Aynı mantık SQL ile denendi: Depoda 1537, Diğer Çıkış 282, Sevk Edildi 431.
  Sevk edilenlerin tamamında sevk fiş no dolu.

### 2. Stopaj fiş açıklamaları İngilizce
- **Ne yapıldı (`Withholding/WithholdingReceiptSync.cs`):**
  - Başlık açıklaması `Withholding Tax dd.MM.yyyy` oldu. Artık sadece yeni fişte değil, her sync'te `SetIfChanged` ile yazılıyor;
    böylece "Yeniden Hesapla" eski fişleri de günceller.
  - Satır açıklaması `Withholding Tax - Invoice {no}` oldu.
- **Commit:** `632a96c` — Koli Sevk Durumu raporu; stopaj fis aciklamalari Ingilizce

## Kararlar
- 17 Depo Transfer çıkış sayılmadı; koli hâlâ şirket deposunda.
- 130 Sarf "sevk" sayılmadı, ayrı durum ("Diğer Çıkış") olarak gösterildi.
- Hata mesajları (kullanıcıya gösterilen) Türkçe bırakıldı; sadece fişe yazılan açıklamalar değişti.

## Açık kalanlar / sonraki adım
- Raporu Live'da açıp kontrol et. Sevk tipi listesi (120,121,123,127,128) kullanıcının iş akışına göre teyit edilmeli.

### 3. Koli Sevk Durumu: Müşteri Sipariş No + İş Emri No
- **Neden:** Kullanıcı rapora müşteri sipariş numarası ve iş emri numarasının eklenmesini istedi.
- **Veri incelemesi (canlı, salt okunur):** 2255 tip-10 koli satırı.
  - `Erp_Box.WorkOrderId` 2255'inde dolu.
  - `Erp_Box.OrderReceiptId` 1827'sinde dolu; bağlı olduğu sipariş tip 2 müşteri siparişi.
  - `CustomerOrderNo` serbest metin alanı fiş başlığında hep boş. İş emrinde sadece 142 satırda dolu ve orada iş emri no'su yazılmış.
  - Bu yüzden "Müşteri Sipariş No" = sipariş fişinin `ReceiptNo` alanı.
  - Siparişi olmayan 428 koli için iş emri kalemi → sipariş kalemi (`Erp_WorkOrderItem.OrderItemId`) üzerinden de bağ çıkmadı, o kolon boş kalıyor.
- **Ne yapıldı:** `Reports/BoxShipmentStatusRpr.cs`
  - Tablolar eklendi: `Erp_OrderReceipt erp_order` ve `Erp_WorkOrder erp_workorder`.
  - Join'ler: `erp_box.OrderReceiptId → erp_order.RecId` ve `erp_box.WorkOrderId → erp_workorder.RecId`, ikisi de left.
  - Kolonlar: "Müşteri Sipariş No" (erp_order.ReceiptNo) ve "İş Emri No" (erp_workorder.WorkOrderNo), Koli Kodu ve Durum'dan sonra.
- **Doğrulama:** Build başarılı. Join'ler satır sayısını değiştirmiyor: 2255 satır; 1827'sinde sipariş, 2255'inde iş emri dolu. Live'da açılmadı.
- **Commit:** `b2e42f9` — Koli Sevk Durumu: Musteri Siparis No ve Is Emri No kolonlari
