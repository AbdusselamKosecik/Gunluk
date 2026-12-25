# techioMES — 2026-12-25

## Bağlam
Kullanıcı bildirimi: Veri Girişi > "Toplu Değiştir" operasyon değişiminde her şeyi değiştiriyor. İstenen: sipariş seçilsin, yalnız o sipariş değişsin; ayrıca tamirler mi sağlamlar mı değişecek seçilsin.
Başlangıç: `829c3ec`.

## Yapılanlar

### 1. Toplu Değiştir: sipariş ve sağlam/tamir seçimi
- **Neden:** `BulkChange` yalnız gün + personel + operasyona göre süzüyordu; tüm siparişler, sağlam ve tamir birlikte değişiyordu.
- **Ne yapıldı (API):** `POST api/TransectionsFrederic/BulkChange` isteğine `SourceOrderId` (Guid?) ve `IsRepair` (bool?; true = tamir, false = sağlam) eklendi. `TargetOperationId` doluysa ikisi de zorunlu, yoksa 400 + mesaj. Süzgeç: `OrderVariant.OrderItem.OrderId` ve `Transections.IsRepair`.
- **Ne yapıldı (UI):** `BulkChangeModal.vue`'ya "Sipariş" ve "Sağlam mı, tamir mi?" alanları. Etiket hedef operasyon seçilince "(zorunlu)" oluyor. Onay metninde sipariş ve kayıt türü yazıyor.
- **Ek düzeltme:** `SelectInput`, `changeMethod`'u yalnız `@option:selected`'da çağırıyor; alan X ile temizlenince önizleme eski kapsamla kalıyordu. Sıfırlama artık kapsamı izleyen tek `watch` (`scopeKey`) ile.
- **Dokunulan dosyalar:** `TransectionsListResponse.cs`, `TransectionsFredericController.cs`, `ui/.../frederic-productivity-entries/components/BulkChangeModal.vue`, `docs/Techio-MES-ve-LocalServer-Bilgi-Dosyasi.md`
- **Doğrulama:** backend ve UI derlemesi hatasız. Gerçek controller geçici LocalDB'de (`BulkChangeTest_Gecici`, silindi) 11/11 senaryo geçti. Pencere, sahte API ile başsız Chrome'da tıklanarak denendi, hepsi geçti. Canlı DB'ye dokunulmadı.
- **Commit:** `b9cb379` — Toplu Degistir: operasyon degisiminde siparis ve saglam/tamir secimi zorunlu

## Kararlar
- Yalnız personel değişiminde iki seçim isteğe bağlı (boş = hepsi): kişi gün boyu yanlış kartla çalıştıysa siparişler tek tek seçilmesin.
- "Hepsi" seçeneği operasyon değişiminde yok; ikisi de değişecekse iki kez yapılır.
- Sağlam = `IsRepair=0`. O siparişteki kayıp zaman ve kaçak satırları da sağlam tarafında değişir.

## Açık kalanlar / sonraki adım
- 192.168.1.69'a (`UZM_WEB`) kurulmadı. API ve UI birlikte kurulmalı; tarif 2026/12/21 "69'a kurulum".
- Eski ekranla fazladan değişmiş kayıtlar düzeltilmedi (izi `ChangedExp` = "TOPLU: ...", ama eski operasyon saklanmıyor).
