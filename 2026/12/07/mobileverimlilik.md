# mobileverimlilik — 2026-12-07

## Bağlam
Sahadan "bu QR okunmuyor" diye bir etiket fotoğrafı geldi (`Doc/Okutamiyorlarmis.jpeg`, repoya eklenmedi).
Hedef: Sorunun uygulamada mı, etikette mi olduğunu bulmak.

## Yapılanlar

### 1. Okunmayan QR etiketinin teşhisi
- **Neden:** Operatörler bir pantolon etiketindeki QR'ı okutamıyor.
- **Ne yapıldı:** Fotoğraf zxing-cpp (Python `zxingcpp`) ile ham, kırpılmış, 2-3 kat büyütülmüş,
  eşiklenmiş (90/110/130/150) ve bulanıklaştırılmış hâlleriyle, try_rotate/try_invert açıkken
  okutuldu → **hiçbirinde okunmadı.** Sonra etiket büyütülüp gözle incelendi.
- **Bulgu (kök neden — etiket baskısı):**
  1. Etiketteki bütün siyah bantlarda ("2372-3090", "287", "96186") **aynı x konumunda ince, dikey
     beyaz bir çizgi** var. Bu, termal transfer yazıcının **kafasında ölü (yanmış) bir nokta** olduğunu
     gösterir. Çizgi QR'ın sol tarafındaki iki konum işaretinin (finder pattern) sağ kenarından
     geçiyor; okuyucunun kodu bulmak için aradığı 1:1:3:1:1 oranı bozuluyor.
  2. Kod yıkamadan geçmiş saten etikette: kırışık, alt satırları dikey yönde esnemiş/kaymış
     (sol alt finder uzamış görünüyor), sol tarafta sessiz bölge (boş kenar) dar.
  - Uygulama kaynaklı değil: bağımsız bir okuyucu (zxing-cpp) da ham fotoğrafı çözemiyor.
- **Uygulama tarafı kontrolü:** `production_service.dart:177` barkodu virgülle ayrılmış 3 alan
  olarak bekliyor. Etiketin altında `?931058062,287` / `122606` yazıyor → manuel girişte
  (sonradan çözüldü: `822931058062,287,122606`, bkz. madde 2).
- **Dokunulan dosyalar:** yok (sadece teşhis; kod değişmedi)
- **Komutlar:**
  ```bash
  python dec.py Doc/Okutamiyorlarmis.jpeg   # zxingcpp ile çoklu ön işleme denemesi
  ```
- **Sonuç / doğrulama:** Hiçbir ön işlemeyle çözülemedi; ölü nokta çizgisi bantlarda net görülüyor.

### 2. QR'ı fotoğraftan elle onarıp çözme
- **Neden:** Kullanıcı "altındaki yazılarla okutmaya çalış" dedi; içerik doğrulanmak istendi.
- **Ne yapıldı:** QR v2 (25x25) varsayıldı. Finder köşeleri + hizalama merkezi + sağ alt köşe
  (14 nokta) fotoğrafta 4x büyütülmüş koordinat ızgarasında elle ölçüldü. Homografi ve kuadratik
  eşleme kırışıklık yüzünden yarım modül kaydı; **thin-plate spline** ile modül merkezleri
  örneklendi. Finder/zamanlama/hizalama/dark module standart değerleriyle yeniden yazıldı
  (ölü noktanın bozduğu yerler bunlar), temiz PNG üretilip zxingcpp ile çözüldü.
- **Sonuç:** `822931058062,287,122606` — ECC seviyesi M. Veri bölgesi sağlam; okunamamanın sebebi
  sadece finder'ların bozulması + kırışıklık. Etiket altındaki yazıda baştaki `822` parmak
  altında kalmıştı (ilk tahmin `2931058062,...` eksikti).
- Format uygulamanın beklediği 3 alanlı yapıya uyuyor → elle girilirse işlenir.

### 3. Çözülen barkodu uygulamanın kontrollerinden geçirme (salt okuma)
- **Neden:** "Okutmayı dene, sorun var mı" — kod çözülse bile uygulamada geçiyor mu?
- **Ne yapıldı:** `_runBarcode` (`production_service.dart:913`) içindeki SELECT'ler aynen,
  `http://172.16.1.2:81/api/BulkInstall/RunSql` üzerinden çalıştırıldı. INSERT
  (`UZM_BarcodeControl`) **çalıştırılmadı**: gerçek okutma kaydı açar.
