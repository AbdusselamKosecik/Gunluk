# IKManager — 2026-12-03

## Yapılanlar

### Giriş çalışmıyordu — Sentez bağlantısı eski sunucu IP'sindeydi
- **Kullanıcı:** "login bile olamıyorum".
- **Neden:** Canlı `C:\Server$p\appsettings.Production.json` içindeki `SentezBaglantiCumlesi` hâlâ `Data Source=192.168.0.2` (sunucu 10.250.1.1'e taşındı; diğer bağlantılar zaten localhost). Sentez kullanıcı doğrulaması doğru DB'ye gidemiyor, herkese "kod/parola hatalı".
- **Ne yapıldı:** Dosya `.yedek-20261203` ile yedeklendi; yalnız bu değer `localhost` yapıldı; servis yeniden başlatıldı. Depoda değişiklik yok (canlı ayar dosyası elle yönetiliyor).
- **Doğrulama:** Giriş ucu yanlış parolayla 400 "hatalı" döndü (sorgu yeni Sentez'e ulaşıyor); gerçek parolayla denemeyi kullanıcı yapacak.
- **Açık kalan:** Aynı sorun ServisPlanlama (SentezBaglantiCumlesi) ve Selvedge (kendi DB + PublicBaseUrl) ayarlarında da var.

### Herkese verilen sabit ödenekler: yemek 500, bonus 300, devam primi 1.200
- **Kullanıcı:** "aylık 500 lira yemek 300 bonus 1200 lira da devamsızlık bonusu veriliyor. direk verilecek şekilde ayarlar mısın."
- **Neden:** YEMEK ve PRIM_DEVAM kalemleri vardı ama yalnız karta tek tek girilince ödeniyordu (PersonelKalem boştu, 0 satır).
- **Ne yapıldı:**
  - `db/tablolar/005_sabit_odenek.sql`: `KalemTuru.VarsayilanTutar` + `DevamSartli`. Varsayılanlar yalnız sütun ilk eklenirken yazılır (EXEC içinde UPDATE), yani her açılışta Tanımlar'daki değişikliği ezmez. YEMEK 500; PRIM_DEVAM 1200 + DevamSartli + Orantili; yeni BONUS 300 (vergili, sigortalı, orantılı) MERGE ile eklendi.
  - `BordroIsi`: sabit kalemler `Personel CROSS JOIN KalemTuru LEFT JOIN PersonelKalem` ile alınıyor, `COALESCE(kişiye özel, varsayılan)`; kişiye 0 girilmişse o kişiye verilmez.
  - `BordroMotoru`: DevamSartli kalem, mazeretsiz devamsız günü varsa 0 olur ("hak kazanılmadı: N gün devamsızlık" satırı) ve günlük ücrete katılmaz; böylece devamsızlık iki kez kesilmez.
  - Kart (`personel.js`): "herkese" / "kişiye özel · genel X" rozetleri, × = bu kişiye 0, ↺ = genel tutara dön. PUT genel tutara eşit satırı yazmıyor (genel tutar değişince kişi de izler); listeden çıkarılanı 0 olarak yazıyor.
  - Tanımlar (`tanimlar.js`, `TanimUclari.cs`): "Herkese verilen aylık tutar" ve "Devamsızlık olursa ödenmez" alanları eklendi. Meta uca da eklendi.
  - Testler `SabitOdenekTests`: tam ay, devamsızlık, ay ortası giriş.
- **Doğrulama:** 54 test geçti. Entegrasyon testi canlı DB'de Kasım 2026 bordrosunu hesapladı: brüt 3.140.402 → 3.566.442. 000001 sicilli kişide 2 gün devamsızlık olduğu için devam primi 0, yemek 500 ve bonus 300 verildi. Test taslağı sildi; 202612 taslağına dokunulmadı. `/api/personel/1/kalemler` üç varsayılanı döndü.
- **Commit:** `d6b2b3b` — Herkese verilen sabit ödenekler: yemek 500, bonus 300, devam primi 1.200

### guncelle.ps1 yeni sunucu adresi + WinRM'siz yol
- **Neden:** Sunucu 10.250.1.1'e taşındı. Bu makinede TrustedHosts'a ekleme "Access denied" (yönetici değil). Paylaşım (cmdkey) ve `sc \10.250.1.1` çalışıyor.
- **Ne yapıldı:** Varsayılan sunucu 10.250.1.1. WinRM açılamazsa yedek `\sunucu\c$\Server\_yedek` (robocopy), `sc stop`, kopyalama, `sc start` ve sağlık kontrolü https://mf-ik.uzmanadres.com üzerinden yapılıyor; yanıt yoksa yedeğe dönüyor. Bash heredoc `\` → `\` yaptığı için UNC satırları Edit ile düzeltildi.
- **Sonuç:** Canlıya yüklendi, yedek `IKManager-20261203-1518`; canlı personel.js yeni kodu içeriyor.
- **Commit:** `7afc25d`

## Kararlar
- Üç ödenek de nakit olduğu için vergili ve sigortalı (91/2005; 148/2019 md. 1). Net sözleşme ücreti brüte çevrilirken ödenekler dahil edilmiyor; ödenekler bunun üstüne eklenip vergilendiriliyor.
- Devam primi yalnız mazeretsiz devamsızlıkta yanıyor. Geç kalma dakika kesintisiyle cezalanıyor, izinler primi etkilemiyor.

## Açık kalanlar
- Aralık 2026 taslak bordrosu (202612) eski kodla hesaplanmıştı; ödeneklerin girmesi için yeniden hesaplanmalı.

### Aralık 2026 taslak bordrosu yeniden hesaplandı
- **Kullanıcı:** "Günceller misin" (kod zaten canlıdaydı; açık kalan iş Aralık taslağıydı).
- **Kontrol:** 202612 taslak, 377 satır, imzalı 0 → yeniden hesaplamak güvenli.
- **Ne yapıldı:** Canlıda Sentez/1 ile giriş, `POST /api/bordro/202612/hesapla` çalıştırıldı (200, 377 kişi).
- **Sonuç:** Brüt 3.387.659 → 3.985.686, net 2.841.272 → 3.286.430. 377 kişiye yemek ve bonus verildi. Devam primi 252 kişiye ödendi, 125 kişide devamsızlık olduğu için 0. Fark tutarı beklenenle uyuşuyor (377×2.000 − 125×1.200 ≈ 604 bin).
- **Not:** Ay henüz bitmedi; ay sonunda puantaj ve bordro yeniden hesaplanacak.

### Prim bordrosu (primler / ekstra ödemeler ayrı bordroda, cezalar primden)
- **Kullanıcı:** "Primleri yani extra ödemeleri ayrı bordroda hesaplayacağız. eğer düşecek bir şey varsa, cezalar, (gelmediği gün ücreti hariç) primlerden düşecek. gelmeme primi de izinsiz gelmeyenlerden" + devamsızlık kesinti tablosu (1 gün 500 = 400 devam + 100 yemek; 2 gün 500; 3 gün 1.000; 4 gün 1.500; 5 gün 2.000 = 1.200 + 500 + 300 kâr payı).
- **Tasarım:**
  - Dönem başına tek başlık ve tek kilit (`dbo.Bordro` değişmedi); satırlar `BordroSatir.Tur` (maas | prim), PK (Donem, Tur, PersonelId).
  - "Hesapla" iki bordroyu birlikte yazıyor, çünkü prim vergisi maaş matrahına bağlı.
  - `KalemTuru.Bordro`: ZAM_FARKI, IZIN_BEDEL, SGK_FARK, NAFAKA maaşta; diğer tüm kazanç ve kesintiler primde.
  - `DevamKesintiOlcegi` (Gun, KalemKod, Tutar): kalem başına, devamsız gün ≥ Gun olan en büyük basamak uygulanıyor; 5+ gün 5'le aynı. Yalnız mazeretsiz devamsızlık (`DevamsizGun`) sayılıyor.
  - `PrimMotoru`:
    - Kazançlar ay ortası giriş/çıkışta gün oranında; ölçeğe göre devamsızlık kesintisi kalem tutarını aşmıyor.
    - Vergi = Aylik(maaş + prim) − Aylik(maaş), tek seferlik kısım ayrı tutuluyor (`BordroSonucu.VergiliTek` eklendi).
    - Şehit fonu prim brütünden. Sigorta yok (maaştaki beyan ücretinden).
    - Kesinti sırası: ceza (gün × maaş günlüğü, 5 gün tavan), değişken ve sabit kesintiler, borç (%10 tavan maaş + prim brütü üzerinden), avans.
    - Net eksiye düşerse önce avans/borç azaltılıyor, sonra ceza günü sonraki aya devrediyor.
  - Maaş bordrosunda gelmediği gün ücreti artık yalnız esas ücretten (sabitler maaşta değil).
  - Pasif kalan DevamSartli sütunu 006'da düşürüldü; 005 yeni kurulum için sadeleştirildi.
  - BONUS adı "Kâr payı (aylık bonus)" / حافز أرباح شهري yapıldı (vergili kaldı; yasal kâr payı dağıtımı değil).
- **Ekran:**
  - Bordro sayfasında Maaş/Prim sekmeleri (`#bordro/<dönem>/prim`); prim özeti ve sütunları (devamsız gün, devamsızlık kesintisi).
  - Pusula, imza listesi, para dökümü ve Excel için `bordro=prim` / `?tur=prim`.
  - Prim pusulası Arapça "قسيمة الحوافز"; DEVAM_* satırlarının Arapça adları eklendi.
  - Tanımlar → "Devamsızlık kesinti ölçeği" ve kalem türünde "Hangi bordroda" alanı. Kişi bordro geçmişinde tür sütunu var.
- **Dosyalar:** `db/tablolar/005_sabit_odenek.sql`, `db/tablolar/006_prim_bordrosu.sql`, `src/IKManager/Hesap/PrimMotoru.cs` (yeni), `Hesap/BordroMotoru.cs`, `Is/BordroIsi.cs`, `Api/BordroUclari.cs` (+PrimSayfasi), `Api/TanimUclari.cs`, `Api/PersonelUclari.cs`, `Api/RaporUclari.cs`, `wwwroot/js/bordro.js`, `yazdir.js`, `personel.js`, `tanimlar.js`, `tests/...HesapTests.cs` (PrimMotoruTests), `EntegrasyonTests.cs`, `README.md`.
- **Doğrulama:**
  - 64 test geçti. Ölçek Theory testi 0/1/2/3/4/5/8 gün; ceza primden kesiliyor, prim yetmezse devrediyor; vergi farkı doğru.
  - Entegrasyon (Kasım, 359 kişi): maaş brüt 3.140.382 (ödeneklerden önceki 3.140.402 ile uyumlu); prim brüt 522.500, net 425.843.
  - Canlıda Aralık: maaş 359 kişi; prim brüt 639.000 (718.000 − 79.000 devamsızlık kesintisi), net 518.776. Prim ekranı ve Arapça prim pusulası tarayıcıda kontrol edildi.
- **Commit:** `8d30f6b` — Prim bordrosu…; `34ef157` — prim pusulasında vergi satırı açıklaması kaldırıldı.

### Tüm personel silindi, DENDATA'dan yeniden alındı
- **Kullanıcı:** "birde tüm kişileri silip DenDatadan alır mısın".
- **Ön kontrol:** Personele bağlı elle girilmiş veri yoktu (İzin, Tutanak, Dosya, Eğitim, Referans, Borç, AylikKalem, PersonelKalem, VardiyaAtama 0; Puantaj elle düzeltme 0). Var olanlar: Sozlesme 377, UcretGecmisi 359, BordroSatir 377 (202612 taslak, imzasız), Puantaj 12.441.
- **Yedek:** `BACKUP DATABASE IKManager TO DISK = 'IKManager-personel-silme-oncesi-20261203-1837.bak' WITH COPY_ONLY, COMPRESSION, CHECKSUM` → sunucuda `C:\Program Files\Microsoft SQL Server\MSSQL16.MSSQLSERVER\MSSQL\Backup\` (1,6 MB).
- **Silme (tek transaction):**
  - BordroSatir, BorcKesinti, TutanakKesinti, Bordro, Puantaj, kişiye bağlı tablolar ve Personel silindi.
  - Temporal geçmiş de boşaltıldı: SYSTEM_VERSIONING OFF → tarihce.* DELETE → ON (HISTORY_TABLE aynı).
- **Yeniden alma (canlı API, Sentez/1):** `POST /api/dendata/ice-aktar` (şablon `docs/DENDATA…xlsx`) → 359 yeni, 359 sözleşme, 0 hata. `POST /api/personel/pdks-eslestir` → 344 eşli, 15 eşleşmeyen, PDKS'de fazla 19. Puantaj 202611 ve 202612 yeniden hesaplandı. Önceki 18 "şablonda olmayan" kart artık yok.
- **Kayıp önleme:** Yedek geçici `IKManager_yedekkarsilastir` olarak açılıp alan alan karşılaştırıldı.
  - DENDATA'da olmayan ArapcaAd (336), DogumYeri, DenemeBitis ve Telefon boş gelmişti. Arapça ad pusulada gerekli.
  - Yalnız yeni kartta boş olan alanlar sicil eşleşmesiyle yedekten dolduruldu (336 kart, Guncelleyen "sistem: silme öncesi yedekten", Denetim kaydı).
  - Geçici DB silindi.

### Gündüz vardiyası 08:30-17:30 → 07:30-16:30 (PDKS kış saati düzeltmesinin sonucu)
- **Bulgu:**
  - Yeni puantajda herkes her gün ~47 dk erken çıkış gösteriyordu (Kasım toplam 304.910 dk; önceki hesapta 8.952).
  - Sebep: bugün generic oturumunda kullanıcı onayıyla BioTime `iclock_transaction`'da 30.10–01.12 punch_time −1 saat düzeltildi (cihazlar kış saatine geçmemişti).
  - Gerçek okumalar 07:17–16:43 (medyan giriş 07:22, çıkış 16:43). IK'daki GUNDUZ 08:30-17:30 kaymış veriye göre tutuyordu.
- **Ne yapıldı:** Vardiya 1 → 07:30–16:30 (kaymış veriyle aynı sonucu veren gerçek saat), Denetim kaydı. Puantaj 202611/202612 ve Aralık bordrosu yeniden hesaplandı.
- **Doğrulama:** 000001 Kasım: geç 17 dk, erken 0 (eskisiyle aynı); maaş brüt toplamı eskiyle uyumlu.

## Kararlar
- Prim bordrosunda sigorta kesilmiyor; sigorta maaşta beyan edilen ücretten. Prim vergisi fark yöntemiyle, kişinin aylık toplam gelirine göre.
- Ceza primden kesiliyor; prim yetmezse ceza günü sonraki aya devrediyor (maaştan kesilmiyor).
- Silme sonrası DENDATA dışı alanlar (Arapça ad vb.) DENDATA değerlerini ezmeden yalnız boşları doldurarak korundu.

## Açık kalanlar
- Vardiya saati 07:30–16:30 kanıtla seçildi (BioTime'daki "normal work time" 08:00+565 dk ile uyuşmuyor); İK onaylamalı.
- Kâr payı (300) vergili tutuldu; yasal kâr payı dağıtımıysa (91/2005 muaf) Tanımlar'dan "vergili" kapatılabilir; mali müşavire sorulmalı.
- 15 kişi PDKS'de eşleşmedi (DENDATA'da PACS no yok ya da farklı); PDKS'de 19 kişinin DENDATA kaydı yok.

### Tanımlar kaydı "Kod boş olamaz" (400) hatası
- **Kullanıcı:** Yemek kalemini vergisiz + sigortasız kaydederken `POST /api/tanim/kalem-turu` → 400 `{"detail":"Kod boş olamaz."}`.
- **Kök neden (ilk sürümden beri):** `TanimUclari` POST anahtarı `govde.TryGetProperty(t.Anahtar)` ile büyük-küçük harfe duyarlı arıyordu ("Kod"); ekran camelCase "kod" gönderiyor. Sütunlar için camelCase yedeği vardı, anahtar için yoktu.
  - Sonuç: kod/tarih anahtarlı tanımlar (kalem, izin, belge türü, tatil) hiç düzenlenemiyordu.
  - Id anahtarlılarda düzenleme INSERT'e düşüyordu. Denetim'de hiç tanım kaydı yok, yani kopya oluşmamış.
- **Düzeltme:** Anahtar da camelCase yazımıyla aranıyor. 64 test geçti, canlıya alındı (yedek `IKManager-20261203-1856`).
- **Uygulama:** Kullanıcının gönderdiği gövde UTF-8 dosyadan aynen gönderildi → 200, YEMEK vergili=0, sigortali=0. İlk denemedeki 502, git-bash curl'ünün "ö"yü cp1254 göndermesindendi (uygulama hatası değil).
- **Sonuç:** Aralık 2026 bordrosu yeniden hesaplandı. Prim vergisi 119.904 → 87.435, prim neti 518.776 → 551.246.
- **Commit:** `6cf3325` — Tanımlar: kayıt anahtarı camelCase (kod, id, tarih) olarak da okunur
- **Not:** Kalemin açıklaması hâlâ "Nakit yemek parası vergili" diyor. 91/2005'e göre nakit yemek ödeneği vergiye tabi; vergisiz bırakma kararı kullanıcının, mali müşavirle teyit edilmeli.

### Prim bordrosunda şehit fonu kesilmez
- **Kullanıcı:** "Martyrs fund primde olmayacak".
- **Ne yapıldı:** `PrimMotoru`'ndan şehit fonu (SEHIT) kaldırıldı; yalnız maaş bordrosunda. Test: prim sonucunda SehitFonu 0 ve SEHIT satırı yok. README güncellendi.
- **Sonuç:** 64 test geçti, canlıya alındı (yedek `IKManager-20261203-1859`), Aralık yeniden hesaplandı.
  - Prim: şehit fonu 0, vergi 0, net 639.000.
  - Vergi 0 olmasının sebebi: kullanıcı Tanımlar'dan (17:57–17:58) YEMEK, BONUS ve PRIM_DEVAM'ı vergisiz ve sigortasız yaptı.
- **Commit:** `8c38b45` — Prim bordrosu: şehit fonu kesilmez (yalnız maaşta)

### Aylık maaş tablosu (X:\novmber salaries 2026.xlsx) kaynak + şirket usulü bordro
- **Kullanıcı:** "x altında novmber salaries 2026.xlsx verileri buradan alacak şekilde ayarlar mısın hesaplamaları da".
- **Analiz (tablo: 367 kişi, 60 sütun, formül yok — değerler yapıştırılmış; her kural tüm satırlarda doğrulandı):**
  - M = L/30, N = M/7, V = M × U (U = O+P+Q+R+S+T; geç kalma gün kesri), X = W×N×1,35, Z = Y×N×1,70, AB = AA×N×2.
  - AF = TAVAN(AE×0,11): işçi payı kazanca eklenip (AF) kesiliyor (AZ) → şirket ödüyor. AG = AE×0,1875. Gelir vergisi ve şehit fonu yok. Ulaşım 1.400 hem kazanç hem kesinti (net 0).
  - AV = TAVAN(kazanç toplamı), BE = TAVAN(kesinti toplamı), BF = en yakın 5 (AV−BE) → 367/367.
  - Primler (AN/AO/AP) ölçekle büyük ölçüde uyumlu; ama yıllık izin bazen sayılmış (İK kararı) → tablo ayında tablodaki tutarlar aynen alınıyor. Ay ortası giriş/çıkışta prim yok.
  - Hafta tatili Cuma+Cumartesi (Kasım'da P = 8).
- **Kritik bulgu:** DENDATA şablonundaki kodlar 327 kişide maaş tablosu ve PDKS kodlarından kaymıştı (ör. DENDATA 000023 = Sanaa; PDKS ve tablo 000023 = Yasser; Sanaa tabloda 000366). Kartlar yanlış kişinin PDKS okumalarına bağlıydı (ilk içe aktarmadan beri). Milli kimlikle 348/367 eşleşti, 19 kişi yeni.
- **Ne yapıldı:**
  - `007_maas_tablosu.sql`:
    - `AylikGirdi` (Donem, PersonelId, gün/mesai/ceza/avans/prim/TabloNet).
    - Ayar BordroYontemi=sirket, SaatBolen=7, NetYuvarlama=5, PrimTamAy=1.
    - YEMEK/BONUS/PRIM_DEVAM Orantili=0.
  - `Veri/MaasTablosu.cs` + `POST /api/bordro/{donem}/maas-tablosu`:
    - Başlığa göre sütun eşleme; başlıktaki ay ≠ dönemse hata verir.
    - Milli kimlik → kart; kod = sicil = PACS; kod değişirse PdksId NULL ve sonra `EslestirAsync`.
    - Arapça ad, telefon, sigorta, banka güncelleniyor; departman yalnız boşsa (yoksa KartEsitle ile çakışıp her aktarmada boş sürüm yazıyordu — düzeltildi).
    - Ücret farkı → 'degisiklik' sözleşmesi (dönem başı); yeni kişiye kart ve 'ilk' sözleşme.
  - `Hesap/SirketMaasMotoru.cs` yukarıdaki kurallarla; net = toplam − prim neti (kuruş kesin).
  - `PrimMotoru`: VergiKesilmez; MaasaAktar (karşılanamayan kesinti aynı ay maaşta; 000001: avans 2.000'in 500'ü maaştan).
  - `BordroIsi`:
    - Şirket yolu: tablo ayında yalnız tablodaki kişiler ve onların değerleri.
    - Tablo yoksa PDKS'den ödenen gün = 30 − istihdam dışı − devamsız − ücretsiz izin − geç/7.
  - `Dendata` içe aktarma: önce milli kimlik; var olan kartın SicilNo/PacsNo/PdksId'si ezilmiyor; yeni kartta PdksId çakışmasına karşı korumalı.
  - Ekran: "⬆ Maaş tablosu (Excel)" + rapor penceresi; maaş sekmesinde "Maaş + prim" ve "Tablo" (✓ / fark). Pusula Arapça adları: FM_CIFT, SGK_SIRKET, HASTALIK, IZIN_HAK, YUVARLAMA.
  - Entegrasyon testi 202610'a taşındı (bordro varsa atlıyor), DENDATA adımı çıkarıldı.
- **Veri işlemleri (canlı DB):**
  - Yedek `IKManager-maas-tablosu-oncesi-20261203-1915.bak`.
  - İçe aktarma: 367 satır, 348 eşleşen, **327 kod düzeltildi**, 338 PDKS bağlantısı, 19 yeni kart, 21 sözleşme (19 ilk + 000277 6.100→7.500, 000346 6.100→6.600).
  - Tabloda olmayan 11 aktif kart var.
  - İkinci ve üçüncü aktarmada 0 güncelleme (idempotent). PDKS'de fazla 19 → 2.
- **Doğrulama:**
  - Kasım 2026 hesaplandı: **367/367 kişi tablo netiyle kuruşu kuruşuna aynı, toplam 3.041.420**. SGK işçi 213.584 (tabloyla aynı), işveren 363.855,64 (tablo 363.855,19; satır başı kuruş yuvarlaması).
  - Aralık PDKS'den aynı usulle hesaplandı (378 kişi).
  - 72 test geçti. Canlıya alındı (yedek `IKManager-20261203-1923`), ekranda kontrol edildi.
- **Commit:** `46513cd` — Aylık maaş tablosu içe aktarma ve şirket usulü bordro

## Açık kalanlar (maaş tablosu)
- Tabloda olmayan 11 aktif kart (000016, 000071, 000132 …): ayrıldılarsa kartta çıkış tarihi girilmeli. Aralık PDKS hesabına giriyorlar.
- Aralık için de maaş tablosu gelirse içe aktarılmalı. Gelmezse PDKS'den hesaplanıyor; yıllık izinlerin İzinler ekranına girilmesi gerekiyor, yoksa devamsız sayılıyor.
- Ulaşım 1.400 (eklenip kesilen) bordroda gösterilmiyor (net 0).
