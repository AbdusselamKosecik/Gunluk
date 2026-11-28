# sentezservis — 2026-11-28

## Bağlam
Kullanıcı sordu: kesimde parça işçilik (Erp_WorkOrderProduction 167) giriliyor; bant sonu ve paketlemede de giriliyor mu? İstek: kesim bitince dikime giriş, bant sonunda dikimden çıkış, paketleme bandına inince paketlemeye kabul, koli olunca paketten çıkış.

## Yapılanlar

### 1. Mevcut durum tespiti (canlı SentezCore, yalnız okuma)
- **Neden:** soruyu cevaplamak.
- **Ne yapıldı:** Erp_Process listesi + Erp_WorkOrderProduction proses/tip/InOut dağılımı; fiş 10/129/130 kalemlerinin iş emri bağı.
- **Sonuç:** Yalnız 167 Kesim (ProductionType 1, 1092 kayıt) aktif. 74 Sewing / 85 Finish ProductionType 2 kayıtları 7–10 adet, son 11.04.2026 (eski). Bant sonu = fiş 10 (→42) + UZM_UretimOkutma; paketleme = fiş 130 + UZM_TezgahHareket/UZM_PaketOkutma. WorkOrderProduction yazılmıyor.
- **Not:** akşam 192.168.0.2:1433 erişilemez oldu (ping zaman aşımı).

### 2. Tasarım: iş emri proses hareketleri
- **Kullanıcı kararları:** dikim = 74 Sewing, paket = 196 Paket; dikime giriş kesim bitince otomatik; iş emri kalemi+beden+gün bazında toplu kayıt; ProductionType 2 InOut 1/2 + Variant; dikime giriş = yalnız Fabric parçası kesim adedi; Sentez'de başka bir şey tetiklemiyor; canlıya alma = yalnız o günden sonra kesimi başlayan iş emirleri (geçmiş doldurma yok).
- **Yaklaşım (A):** SentezServis'te 5 dk'lık eşitleme işi `isemri-proses-hareketleri`; kaynaklar: kesim 167/type1/Fabric (giriş 74), UZM_UretimOkutma SUM(Miktar) (çıkış 74), UZM_TezgahHareket Islem 1 (giriş 196), Islem 2+4 kapanmış koli KapanisAt (çıkış 196). Eşleme tablosu UZM_ProsesHareket; yalnız kendi kayıtlarını günceller/IsDeleted. YazmaAcik=false kuru çalışma. Planlama panosuna IsDeleted filtresi + Paketleme aşamasına 196.
- **Dokunulan dosyalar:** `docs/superpowers/specs/2026-11-28-isemri-proses-hareketleri-design.md`
- **Commit:** `9e5c449` — docs: iş emri proses hareketleri tasarımı

### 3. Canlıdan kayıt biçimi doğrulandı (VPN sonrası, yalnız okuma)
- **Bulgular:** Sentez ekranından girilmiş 74 kayıtları: ProductionType 2, InOutType 1, StartProductionTime 1899-12-30 hh:mm:ss, StartQuantity/GivenQuantity 0, Variant satırları kalemin tüm varyantları (0 dahil). Kesim kayıtlarının 1059/1092'sinde WorkOrderId boş → WorkOrderItemId üzerinden. Markers1 her zaman ana kumaş (AnaKumas/ANA KUMAS/Fabric) → Fabric = ProductionSubType 1 sabit (ad eşlemesi kaldırıldı).
- **Commit:** `07e4bc5` — docs: canlıdan doğrulanan Sentez kayıt biçimi

### 4. Kalite ve paket birimi netleşti
- 2. kalite/hatalı okutmalar dikim/paket çıkışına dahil; Erp_WorkOrderProduction(+Variant)'ta kalite sütunu yok (canlı INFORMATION_SCHEMA) → kalite dağılımı raporda.
- Paket çıkışı = parça adedi: kaynak UZM_TezgahHareket (KoliDeposu bileşen × paket adedi yazıyor); Erp_BoxItemVariant/UZM_PaketOkutma paket biriminde, kullanılmaz.
- **Commit:** `beebdc1`

## Kararlar
- B (her uygulama anında yazar) ve C (trigger) elendi: elle Sentez kesimi kaçar / ERP tablosuna trigger riski.

## Açık kalanlar / sonraki adım
- Kullanıcı tasarım belgesini onaylayacak → writing-plans → uygulama.
- Ayrı iş: bantsayim kesim aşımı kontrolü 167'nin tüm parçalarını topluyor; Fabric kuralı orada da uygulanmalı mı sorulacak.