- **Sonuç:**
  1. `Erp_InventoryBarcode` → 822931058062 = 2372-3090 THE BRYNN PETITE 28.5 ✓
  2. `UZM_BarcodeControl` → daha önce okutulmamış ✓
  3. ERP iş emri RecId 122606 → WorkOrderNo 96186, renk BLUMR, **beden 23** ✓
  4. Standart zaman kayıtları var ✓
  5. **Yerel `Orders`'ta 96186 → BLUMR / 23 varyantı YOK** ✗. Yerelde bedenler `23,5`, 24…31;
     ERP'de 23, 24…31. Uygulama "Barkoda ait sipariş bilgisi bulunamadı." der ve keser.
  - Kanıt: 96186'da bugün 24–31 bedenleri yüzlerce kez okutulmuş (ör. 28: 144, 27: 119),
    **23 bedeni hiç okutulmamış (0)**. Aynı yazıcıdan çıkan diğer bedenler okunuyor.
- **Revize teşhis:** Asıl engel beden eşleşmesi (ERP `23` ↔ verimlilik siparişi `23,5`). Ölü nokta
  gerçek ama tablet okuyucusu diğer bedenlerde onu tolere ediyor; ikincil sorun.

### 4. "23,5" nereden geliyor — kök neden
- **Neden:** Kullanıcı 23,5'i siliyor ama geri geliyor; kaynağı bulunamıyordu.
- **Bulgular (hepsi salt okuma):**
  1. ERP kesim kayıtları (96186) beden olarak `23` gönderiyor → ERP temiz.
  2. Siparişi merkeze gönderen kod: `techiocontrol/src/TechioControl/Models/BulkOrders.cs` →
     `POST http://192.168.1.69:81/api/BulkInstall` → `techtsio-core/.../BulkInstallController.cs:379`
     `SizeId = _sizeCardsDal.Table.FirstOrDefault(x => x.Code == item.Size).Id`
     (IsDeleted filtresi ve sıralama yok; 6 tane "23" kartı var, rastgele birini seçebilir).
  3. Varyantın bağlı olduğu kart `9073cd9c-1c19-46ae-8b6f-7af7b888e9ff`: Code/Name = `23,5`,
     UpdatedAt **2026-12-01 09:28:45**, UpdatedBy = ortak admin (E001). Aynı 10 sn içinde
     (09:28:40–50) **tüm SizeCards** ~35 ms arayla tek tek güncellenmiş → toplu bir işlem/araç.
  4. Bu kartı kullanan 400 siparişin 399'u ERP'de `23` (hiçbiri 23,5 değil) → kart aslında "23"
     kartıydı, kodu `23,5` yapılmış. Eylülden beri ERP ile çelişen 410 varyantın 410'u bu kartta
     (+ 22,5 kartında 3 tane).
  5. Merkez (MERKEZANALIZ, yayıncı) da `23,5`. DIKIMANALIZSRV.TechtsioMerkez abone
     (`MSreplication_subscriptions` → publisher MERKEZANALIZ, publication "Merkez"/"Merkezz";
     `sp_MSins/upd/del_dboSizeCards` replikasyon procları). Dikim tarafında yapılan silme/düzeltme
     merkezden gelen güncellemeyle eziliyor → "sildim geri geldi".
  6. Beden 23 okutmaları: 11-24..11-30 günde 260–836 → 12-01: 145, sonra 12–60. Yani hata 12-01
     sabahından beri **sistem genelinde** tüm 23 bedenlerini vuruyor.
- **Bulunamayan:** 12-01 09:28'deki toplu güncellemeyi hangi araç yaptı (kodda SizeCards'ı toplu
  güncelleyen yer yok; tek Update `SizeCardsManager.cs:137`, UI üzerinden). Merkez `LogTable`
  sorgusu 500 verdi.

