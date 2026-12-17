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

### 6. Her şey yıllık (52 hafta)
- **Neden:** Kullanıcı: 13 haftalıklar çıksın, her şey yıllık olsun; yıllık net satış unutulmasın.
- **Ne yapıldı:** `sql/02_InventoryTurnoverViews.sql` view'ına 52h pencereler (GrossSales, Returns, Incoming, ExcludedOut/In, StartStock) ve `NetSales_52w_LY` eklendi. Canlıya pyodbc ile (`ErpBaglantiCumlesi`, appsettings'ten; anahtarlar UID/PWD'ye çevrilmeli, aksi halde "Login failed for user ''") GO bölümleriyle uygulandı, `EXEC dbo.sp_RefreshInventoryTurnoverWeekly`. 607.577 satır, superset_okur yetkisi duruyor. `olustur.py`: metrik id'leri yeniden adlandırıldı (devir_suresi, sevk_devir_suresi, net_satis_52h, iade_orani_52h, sell_through_52h, kardes_cikis_52h), 13h/4h metrikler ve stok yeterlilik kaldırıldı; ölü stok = 1 yılda satış yok; tükenmek üzere = stok × 364 < 21 × yıllık satış. Pano + 29 grafik + dataset silinip temiz import.
- **Not:** Önce VPN açıktı, 192.168.1.3:1433 erişilemedi; kullanıcı kapatınca uygulandı.
- **Sonuç:** Satış devir süresi 1.565 gün, stokta kalma 2.200, sevk bazlı 563, yıllık sell-through %8,4, iade %0,1, yıllık satış değişimi −%22; 4 sekme hatasız. Kapsam: şirket 2, depo '0' (01 SQL `WarehouseCode='0' AND CompanyId=2`).
- **Commit:** `cb20298`, README.

### 7. Renk bazlı sekme
- **İstek:** 4→5, 3→4, yeni 3 = aynısı ama yalnız renk (beden yok).
- **Ne yapıldı:** `olustur.py`: `RENKLI` (kod, ad, renk) ve `URUN_RENKLI` listeleri; 3. sekme bloğu kopyalanıp grup listeleri ve grafik adları değiştirildi (adlar uuid5 kaynağı, benzersiz olmalı), trend grubu kod+renk. 35 grafik. Pano + grafikler + dataset silinip temiz import.
- **Sonuç:** 5 sekme hatasız; 3. sekme tablosu: Ürün Kodu, Ürün Adı, Renk, Kategori, Grup, Stok, Yıllık Net Satış...

### 8. Renk/beden ters eşlenmişti
- **Bulgu:** Kullanıcı: renk kolonunda beden var. DB: ColorCode = 80B/38, SizeCode = SİYAH. `sql/01_InventoryWeeklyStock.sql` renk için Variant2Id, beden için Variant1Id kullanıyordu; doğrusu Variant1 = renk, Variant2 = beden.
- **Ne yapıldı:** İki sorguda join'ler değiştirildi; 01 SQL canlıya uygulandı, `sp_RefreshInventoryWeeklyStock` + `sp_RefreshInventoryTurnoverWeekly`. 607.578 satır, stok 1.040.958, superset_okur yetkisi duruyor. Pano `?force=true` ile açıldı: renk sekmesinde TEN/BEYAZ/SİYAH.

### 9. Sayfa altı açıklamalar
- **Ne yapıldı:** `olustur.py`: `ACIKLAMA` (sekmeye özel okuma notu) + `ORTAK` (kapsam, dönem, kardeş şirket, renk kuralı) + `TANIMLAR` (12 alanın anlamı ve formülü, markdown tablo); `dashboard_zip` her sekmenin sonuna 12 genişlik, 120 yükseklik MARKDOWN satırı ekler. Temiz import.
- **Sonuç:** 1. sekmede açıklama kutusu 960 px, tablo içinde kesilmeden görünüyor.

