
### Vardiya dönemleri: son inceleme düzeltmeleri
- **Bulgular ve kararlar:**
  - I1/I2: GUNDUZ eski kural 60 dk mola düşüyordu (canlı `Vardiya.MolaDk = 60`), dönemle 45 dk → tam gün 490 → 505 dk. Telafi izni dakikası her okunuşta dönemden hesaplandığı için kilitli ayların telafi bakiyeleri de değişti. **Kullanıcı kararı: her yerde yeni kural** (kod değişmedi). Kilitsiz ayların (Aralık dahil) puantajı İK'dan yeniden hesaplatılmalı — kayıtlı satırlar eski kuralla.
  - I3: tüm GUNDUZ dönemleri silinirse açılışta tohum yeniden ekleniyordu → `dbo.Ayar 'Tohum020VardiyaDonem'` işaretiyle yalnız bir kez (işaret yok + dönem yok → tohum + işaret; dönem var → yalnız işaret). Tek işlem, XACT_ABORT.
  - I4: dönemi olan vardiyada Vardiya sekmesindeki Başlangıç/Bitiş/MolaDk etkisizdi → formda salt-okunur + bilgi notu (TR/EN/AR), sunucu değişikliği `IsKuraliHatasi` ile reddeder (`VardiyaSaatleriDegisti`).
  - I5: molasız dönem İK ekranında net 550, puantajda −60 → `MolaliMi => Molalar is not null`: dönem uygulandıysa boş mola listesi = mola yok.
- **Dokunulan dosyalar:** `db/tablolar/020_vardiya_donem.sql`, `src/IKManager/Api/TanimUclari.cs`, `src/IKManager/Hesap/PuantajMotoru.cs`, `src/IKManager/wwwroot/js/tanimlar.js`, `tests/IKManager.Tests/HesapTests.cs`
- **Doğrulama:** `dotnet test` 152/152; tohum bloğu canlıda `BEGIN TRAN … ROLLBACK` içinde denendi (yalnız işaret eklendi, dönem eklenmedi). Yayın sonrası canlı: işaret 1, dönem 1, mola 2.
- **Yayın:** `deploy\guncelle.ps1`; önceki sürüm `C:\Server\_yedek\IKManager-20261210-0013`; TAMAM.
- **Commit:** `a5f62ad`

## Açık kalanlar
- Kilitsiz ayların puantajını yeniden hesaplat (İK ekranından).
- Küçük inceleme notları: `kontrolpanosu/.superpowers/sdd/2026-12-09-vardiya-donem-gunluk-hedef/final-review.md` (olmayan VardiyaId → 500, bordro kilidi yalnız başlangıç ayı, denetim metninde molalar yok).
# IKManager — 2026-12-10

## Bağlam
"PDKS'ye gönder" kullanılamıyordu: canlı ayarda `BioTimeApiKullanici` ve `BioTimeApiSifre` tanımlı değildi; pencere "API kullanıcısı tanımlı değil" uyarısı gösteriyordu. Kullanıcı BioTime API kullanıcısının kendisi için eklenmesini istedi.

## Yapılanlar

### 1. BioTime API kullanıcısı `ik_api`
- **Önce yedek:** `C:\Yedek\zkbiotime_20261210_ik_api_oncesi.bak` (COPY_ONLY, CHECKSUM, VERIFYONLY geçerli).
- **Ne yapıldı:**
  - BioTime Django tabanlı. `auth_user` tablosuna, mevcut yöneticilerle aynı yapıda bir kullanıcı eklendi: `username=ik_api`, `is_superuser=1`, `is_staff=1`, `is_active=1`, id 3012.
  - Şifre özeti `pbkdf2_sha256$390000$<tuz>$<hash>` biçiminde.
  - `auth_user_profile` tablosuna da profil satırı eklendi (`preferences = {"need_set_protection_question": false}`).
  - Şifre 24 karakter, rastgele üretildi ve yalnız sunucudaki `C:\Server\IKManager\appsettings.Production.json` dosyasına yazıldı. Ekrana, depoya ve günlüğe girmedi. Ayar dosyasının önceki hali `.20261210.bak` olarak saklandı.
