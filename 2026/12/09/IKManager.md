# IKManager — 2026-12-09

## Bağlam
İK'dan gelen 6 maddelik geri bildirim:
1. saatlik izin (2 saat geç → maaştan ya da izinden düşülsün);
2. devir yıllık izin ve eski kullanılan yıllık izin girilebilsin;
3. PDKS'den resimleri al;
4. personelden parmak izi / resim kaydı başlat;
5. yıllık / mazeret dışında "müdür izin verdi" türü izin, nedeni yazılsın;
6. yapılan değişiklikler kayıt altına alınmıyor, ekranda görünmüyor.

## Yapılanlar

### 1. Saatlik izin
- **Neden:** Geç gelme ya da erken çıkmanın yıllık izinden mi, maaştan mı düşeceği işlenemiyordu.
- **Ne yapıldı:**
  - Yeni tablo `dbo.SaatlikIzin` (`Kaynak` = `yillik` | `maas`, neden zorunlu). Kayıt silinmez; iptal edilir (iptal eden, zaman, neden tutulur).
  - Yıllıktan düşen dakika `TelafiIsi.Ozet` içinde telafiden önce `Telafi.Uygula(s, 0, dk)` ile geç / erkeni karşılar; böylece maaştan kesilmez. Yeni alan `PuantajOzeti.SaatlikIzinDk`.
  - Bakiyede `SaatBolen` (Ayar, 7) saat = 1 gün kullanılan sayılır.
  - Maaştan seçilirse hesap değişmez, ama kayıt "izinli" diye belgelenir.
  - Uçlar: `GET` ve `POST /api/izin/saatlik`, `POST /api/izin/saatlik/{id}/iptal`.
  - Ekran: puantaj gün penceresinde "🕑 Saatlik izin" düğmesi (süre o günün geç + erken toplamıyla dolu gelir), hücrede "S" işareti; İzinler sayfasında ve kişi kartındaki İzinler sekmesinde liste.
- **Test:** `TelafiTests`: saatlik izin telafiden önce uygulanıyor; saatlik izin yoksa geç kalma kesiliyor.

