# paketleme — 2026-11-29

## Bağlam
Kullanıcı Paketleme masaüstü uygulamasını açtırdı, ardından Koli QR (KLY kolileri) küçük etiketinde birden fazla renk/beden
olunca hepsinin küçük küçük yazılmasını istedi: "db'ye en fazla renk beden olan var, ona göre box etiketini düzenle".

## Yapılanlar

### 1. Uygulamayı çalıştırma
- `dotnet build Paketleme.Desktop/Paketleme.Desktop.csproj -c Debug`, `bin/Debug/**/Paketleme.Desktop.exe` başlatıldı
  (pencere "Modfex — Paketleme"). Değişiklikten sonra yeniden derlenip yeniden açıldı.

### 2. Koli QR etiketi: çok renk / beden
- **Neden:** Liste sorgusu `MIN(r.ItemCode)` ile yalnız ilk rengi, `Bedenler`'i renksiz basıyordu; karma kolide renkler kayboluyordu.
- **DB ölçümü (salt okunur, CompanyId=2):** KLY kolilerinde en çok 4 satır / 2 renk (8 koli çok renkli / 1540);
  tüm Erp_Box'ta en kötü 11 satır = 5 renk × 4 beden, bir kolide 10 satır / 9 renk, en uzun renk adı 11 karakter.
- **Ne yapıldı (`Paketleme/Ekranlar/Veri/KoliQrEtiketi.cs`):**
  - `KoliQrDetay(BoxId, Model, Renk, Beden, Adet)` ikinci sorgu (BoxId IN, 1000'lik parça; GROUP BY koli/model/renk/beden,
    sıra Variant1Order/Variant2Order) → `RenkSatirlariOlustur` → `KoliQrKaydi.RenkSatirlari` (çok modelde "Model Renk",
    KoliEtiketi.Matris kuralıyla aynı). `RenkOzet` liste sütunu (KoliQrView.axaml `K.RenkOzet`).
  - 45×20: tek renkte eski düzen. Çok renkte barkod ≤ 2,8 mm, "Model = toplam", sonra `RenkSatirlariCiz`:
    önce "RENK 80B:17 85B:17" düz satırlar (≥ 1,5 mm sığarsa), sığmazsa mini tablo (üst satır bedenler, renk başına adetler);
    yazı 2,0 → en az 1,15 mm; en az boyda sığmayan renkler "+N RENK / COLOR".
  - 100×100: çok renkte QR 46 mm, barkod 6 mm, "Model = toplam", renk satırları 66,5–87,5 mm, ORDER satırı yerinde.
