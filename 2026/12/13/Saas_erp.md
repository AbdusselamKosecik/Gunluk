# Saas_erp — 2026-12-13

## Bağlam
Sahibinin isteği: 18 eski mobil projeyi (`D:\Backup\007-Coding\` altında Nitro, Sentez el terminalleri, PocketRoute/LiveRoute, PocketShop, PocketRest, LilaTicari) incele, API'leri ve kartları hazırla, en az sayıda mobil uygulamada topla, depolarını aç. "Bana bir şey sormadan tamamla." Akşam ek istek: "E-irsaliye e-fatura kısımlarına da bak."

## Yapılanlar

### 1. Eski projelerin analizi
- **Dokunulan dosyalar:** `docs/design/eski-mobil/01..04`, `docs/design/2026-12-13-eski-mobil-uygulamalar-yeni-mobil.md` (eşleştirme, kurul kararları K1-K13, API sözleşmesi A/B/C).
- **Karar:** 18 → 3 uygulama: Depo, Saha, Garson. Neden: kullanıcı, cihaz ve izinler ayrışıyor (konum izni depocudan istenmesin). Saas_mobile yönetici uygulaması olarak kalır.
- Eski kaynaklar yalnız okundu. Bazılarında düz metin parola var (LiveRoute.cfg, PocketRoute cihaz parametreleri, LiveCountingApp Startup.cs/query.txt, cihaz Parameters.cfg); değer hiçbir yere kopyalanmadı, hâlâ geçerliyse değiştirilmeli.
- **Commit:** `f934ce3b2`, `92515763a`

### 2. Ortak altyapı (A0)
- Sunucunun belge içinden fiş açması (`InternalReceiptService`: kalıcı anahtar + açık onay kipi), kasa fişinde tekrar koruması ve izinler, fiyat/plasiyer port'ları.
- **Commit:** `503529533`, `b09487e08`

### 3. Dilim A — depo (Inventory)
- Barkod kuralı, okutma, çok cihazlı kör sayım (fark fişleri taslak), yoldaki depolu iki adımlı transfer, fiyat bulma. Migration `20261213171355_Sprint014_MobileWarehouse`.

### 4. Dilim B — saha satış (Crm/Orders/Inventory/Finance)
- Rut, ziyaret nedeni, saha kullanıcısı, ziyaret, saha siparişi, araç satışı/iadesi, tahsilat. Migration `20261213170717_Sprint014_MobileFieldSales`. Konum 180 gün sonra silinir.

### 5. Dilim C — restoran (yeni modül `VuoApp.Modules.Restaurant`)
- Bölüm, salon, masa, istasyon, menü, seçenek, ödeme tipi, neden kartları; adisyon, ödeme, ayırma/taşıma, mutfak fişi, gün sonu; değiştirilemeyen `BillEvent` geçmişi. Migration `20261213173843_Sprint014_Restaurant`. Stok/finans kaydı v1'de yok.

### 6. Web ekranları
- Ortak `card-page` bileşeni, 17 ekran, 11 dil.

### 7. E-belge (E1)
- **Bulgu:** e-fatura var ama hatalıydı: dövizli fatura TRY gidiyordu, birim hep C62, satıcı kimliği bütün firmalarda ortaktı. **E-irsaliye hiç yok** (E2: entegratör seçimi + test hesabı gerekir).
- **Yapılan:** gönderim öncesi denetimler, firma bazlı satıcı kimliği, "sonuç bilinmiyor" durumu, sahiplenmeli tek gönderim, birim kodu ve para birimi kuralı, irsaliyeden faturaya doğru fiyat.
- **Belgeler:** `docs/design/2026-12-13-e-belge-e-irsaliye.md`, `docs/runbooks/einvoice-supplier.md`
- DEV'de gönderilmiş e-belge ve tanımlı entegratör yok (salt okunur sorgu). PROD'a bakılmadı.

### 8. Güvenlik incelemesi
- Depo dilimi **BLOK** aldı: istemci `X-Idempotency-Key: transfer:<id>:dispatch` ile taslak fiş açıp stok düşmeden transferi "yolda" gösterebiliyordu. Çözüm: istemci anahtarında `:` kabul edilmez (`VuoApp.Shared/Http/ClientRequestKey.cs`), iç kipte tür/onay tutmayan fiş reddedilir. İkinci bakışta blok kalktı.
- Diğerleri: kör sayım sunucuda belirlenir; araç deposu bağlamak/devretmek `inventory:approve` ister; saha siparişi otomatik onaylanmaz; kuver düşürme yetki + neden ister; e-faturada alıcı unvanı her yolda denetlenir.

### 9. Doğrulama
- Son kod: birim 10.262, web 4.089 geçti. PostgreSQL 588 testte 25 hata; aynıları değişikliksiz `dev`'de de var.
- Uçtan uca senaryo (`wt/i-e2e.py`, geçici yerel PostgreSQL + gerçek API): mal kabul, sayım, transfer, ziyaret, sipariş, araç satışı, tahsilat, adisyon, gün sonu: hata 0.

- Ekran incelemesi (2 tur): "1.250" fiyatı 1,25 kaydediliyordu, hata alanın yanında değildi, `TL` kodlu firmada e-fatura reddediliyordu, fatura tek tıkla iptal oluyordu; hepsi düzeltildi.
- **Commit (dev):** `f8517b766` (11 özellik/düzeltme commit'i, `d21aec046..f8517b766`)

## Kararlar ve dersler
- Proje ajanları ~20-25 turda duruyor; büyük dilimler `general-purpose` ajanla yürütüldü.
- Dilimler ayrı worktree'de yazıldı, `son-entegrasyon` dalında `wt/i-resolve.py` ile birleştirildi (JSON sözlükler anahtar bazında, migration snapshot'ı bizden).
- Geçici ortam betiği `wt/tw-up-k.sh`; `Seq__Url` ve `OpenTelemetry__Endpoint` boşsa API açılmıyor.
- Kart formunda "1.250" = 1250 (binlik). Form değeri bu yüzden virgüllü ondalıkla yazılıyor.

## Açık kalanlar
- **DEV yayını takılı:** .57'deki `vuoapp-deploy` servisi (tek iş parçacıklı Python) 14:52 UTC'den beri dışarıdan açık kalan bir bağlantıda bekliyor; Actions koşusu 60 dk'da zaman aşımına düştü. `sudo systemctl restart vuoapp-deploy` sahibinden bekleniyor. Betik root çalışıyor ama herkes yazabiliyor, port da internete açık.
- Eski stok bakiyesi uçları kör sayımda da `inventory:read` sahibine miktar gösteriyor: karar bekliyor.
- PROD'a çıkmadan önce `EInvoice__Supplier__TenantId` (runbook).
- 25 eski entegrasyon testi hatası.