- **Karşılaşılan sorunlar:**
  - sqlcmd `-Q` parametresinde çift tırnak bozuldu; `NCHAR(34)` ile aşıldı.
  - `python -I` ortam değişkenlerini yok saydığı için Türkçe çıktıda karakter kodlaması hatası verdi.
  - Ağ yolu ters eğik çizgi yüzünden bulunamadı.
  - Bu yüzden şifre iki kez yeniden üretilip `UPDATE` ile güncellendi.
- **API bulgusu:**
  - `jwt-api-token-auth/` token veriyor, ama `Authorization: JWT` başlığıyla istekler 401 dönüyor.
  - `api-token-auth/` + `Authorization: Token` çalışıyor.
  - Yanıtlar `{"count", "msg", "code", "data"}` biçiminde.
  - Zararsız deneme: `PATCH /personnel/api/departments/2/` (aynı adla) 200 döndü.
- **Ek bulgu:** BioTime'da `nickname` alanı Arapça adı, `last_name` alanı ise görevi tutuyor.

### 2. `PdksGonderim.cs` düzeltmeleri
- Kimlik doğrulama önce Token, sonra JWT.
- 200 ile gelen `code≠0` ve HTML yanıtları hata sayılıyor.
- Arapça ad `nickname` alanına gönderiliyor ve önizlemede fark olarak görünüyor.
- Önizleme sonucu: departman 1, görev 36, personel 369 (Arapça ad farkı 90), yeni 4.
- **Commit:** `5dbb9c6`. Canlıya yüklendi; önceki sürüm `IKManager-20261210-0935` adıyla yedeklendi. Servis yeni ayarla başladı.

