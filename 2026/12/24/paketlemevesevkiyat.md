# paketlemevesevkiyat — 2026-12-24

## Bağlam
Bildirim: 2. kalite sayımda (Depo Sayım) aynı model (Inventory) farklı order (WorkOrder) ise birleşiyor. İstek: kontrol.
Kod ve DB'de değişiklik yapılmadı; DB'de yalnız SELECT çalıştırıldı.

## Yapılanlar

### 1. Sayımda iş emri birleşmesi — kök neden bulundu
- **Neden:** Sayım fişi satırını C# değil, SentezLive'daki `UZM_Sevkiyat_Sayim_BoxRead` SP'si yazıyor (repoda yok, son değişiklik 05.03.2025).
- **Kök neden:** SP satır 412-416, fiş kalemini iş emrine bakmadan arıyor:
  ```sql
  Select @ReceiptItemId = RecId from Erp_InventoryReceiptItem
  where InventoryId = @BoxInventoryId and InventoryReceiptId = @ReceiptId and BoxId = @BoxId
  ```
  Kolideki ikinci iş emri, ilkinin kalemine ekleniyor.
- **Karşılaştırma:** sevkiyat SP'si `UZM_Sevkiyat_BoxRead` (satır 521-526) aynı aramada `WorkOrderReceiptItemId = @BoxUD_WorkOrderItemId` kullanıyor.
  Koli oluşturma `UZM_Sevkiyat_BarcodeProcess2` (satır 230-234) de iş emriyle ayırıyor; koli içeriği doğru.
- **Canlı veri:** 2 sayım fişi, 510 koli; 32 kolide aynı model + farklı iş emri var, hepsi birleşmiş.
  - 00003297 (2K Giyilebilir): 3.708 adedin 42'si yanlış iş emrinde, 12 koli.
  - 00003299 (2K Giyilemez): 5.990 adedin 59'u yanlış iş emrinde, 20 koli.
  - Toplam adetler koli toplamıyla aynı; hata yalnız iş emri dağılımında.
- **Komutlar:** tanım okuma: `SELECT m.definition FROM sys.sql_modules m JOIN sys.objects o ON o.object_id=m.object_id WHERE o.name LIKE 'UZM[_]Sevkiyat%'`
  (bağlantı: uygulamanın `Belgeler\Frederic\parameter.json` ayarı).

### 2. Aynı SP'de "Sil" hatası
- Satır 56 `UD_IsReadInReceipt=0` ise -3 ("daha önce okutulmamış") dönüyor; sayım bu alanı hiç 1 yapmıyor → sayılan 510 kolinin 510'unda Sil reddedilir.
- Satır 70-72 yalnız tek kalem siliyor; 510 kolinin 362'sinde birden çok kalem var.

## Önerilen düzeltme (uygulanmadı, denenmedi)
- Satır 416'dan sonra: `and ISNULL(WorkOrderReceiptItemId,0) = ISNULL(@BoxUD_WorkOrderItemId,0)`
- Sil kontrolü `UD_IsReadInReceipt` yerine `@BoxInventoryReceiptId`'ye baksın; silme `BoxId`'nin fişteki tüm kalemlerini kapsasın.

## Açık kalanlar / sonraki adım
- Kullanıcı onayı: SP düzeltmesi (canlı) ve 00003297 / 00003299 fişlerindeki 32 kolinin onarımı.
