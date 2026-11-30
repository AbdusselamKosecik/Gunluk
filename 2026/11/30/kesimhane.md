# kesimhane — 2026-11-30

## Bağlam
Kullanıcı: "TEST01 için tüm kesim hareketlerini temizleyebilir misin?" (canlı SentezCore, CompanyId 2).

## Yapılanlar

### 1. TEST01 kesim hareketleri silindi (canlı)
- **Tespit (salt okunur):** İş emri TEST01 = Erp_WorkOrder 81574 (kalemler 94479–94481). Kesim hareketleri
  `Erp_WorkOrderProduction` (ProcessId 167; WorkOrderId boş, WorkOrderItemId ile bağlı): 194912 (tip 1, 700), 195044 (tip 1, 560),
  195045 (tip 1, 70), 195041 (tip 5 planlanan, 140) + 28 `Erp_WorkOrderProductionVariant`. Allocation / SerialTransaction /
  ProductionEmployee / Invoice / Item / UZM_UretimOkutma bağlı satırı 0. UZM_KesimGiris boş.
- **Ne yapıldı:** scratchpad `sqldene/test01sil.cs` — deneme ROLLBACK → `--onayla` ile JSON yedek + COMMIT → tekrar çalıştırınca 0 satır.
  Yedek: `X:/Gitlab/modfex-apparel/yedek/sentez-test01-kesim-20261130-113147.json` (tüm kolonlar).
