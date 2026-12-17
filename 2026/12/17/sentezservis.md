# sentezservis — 2026-12-17

## Yapılanlar

### 1. Stok Devir Hızı panosu Superset'e kuruldu
- **Neden:** Kullanıcı msr.uzmanadres.com'a kurulmasını, eskinin silinmesini istedi.
- **Ne yapıldı:** `python -X utf8 olustur.py` ile ZIP yeniden üretildi. Tarayıcıdaki açık yönetici oturumuyla API: eski pano (id 4) ve 29 grafiği DELETE; `POST /api/v1/dashboard/import/` (overwrite=true, passwords = `databases/SentezCore2026_Modasima.yaml` için superset_okur şifresi, şifre dosyası `~/superset_okur_sifre.txt`). Yeni pano id 5, `/superset/dashboard/modasima-stok-devir-hizi/`.
- **Not:** Yerel http sunucusundan fetch, Chrome özel ağ engeline takıldı; dosya geçici bir file input'a yüklenip JS ile okundu.
- **Sonuç:** 4 sekme açıldı, hata kutusu yok; Stok 1.040.991, devir 0,14, sevk bazlı devir 0,92.
- **Commit:** README durum + ZIP.

### 2. Raporlar renk/beden bazına çevrildi
- **Neden:** Kullanıcı: raporlar ürün değil renk/beden bazlı olmalı.
- **Ne yapıldı:** `olustur.py`: `URUN` grubuna ColorCode, SizeCode eklendi; yeni `VARYANT` listesi (kod, ad, renk, beden) en hızlı/yavaş 25, ölü stok, tükenmek üzere tablolarında; trend grafiği kod+renk+beden serisi; `stoklu_urun` metriği InventoryVariantId sayar ("Stoklu Varyant"); 3. sekme adı "Renk / Beden Bazlı Devir Hızı". ZIP yeniden üretildi, aynı yöntemle overwrite import.
- **Sonuç:** 4 sekmede hata yok; 3. sekme tablolarında Renk ve Beden kolonları görünüyor.

### 3. Stokta kalma günü 90–120 sarı
- **Ne yapıldı:** `olustur.py` URUN_RENK'e `≤ x ≤` 90–120 SARI (#F9A825) kuralı. ZIP import 200 döndü ama mevcut grafiklerin params'ını güncellemedi (changed_on değişmedi); 3 tabloya (Kategori/Grup Özeti, Renk/Beden Bazlı Devir, Varyant Bazlı Devir) `PUT /api/v1/chart/<id>` ile kural eklendi.
- **Ders:** Superset'te bu sürümde overwrite import grafik params'ını her zaman yenilemiyor; değişiklikten sonra API'den params kontrol et.
- **Sonuç:** 93/105/108 günlük hücreler sarı, >120 kırmızı.

### 4. Devir hızı ve stok yeterlilik gün oldu
- **Neden:** Kullanıcı devir hızını gün olarak ve ürünün stokta kaç gün durduğunu görmek istedi; sonra stok yeterliliği de gün istedi.
- **Ne yapıldı (`olustur.py`, metrik id'leri aynı):** devir_hizi_13h = SUM(AvgStock_13w)*91/SUM(NetSales_13w); devir_hizi_52h = AvgStock_52w*364/NetSales_52w; sevk = AvgStock_13w*91/(satış+kardeş net çıkış); stokta_kalma_gunu = ClosingStock*91/NetSales_13w; stok_yeterlilik = ClosingStock*28/NetSales_4w (gün). En hızlı 25 artık artan sıralı. Renk kuralları gün eşiklerine çevrildi.
- **Kurulum:** Pano 5 + 29 grafik + 5 sahipsiz eski grafik (isim değişince kalan) + dataset 6 silindi, ZIP temiz import edildi.
- **Sonuç:** Genel: satış devir süresi 2.613 gün, stokta kalma 2.453 gün, sevk bazlı 396 gün; 4 sekme hatasız.

### 5. 90 gün altı sarı
- **Neden:** Kullanıcı: 90 günün altı değerli, sarı olsun.
- **Ne yapıldı:** Devir süresi ve stokta kalma günü: <90 SARI, >120 KIRMIZI, 90–120 renksiz (eski yeşil ve 90–120 sarı kaldırıldı). Tüm kurallara `useGradient: false` (gradyanda 0.05 opaklıkla görünmüyordu). Canlıda 3 tabloya `PUT /api/v1/chart/<id>`; `olustur.py` aynı.
- **Sonuç:** 61 gün hücresi düz sarı, 197 düz kırmızı.
