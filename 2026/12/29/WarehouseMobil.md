# WarehouseMobil — 2026-12-29

## Yapılanlar

### 1. "Sipariş satırları desteklenmiyor; faturayı ofis kesmeli"
- **Neden:** SentezServis `fe160fe` ile kargo masrafı kartsız ve KDV'siz yazılıyor (`ExpenseId` NULL, `Explanation` = Kargo). `sp_WM_SiparisFaturala` kartsız masrafı 51008 ile reddediyordu.
- **Ne yapıldı:** o koşul kaldırıldı, masraf satırının `Explanation`'ı da faturaya taşınıyor (bugün düzeltilen 109 faturayla aynı biçim). Canlıya kuruldu; eskisi `dagitim/sql-yedek/sp_WM_SiparisFaturala-20261229-oncesi.sql`.
- **Doğrulama:** atanmış 3 sipariş (00338639, 00338674, 00338759) kontrollerden geçiyor, satır toplamı = genel toplam. Fatura kesilmedi; ilk gerçek fatura kontrol edilecek.

### 2. Kargo fişine beden (0.7.6)
- **Karar (kullanıcı):** beden fişe geri kondu (26.12'de müşteri şikâyetiyle çıkarılmıştı). Ayrı BEDEN sütunu; ürün adı ve fiyat yine yok.
- **Dosyalar:** `CargoSlip.kt`, `SlipRenderer.kt`, `SlipRepo.kt`. Emülatörden sahte yazıcıya basılıp görüntüsü kontrol edildi.
- **Paket:** `dagitim/WarehouseMobil-0.7.6.apk` (versionCode 24), FreeMDM'e yükleniyor.
- **Commit:** `e71ea19`

### 3. Fişte toplam adet (0.7.7)
- İstek: satırların sonuna toplam adet. `CargoSlip.totalQty`, `SlipRenderer` TOPLAM satırı; sığmayan kalemler de toplama dahil.
- Doğrulama: `SlipTotalTest`; örnek fiş (17) ve 22 kalemli gerçek fatura (22) sahte yazıcıda görüldü.
- Paket: `dagitim/WarehouseMobil-0.7.7.apk` (versionCode 25), FreeMDM e yükleniyor. **Commit:** `1d67a05`