## Açık kalanlar
- İlk gönderim yalnız "Departmanlar" ile denenecek, sonra diğer bölümler.
- `last_name` (BioTime'da görev metni) gönderimde boşaltılıyor; görev artık `position` alanında.

### 3. "PDKS'ye gönder" 404 hatası
- **Bulgu (canlı günlük `cikti.log`):**
  - İlk gönderim: **392 başarılı, 19 hata**. Departman, görev, personel ve yeni personel bölümleri gitti.
  - Sonraki iki deneme yalnız bu 19 kişiyi tekrar denediği için "0 başarılı, 19 hata" dedi.
  - 19 hatanın hepsi `PATCH /personnel/api/employees/{id}/` → 404 `{"detail":"Bulunamadı."}`.
- **Kök neden:**
  - Bu 19 kişi BioTime'da işten ayrılmış: `status=100` ve `personnel_resign` kaydı var; ayrılma tarihleri 25.08 ile 08.12 arası.
  - İK'da ise çıkış tarihi girilmemiş, aktif görünüyorlar.
  - BioTime API ayrılmış personeli listelemediği için 404 dönüyor.
- **Düzeltme:**
  - `FarklarAsync`: PDKS'de pasif ya da istifa kaydı olan kişi güncellenmiyor; yeni bilgi türü `pdks_ayrilmis` (PDKS ayrılma tarihi ve son okuma) olarak gösteriliyor. `GonderAsync` bu türü göndermiyor.
  - Pencerede "⚠ PDKS'de ayrılmış, İK'da aktif" bölümü eklendi (onay kutusu yok); İK'da çıkış tarihi girilmesi isteniyor.
- **Doğrulama:** Yerelde önizlemede yalnız `pdks_ayrilmis` 19 kayıt kaldı; diğer farklar 0. Yani ilk gönderim gerçekten uygulanmış.
- **Commit:** (bu tur). Canlıya yüklendi.

## Açık kalanlar
- 19 kişi için İK'ya çıkış tarihi girilecek (PDKS ayrılma tarihleri listede). Kişi geri döndüyse PDKS'de yeniden aktifleştirilecek.

### 4. PDKS cihaz eşitleme düğmesi
- **Neden:** Kullanıcı PDKS cihazlarıyla eşitlemenin bir düğmeyle yapılabilmesini istedi.
- **Kaynak:** BioTime'ın sunucudaki API belgeleri (`C:\ZKBioTime\files\api-docs\assets\terminal_api*.js` ve `employee_api*.js`):
  - `POST /personnel/api/employees/resync_to_device/ {"employees":[id..]}`
  - `POST /iclock/api/terminals/upload_all/ {"terminals":[id..]}`
  - `POST /iclock/api/terminals/upload_transaction/ {"terminals":[id..]}`
  - Ayrıca `reboot`, `clear_command`, `clear_capture`, `adjust_regsin` uçları var.
- **Ne yapıldı:**
  - `PdksGonderim.CihazEsitleAsync(yon, cihazlar)` yazıldı; `yon` = `cihaza` / `cihazdan` / `okuma`.
  - `cihaza`: aktif personel (status 0, istifa kaydı yok) 100'erli gruplar halinde `resync_to_device`'a gönderiliyor.
  - İşlem Denetim'e yazılıyor.
  - Ortak `BaglanAsync` eklendi (Token girişi bir kez yapılıyor).
  - Uç: `POST /api/personel/pdks-cihaz-esitle` (Yonetici).
  - Personel sayfasına "⇄ Cihaz eşitle" penceresi eklendi: cihaz listesi (yüz ve parmak sayısı, son bağlantı, 30 dakikadan uzun süredir bağlanmayana "bağlantı yok" rozeti) ve 3 düğme.
- **Doğrulama:** Yuz2'de `upload_transaction` → `{"detail":"Success."}`; `iclock_terminalcommand` tablosuna `CHECK LOG` komutu düştü.
- **Bulgu:**
  - **Yuz1 (10.250.1.30) 09.12 07:41'den beri BioTime'a bağlanmıyor**, ama ping cevap veriyor.
  - Kuyruğunda 12 bekleyen komut var; 000382 yüz kaydı da bunların arasında.
  - O cihazın okumaları sunucuya gelmiyor; puantajı etkiler. Cihazda bulut sunucu ayarı kontrol edilmeli ya da cihaz yeniden başlatılmalı; bağlanınca "Cihazdan tüm verileri çek" çalıştırılmalı.
- **Commit:** `20ee500`. Canlıya yüklendi; önceki sürüm `IKManager-20261210-1018` adıyla yedeklendi.

### 5. Panoda çalışmayan PDKS cihazı uyarısı
- **İstek:** Çalışmayan cihazlar ekranda görünsün. Talimat sırası kullanıcının belirlediği gibi: 1) elektriği kesip yeniden bağlayın, 2) olmazsa ağı kontrol ettirin, 3) olmazsa administrator'a haber verin.
- **Ne yapıldı:**
  - `/api/rapor/pano` yanıtına `CihazYok` eklendi: `iclock_terminal.last_activity` 30 dakikadan eski olan cihazlar; ad, IP, son bağlantı, kaç dakikadır bağlantısız olduğu ve bekleyen komut sayısı.
  - `pano.js`: bu cihazlar için en üstte kırmızı kutu, cihaz tablosu ve 3 adımlı talimat. Altında not: bağlanınca biriken okumalar kendiliğinden gelir, gelmezse "Cihaz eşitle › Cihazdan tüm verileri çek".
  - Görünüm, sahte bir çevrim dışı cihazla (fetch yamalanarak) ekran görüntüsü alınıp doğrulandı.
- **Durum:** Yuz1 10.12 09:25'te (sunucu saati) yeniden bağlandı. 09.12 tarihli 333 ve 10.12 tarihli 171 okuma sunucuya geldi; bekleyen komut 12'den 4'e indi.
- **Commit:** bu tur. Canlıya yüklendi.

### 6. Yeniden kontrol (11:38)
- **Cihazlar:** Yuz1 ve Yuz2 çevrim içi; son bağlantı 3-4 dakika önce.
  - Yuz2'nin 07:47'den sonra okuma vermemesi normal: o cihazda okumalar yalnız saat 7 ve 16'da yoğunlaşıyor (vardiya giriş ve çıkışı).
