# kesimhane — 2026-12-01

## Bağlam
- Kullanıcı: "Planlanan, Telegram'dan onaylanan kayıtları kes komutu vermemiz lazım. Kesim yapıldığında adetlerin kesilmesi gerekiyor, Sentez'in parça işçiliğine tip 1 olarak girilmesi gerekiyor. Bir buton yeter, planlananı keser."
- Önceki durum (30.11, `a8928e2`):
  - Liste yalnız planlanan (tip 5) kayıtları gösteriyor.
  - Kesilen (tip 1) kayıtlar aynı kalem + pastal türündeki planlananlara kayıt sırasıyla dağıtılıp "kesilen / kalan" olarak yazılıyor.
  - 30.11'de kullanıcı tip 5 → 1 dönüşümünü geri aldırmıştı: "planlananda kalsın, ona göre hammadde çıkacağız".

## Yapılanlar

### 1. Sentez probu (salt okuma)
- **Komut:** scratchpad `q.ps1` + `a.sql`/`gen.sql` (`powershell -ExecutionPolicy Bypass -File q.ps1 a.sql`).
- **Proses 167 kayıt sayıları:** tip 1 = 1097, tip 5 = 28, tip 3 = 1. `Erp_WorkOrderProductionEmployee` hiç kullanılmamış. Kesim kaydında fiş, işçi ya da ücret alanı dolu değil.
- **Kullanıcının Sentez'den girdiği tip 1 (195219, 29.11):**
  - `WorkOrderId` NULL; `WorkOrderItemId` ve `WorkOrderItemIds` (metin) dolu.
  - InventoryId, ProductionSubType ve tarih/saat dolu. Quantity ile bedenler `Erp_WorkOrderProductionVariant`'ta.
  - MarkerNo ve Cutter boş, kat 1, marker alanları 0. DocumentNo serbest metin (çoğu NULL).
- **`ParentProductionId`:** hiçbir kayıtta dolu değil.
- **Onaylı planlananlar:** TEST01 195275–195277 (pastal 3/2/1, "Onay: …").