- **Dokunulan dosyalar:** `Paketleme/Ekranlar/Veri/KoliQrEtiketi.cs`, `Paketleme/Ekranlar/KoliQrView.axaml`,
  `Paketleme.Tests/KoliQrEtiketiTestleri.cs` (renk gruplama, 2×2 düz satır, 3/5 renk × 4 beden tablo, 9 renk "+N",
  100'lük çok renk, tek renk eski düzen; alanlar etiket içinde, yazı ≥ 9 nokta).
- **Sonuç / doğrulama:** `dotnet test` 180 geçti / 57 atlandı. ZPL, `yaziciaktarici/ZebraSimulator` ZplCizici ile PNG'ye
  çizilip gözle kontrol edildi (1×2, 2×2, 2×4, 5×4, 9×4). Canlı `ListeAsync(2)` salt okunur: 1540 koli, 8 çok renkli,
  ör. EXP2600709 "SİYAH-EKRU 80B:1 / SİYAH-TEN 75B:16 85B:15 90B:3".
- **Commit:** `65bde79` — Koli QR: cok renkli kolide her renge ayri satir, sigmazsa renk x beden mini tablo (push: main)

## Kararlar
- Küçük etikette en küçük yazı 1,15 mm (203 dpi'de 9–10 nokta); altına inilmez, sığmayan renk "+N" olur.

## Açık kalanlar / sonraki adım
- Gerçek Zebra'da basılıp okunurluk denenmedi; dağıtım yaması (zip) üretilmedi, makinelere kurulmadı.

### 3. Koli QR küçük etiket: üst boşluk yarıya
- **Neden:** Kullanıcı: "boşluk fazla, yukarıdan kaç mm aşağıdaysa yarısı kadar yukarı al".
- **Ne yapıldı:** `ZplIkili` ^LT = Ayarlar `EtiketUstMm` / 2; `CizKucuk` üst kenar 1,5 → 0,75 mm (QR boyu aynı, alt kenar 1,5).
  Varsayılan 3 + 1,5 = 4,5 mm → 2,25 mm. Ürün etiketi ve 100×100 değişmedi.
- **Test:** `Kucuk_etikette_ust_bosluk_yariya_iner` (^LT12, QR ^FO12,6, barkod y=14) önce kırmızı, sonra yeşil; tüm suite 181 geçti / 57 atlandı.
- **Commit:** bkz. paketleme `git log` — "Koli QR kucuk etiket: ust bosluk yariya". Gerçek yazıcıda denenmedi.

### 4. Koli QR küçük etiket: üst boşluk ortalamaya
- **Neden:** Kullanıcı: "şimdi de çok yukarıda, eskisi ile şimdikinin ortalaması".
- **Ne yapıldı:** ^LT = `EtiketUstMm` × 0,75; üst kenar 1,125 mm. Varsayılan ayarla 4,5 (eski) / 2,25 (yarı) → 3,375 mm.
- **Test:** `Kucuk_etikette_ust_bosluk_eski_ile_yarisinin_ortalamasi` (^LT18, QR ^FO12,9, barkod y=17); suite 181 geçti / 57 atlandı.

### 5. İş emri no'ları Excel'e göre (canlı SentezCore, CompanyId=2)
- **Neden:** Kullanıcı: "order numaralarını Excel'dekilerle değiştir; WorkOrderNo yeterli, çakışıyorsa eski kodun sonuna -IPT".
  Kaynak: `X:\Gitlab\modfex-apparel\EXPORT 26 - koli raporu.xlsx` (Koliler sayfası, koli barkodu → İş emri).
- **Karşılaştırma (salt okunur):** 770 KLY kolinin tamamı Sentez'de; 8 grup uyumlu. Farklı: PZR-P (39 koli, WO 4315),
  PZR-F (22 koli, WO 4321), 6813-2 (81 koli, WorkOrderId boş — Excel 4836-2; Sentez'deki 4836-2 RecId 81591 aslında 6816 kalemli,
  6813 iş emirleri 4558/4559).
- **Yapılan (scratchpad `sqldene/isemriad.cs`, deneme ROLLBACK → `--onayla` COMMIT → tekrar 0 değişiklik):**
  `Erp_WorkOrder` 81599 '4315' → 'PZR-P', 81600 '4321' → 'PZR-F' (+ `UZM_SiparisWorkOrder.WorkOrderNo`). Çakışma yoktu.
  Eski değerler betikte yorum olarak saklı.
- **Yapılmayan:** 6813-2 — kolilerin iş emri bağı yok; yalnız ad değiştirmek etikete yansımaz. Kullanıcıya soruldu.

### 6. EXP2600173–253 order yok + etikete order
- **Soru:** "EXP2600253 ile 173 arasında order yok, nedendir" → bu 81 koli 6813-2; `Erp_Box.WorkOrderId` boş (salt okunur
  sorguyla doğrulandı: 170–172 4284-4, 173–253 iş emri yok, 254– 4312). Koli listesi yüklenirken 6813-2 için iş emri
  bulunamamış (Excel 4836-2, Sentez'deki 4836-2 ise 6816 kalemli). Düzeltme kullanıcı kararını bekliyor (madde 5).
- **İstek:** "etikete model kodunun yanına order ekle" → `ModelOrder(k)` = "Model · IsEmriNo"; çok renkte "… = toplam";
  sığmazsa yazı 2,3/2,2 → en az 1,7 mm (`SigdirBoy`). İş emri yoksa yalnız model.
- **Test:** `Kucuk_etikette_model_yaninda_order_is_emri_no` önce kırmızı, sonra yeşil; suite 182 geçti / 57 atlandı;
  ZebraSimulator PNG ile gözle kontrol.

### 7. 4836-2M iş emri açıldı, 6813-2 kolileri bağlandı (canlı)
- **Neden:** Kullanıcı: "order gene yok, 4836-2M diye order açıp ona bağlar mısın".
- **Şablon:** PZR-P (RecId 81599): WorkOrderType 15, CurrentAccountId 625458, renk başına Erp_WorkOrderItem + varyantlar,
  UZM_SiparisWorkOrder (sipariş 585627 / kalem 964639). Koli bağları 4 yerde: Erp_Box.WorkOrderId,
  Erp_BoxItem.UD_WorkOrderItemId, UZM_PaketKoli.WorkOrderId, Erp_InventoryReceiptItem.WorkOrderId (mamul fişi 796590).
- **Betik:** scratchpad `sqldene/wo4836m.cs` (deneme ROLLBACK ×2 → `--onayla` COMMIT). Yeni iş emri **RecId 81603** "4836-2M",
  kalemler 94577 (renk 219, 873), 94578 (297, 1935), 94579 (533, 872); toplam 3680 = sipariş kalemi.
  81 koli / 81 koli kalemi / 81 UZM_PaketKoli / 81 fiş satırı (rowcount 729 tetikleyici kaynaklı; gerçek satır 81, başka ürün 0).
  Çakışan 4836-2M yoktu. Geri alma adımları betik başında.
- **Doğrulama:** EXP2600173–253 → 4836-2M (81 koli), fiş 796590'da 6813-2 satırları 4836-2M.

### 8. Yazdırmada model değişince 2 boş sıra
- **İstek:** "yazdırmada her model değişiminde araya 2 sıra boşluk".
- **Ne yapıldı:** `ZplIkili`: liste sırasında art arda aynı model = grup; her grup yeni sıradan başlar, gruplar arası
  `ModelArasiBosSira = 2` boş ^XA…^XZ. Yalnız 2'li küçük etiket; 100×100 değişmedi.
- **Test:** `Model_degisince_yeni_siradan_baslar_araya_iki_bos_sira` kırmızı → yeşil; suite 183 geçti / 57 atlandı.
  Boş sıranın Zebra'da boş etiket olarak ilerlediği gerçek yazıcıda denenmedi.
