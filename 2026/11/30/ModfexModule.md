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