- **Canlı:** Hata günlüğü temiz; `/api/rapor/pano` yükleme sonrasında 200 dönüyor.
- **Yüz kaydı komutları:**
  - Yuz1'de 3 `ENROLL_BIO` komutu var. Hepsi 09:25:45'te cihaza iletilmiş (`transfer_time`) ama yanıt gelmemiş (`return_time` NULL).
  - 381 (emp 9567): yüzü 09.12 16:49'da zaten kayıtlı; bu komutlar gereksiz.
  - 000382 (emp 9568): hiç biyometrik kaydı yok.
  - Uzaktan `ENROLL_BIO` gerçek cihazda sonuç vermedi; muhtemelen kayıt ekranı kişi önünde yokken zaman aşımına uğradı. 000382'nin yüzü cihazda yerinde kaydedilmeli.
- **Puantaj:**
  - Aralık puantajı en son 09.12 10:28'de hesaplanmış, yani Yuz1'den sonradan gelen okumalar puantaja yansımamıştı.
  - Yerel sunucudan (canlı veritabanı) `POST /api/puantaj/202612/hesapla` çalıştırıldı: 3.818 gün hesaplandı. Elle düzeltilen günler korunuyor.
  - 09.12: çalıştı 270 → 279, devamsız 109 → 101.
- Kod değişikliği yok.

### 7. Ad düzenleme, eşleştirmede "yok" diyenler, PDKS'den İK'ya alma
- **İstek:**
  1. Ad soyad düzenlenebilsin.
  2. PDKS'ye gönderebilelim; eşleştirmede "yok" denenler gerçekte PDKS'de var.
  3. PDKS'de olup İK'da olmayanlar seçilip alınabilsin.
- **Kök neden (2):**
  - Eşleşmeyen 8 kart, sicil numarası sonradan yeni bir çalışana verilmiş eski çalışanlara ait. Örnek: 000071 hem Shahd Amin Nasr (İK Id 4086) hem Walid Mamdouh (İK Id 496 → PDKS 4086) kartında.
  - Bu kişiler PDKS'de eski kodlarıyla duruyor (4336, 5261, 5329, 5354, 5452, 5517, 5519) ve hepsi işten ayrılmış. Sabha (000132) PDKS'de hiç yok.
  - `PdksGonderim` "yeni" türü, kodu PDKS'de dolu olan kişiyi sessizce atlıyordu; bu yüzden gönderilemiyorlardı.
  - İK'da `SicilNo` için benzersizlik kısıtı yok; 8 mükerrer sicil var.
