# mobileverimlilik — 2026-12-12

## Bağlam
Saha sunucusunda (192.168.10.58:81) `Eksik/yavaş istek gövdesi: POST /api/BulkInstall/RunSql` WARN satırları
(11:12–14:30 arası 7 adet, 5 farklı tablet). Kullanıcı ayrıca örnek sorgu ve indexlere bakılmasını istedi.

## Yapılanlar

### 1. Teşhis (kod ve DB değişikliği YOK, yalnız SELECT + ping)
- **Uyarının anlamı:** başlıklar geldi, gövde tamamlanmadı → istek SQL'e hiç ulaşmadı. WARN satırını 19.11'de biz
  eklemiştik (Techio.md §13).
- **Content-Length → sorgu eşlemesi** (`production_service.dart` SQL metinleri + parametre uzunlukları):
  - 515–517 = `_checkBarcode` (mükerrer kontrolü, her okutmanın ilk isteği)
  - 604 = standart zaman kontrolü
  - 1007 = `_saveBarcodeToControl` (UZM_BarcodeControl INSERT). Hata yutuluyor (`debugPrint`), tekrar deneme yok →
    adet yerelde sayılıyor, mükerrer kontrol kaydı oluşmuyor, aynı barkod yeniden okutulabilir.
- **Ping (40 paket):** sunucu %5; 10.69 %57, 10.16 %62, 9.217 %65, 9.171 %80, 11.26 %87 kayıp. Son turda 9.171 ve 11.26
  hiç cevap vermedi. Çekince: uyuyan tablet de ping kaçırır; sorunsuz bir tabletle kıyas yapılmadı.
- **İstemci:** `DioClient` connect/receive timeout 10 sn, retry yok; süre dolunca dio isteği abort ediyor.

### 2. Sorgu / index kontrolü (RunSql üzerinden, 12 gerçek barkod, VPN dahil süre)
| Sorgu | medyan | max |
|---|---|---|
| `select 1` (baz) | 117 ms | 703 |
| mükerrer | 153 | 3163 (1 kez) |
| standart zaman | 128 | 401 |
| iş emri | 134 | 414 |
| varyant | 236 | 785 |
| sipariş no | 203 | 490 |
- `UZM_BarcodeControl` 1.114.843 satır, `IX_ProcessIdBarcode (ProcessId, Barcode)` var ve sorguya uygun.
  `Erp_InventoryBarcode (Barcode)`, `Erp_InventoryWorkStudy (InventoryId, ProcessId)` da var. Çalışma planı alınmadı.

## Kararlar
- Yeni index gerekmiyor; uyarıların sebebi DB değil, tablet bağlantısı.

## Açık kalanlar / sonraki adım
- Saha: 5 tabletin Wi-Fi sinyali / AP / pil tasarrufu kontrolü.
- Öneri (onay bekliyor): SELECT'lerde kısa timeout + retry; UZM_BarcodeControl kaydı için yerel kuyruk +
  `NOT EXISTS` ile mükerrersiz tekrar gönderim.

## Ek — "Yoğun kullanımda ne olmuş olabilir?" (13.12'de bakıldı, yalnız SELECT + kod okuma)
- 12.12 `UZM_BarcodeControl`: 4.154 okutma, 12 kişi; en yoğun dakika 10:38 = 51 okutma (~4–5 istek/sn).
- Uyarı dakikalarında kaydedilen okutma: 11:12=0, 13:44=5, 14:05=4, 14:19=5, 14:28=3, 14:30=5 (14:00 saati ort. ~9/dk).
  En yoğun 8 dakikanın hiçbirinde yapıştırılan logda uyarı yok → sunucu yüküyle ilişki görünmüyor (örnek küçük: 7 uyarı).
- `BulkInstallController.RunSql` senkron (`con.Open`/`ExecuteReader`), thread bloklar; bu yükte sorun beklenmez,
  SENTEZ linked server takılırsa istekler birikir. Async'e çevirmek ikincil iyileştirme.
- Sunucu CPU / Wi-Fi AP verisi yok; AP tarafındaki yoğunluk elenmedi.