### 2. Yıllık izin açılışı
- Yeni tablo `dbo.IzinAcilis` (`PersonelId`, `Yil`, `DevredenGun`, `KullanilanGun`, `Aciklama`).
- Satır yoksa devreden olarak `Personel.DevredenIzinGun` (DENDATA'dan gelen) kullanılır.
- Bakiye = hak + devreden − sistem öncesi kullanılan − izin kayıtları − saatlik izinler.
- Uç: `PUT /api/personel/{id}/izin-acilis`. Kart › İzinler sekmesine yıl seçimi ve "Devir / önceki kullanım" düğmesi eklendi.

### 3. İdari izin ve zorunlu neden
- `IzinTuru` tablosuna `NedenZorunlu` sütunu eklendi.
- Yeni tür `idari`: yönetici izni, ücretli, yıllıktan düşmez, neden zorunlu.
- Tek seferlik olarak `ucretsiz` türünde de neden zorunlu yapıldı. Tanımlar ekranından değiştirilebilir.

### 4. Değişiklik geçmişi
- `Denetim` tablosuna `PersonelId` sütunu eklendi; `Db.DenetimAsync(..., personelId)`.
- İzin girme ve silme, saatlik izin, izin açılışı, telafi, evrak ve sabit kalem işlemleri kişiye bağlandı.
- İzin silinince satır önce `IzinSilinen` tablosuna kopyalanıyor; silme nedeni soruluyor.
- `GET /personel/{id}/tarihce` artık kartın temporal tablo farklarına bu işlemleri de ekliyor.
- Geçmiş, İzinler ve Telafi sekmeleri her açılışta yeniden okunuyor. Önceden ilk yüklemede önbelleğe alındığı için yeni değişiklik görünmüyordu.

### 5. PDKS fotoğrafı ve cihazda kayıt
- `Veri/PdksCihaz.cs` eklendi.
- `FotoAlAsync`: PDKS (BioTime `auth_files`) JPEG'ini `Dosya` tablosuna `foto` kategorisiyle kopyalar. Aynı SHA'lı dosya zaten varsa atlanır.
- `BaslatAsync`: BioTime komut kuyruğuna (`iclock_terminalcommand`) komut yazar:
  - yüz: `ENROLL_BIO TYPE=9\tPIN=..\tRETRY=3\tOVERWRITE=1`
  - parmak: `ENROLL_FP PIN=..\tFID=n\tRETRY=3\tOVERWRITE=1`
- `DurumAsync`: komutun durumunu kuyruktan ve `iclock_terminalcommandlog`'dan okur.
- Cihazlar: Yuz1 (10.250.1.30) ve Yuz2 (10.250.0.29), ikisi de SpeedFace-V5L.
- Ekran: kart başlığında "☝ PDKS" penceresi; listede "📷 PDKS'den resimleri al" (toplu).

- **Dokunulan dosyalar:**
  - `db/tablolar/016_izin_ekleri.sql`
  - `Veri/PdksCihaz.cs`, `Veri/PdksFoto.cs`, `Veri/Db.cs`
  - `Api/HareketUclari.cs`, `Api/PersonelUclari.cs`, `Api/ArsivUclari.cs`, `Api/RaporUclari.cs`, `Api/TanimUclari.cs`
  - `Is/TelafiIsi.cs`, `Is/PuantajIsi.cs`, `Hesap/PuantajMotoru.cs`
  - `wwwroot/js/hareket.js`, `personel.js`, `puantaj.js`, `arsiv.js`, `tanimlar.js`
  - `tests/IKManager.Tests/TelafiTests.cs`
- **Sorun ve çözüm:** `Denetim` tablosunda süzgeçli dizin kullanınca `QUOTED_IDENTIFIER OFF` oturumlarda (sqlcmd) yazma hata verdi. Dizin süzgeçsiz yapıldı; migration eski süzgeçli dizini siliyor.
- **Sonuç / doğrulama:**
  - Derleme temiz, 111 test geçti.
  - Yerelde canlı veritabanıyla denendi: idari izin nedensiz girilince 400 dönüyor; 120 dk saatlik izin yıllıktan düşüyor (bakiye −0,29 gün, `saatlikIzinDk=120`); açılış bakiyeye yansıyor; geçmişte işlem satırları görünüyor; cihaz listesi geliyor.
  - Deneme kayıtları silindi.
  - Cihaza komut gönderilmedi.
- Canlıya yüklendi; önceki sürüm `IKManager-20261209-1001` adıyla yedeklendi.
- **Commit:** `5274f4b`

## Kararlar
- Cihaz kayıt komutu BioTime'ın kendi kuyruğuna yazılıyor, çünkü BioTime API'de uzaktan kayıt ucu yok. İlk deneme cihaz başında yapılmalı; komutların durum listesinde sonuç kodu görülüyor.
- Saatlik izin bordro dönemi kilitliyse girilemez ve iptal edilemez.

## Açık kalanlar
- Yüz ve parmak izi komutunun SpeedFace-V5L'de (push 2.0.33) çalıştığı, cihaz başında bir kişiyle denenecek.
- `IzinSilinen` arşivi için henüz bir liste ekranı yok; bilgi kişinin geçmişinde görünüyor.
- PDKS API kullanıcısı hâlâ tanımlı değil (dünkü "PDKS'ye gönder" bunu bekliyor).

### Primden devamsızlık kesintisi: gün + oran / tutar / günlük
- **Neden:** Kullanıcı primden kesintide gün eşiğini ve oran ya da tutarı kendisi belirlemek istedi. İstenen kurallar: "günlük verilecek", "x gün gelmezse kesilecek", "y gün gelmezse kesilecek".
- **Ne yapıldı:**
  - `db/tablolar/017_devam_olcegi_tip.sql`: `DevamKesintiOlcegi` tablosuna `Tip` (`tutar` | `oran` | `gunluk`, varsayılan `tutar`) ve `Oran` (0-100) sütunları eklendi. Mevcut satırlar `tutar` olarak kaldı, davranış değişmedi.
  - `DevamBasamagi.Kesinti(kalem, devamsizGun, ayGun)`:
    - `oran`: kalem × %
    - `gunluk`: devamsız gün × (tutar; yoksa kalem × %; o da yoksa kalem ÷ ay gün sayısı)
    - Kesinti kalemi aşmaz; devamsız gün ≥ Gün olan en büyük basamak uygulanır (eski kural).
  - Tanımlar sekmesinin adı "Primden devamsızlık kesintisi" oldu. Formda kalem, gün, şekil, tutar ve oran var; listede okunur kesinti metni gösteriliyor.
- **Hata bulundu ve düzeltildi:** `secenekAd` sabiti hem `personel.js` hem `tanimlar.js`'te üst düzeyde tanımlıydı (dünkü `52db867` çeviri commit'inden). Tarayıcı "Identifier has already been declared" hatası verdiği için `tanimlar.js` hiç yüklenmiyor, **Tanımlar sayfası canlıda dünden beri açılmıyordu.** `tanimlar.js`'teki ad `secenekBicim` yapıldı. index.html'deki 12 betiğin üst düzey adlarını tarayan bir betikle başka çakışma olmadığı doğrulandı (betik scratchpad'de: `globaller.js`).
- **Test:** `PrimMotoruTests.Devam_kesinti_sekilleri` (6 durum) ve `Oranli_olcek_bordroda_uygulanir` eklendi; toplam 118 test geçti.
- Canlıya yüklendi; önceki sürüm `IKManager-20261209-1006` adıyla yedeklendi.
- **Commit:** `25ffcd3`

## Kararlar
- Ön yüzde global kapsam ortak; yeni üst düzey ad eklerken çakışma taraması yapılmalı.

### Yıllık izin aylık hakedişi (1/12)
- **Neden:** Mısır'da yıllık izin her ay yıllık hakkın 1/12'si olarak hakediliyor (15 günlük hak → ayda 15/12 = 1,25 gün). Kullanıcı bunun ayın 1'inde çalışan bir servisle geçmişe (deftere) yazılmasını ve elle de çalıştırılabilmesini istedi.
- **Ne yapıldı:**
  - `db/tablolar/018_izin_hakedis.sql`: yeni tablo `dbo.IzinHakedis` (`PersonelId`, `Donem`, `YillikHak`, `Gun`, `Kaynak` = `servis` | `manuel`, `Calistiran`, `Kayit`; benzersiz anahtar `PersonelId` + `Donem`). Ayar `IzinHakedisBaslangic` = `202601`.
  - `IzinHakki.AylikHakedis`:
    - Hesap: yıllık hak (ay sonu itibarıyla) / 12 × ay içinde çalışılan takvim günü oranı (ay ortası giriş / çıkış).
    - İlk 6 ayda `Yillik()` 0 döndüğü için ilk yıl hakkı (15, engelliyse 45) kullanılıyor, yani hakediş birikiyor.
  - `Is/IzinHakedisIsi.cs`:
    - `CalistirAsync`: MERGE ile yazar; yeniden çalıştırılınca günceller; işlem Denetim'e yazılır.
    - `EksikleriCalistirAsync`: başlangıç ayından geçen aya kadar eksik dönemleri yazar.
    - `IzinHakedisServisi` (BackgroundService): başlangıçta ve saatte bir eksikleri tamamlar; ay bitmeden servis o ayı yazmaz.
  - Bakiye: Kalan = hakedilen (o yılın aylık toplamı) + devreden − kullanılan. Tam yıllık hak artık yalnız bilgi olarak gösteriliyor.
  - Uçlar:
    - `GET /api/izin/hakedis` (dönem özeti)
    - `GET /api/izin/hakedis/{personelId}`
    - `POST /api/izin/hakedis/calistir {donem}` (yönetici)
  - Ekran: İzinler sayfasında hakediş dönemleri listesi ve "Hakedişi çalıştır" (ay seçerek); kişi kartı › İzinler'de "hakedilen" kutusu ve "Aylık hakediş geçmişi" tablosu.
- **Sonuç:**
  - Servis Ocak–Kasım 2026'yı yazdı (Kasım: 378 kişi, 617,47 gün; dağılım: 15 gün hak 128 kişi, 21 gün 224, 30 gün 21, 45 gün 5).
  - Örnek: 000177 (giriş 2025-01-01, hak 21) → 11 × 1,75 = 19,25 gün, doğru.
  - Aralık hakedişi 2027-01-01'de yazılacak.
  - 124 test geçti (`IzinHakedisTests` eklendi).
  - Canlıya yüklendi; önceki sürüm `IKManager-20261209-1042` adıyla yedeklendi.
- **Commit:** `9da6df6`

## Kararlar
- Hakediş, biten ay için ayın 1'inde yazılıyor (çalışılmış ay).
- Ücretsiz izin ve devamsızlık hakedişi azaltmıyor (henüz kural yok).

### Yıllık izin md. 124'e göre düzeltme
- **Neden:** Kullanıcı 14/2025 sayılı kanunun 124. maddesinin tam metnini istedi; metne göre sistemin düzeltilmesini de istedi. Metin Andersen Egypt'in İngilizce çevirisinin 49. sayfasından okundu. Maddenin kuralları:
  - 15 gün (ilk yıl) ve 21 gün (2. yıldan itibaren) bu işverendeki süreye göre.
  - 30 gün: "bir ya da birden çok işverende" tam 10 yıl ya da 50 yaş üstü.
  - Bir yıldan az çalışanda izin süre oranında; şart, işverenin yanında en az 6 ay çalışmış olmak.
- **Ne yapıldı:**
  - `IzinHakki.Yillik(..., ilkIseGiris)`: 10 yıl `Personel.IlkIseGiris`'ten (hayattaki ilk iş) sayılıyor. 6 ay şartı ve 15/21 gün `IseGiris`'e göre.
  - Yeni `IzinHakki.AltiAyDoldu` eklendi.
  - `AylikHakedis`: 6 ay dolmadan ayrılana 0. `CalistirAsync` bu kişilerin o dönemdeki eski satırını siliyor.
  - Bakiyeye `AltiAyDoldu` alanı eklendi; 6 ay dolmadan ayrılanın hakedilen değeri 0.
  - Yıllık izin girişinde 6 ay dolmadıysa uyarı veriliyor.
  - Kişi kartında 6 ay dolmadıysa bilgi kutusu çıkıyor; "Hayattaki ilk iş" alanına ipucu eklendi.
- **Sonuç:**
  - 126 test geçti.
  - Ocak–Kasım 2026 hakedişleri elle (çalıştıran: `gelistirici`) yeniden çalıştırıldı. Kasım dağılımı: 30 gün 21 → 31 kişi, 21 gün 216, 15 gün 126, 45 gün 5.
  - 2026'da 6 ay dolmadan ayrılan kimse yok.
  - Canlıya yüklendi.

### Telafi (zaman bankası) kullanırken hata
- **Belirti:** Kullanıcı bankadaki zamanı kullanırken hata alıyordu. nginx günlüğünde 10:41 (+0200) saatinde iki `POST /api/puantaj/telafi` isteği 400 dönmüş, yanıt gövdesi boş. Kullanıcı 000177'nin kartındaki "Mesai ve telafi" sekmesindeydi.
- **Kök neden:**
  - Formdaki alan "Dakika" idi ve `int` bekliyordu, ama bakiye ekranda saat olarak gösteriliyor. Kullanıcı küsuratlı değer (ör. 1,5) girince JSON okunamıyor ve istek 400 dönüyordu.
  - Canlıda `ThrowOnBadRequest` kapalı olduğu için yanıt gövdesi boş geliyor, ekranda anlamsız bir hata görünüyordu.
  - Yerelde `dk: 1.5` ile ve boş tarihle tekrarlandı.
- **Düzeltme:**
  - `puantaj.js` `telafiForm`: süre artık saat:dakika olarak giriliyor. "1:30", "1,5", "2" kabul ediliyor; devir için başa "-" konabiliyor. Biçim hatalıysa form açık kalıyor ve uyarı veriyor.
  - `Program.cs`: `RouteHandlerOptions.ThrowOnBadRequest = true` (tüm ortamlarda).
  - `HataYakalayici`: `BadHttpRequestException` yakalanıyor ve JSON yolundan alan adıyla üç dilli 400 mesajı dönüyor (ör. `"dk"` okunamadı).
- **Doğrulama:**
  - Yanlış değerde mesaj: `Girilen değer okunamadı: "dk"`.
  - Form çevirisi: 1:30 → 90, 1,5 → 90, -2 → −120 (devir); "45x" reddedildi.
  - 126 test geçti.
  - Canlıya yüklendi.

### İkame hafta tatili takibi (md. 121)
- **Neden:** Kanun 14/2025 md. 121'e göre hafta tatilinde (Cuma) çalışana ek bir günlük ücretin **yanında** takip eden hafta içinde 1 gün ikame izin verilmesi gerekiyor. Kullanıcı bunun takibini istedi.
- **Ne yapıldı:**
  - `db/tablolar/019_ikame_hafta_tatili.sql`:
    - Yeni izin türü `ikame`: ücretli, yıllıktan düşmez.
    - Yeni tablo `IkameKapama` (`PersonelId`, `Tarih`, `Neden`, `Kapatan`).
    - Ayar `IkameBaslangic` = `2026-12-01`.
  - `Hesap/Ikame.cs` `Eslestir`:
    - Hak: Puantaj'da `Durum = hafta_tatili` ve `TatilCalismaDk > 0` olan, vardiyanın `HaftaTatili` listesindeki ilk güne (Cuma) denk gelen gün. Cumartesi çalışması ikame doğurmaz, çünkü şirkette Cumartesi saatleri hafta içine dağıtılıyor ve kanuni hafta tatili Cuma.
    - Son gün: çalışılan gün + 7.
    - Kullanım: 'ikame' türündeki izin günleri, çalışılan günden sonraki en eski açık hakka sayılıyor (FIFO).
    - Durumlar: kullanildi / kapatildi / acik / gecikti.
  - `Is/IkameIsi.cs` ve uçlar:
    - `GET /api/izin/ikame?personelId&acik`
    - `POST /api/izin/ikame/kapat` (neden zorunlu; kanunen paraya çevrilemediği için yalnız kullanılamayacak hak için)
    - `POST /api/izin/ikame/geri-al` (yönetici)
  - Ekranlar:
    - Pano: "İkame hafta tatili bekleyen" kartı (son gün ya da gecikti).
    - İzinler sayfası: bekleyenler listesi.
    - Kişi kartı › İzinler: ikame tablosu.
    - Puantaj: çalışılmış Cuma gününün penceresinde "🔁 İkame gün ver" düğmesi. İzin formu tür `ikame`, tarih ertesi Pazar, açıklama otomatik dolu açılıyor.
- **Sonuç:** Canlı veride Cuma 04.12.2026 çalışan 7 kişi listelendi; hepsi açık, son gün 11.12. 128 test geçti (`IkameTests` eklendi). Canlıya yüklendi.

## Açık kalanlar
- Hafta tatili çalışması için md. 121'deki 7 gün içinde idari makama bildirim yükümlülüğü henüz takip edilmiyor.
- "Telafi izni" türünün açıklamasında da md. 121 yazıyor; telafi zaman bankası, ikame ayrı bir hak. Açıklamanın Tanımlar'dan düzeltilmesi önerildi.

### Sentez HR rolüne tam İK yetkisi
- **Neden:** Kullanıcı HR rolündekilerin de tam yetkiyle girebilmesini istedi.
- **Bulgu:** Sentez'de `Meta_User` rolleri: 01 Yonetici (1 kişi), 02 Kullanici (0), **HR "Humman Resource" (1)**, OnlySql (10). Canlı ayarda `GirisKodlari` boş olduğu için Sentez kullanıcısı olan herkes girebiliyordu. Ancak yalnız 01 rolü ve `YoneticiKodlari` (Sentez, ADM-01/02/03) yönetici sayılıyordu; HR rolü kısıtlı "ik" rolü alıyordu (ücret, bordro, prim, avans, tanımlar ve hakediş çalıştırma yok).
- **Ne yapıldı:**
  - `SentezGirisi` artık rol kodunu (`r.UserCode`) okuyor.
  - Yeni ayar `Ayarlar.YoneticiRolleri` (varsayılan `["01", "HR"]`). Rol kodu bu listede olan kullanıcı yönetici sayılıyor.
  - Test: `Sentez_HR_rolu_yonetici_yetkisi_alir`. 129 test geçti.
- **Not:** HR kullanıcısının yeni yetkiyi alması için bir kez çıkış yapıp yeniden girmesi gerekiyor (oturum çerezi).
- Canlıya yüklendi.

### İkame: Cumartesi dinlenen listeden çıkar
- **Karar (kullanıcı):** Cuma çalışıp Cumartesi tatil yapan (Cumartesi çalışmayan) kişiler ikame listesinde çıkmasın.
- **Gerekçe:** Md. 120'deki 24 saatlik hafta tatili Cumartesi ile sağlanmış oluyor.
- **Ne yapıldı:**
  - `Ikame.GerekliMi(tarih, tatilGunleri, calisildi)`: vardiyanın diğer tatil günlerinin (`GUNDUZ` vardiyasında `5,6` → Cumartesi) hepsinde çalışılmışsa ikame gerekiyor; birinde bile dinlenildiyse gerekmiyor.
  - `IkameIsi` artık tüm hafta tatili çalışmalarını okuyup bu kurala göre süzüyor.
  - Test eklendi; toplam 130 test geçti.
- **Sonuç:** Liste 7 kişiden 1'e indi. Kalan 000112: `GUNDUZ` vardiyası, hem 04.12 Cuma (7:30) hem 05.12 Cumartesi (7:20) çalışmış.
- **Commit:** `cff2b01`. Canlıya yüklendi; önceki sürüm `IKManager-20261209-1215` adıyla yedeklendi.

### PDKS (ZKBioTime) yedeği
- **Neden:** Kullanıcı PDKS'nin yedeğini istedi.
- **Ne yapıldı:**
  - Veritabanı yedeği:
    - Sunucu `modfexsrv`, veritabanı `zkbiotime` (3 GB, SQL Server Developer).
    - Önceki yedeklerle aynı klasöre, `C:\Yedek\` altına alındı.
    - `COPY_ONLY` kullanıldı, böylece var olan yedek zinciri bozulmadı. Yedek sıkıştırılmış ve sağlama toplamlı alındı.
    - Komut:
      ```sql
      BACKUP DATABASE zkbiotime TO DISK = N'C:\Yedek\zkbiotime_20261209_1230.bak'
        WITH COPY_ONLY, COMPRESSION, CHECKSUM, INIT;
      RESTORE VERIFYONLY FROM DISK = N'C:\Yedek\zkbiotime_20261209_1230.bak' WITH CHECKSUM;
      ```
    - Sonuç: 2.003 MB veri, sıkıştırılmış dosya 449 MB, süre 6 sn. Doğrulama: "The backup set on file 1 is valid".
  - Dosya yedeği:
    - Fotoğraflar, lisans ve sertifika veritabanında değil diskte duruyor.
    - `C:\ZKBioTime\files` klasörü (fotoğraf, biophoto, lisans, sertifika; 130 MB, 153 dosya, 25 klasör) robocopy ile `C:\Yedek\zkbiotime_dosyalar_20261209_1230\files` altına kopyalandı.
    - Yanına `conf.ini`, `attsite.ini` ve `iclockservice.ini` da kopyalandı.
    - Doğrulama: robocopy `/L` ile 0 fark, 0 hata.
- **Not:**
  - Yedek, PDKS ile aynı sunucunun aynı diskinde duruyor. Disk arızasına karşı başka bir yere (NAS ya da harici disk) kopyalanması önerildi.
  - Kodda değişiklik yok, commit yok.

### Vardiya dönemleri: API, denetim ve ekran (Görev 4)
- **Neden:** Tarihli vardiya dönemi (saat + mola) yönetilebilsin.
- **Ne yapıldı:** `VardiyaDonemDenetimi.Denetle` (mola vardiya içinde, gece yarısını aşmaz, çakışmaz; önce 8 test RED→GREEN); `GET/POST/DELETE /api/vardiya-donem` (POST/DELETE Rol.Yonetici, bordro kilidi, tek işlemde dönem+mola, SqlException 2627/2601 → "Bu tarihte bu vardiyanın dönemi var"); tanimlar.js "Vardiya dönemleri" alt sekmesi; molalar tek metin alanı "10:00-10:15, 13:00-13:30" (istemcide ayrıştırılır, HH:mm:ss gönderilir).
- **Dokunulan dosyalar:** `src/IKManager/Api/TanimUclari.cs`, `src/IKManager/Hesap/VardiyaDonemDenetimi.cs`, `src/IKManager/wwwroot/js/tanimlar.js`, `tests/IKManager.Tests/HesapTests.cs`
- **Doğrulama:** `dotnet test tests/IKManager.Tests` 148/148; `node --check` tamam. Uygulama yerelde açılmadı (canlı DB). Yayın (Adım 6) onay bekliyor.
- **Commit:** `eb77ef7` — Vardiya dönemleri: API, denetim ve ekran

### Tarihli vardiya dönemleri ve molalar (Görev 1–3) + canlıya yayın
- **Neden:** Kullanıcı kararı: puantajda yalnız **çalışılan süre** değişsin (geç/erken/mesai kuralları aynı). Vardiya saatleri ve molalar tarihli dönem olarak tutulsun ki geçmiş aylar eski düzenle, yeniler yeni düzenle hesaplansın. Aynı dönem Bant Durum ekranı ve Kontrol Panosu'nda anlık bant hedefi için kullanılıyor.
- **Ne yapıldı:**
  - `db/tablolar/020_vardiya_donem.sql`: `dbo.VardiyaDonem` (Id, VardiyaId, GecerliBaslangic date, Baslangic/Bitis time, Giren, Zaman; benzersiz VardiyaId+GecerliBaslangic) ve `dbo.VardiyaDonemMola` (DonemId, Baslangic, Bitis; IX_VardiyaDonemMola_Donem). Tohum: GUNDUZ dönemi 2000-01-01 ("başlangıçtan beri"), 07:30–16:40, molalar 10:00–10:15 ve 13:00–13:30, Giren 'sistem'. İdempotent (her açılışta yeniden çalışır).
  - `PuantajMotoru`: `record Mola(TimeOnly Baslangic, TimeOnly Bitis)` (gece yarısını aşan Dk), `VardiyaKurali(..., Molalar)`, `NetDk`, `MolaCakismaDk` — fiili çalışmadan yalnız molayla çakışan dakika düşülür; molasız kural eski `SureDk − MolaDk` davranışı. `IzinGunuDk = Max(0, NetDk)`.
  - `Is/VardiyaDonemleri.cs`: `YukleAsync` + `Uygula` — günün kuralı o güne geçerli en son dönemden; PuantajIsi, TelafiIsi (Ozetler/Gecmis/Hareketler) bunu kullanır.
- **Test değerleri:** 505 dk tam gün; 255 / 315 / 355 (Gec 155); tatil 240; gece vardiyası 450; NetDk 505/490. `dotnet test` 137 → 140 → 148.
- **Yayın (kullanıcı onayıyla, 09.12 23:12):** `powershell -ExecutionPolicy Bypass -File deploy\guncelle.ps1` (WinRM açılmadı → paylaşım + sc.exe yolu). Önceki sürüm `C:\Server\_yedek\IKManager-20261209-2312`. Sağlık 200; canlıda `VardiyaDonem` GUNDUZ 07:30–16:40 + 2 mola okundu (sqlcmd, uzman).
- **Commit:** `fc98989` Göç 020, `ccf219d` Puantaj mola çakışması, `6a4f577` dönemden günün kuralı, `eb77ef7` API/ekran.
- **İnceleme notları (küçük, açık):** olmayan VardiyaId → FK hatası 500; bordro kilidi yalnız GecerliBaslangic ayı için; denetim metninde molalar yok; Baslangic=Bitis 24 saat sayılıyor.
- **Not:** Yeni dönem eklenince geçmiş aylar için puantaj yeniden hesaplanmalı (ekranda hatırlatma var).
