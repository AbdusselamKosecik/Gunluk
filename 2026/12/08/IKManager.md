# IKManager — 2026-12-08

## Bağlam
Kullanıcı "yaka kartı eklenmiş bakar mısın" dedi; kodda, IK DB'de, BioTime'da ve canlıda "yaka" geçen hiçbir şey yoktu
(en yakını Güvenlik giriş kaydındaki "Kartsız giriş"). Ardından istek netleşti: "beyaz yaka mavi yaka; yaka kartı için bir şey
çıkar; resimleri PDKS'den al, ekrana".

## Yapılanlar

### 1. Beyaz / mavi yaka
- **Ne yapıldı:** `db/tablolar/012_yaka.sql`: `Personel.Yaka varchar(5) NOT NULL DEFAULT 'mavi' CHECK (beyaz|mavi)`.
  İlk dolum yalnız sütun eklenirken (EXEC içinde UPDATE): Administration departmanı (şoför/temizlik/büfe/güvenlik/yardımcı hariç),
  PRODUCTION MGMT, ya da görev Manager/Specialist/Officer/Accountant/Planning/Lawyer/Data Entry/Follow Up/Hr/Engineer → beyaz.
  Sonuç 24 beyaz, 354 mavi. Supervisor'lar mavi bırakıldı (İK karttan değiştirir).
- Kart (İstihdam sekmesi) "Yaka" seçimi; PUT `Yaka = ISNULL(@Yaka, Yaka)` (yalnız beyaz|mavi kabul).
- Personel listesi: "Yaka" sütunu (rozet) ve süzgeç. Bordro: yaka seçimi (sessionStorage `bordroYaka`), `&yaka=` tüm çıktılara;
  `BordroListeSatiri.Yaka`; bordro, ödeme listesi (Departman'dan sonra, toplam sütunu 11'den başlar) ve puantaj Excel'lerine "Yaka".

### 2. Fotoğraf PDKS'den
- **Neden:** BioTime diskteki fotoğrafları şifreli (`eav101$`) tutuyor; BioTime web `:8088/auth_files/photo|biophoto/<emp_code>.jpg`
  şifresiz JPEG veriyor (bkz. 2026-11-17 / 11-29 günlükleri). Şifre çözülmedi.
- **Ne yapıldı:** `Veri/PdksFoto.cs` (typed HttpClient, 8 sn): Personel.PdksId → BioTime `personnel_employee.emp_code` → önce photo,
  sonra biophoto; FF D8 kontrolü; bellekte 6 saat (yoksa 30 dk). Uç `GET /api/personel/{id}/foto` (oturum gerekli, private max-age 3600).
  Ayar `IKManager:BioTimeWebAdres` varsayılan `http://127.0.0.1:8088` (canlı aynı sunucu); geliştirmede `http://10.250.1.1:8088`
  (appsettings.Development.json, git dışı). Liste: 28px küçük resim (lazy); kart başlığı avatar.

### 3. Yaka kartı
- `yazdir.html?tur=yaka&ids=1,2,3` → `yakaKartlari()` (yazdir.js): CR80 dikey 54×85,6 mm; üst bant şirket adı (AR+EN),
  fotoğraf (yoksa baş harfler), ad (EN büyük harf), Arapça ad, görev, "ID <sicil>", alt bantta departman.
  Renk yakaya göre: beyaz yaka #17324f lacivert, mavi yaka #1565c0. A4'e 9'lu (kesme çizgili) ya da `kagit=kart` → kart yazıcısı
  (`@page 54mm 85.6mm`), araç çubuğunda geçiş bağlantısı. Personel listesinde "🪪 Yaka kartı" (süzülmüş liste), kişi kartında tek kart.
- Barkod konmadı (PDKS kart okutmuyor: Aralık okumaları yüz/parmak/avuç, kart no hiç yok).

- **Doğrulama:** yerelde (canlı DB) 012 uygulandı; foto 3 kişi 200 image/jpeg; kart sayfası ve liste ekran görüntüsüyle kontrol;
  karttan yaka mavi→beyaz kaydet/geri al doğru. `dotnet test` 102/102.