### 2. Kes komutu (`0906605`)
- **Karar (benim, 30.11'deki "planlananda kalsın" isteğine dayanarak):** "Kes" planlananı dönüştürmüyor, yanına yeni bir tip 1 kaydı açıyor:
  - Kalem, pastal türü, pastal no, kat, kumaş, Cutter, FabricType ve Explanation1 planlanandan kopyalanıyor.
  - Bedenler planlananın henüz kesilmemiş (kalan) bedenleri; Quantity bunların toplamı.
  - Tarih/saat şimdiki zaman, DocumentNo boş, `ParentProductionId` = planlanan kaydın RecId'si.
  - Planlanan tip 5 olarak kalıyor (adet ve onay değişmiyor).
- **Bağ neden gerekli:** Sıralı dağıtımda "Kes"e ikinci pastalda basılırsa kesilen birinci pastala yazılırdı.
  - `KesilenBeden.PlanRecId` eklendi; bağlı kesilen önce kendi pastalına yazılıyor.
  - Bağsız kesilen (Sentez'den girilen) pastalların boş kapasitesini sırayla dolduruyor, fazlası son pastalda kalıyor.
  - Bağlı pastal artık listede yoksa (silinmişse) kesilen bağsız sayılıyor.
- **Ne yapıldı:**
  - `SentezKesimDeposu.KesAsync(recId)` (serializable; planlanan satır UPDLOCK/HOLDLOCK).
    - Hatalar: tip 5 değilse `KesimKaydiYok`; onaylı değilse ya da pastal no / kat yoksa `KesimOnaysiz`; kalan bedeni yoksa `KesilecekYok`.
  - Plan + kesilen sorgusu `PaylarAsync` olarak ayrıldı (liste ve Kes ortak). Kes içindeki okumalar NOLOCK'suz.
  - `SentezKesim.Kesilebilir` = planlanan, pastal hazır, Onaylı ve Kalan > 0.
  - Liste:
    - Satırda "Kes" butonu (`kucuk ver`).
    - İlk basış: buton "Kesimi onayla" olur (`tehlike`) ve "N adet kesilecek…" bilgisi çıkar. Başka satıra basılırsa önceki teyit düşer. İkinci basış keser ve listeyi yeniler.
    - `KesimSatiri` artık ObservableObject (`KesTeyit`); `Kesici`, `Yenileyici`, `Bildirici` testte değiştirilebilir.
  - Metinler: `Kes`, `KesTeyit`, `KesTeyitUyari`, `KesimYapildi`, `KesimOnaysiz`, `KesilecekYok` (TR/EN/AR).
- **Bulunan hata (30.11 commit'i):** `KesilenAdet` iki kez tanımlıydı: liste "kesilen {0}", pastal girişi sütun başlığı "Kesilen". Sonraki kazandığı için listede kesilen adedi görünmüyordu.
  - Liste anahtarı `KesilenSayisi` oldu.
  - `Metin_anahtarlari_tekildir` testi eklendi.
- **Bozuk test:** `Canli_TEST01_listelenir_ve_onaya_gonderilir` sabit RecId 194912 bekliyordu (30.11'de silindi). Artık TEST01'in pastallı ilk planlanan kaydını kullanıyor.
- **Testler (önce kırmızı):**
  - `Bagli_kesilen_kendi_pastalina_yazilir_bagsiz_bos_kapasiteyi_doldurur`.
  - `Onayli_planlanan_kesilir_tip1_kaydi_acilir_planlanan_degismez` (canlı TEST01, ROLLBACK): tip 1, Parent, marker, kalem ve bedenler doğru; planlanan aynı; kalan 0; ikinci kesim ve onaysız kesim reddediliyor.
  - `Kes_iki_basista_calisir`, `Metin_anahtarlari_tekildir`.
- **Komutlar:**
  ```bash
  MODFEX_DB_TEST=1 MODFEX_TEST_CIKTI=<klasör> dotnet test Kesimhane.Tests   # 59/59
  ```
- **Dokunulan dosyalar:** `Kesimhane/Ekranlar/Veri/KesilenDagitimi.cs`, `Kesimhane/Ekranlar/Veri/SentezKesimDeposu.cs`, `Kesimhane/Ekranlar/KesimListeViewModel.cs`, `Kesimhane/Ekranlar/KesimListeView.axaml`, `Kesimhane/Ekranlar/UygulamaMetinleri.cs`, `Kesimhane.Tests/KesilenDagitimiTestleri.cs`, `Kesimhane.Tests/KesimListesiKesilenTestleri.cs`, `Kesimhane.Tests/SentezKesimTestleri.cs`
- **Sonuç:**
  - Render'da TEST01'in üç onaylı satırında "Kes" butonu ve "kesilen 0 / kalan …" görünüyor.
  - Masaüstü kapatılıp (CloseMainWindow) yeniden derlendi ve açıldı.

### 3. Kesilen dikime girer (`31a0549`)
- **Neden:** Kullanıcı: "Güzel ama dikim için giriş yapılmadı." 30.11 gecesi TEST01'de Kes'e basmış: 195294 (plan 195277) ve 195295 (plan 195276) açılmış, dikim kaydı yok.
- **Sentez probu (salt okuma):**
  - Proses listesi (`Erp_Process`): 74 "Sewing" (CP-46). 54, 56, 74, 85, 86 ve 87'nin üst prosesi 221 "Sewing" (kod 60).
  - `Erp_Route` 1 "GENERAL ROUTE" (66 modelin hepsi, TEST-001 dahil): 1 Print 56 → 2 Sewing 74 → 3 Finish 85.
  - `Erp_WorkOrderItemProcess` kullanılmıyor.
  - Proses kayıtları tip 2: InOut 1 = giriş, 2 = çıkış; InOutType 1, ProductionSubType 0. Selvedge Sentez'inde de aynı kalıp (dikim 15/22, InOut 1/2).
  - Kullanıcının Sentez'den girdiği 74 girişi (23291): bedenler `Erp_WorkOrderProductionVariant`'ta. 2026 kayıtlarında WorkOrderId dolu.
  - CurrentAccountId 625440 = "Null Account Please Select Reel Account" (yer tutucu); boş bırakıldı.
- **Ne yapıldı:**
  - `SentezKesimDeposu.DikimGirisiAsync(kesimRecId)` (sabit `DikimProsesi = 74`).
    - Yalnız proses 167 / tip 1 kesim kaydı için çalışıyor.
    - Açtığı kayıt: proses 74, tip 2, alt tip 0, InOut 1, InOutType 1, SourceType 0. WorkOrderId kalemden, WorkOrderItemId ve WorkOrderItemIds dolu, Quantity kesimin adedi.
    - `ParentProductionId` = kesim kaydı; bedenler kesimin Quantity > 0 olan varyantları.
    - Kesimin girişi zaten varsa onu döndürüyor (idempotent, UPDLOCK/HOLDLOCK).
  - `KesAsync` aynı transaction'da `DikimGirisiAsync`'i çağırıyor.
- **Test (önce kırmızı):** `Onayli_planlanan_kesilir_tip1_kaydi_acilir_planlanan_degismez` genişletildi:
  - Tek dikim girişi açılıyor; adet, kalem, order ve bedenler kesimle aynı.
  - İkinci çağrı aynı RecId'yi döndürüyor; giriş silinirse yeniden açılıyor; planlanan RecId verilirse null.
  - 59/59.
- **Canlı tamamlama (eksik iki giriş):**
  - Uygulamanın metodu dosya tabanlı betikle çağrıldı: scratchpad `dikimtamamla/dikim.cs`, `#:project …/Kesimhane.csproj`.
  - Betikte `#:property PublishAot=false` şart: AOT'de JSON yansıması kapalı olduğundan ayar dosyası okunmuyor, bağlantı boş kalıyordu.
    ```bash
    dotnet run dikim.cs -- 195294 195295
    ```
  - Sonuç: 195294 → dikim girişi **195301**, 195295 → **195302**. Her biri 7 beden, toplam 1470; bedenler kesimle birebir aynı (SQL ile doğrulandı).
  - Geri alma: 195301/195302 ve bunların varyant satırları silinir.
- **Dokunulan dosyalar:** `Kesimhane/Ekranlar/Veri/SentezKesimDeposu.cs`, `Kesimhane.Tests/KesimListesiKesilenTestleri.cs`
- Masaüstü kapatılıp yeniden derlendi ve açıldı.

## Açık kalanlar (güncel)
- **Kullanıcı kontrolü:** Kullanıcı Sentez'de dikim (Sewing 74) ekranında 195301/195302 girişlerini görmeli.
- **Dikim yeri:** Dikim fasonda yapılıyorsa CurrentAccountId (fason firma) gerekebilir; şimdilik boş.
- **Dikim çıkışı:** Dikim çıkışı (InOut 2) ve Finish girişi bu işin kapsamında değil.
- **Diğer rotalar:** Modelin rotası ileride farklı olursa dikim prosesi rotadan okunmalı (şu an tek rota var, 74 sabit).

## Kararlar
- Kes = yeni tip 1 kaydı. Planlanan değişmiyor (hammadde planlanana göre çıkıyor).
- Kesilen adet = planlananın kalanı (bir buton; adet düzenleme yok). Fazla/eksik kesim gerekirse Sentez'den girilir ya da ileride Kes'e adet girişi eklenir.
- Bağ `ParentProductionId` ile kuruldu (Sentez'de kullanılmayan alan).
- Kesilen kayda onay (`UD_CuttingApprove`) kopyalanmadı; onay planlananda duruyor ve malkabul onu okuyor.

## Açık kalanlar / sonraki adım
- **Canlı deneme:** kullanıcı TEST01'de "Kes"e basıp Sentez parça işçiliğinde kaydı görmeli. Sentez ekranının `ParentProductionId` dolu kayda bir tepki verip vermediği izlenmeli.
- **Kısmi kesim:** istenirse Kes'e beden adedi girişi eklenebilir.
- **Malkabul paketleri:** malkabul'de SqlClient 6.1.4 / Pkcs 9.0.11 yaması hâlâ bekliyor.