### 10. Son giriş gün, "Kaç Günlük Stok" geri
- **Ne yapıldı:** `son_giristen_gun` = MAX(WeeksSinceLastIncoming)*7; yeni `gunluk_stok` = SUM(ClosingStock)*28/SUM(NetSales_4w) ("Kaç Günlük Stok (son 4 hafta hızıyla)"), <21 turuncu; ürün tablolarına ve tükenmek üzere tablolarına eklendi; açıklama tablosu güncellendi. Temiz import.
- **Karar:** Yıllık hızla olan "Stokta Kalma Günü" ile güncel (4 hafta) hızla olan "Kaç Günlük Stok" ikisi birlikte duruyor; ikincisi güncel durumu gösterir.
- **Sonuç:** 3. sekme örnek: 6025 TEN stok 3.208, yıllık net satış 9.379, devir 93 gün, stokta kalma 125, kaç günlük stok 240, son giriş 147 gün.

### 11. Kaç günlük stok yıllık hızla
- **Neden:** Kullanıcı: son 4 hafta değil son seneye göre; sezonluk firma değiliz.
- **Ne yapıldı:** `gunluk_stok` (4 hafta) silindi; `stokta_kalma_gunu` (bugünkü stok × 364 / yıllık net satış) etiketi "Kaç Günlük Stok Var (stokta kalma günü)", KPI kutusu "Kaç Günlük Stok Var". Açıklama tablosu güncellendi. Dashboard'da artık 4 haftalık metrik yok. Temiz import.
- **Not:** İlk denemede yama betiği assert'te durdu, pano o sırada silinmişti; düzeltilip birkaç dakika içinde yeniden yüklendi.
- **Sonuç:** KPI 2.200 gün; 3. sekme sıralı (6025 TEN 9.379 ilk).

### 12. Üç şirket birleşik (01 + 03 + 04, depo 0)
- **Neden:** Kullanıcı: varyantın ana tanımı 01'de; 03 ve 04'teki satış/iade barkoda göre 01'dekilerle toplanacak; stok tek stok; tüm şirketlerde 0 depo.
- **Şirketler:** Erp_Company RecId 2 = 01 Modasima, 5 = 03 Viumod, 7 = 04 Viuma (8/9/10 = 2027 kopyaları, kullanılmadı). Depo 0: 2 "İst. Merkez Mamul Toptan", 5 "İst. Merkez Mamul", 7 "Tokat Depo".
- **Ne yapıldı (`sql/01_InventoryWeeklyStock.sql`):**
  - `@ExcludedAccounts` şirket bazlı oldu (aynı kod başka şirkette başka cari): 2: 120.01.246, 120.01.004, 320.01.001, 120.01.048, 120.01.048-1; 5: 320.01.001, 120.01.003, 120.01.006, 320.01.004, PCLN-16149, PCLN-16243; 7: 320.01.001, 320.01.002, 320.02.001/002/003, 120.01.006. VIUMA INTERNATIONAL B.V. (yurt dışı) hariç tutulmadı.
  - `#VarMap`: 01 varyantları kendine; 03/04 varyantları aynı barkodlu 01 varyantına (ilk eşleşme). Eşleme oranı: 5'te 4.481/4.499, 7'de 3.707/3.773 varyant.
  - `#Lines` artık yalnız 0 depoları (2,5,7) okur, varyant/ürün id'leri 01'e çevrilir, eşleşmeyen satır silinir (7.088 satır). CompanyId sonuçta sabit 2.
- **Sonuç:** 609.315 satır. Stok 1.040.754 (03/04 depo 0 stokları ≈ 0: −533 / −736). Yıllık net satış 172 bin → 840 bin. Satış devir süresi 1.565 → 418 gün, kaç günlük stok 2.200 → 451, sell-through %25,8, iade %5,0, yıllık satış değişimi +%69. superset_okur yetkisi duruyor; pano yeniden kuruldu, açıklama metni güncellendi.
- **Açık:** Şirketler arası net çıkış 68.868 kaldı (1,30 M çıkış vs 1,23 M giriş); fark, 03/04'ün 0 dışı depolarına giden sevkler veya eşleşmeyen satırlar olabilir, incelenmedi.