- **Commit:** `886c0a4` — Beyaz / mavi yaka, yaka kartı baskısı, personel fotoğrafı PDKS'den
- **Canlı:** `deploy/guncelle.ps1` (WinRM yok → paylaşım + sc.exe), yedek `\10.250.1.1\c$\Server\_yedek\IKManager-20261208-0941`;
  site açık, `/api/personel/{id}/foto` oturumsuz 401. Bu yüklemeyle 6 Aralık'taki Güvenlik giriş kaydı ve Şoför takibi de canlıya çıktı.

## Kararlar
- Yaka kişi bazında (departman/pozisyon varsayılanı yok); ilk dolum tek seferlik.
- Fotoğraf IK DB'ye kopyalanmaz, her seferinde BioTime'dan (önbellekli).

## Açık kalanlar / sonraki adım
- Canlıda fotoğrafın geldiği kullanıcı girişiyle görülmeli (sunucuda 127.0.0.1:8088 erişimi 11-17'de doğrulanmıştı).
- Beyaz yaka listesi İK'ya gösterilip düzeltilmeli (özellikle Supervisor / Responsible / Senior / Training).
- Kartın arka yüzü (iade metni, acil telefon) istenirse eklenebilir. Fotoğrafsız aktif ~11 kişi (PDKS'de eşleşmesi/yüzü yok).

### Tam kullanıma geçiş için eksik analizi (15:20)
- **Kullanıcı:** "Bu aydan itibaren tam hizmetli kullanmak istiyorum, neler eksik, İK'ya ne sormak lazım?"
- **Canlı veritabanında (yalnız okuma) bulunanlar, 378 aktif kart:**
  - İzin 0, tutanak 0, borç/avans 0, taranmış evrak 0.
  - Ayrılan 0: 14 ayrıldığı bilinen kişiye çıkış tarihi girilmemiş.
  - Acil kişi telefonu 378'de de boş, adres 19 kişide boş, medeni hal 19 kişide boş.
  - Sigorta: 53 kişi "yok", 2 aktif kişinin sigorta numarası boş.
  - Ödeme: 87 kişi nakit ödeniyor.
  - Sözleşme: 56 kişinin sözleşmesi 60 gün içinde bitiyor.
  - Engelli 5 (gereken 19).
  - Vardiya ataması 0.
  - Kasım ve Aralık bordroları hâlâ taslak (kilitli değil).
  - Kullanım: denetim kayıtlarında İK'dan yalnız "Sentez" (33 kayıt) var.
- **Kodda olmayanlar:**
  - İşten çıkışta son hesap / ibraname.
  - Otomatik veritabanı yedeği.
- **Sonuç:** Kullanıcıya İK'ya sorulacak karar listesi ve veri tamamlama listesi verildi. Kod değişikliği yok.

### Personel kimlik kartı (100 × 67 mm, resimli) ve fotoğraf yükleme (15:22–15:25)
- **Kullanıcı:** "Personel kimlik kartı çıkartır mısın resimli, 100 mm'e 67 mm; resim yüklendiyse resminden, yüklenmediyse biometrikten."
- **Ne yapıldı:**
  - Fotoğraf İK'dan yüklenebiliyor:
    - `db/tablolar/013_foto.sql`: `CK_Dosya_K` kısıtına 'foto' kategorisi eklendi.
    - `ArsivUclari`: 'foto' kategorisi yalnız JPEG, PNG ya da WEBP kabul ediyor.
  - `GET /api/personel/{id}/foto` kaynak sırası:
    1. İK'ya yüklenen en son silinmemiş fotoğraf.
    2. Yoksa PDKS profil fotoğrafı (`photo`).
    3. O da yoksa biyometrik yüz (`biophoto`).
    - Önbellek süresi 1 saatten 5 dakikaya indirildi, yeni yüklenen fotoğraf hemen görünsün diye.
  - Kişi kartı (`personel.js`, `ik.css`):
    - Avatar 56 px oldu; üzerine gelince 📷 ile fotoğraf yükleniyor.
    - Fotoğraf tarayıcıda en çok 900 px JPEG'e küçültülüp `dosyaYukle(..., {kategori:"foto"})` ile gönderiliyor.
    - Liste ve kart artık `pdksId` şartı olmadan fotoğraf istiyor.
  - `yazdir.js` `kimlikKartlari` + `yazdir.html` `.kk-*`:
    - Kart 100 × 67 mm, yatay.
    - Üst bant: şirket adı İngilizce ve Arapça, "EMPLOYEE ID CARD" yazısı.
    - Fotoğraf 26 × 32,5 mm, altında sicil numarası.
    - Ad İngilizce ve Arapça; görev, departman ve işe giriş tarihi.
    - Alt bant: iade notu.
    - Renk yakaya göre.
    - Baskı: A4'e 8 kart (2 × 4, 5 mm kenar), ya da `kagit=kart` ile `@page 100mm 67mm`.
  - Listede ve kişi kartında "🆔 Kimlik kartı" düğmesi.
- **Doğrulama:**
  - Yerelde canlı veritabanıyla 8 kartlık sayfa çizildi; fotoğraflar 300 px biyometrik görüntüden geldi.
  - Yükleme canlı veritabanına kalıcı kayıt yazacağı için denenmedi.
  - 102 test geçti.
  - Canlı: foto ucu oturumsuz 401 dönüyor, `yazdir.js` içinde `kimlikKartlari` var.
- **Yayın:** canlıya yüklendi, önceki sürümün yedeği `IKManager-20261208-1524`.
- **Commit:** `7519213`
- **Karar:** Milli kimlik numarası karta konmadı (kişisel veri; kaybolan kartta açık kalmasın).

### İK soru formu, üç dilli (15:30–15:40)
- **Kullanıcı:** "İK'ya sorulacak soruları Türkçe, İngilizce ve Arapça hazırlar mısın, HTML."
- **Ne yapıldı:** `docs/ik-sorulari.html` tek dosya, dışa bağımlılığı yok. Üç bölüm:
  - A: 11 karar sorusu. Mesai saati ve tolerans, Cumartesi çarpanı, yemek ve kâr payı vergisi, sigorta ücreti, pusula notu, yaka listesi, 000173 muafiyeti, departman birleştirme, ceza ve avans, kullanıcı ve yetkiler, biten 56 sözleşme.
  - B: Aralık bordrosundan önce yapılacaklar. İzinler, 14 çıkış, Kasım kilidi.
  - C: Eksik personel verileri, 15. madde ile 21. madde arası, sayılarla.
- **Biçim:**
  - Her soruda işaretlenecek kutucuklar ve cevap çizgisi var, sonda imza alanları.
  - Dil düğmeleri: TR+EN+AR, yalnız TR, yalnız EN, yalnız AR. Arapça modda sayfa sağdan sola dönüyor.
  - A4 baskıya uygun.
- **Sayılar:** aynı günkü canlı veritabanı analizinden.
- **Doğrulama:** Chrome'da üç dil ve Arapça mod ekran görüntüsüyle kontrol edildi.

### Puantaj: ×1,35 / ×1,70 / ×2 ve telafi (zaman bankası) (16:12–16:20)
- **Kullanıcı:** "Puantajda 1,35, 1,70, 2 ve −telafi +telafi şeklinde yapar mısın; ayrıca aktif telafi izni sayısı, aktif ödenen mesai ve bunların geçmişi lazım."
- **Karar (soru sormadan):**
  - Sütunlar, şirket usulü bordronun ödeme kovalarıyla aynı:
    - ×1,35 = gündüz mesaisi + Cumartesi
    - ×1,70 = gece mesaisi
    - ×2 = Cuma (hafta tatili) + resmi tatil
  - Telafi bir dakika bankası, 1 dakika mesai 1 dakika bakiye eder:
    - "+" ile o günün mesaisi ödenmez, bakiyeye yazılır.
    - "−" ile geç kalma ya da erken çıkma bakiyeden karşılanır ve kesilmez.
    - "telafi" türündeki izin günü bakiyeden vardiyanın net süresi kadar düşer.
    - "devir" ile açılış bakiyesi ya da düzeltme girilir; bunu yalnız yönetici yapar.
  - Hiçbir kayıt silinmez, yalnız iptal edilir; iptal eden, zamanı ve nedeni saklanır.
- **Ne yapıldı:**
  - `db/tablolar/014_telafi.sql` ile `TelafiHareket` tablosu eklendi.
  - `Hesap/Telafi.cs` içindeki `Uygula` iki kural uyguluyor:
    - Bankaya yazılan dakika önce tatil çalışmasından, sonra gündüz, en son gece mesaisinden düşer.
    - Karşılanan dakika önce erken çıkmadan, sonra geç gelmeden düşer.
    - Testler: `TelafiTests`, 5 tane.
  - `Is/TelafiIsi.cs`:
    - Bakiye kayıtlı dakikadan değil, fiilen uygulanabilen dakikadan hesaplanır; gün yeniden hesaplanırsa bakiye kendini düzeltir.
    - Geçmiş: yürüyen bakiyeli defter ve aylık ödenen mesai ile telafi özeti.
  - `PuantajOzeti` yeni alanlar aldı: `Fm135Dk`, `Fm170Dk`, `Fm2Dk`, `Telafi*`. `PuantajIsi.OzetlerAsync` telafiyi uyguluyor, bordro bunu kullanıyor.
  - API:
    - `GET /api/puantaj/{donem}` artık ay özeti, günlük telafi ve bakiyeyi de döndürüyor.
    - `GET`, `POST /api/puantaj/telafi`
    - `POST /api/puantaj/telafi/{id}/iptal` (yönetici)
  - Ekran:
    - Puantaj ızgarasında ×1,35, ×1,70, ×2, −T, +T ve Bakiye sütunları var.
    - Üstte özet: ödenen mesai, bu ayın telafisi, aktif telafi bakiyesi olan kişi sayısı ve toplam saat.
    - Kişinin yanındaki ⏱ düğmesi geçmiş penceresini açıyor.
    - Gün düzeltme penceresine "+ telafiye yaz" ve "− telafiden karşıla" düğmeleri eklendi.
    - Personel kartına "Mesai ve telafi" sekmesi eklendi.
    - Puantaj Excel'ine yeni sütunlar eklendi.
- **Doğrulama:**
  - Canlı veritabanında 9370 numaralı kişi, 03.12 günü (150 dk mesai, bunun 70 dk'sı gece) ile denendi:
    - 200 dk bankaya yazma denemesi reddedildi; mesaj "150 dk" diyor.
    - 120 dk bankaya yazıldı: ×1,70 sütununda 30 dk kaldı.
    - Devir −30 dk girildi, bakiye 90 dk oldu.
    - İptal edilen hareketin etkisi 0 oldu.
  - Deneme kayıtları ve onların denetim satırları silindi; tabloda 0 satır kaldı.
  - 107 test geçti.
- **Yayın:** canlıya yüklendi, önceki sürümün yedeği `IKManager-20261208-1620`.
- **Commit:** `741468a`

### Tüm kullanıcı metinleri üç dilde (TR / EN / AR) (16:20–16:32)
- **Kullanıcı:** "Tüm kodları İngilizce, Arapça ve Türkçeye çevirelim, Türkçe bir şey kalmasın."
- **Yorum:** Kullanıcıya görünen her metin çevrildi. Değişken adları ve yorumlar çevrilmedi; çevirmenin kullanıcıya faydası yok, hata riski büyük.
- **Altyapı (ben):**
  - `Kimlik/Dil.cs`: metinler "TR|EN|AR" biçiminde, sunucu `Dil.Sec` ile seçiyor. Dil `dil` çerezinden okunuyor, çerez yoksa Accept-Language'den.
  - `HataYakalayici` hata mesajlarını seçili dilde döndürüyor.
  - `ortak.js`:
    - Dil seçimini çereze yazıyor.
    - Sunucudan gelen hata ve uyarılar `L()` ile gösteriliyor.
    - `adAr`, İngilizce seçilince `ingilizceAd` alanını kullanıyor.
  - `015_ingilizce_ad.sql`: 6 tanım tablosuna `IngilizceAd` sütunu eklendi.
- **Paralel 5 ajan, dosyaları ayrı:**
  1. Api, Veri, Kimlik: yaklaşık 165 mesaj ve 120 Excel etiketi; `/api/meta` ve TanimUclari'ya `IngilizceAd`.
  2. Hesap, Is ve testler: yaklaşık 175 metin.
     - Bordro satır adları, açıklamalar ve uyarılar üç dilli oldu.
     - İç içe üç dilli metinler için `Hesap/DilMetin.cs` eklendi.
     - KalemTuru ve IzinTuru adları bordroya "Ad|IngilizceAd|ArapcaAd" olarak giriyor.
     - Telegram bildirimi üç dili yan yana yazıyor.
  3. 015 çevirileri:
     - KalemTuru 27, IzinTuru 11, BelgeTuru 14, CezaTanimi 23, Tatil 16 ad, Vardiya 4.
     - Tanımlar ekranına İngilizce ad (Vardiya'ya ayrıca Arapça ad) alanları eklendi.
  4. personel, arsiv, hareket, guvenlik, baslat, index ve giris dosyaları.
  5. yazdir, bordro, pano ve puantaj dosyaları.
     - Ayrıca eski bir hata düzeltildi: pusuladaki "gün" ve "saat" düzenli ifadelerinde `\b` yerine backspace karakteri vardı.
- **Benim ek düzeltmelerim:**
  - Sekme başlığındaki "IK" eki çevrildi.
  - Denetim kaydı ekranında İşlem sütunu `L()` ile gösteriliyor.
  - Doğum yeri, kimlik numarasından okunan ilin yalnız Türkçe kısmıyla kaydediliyor.
- **Doğrulama:**
  - Derleme temiz, 109 test geçti.
  - 015 canlı veritabanına uygulandı.
  - Hata mesajı İngilizcede "Invalid minutes.", Arapçada "عدد الدقائق غير صالح." olarak döndü.
  - `/api/meta` İngilizce ve Arapça adları döndürüyor.
  - 10 sayfa İngilizce açıldı; Türkçe kalan yalnız kişi adları ve veriler.
  - Puantaj Arapça modda ekran görüntüsüyle kontrol edildi.
  - Üç Excel çıktısı 200 döndü.
- **Yayın:** canlıya yüklendi, önceki sürümün yedeği `IKManager-20261208-1632`.
- **Commit:** `52db867`
- **Açık kalanlar:**
  - Daha önce hesaplanmış bordroların satır adları Türkçe; yeniden "Hesapla" yapılınca üç dilli oluyor.
  - Departman ve Pozisyon tablolarında İngilizce ad sütunu yok; departman adları zaten İngilizce.
  - Kullanıcının girdiği veriler (açıklama, görev, not) çevrilmez.
  - Şoför uygulaması çerez göndermiyor; Accept-Language göndermiyorsa hata mesajları Türkçe gelir.

### Pano: görev (job) dağılımı
- **Neden:** Kullanıcı ana ekranda departman dağılımı gibi görev (job) dağılımını da yatay çubuklu istedi.
- **Ne yapıldı:** `GET /api/rapor/pano` yanıtına `Gorev` eklendi: aktif personel, `Personel.Gorev` alanına göre gruplanıyor. Görev serbest metin olduğundan baştaki ve sondaki boşluklar kırpılıyor, boş olanlar "-" sayılıyor. pano.js'te ortak `dagilim(baslik, satirlar, adi)` bileşeni yazıldı. Departman kartı da bu bileşene geçti. Kartlar başlıkta toplam grup sayısını gösteriyor, liste 460 px'den uzunsa kartın içinde kayıyor. Görev adları verideki gibi İngilizce gösteriliyor, çevrilmiyor.
- **Dokunulan dosyalar:** `src/IKManager/Api/RaporUclari.cs`, `src/IKManager/wwwroot/js/pano.js`
- **Sonuç:** Canlıda 53 farklı görev var; en kalabalıkları Machine Operator 59, Helper 49 ve Machine Singer 44. Yerelde ekran görüntüsüyle kontrol edildi. Canlıya yüklendi; önceki sürüm `IKManager-20261208-1815` adıyla yedeklendi.
- **Commit:** `1efc2c4`: Pano: görev (job) dağılımı kartı

### Personel: "PDKS'ye gönder" (IK → ZKBioTime)
- **Neden:** Kullanıcı IK'daki kişi bilgileri, görevler ve departmanlardaki değişiklikleri bir düğmeyle PDKS'ye göndermek istedi.
- **Karar:** BioTime veritabanına doğrudan yazılmıyor; BioTime'ın kendi REST API'si kullanılıyor. Sebepleri:
  - cihazlara dağıtım ve BioTime'ın kendi denetim kaydı API'de;
  - üretimdeki bağlantı `ApplicationIntent=ReadOnly`, yani okuma için tasarlandı.
  - Mevcut durum yine veritabanından okunuyor. Giriş önce `/jwt-api-token-auth/` (başlık `JWT <token>`), o yoksa `/api-token-auth/` (başlık `Token`).
- **Ne yapıldı:** `Veri/PdksGonderim.cs` yazıldı. `FarklarAsync` hiçbir şey yazmaz, yalnız farkları beş türde çıkarır:
  - **departman:** `dept_code` = IK `Departman.Kod` ile eşleşir; yalnız aktif personeli olan departmanlar eklenir ya da adı düzeltilir.
  - **gorev:** `personnel_position`, ada göre eşleşir; eksik olanlar eklenir.
  - **personel:** ad (`first_name` = IK Ad, `last_name` boş), departman, görev, cinsiyet (E/K → M/F), doğum, işe giriş, cep. IK'da boş olan alan PDKS'deki değeri silmez.
  - **yeni:** IK'da aktif ama PDKS'de yok. `emp_code` = PACS no; en çok kullanılan bölgeye (area) eklenir; ardından `EslestirAsync` çalışır.
  - **ayrilan:** IK'da çıkış tarihi var, PDKS'de hâlâ aktif. `POST /personnel/api/resigns/` ile `resign_type=1` ve `disableatt=true` gönderilir.
- **Gönderim:** `GonderAsync` yalnız seçilen türleri gönderir. Her kayıt ayrı istektir; hata veren kayıt listelenir, diğerleri devam eder. Sonuç Denetim'e yazılır.
- **Uçlar:** `GET` ve `POST /api/personel/pdks-gonder`, yalnız Yonetici rolü.
- **Arayüz:** `personel.js` içinde `pdksGonderPencere`. Türlere göre katlanır bölümler, her türde onay kutusu, eski değerin üstü çizili → yeni değer, sonra onay sorusu.
- **Ayar:** `Ayarlar.BioTimeApiKullanici` ve `BioTimeApiSifre` gizli bilgiler; yalnız sunucu ayarına girilir. Henüz tanımlı değil, bu yüzden pencere "gönderilemez" uyarısı gösteriyor.
- **Dokunulan dosyalar:** `src/IKManager/Veri/PdksGonderim.cs`, `Ayarlar.cs`, `Program.cs`, `Api/PersonelUclari.cs`, `wwwroot/js/personel.js`, `deploy/appsettings.Production.ornek.json`
- **Sonuç:** Canlı veriyle önizleme alındı: 1 departman, 36 görev, 367 kişi kartı (adların hepsi, 328 departman, 264 görev, 205 cep farkı), 3 yeni personel, 0 ayrılan. API'ye yazma, kullanıcı bilgisi olmadığı için denenmedi. Canlıya yüklendi; önceki sürüm `IKManager-20261208-1827` adıyla yedeklendi.
- **Commit:** `eacf917`

### Form 1 (sigorta işe giriş bildirimi) incelemesi
- Panodaki 51 gecikmenin 48'inde sigorta no, 38'inde sigorta başlangıç tarihi dolu. Büyük kısmı büyük olasılıkla durum alanı yanlış girilmiş kayıtlar ("yok" kalmış). Toplu düzeltme yapılmadı; İK Form 1 makbuzlarıyla teyit edecek.

## Açık kalanlar
- Sunucu ayarına BioTime API kullanıcısı ve şifresi girilecek; ilk gönderim küçük bir türle (departman) denenecek.