### 5. Merkeze nasıl geldi — toplu beden kartı işlemi
- **Bulgu:** MERKEZANALIZ'de 2026-12-01 09:28:40–09:29:22 arasında **582 SizeCards** satırı tek tek
  (~35 ms arayla, Code'a göre metin sıralı: 10,5 → 11,5 → 11.5 → … → 22,5 → 23,5 → 278 …) güncellenmiş;
  bazı `,5` kartları aynı anda yeniden eklenmiş (InsertedAt=09:28:41, hemen ardından Update).
  `22,5` (`c9d08d1b`, 09:28:45.530) ve `23,5` (`9073cd9c`, 09:28:45.542) art arda; `23` (`8406ee43`) 09:28:50.
- Aynı araç geçmişte de çalışmış (her seferinde ~15 yeni `,5` kartı açıyor → 19'ar kopya):
  2024-12-02 12:40/12:41/12:46, 2025-03-03 09:02 & 15:38, 2025-04-15 09:00, 2025-08-08 16:12 & 23:43,
  2025-09-22 10:49, 2025-09-23 10:58, 2025-11-04 14:02, 2026-01-20 17:07 & 17:09, 2026-02-02 11:04,
  2026-02-23 13:46, 2026-12-01 09:29. Düzensiz saatler → elle başlatılan bir aktarım.
  "23" kartlarının InsertedAt'leri de bu anlara denk (2024-12-02, 2025-03-03, 2025-04-15).
- **Aranıp bulunamayan:** `X:/Gitlab/fredericTr` altındaki hiçbir kaynak SizeCards'ı toplu güncellemiyor
  (BulkInstall sadece ekliyor; UI'da tek kayıt düzenleme). Merkez DB'de SizeCards'a yazan
  proc/trigger/SQL Agent işi yok. Oturumlar: yalnız replikasyon (Merkezz → 10.10.10.200, 172.16.1.2,
  SURMEVERIMLILIK) ve ANALIZSERVER'dan `sa` ile bağlanan bir SqlClient uygulaması.
- **Hipotez (doğrulanmadı):** Araç ERP bedenini karta sayısal/kırpılmış değerle eşliyor
  (`23,5` → 23 → "23" kartını bulup kodunu `23,5` yapıyor; `22,5` → "22" kartı aynı şekilde).
- **Sıradaki:** 12-01 09:28'de merkezde/ANALIZSERVER'da hangi programın çalıştırıldığını kullanıcıya sor.

### 6. Bozuk buçuk beden kartlarının düzeltilmesi (CANLI, merkez)
- **Neden:** Kullanıcı "DB'den tüm buçukları update eder misin" dedi.
- **Analiz (salt okuma, merkez 192.168.1.69):** Code `%,5`/`%.5` olup siparişe bağlı 19 kart; her birinin
  varyantları (sipariş+renk) ERP iş emri bedeniyle karşılaştırıldı. **19'unda da ERP'de buçuk eşleşmesi 0**,
  tam sayı eşleşmesi = varyant sayısı (yalnız 709a526c `22,5`: 238 tam sayı + 12 ERP'de bulunamadı).
  23,5 → 6 kart / 3433 varyant; 22,5 → 9 kart / 340; 10,5, 12,5, 14,5, 6,5 → birer kart / 3'er.
  Siparişe bağlı olmayan kopya `,5` kartlarına dokunulmadı.
- **Yapılan (merkez = yayıncı):**
  - Yedek: `TechtsioMerkez.dbo.SizeCards_yedek_20261207` (19 satır, YedekZamani kolonu ile).
  - `UPDATE SizeCards SET Code/Name = sondaki ',5' atılmış hâli, UpdatedAt=SYSDATETIME()` —
    tek transaction, @@ROWCOUNT 19 değilse ROLLBACK → **COMMIT, 19 satır**.
  - Script: scratchpad `bucuk_analiz.json` + `fix.py` (RunSql API üzerinden).
- **Doğrulama:** Dikim (172.16.1.2) kart `9073cd9c` Code=`23` (replikasyonla geldi, 22:26).
  Uygulamanın `_getBarcodeData` 2. sorgusu 96186/23/BLUMR → OrderItemVariantId `b3dc700b…` döndü ✓.
- **Geri alma:** `UPDATE s SET Code=y.Code, Name=y.Name FROM SizeCards s JOIN SizeCards_yedek_20261207 y ON y.Id=s.Id`.
- **Risk:** 12-01'deki toplu aracı (kaynağı bulunamadı) tekrar çalışırsa aynı bozulmayı yapabilir.

## Kararlar
- Uygulamada kod değişikliği yapılmadı; sorun etiketin basılmasında.

## Açık kalanlar / sonraki adım
- ~~Merkezde 9073cd9c → 23~~ yapıldı (madde 6, 19 kart).
- 12-01 09:28 toplu SizeCards güncellemesini yapan aracı bulmak.
- `BulkInstallController.cs:379` FirstOrDefault → `!IsDeleted` filtresi + deterministik seçim.
- Etiket yazıcısının kafası temizlenmeli/değiştirilmeli (ölü nokta). Geçici çözüm: QR'ı
  etiket üzerinde kaydırıp ölü noktanın finder'lara denk gelmemesini sağlamak, modül boyunu büyütmek,
  hata düzeltme seviyesini (ECC) M/Q'ya çıkarmak.
- Basılmış olanlar için: altındaki metinden barkodu elle girmek.
