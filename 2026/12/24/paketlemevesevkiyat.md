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

### 3. Prosedür düzeltildi ve canlıya alındı (16:12)
- **Neden:** kullanıcı "prosedürü düzelt, eski kayıtları onlar düzeltsin, listesini çıkar" dedi; canlıya alma ayrıca onaylandı.
- **Ne yapıldı:** `UZM_Sevkiyat_Sayim_BoxRead` içinde üç yer:
  1. Kalem aramasına `and ISNULL(WorkOrderReceiptItemId,0) = ISNULL(@BoxUD_WorkOrderItemId,0)`.
  2. Sil kontrolü `@BoxIsReadInReceipt` yerine `@BoxInventoryReceiptId` (koli bu sayım fişinde mi).
  3. Sil, kolinin fişteki tüm kalem ve varyantlarını siler. Trigger'lar cursor ile satır satır çalışıyor, çok satır silmek sorun değil.
- **Dosyalar:** `sql/2026-12-24-sayim-is-emri/` → `01_..._BoxRead.sql`, `01_..._geri_al.sql`, `02_duzeltilecek_koliler_listesi.sql`, `README.md`
- **Test:** LocalDB'ye 11 tablo ve 510 gerçek koli kopyalandı (trigger'lar hariç), her iki prosedürle baştan sayıldı.
  Eski: 2.558 kalem, 150 beden satırı farklı (canlıyla aynı). Yeni: 2.591 kalem, 0 fark; toplam adet ikisinde 9.698.
  32 birleşmiş kolide Sil + yeniden okut → 0 fark. Test DB silindi.
- **Canlı doğrulama:** canlı tanım = script; eski fişler değişmedi (2.558 kalem, 9.698 adet). Canlıda gerçek koli okutulmadı.
- **Commit:** `9210442` — Sayim: ayni model farkli is emri ayri kalem, Sil duzeltmesi

### 4. Düzeltme listesi
- `X:\Gitlab\fredericTr\Sayim-Duzeltme-Listesi-2026-12-24.xlsx`: 32 koli (00003297: 12 koli / 42 adet, 00003299: 20 koli / 59 adet), beden detayı ayrı sayfada.
- Düzeltme yolu: Depo Sayim Listesi > Duzenle > koliyi "Sil" ile okut, sonra tekrar okut.

### 5. Sahada doğrulama (yeniden sayım)
- 00003297 ve 00003299 fişleri Sentez'den silindi (`Log_Transaction`: Planlama-002, GURHAN-CAN, 16:37 ve 16:41), depo yeniden sayıldı.
- Yeni fişler: 00003296 (04-05, 195 koli, 1.042 kalem, 3.706 adet), 00003297 (04-06, 315 koli, 1.549 kalem, 5.990 adet).
- `02_duzeltilecek_koliler_listesi.sql` canlıda **0 satır**: order'lar ayrı yazılmış. Excel listesine gerek kalmadı.

## Açık kalanlar / sonraki adım
- Yok. Mobil uygulama: `paketlemesevkiyatmobil.md`.
