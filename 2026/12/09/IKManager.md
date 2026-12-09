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