- **Ne yapıldı:**
  - **Ad:** `PersonelGirdisi.Ad` (isteğe bağlı) eklendi. PUT işlemi `Ad = ISNULL(NULLIF(@yeniAd,''), Ad)` ile adı güncelliyor; ad değişince Denetim'e "Ad değişti: eski → yeni" yazılıyor. Kartta alan "Ad soyad (Latin)" adıyla zorunlu ve düzenlenebilir.
  - **Eşleştirme:**
    - Eşleşmeyen kişi için `KodSahibi` (PDKS'de o sicil kimde) ve `Adaylar` döndürülüyor: ada göre en benzer 3 kişi.
    - Benzerlik = ortak sözcük / kısa addaki sözcük sayısı. "el, al, abu, bin" gibi ek sözcükler sayılmıyor. En az %60 benzerlik ve 2 ortak sözcük gerekiyor; eşitlikte Jaccard'a göre sıralanıyor.
    - `POST /api/personel/{id}/pdks-esle` ile elle eşleme yapılıyor; Denetim'e yazılıyor.
  - **PDKS'den alma:** `POST /api/personel/pdks-al {ids}`. PDKS'deki ad, nickname, departman (`dept_code` → Departman.Kod), pozisyon adı (Görev), cinsiyet (M/F → E/K), doğum tarihi, işe giriş ve cep telefonuyla yeni İK kartı açılıyor ve `PdksId` bağlanıyor. Sicili veya PDKS kaydı İK'da zaten olan atlanıyor.
  - **PDKS'ye gönder:** yeni bilgi türü `kod_cakisma` ("Sicili PDKS'de başka kişide"); gönderilmiyor.
  - **Ön yüz:** eşleştirme sonucu artık `pdksEslestirmePencere`. Her kişi için aday seçimi ve "Eşle" düğmesi, "PDKS'de fazla" listesinde onay kutuları ve "Seçilenleri İK'ya al" düğmesi var.
  - Test: `PdksAdBenzerligiTests`. Toplam 153 test geçti.
- **Doğrulama (yerel sunucu, canlı veritabanı):** 7 kişinin ilk adayı doğru PDKS kaydı (çoğu %100); Sabha'ya aday çıkmıyor. "PDKS'ye gönder" penceresinde `kod_cakisma` = 8. Kart sayfasında ad alanı açık ve zorunlu.
- Canlı veride eşleme ya da İK'ya alma yapılmadı; kullanıcıya bırakıldı.
- **Commit:** `545e089`. Canlıya yüklendi; önceki sürüm `IKManager-20261210-1153` adıyla yedeklendi.

## Açık kalanlar
- 7 eski kartın eşlenip çıkış tarihlerinin girilmesi; Sabha'nın (000132) durumu.
- PDKS'de olup İK'da olmayan 000378, 000379, 000380 ve 000383'ün İK'ya alınması. 117733 (Abdusselam) test kaydı; alınmayacak.
- İK'da SicilNo benzersizliği: 8 mükerrer temizlendikten sonra benzersiz indeks eklenebilir.

### 8. DENDATA dosyasını içe aktarma (sonra geri alındı)
- **İstek:** Tüm personeli silip masaüstündeki DENDATA dosyasından yeniden almak.
- **Dosya:** `OneDrive\Masaüstü\DENDATA_Employee_Information_Transfer_Template.xlsx`, 26.11 tarihli, 348 kişi, sicil 000001–000363.
- **Neden silme yapılmadı:**
  - Personele bağlı veriler: 380 sözleşme, 380 ücret geçmişi satırı, 367 aylık girdi, 353 dosya, 3.414 izin hakedişi, 26.537 puantaj günü, 374 PDKS eşlemesi.
  - Dosyada olmayan 16 yeni çalışan var.
  - Kullanıcıya soruldu, "silmeden üzerine yaz" seçildi.
- **Yapılanlar:**
  1. Yedek: `C:\Yedek\IKManager_20261210_dendata_oncesi.bak` (COPY_ONLY, CHECKSUM, VERIFYONLY geçerli).
  2. Yerel sunucudan (canlı veritabanı) `POST /api/dendata/ice-aktar`: 0 yeni, 72 güncellenen, 276 değişmeyen, 1 sözleşme kaydı, 0 hata. Şablonda olmayan 34 kişi.
  3. Yedek `IKManager_dendata_oncesi` adıyla geçici veritabanına açıldı ve alan alan karşılaştırıldı. Sonuç: 26.11 dosyası, 03.12 maaş tablosu düzeltmelerini eskiye çevirmişti:
     - Sigorta durumu 39 kişide değişmişti (35 yok → aktif, 4 aktif → yok).
     - Ödeme şekli 38 kişide değişmişti (33 banka → nakit).
     - Sözleşme türü 15 kişide belirsiz → deneme olmuştu.
     - 000277'nin ücreti 7.500 → 6.100'e düşmüş, bugün tarihli yeni "değişiklik" sözleşmesi (Id 381) ve ücret geçmişi satırı (Id 742) eklenmişti.
     - 9 görev adı değişmişti.
  4. **Geri alındı:**
     - UcretGecmisi 742 ve Sozlesme 381 silindi.
     - 15 sözleşme ve 72 kart, yedekteki değerlere döndürüldü (dinamik `UPDATE`, oluşturulan ve hesaplanan sütunlar hariç).
     - Denetim'e not düşüldü.
     - Kontrol: yalnız `GecerliBas` (sistem zamanı) farkı kaldı; sözleşme ve ücret satır sayıları 380 / 380.
  5. Geçici veritabanı silindi; yedek dosyası duruyor.
- **Ders:** DENDATA içe aktarmanın, maaş tablosundan daha eski bir dosyayla çalıştırılması sigorta ve ödeme bilgisini bozar. Kalıcı çözüm için önizleme ve tarih uyarısı önerildi.
- Kod değişikliği yok.

### 9. Tüm personeli silip DENDATA'dan yeniden yükleme
- **Karar (kullanıcı, iki kez onaylandı):** Önce "koda göre güncelle", ardından "hepsini sil ve yükle". Kaybolacaklar soruda tek tek sayıldı ve kullanıcı "Evet, hepsini sil ve yükle" seçti.
- **Yedek:** `C:\Yedek\IKManager_20261210_silme_oncesi.bak` (VERIFYONLY geçerli). Geri dönüş yalnız bu yedekten mümkün.
- **Silme (tek transaction, `sil.sql`):**
  - Denetim, GuvenlikKayit ve Referans.ReferansPersonelId'de personel bağlantısı NULL yapıldı; kayıtlar korundu.
  - Silinen tablolar:
    - Dosya ve DosyaIcerik
    - Borc ve BorcKesinti
    - Tutanak ve TutanakKesinti
    - BordroSatir ve taslak Bordro (202611, 202612)
    - UcretGecmisi ve Sozlesme
    - AylikGirdi, AylikKalem, PersonelKalem, PersonelBelge
    - Egitim, Referans, IkameKapama
    - Izin, IzinAcilis, IzinHakedis, IzinSilinen, SaatlikIzin
    - TelafiHareket
    - SoforErisim, SoforMesai, SoforKonum
    - VardiyaAtama, Puantaj, Personel
  - Temporal tablolarda (Personel, Sozlesme, UcretGecmisi, PersonelBelge, PersonelKalem) silinen satırlar `tarihce` şemasında kaldı.
- **Yükleme (yerel sunucu, canlı veritabanı):**
  - `POST /api/dendata/ice-aktar`: 348 yeni kart, 348 sözleşme, 0 hata.
  - PDKS eşleştirme: 348 kişinin hepsi bağlı (içe aktarma PACS koduyla bağladı); PDKS'de olup İK'da kartı olmayan 24 kişi.
  - Puantaj: 202610 (10.571 gün), 202611 (10.440 gün), 202612 (3.480 gün).
  - İzin hakedişi 202601–202612 için çalıştırıldı (202612: 348 kişi, 588,75 gün).
- **Sonuç:**
  - 348 personel, hepsi PDKS'li, departmanı boş olan yok, mükerrer sicil yok.
  - Sigortalı 344, banka ile ödenen 250 (dosyadaki değerler).
- **PDKS'de olup İK'da olmayan 24 kişi:** 000016, 000334, 000344, 000364–000375, 000377 (büşra, test), 000378, 000379, 000380, 000382, 000383, 001111 (büşra, test), 117733 (Abdusselam, test), 381 (doaa). Bunlar "PDKS eşleştir › Seçilenleri İK'ya al" ile alınabilir.
- Kod değişikliği yok.

## Açık kalanlar
- 24 PDKS kişisinden gerçek çalışanların (test kayıtları hariç) İK'ya alınması; ücret ve sigorta bilgilerinin girilmesi.
- Kasım bordrosunun yeniden hesaplanması; Kasım maaş tablosu içe aktarması (AylikGirdi ve sigorta düzeltmeleri) gerekirse yeniden yapılmalı.
- DENDATA içe aktarma eşlemesi önce milli kimliğe bakıyor; kullanıcı "koda göre" istedi. Silip yükleme yapıldığı için bu tur fark etmedi; ileride sicil öncelikli eşleme düşünülebilir.