- **Dokunulmayan:** Pastal tanımı UZM_Pastal 310002 (6328-4731001-EKRU-D) + revizyonlar 100026/150031 (PDF'ler), iş emri, kalemler, Erp_Requirement.
- **Kod değişikliği yok.**

### Uygulama logosu (13:10)
- **Neden:** Kullanıcı: "tüm desktop ve mobil uygulamalara repository bazlı farklı logo".
- **Ne yapıldı:** Avalonia varsayılan logosu yerine Modfex/Selvedge işareti dili: yuvarlak kare, degrade, solda kumaş kenarı şerit (#E0913A, #DC4A3F), ortada "KH" (Segoe UI Bold, #FCEEDD); bu uygulamanın rengi #D2463C→#7A1E19. `Assets/uygulama.ico` (16–256), MainWindow `Icon`, Desktop csproj `ApplicationIcon`, Android `Icon.png` (400). `avalonia-logo.ico` silindi. Üretici: Pillow betiği (scratchpad `logo/logo.py`, renk tablosu 10 uygulama için günlüklerde).
- **Doğrulama:** Desktop derlemesi 0 hata. **Commit:** `2c457ee` (push: main).

### TEST01 kesilecek kayıtları (16:58)
- **Neden:** Kullanıcı: "TEST01'de kesilen miktarlar 0 ama Kesimhane'ye gelmiyor". Kesimhane listesi yalnız Sentez kesim kayıtlarından (Erp_WorkOrderProduction, proses 167, tip 1/5) gelir; TEST01'de hiç kayıt yoktu (silinmiş dahil). Kullanıcı: "sadece kesilecekleri oluştur".
- **Ne yapıldı (canlı, scratchpad `sqldene/test01kesim.cs`, deneme ROLLBACK → `--onayla` COMMIT):** Sentez'in kendi plan kaydı (133765) şablon: kalem başına planlanan kayıt (tip 5, alt tip 1, DocumentNo sıradaki, Cutter "1.Table", FabricType "Düz", kat 1, adet = kalem), bedenler Erp_WorkOrderProductionVariant (kalem varyantlarının adetleri).
  - 195275 (00000026) kalem 94479 TURKUAZ 700, 195276 (00000027) 94480 TURUNCU 1400, 195277 (00000028) 94481 SİYAH 1400; her biri 7 beden (70B–105B).
  - Geri alma: bu RecId'lerin varyant ve kayıt satırları silinir.
- **17:10 düzeltme:** Kullanıcı: "senin girdiklerini Sentez görmüyor; 195278 benim Sentez'den girdiğim". Fark: Sentez bugün kesim kaydını order'a KALEM üzerinden bağlıyor — `WorkOrderId` NULL, `WorkOrderItemIds` = kalem RecId (metin). Şablon aldığım Ocak kaydı (133765) eski biçimdeydi (WorkOrderId dolu, WorkOrderItemIds boş). `sqldene/test01bag.cs` (deneme → COMMIT): 195275–195277 `WorkOrderId=NULL, WorkOrderItemIds=WorkOrderItemId` (önce 81574 / NULL). Kayıtlar Kesimhane'de kullanılmıştı (pastal 3/2/1, adet 735/1470/1470), dokunulmadı. **Ders:** Sentez kaydı için şablonu en yeni ve kullanıcının girdiği kayıttan al.
- **17:20 tip 1:** Kullanıcı: "ProductionType orası 1 olacak, kesimlerin değeri 0" (Sentez'deki kullanımı: kesim kaydı tip 1, adet 0 ile açılır). `sqldene/test01tip1.cs` (deneme → COMMIT): 195275–195277 ProductionType 5→1, Quantity 735/1470/1470→0, DocumentNo 00000026–28→NULL, beden adetleri (105×7, 210×7, 210×7)→0. Pastal no (3/2/1) ve onay korunur.
  - **Açık:** Kesimhane kodu planlanan = tip 5, kesilen = tip 1 varsayıyor (liste tip 1/5'i gösterir; Kalan/Kesilen hesabı ve "yeni pastal" tip 5 açar). Kullanıcıya soruldu: Kesimhane de bu kurala çevrilsin mi.
- **17:35 geri alındı:** Kullanıcı: "yaptıklarını geri al, gene 5 olsun, planlananda kalsın; ona göre hammadde çıkacağız". `sqldene/test01tip5geri.cs` (deneme → COMMIT): 195275–195277 yeniden tip 5, adet 735/1470/1470, belge 00000026–28, bedenler 105/210. Kalem bağı (WorkOrderId NULL + WorkOrderItemIds) korunuyor — Sentez'in görmesi için gerekli. Kesimhane kodu değişmedi (planlanan = 5 kuralı doğru).

### Kesim listesi: kesilen planlanan satırda (17:55)
- **İstek:** "Kesim ekranında kesilenleri ayrı gösterme; ilgili satırda planlanan miktarların yanında, kalanla birlikte göster." Dağıtım kararı (kullanıcı seçti): kesilen, aynı kalem + pastal türündeki planlanan pastalları kayıt sırasıyla doldurur; fazlası son pastalda (kalan eksi).
- **Ne yapıldı:** `Ekranlar/Veri/KesilenDagitimi.cs` (PlanBeden, KesilenBeden, BedenDurumu, `Dagit`, `Metin`); `SentezKesimDeposu.KesimlerAsync` yalnız tip 5 + `KesilenleriEkleAsync` (kalemlerin tüm planlanan beden satırları ve tip 1 beden toplamları, 1000'lik parça); `SentezKesim.BedenDurumlari/Kesilen/Kalan`, `BedenOzet` = "70B 105/30/75 · …". Liste satırında adet altında "kesilen X" ve "kalan Y"; başlık ipucu "planlanan / kesilen / kalan" (TR/EN/AR).
- **Test:** `KesilenDagitimiTestleri` (5, saf) + `KesimListesiKesilenTestleri` (canlı TEST01, ROLLBACK: tip 1 eklenince satır listelenmez, planlanan satırın kesileni +7, kalan = adet − kesilen) kırmızı → yeşil. Suite 54/55; kalan `Canli_TEST01_listelenir_ve_onaya_gonderilir` değişiklikten önce de kırmızı (sabit kayıt 194912 canlıda yok).
- **Commit:** bkz. kesimhane `git log` — "Kesim listesi: kesilen (tip 1) ayri satir degil…" (push: main). Masaüstü yeniden başlatıldı.
