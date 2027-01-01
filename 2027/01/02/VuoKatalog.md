# VuoKatalog — 2027-01-02

## Bağlam
Vuotech için PDF ürün ve hizmet kataloğu istendi: pamuk, iplik, dokuma, örme, boyahane, yıkama, dikim, sevkiyat + TimeArt, pbxtr, VuoAI. VuoAI ya da VuoTech reposunun içine değil, ayrı klasöre yazıldı.

## Yapılanlar

### 1. 16 sayfalık A4 katalog
- **Neden:** Müşteriye gönderilecek/basılacak tek belge. 16 sayfa, dörde bölündüğü için tel dikişe uygun.
- **Referanslar:** Dribbble 27668195 (kapaktaki 8 renkli dikey şerit), 27739734 (lacivert blok, mavi bant), 27992147, 27992184; Behance 253243131 (yarım sayfa fotoğraf, iki renkli başlık, numaralı işaret). Düzen fikri alındı, görsel kopyalanmadı.
- **Ne yapıldı:** 1 kapak, 2 hakkımızda, 3 içindekiler, 4-11 aşamalar, 12 TimeArt, 13 pbxtr, 14 VuoAI, 15 nasıl çalışırız, 16 arka kapak. HTML + CSS, Chrome ile PDF (puppeteer-core). Yazı tipi Archivo (geniş kesim başlıkta).
- **Dokunulan dosyalar:** `X:\GitHub\vuo-app\VuoKatalog`: `icerik.mjs` (metin, renk, iletişim), `stil.css`, `uret.mjs`, `gorsel/`, `logo/`, `cikti/vuotech-katalog.pdf`
- **Komutlar:**
  ```bash
  npm install && npm run pdf
  ```
- **Metin kaynağı:** İplik, dokuma, örme, boyahane, dikim, TimeArt, pbxtr metinleri VuoTech sitesinden. Pamuk, yıkama, sevkiyat ve bütün "Ne kurarız" cümleleri yeni yazıldı, onay bekliyor.
- **VuoAI ekranı:** `VuoAI/web` geçici klasöre kopyalandı, `vite --mode sahte` ile örnek veri tekstile uyarlanıp çekildi. VuoAI reposuna dokunulmadı.
- **Sonuç / doğrulama:** Üretim betiği taşma ve eksik görsel denetiminden geçti; 16 sayfa PDF'ten görüntüye çevrilip gözle bakıldı; Türkçe karakterler metin olarak seçilebiliyor. 9 MB.
- **Commit:** `526aa02` — Katalog: 16 sayfa A4, pamuktan sevkiyata 8 asama, TimeArt, pbxtr ve VuoAI (yalnız yerelde, remote yok)

## Kararlar
- Uydurma rakam, müşteri adı ve referans konmadı.
- VuoAI'da belgeden cevap ve programlara bağlanma "geliştirmesi sürenler" diye ayrıldı; çalışan özellik gibi yazılmadı.
- Fotoğraflar Pexels lisanslı, numaraları README'de.

## Açık kalanlar / sonraki adım
- GitHub deposu açılacak (remote yok, push edilemedi).
- Adres: `icerik.mjs` içindeki `iletisim.adres` (telefon, WhatsApp ve e-posta girildi).
- Metin onayı. Matbaaya gidecekse taşma payı ve CMYK.

---

## İkinci tur: referanslar ve iletişim

### 2. 20 sayfaya çıkarıldı
- **Neden:** Kullanıcı referans listesini, telefonu (+90 551 231 83 67, WhatsApp aynı) ve info@vuotech.com adresini verdi.
- **Ne yapıldı:** 15 diğer çözümler (planlama, verimlilik, parça işçilik, kalite, satın alma, depo, pazaryeri, B2B, finans), 16-17 referanslar, 19 doldurulabilir not sayfası. Dokuma, yıkama, dikim, sevkiyat ve TimeArt sayfalarına "Birlikte çalıştığımız" satırı. Arka kapağa ve 19. sayfaya WhatsApp karekodu (`qrcode-generator`). Sayfa sayısı dörde bölünsün diye 20.
- **Referanslar:** MFG Giyim, Mito Tekstil, Modasima (Pierre Cardin), Modfex (Mısır), Lacarino, Viola Ofis, Bluefun, Nurhas Tekstil, Arifoğlu. **Çalıştıklarımız:** Arık Bey (Adidas entegrasyonu), Saide, Doğruol, Derby, MAN (bant planlaması).
- **Dokunulan dosyalar:** `icerik.mjs`, `uret.mjs`, `stil.css`, `README.md`, `cikti/vuotech-katalog.pdf`
- **Sonuç / doğrulama:** Taşma denetimi geçti; karekod PDF'ten okutuldu, `wa.me/905512318367` çıktı.
- **Commit:** `c9ee7b8` (yalnız yerelde, remote yok)
- **Karar:** Firma logoları konmadı, adlar yazıyla; logo ve ad kullanımı için firmalardan izin alınmalı. Modfex'teki "yapay zekâ" işi VuoAI müşterisi diye yazılmadı.

### 3. Müşteriye sorular
- **Neden:** Kullanıcı "yanlış sevkiyat var mı, üretim ile depo doğruluyor mu, gerçek fire ile kâğıttaki yakın mı, en eski ürün kaç günlük, devir hızı ne" gibi sorular istedi.
- **Ne yapıldı:** Bu beş soru 3. sayfada. 19. sayfa üretim, depo, sevkiyat, fire ve maliyet başlıklarında 14 doldurulabilir soruya çıktı.
- **Dokunulan dosyalar:** `icerik.mjs` (`sorular`, `notSorulari`), `uret.mjs`, `stil.css`, `cikti/vuotech-katalog.pdf`
- **Sonuç / doğrulama:** Taşma denetimi geçti, sayfalara gözle bakıldı.
- **Commit:** `71e80c0` (yalnız yerelde, remote yok)

---

## Üçüncü tur: broşürler, VuoSee, kapasite planlama

### 4. TimeArt, pbxtr ve VuoAI broşürleri
- **Neden:** Kullanıcı her ürün için katalogla aynı görünümde ayrı PDF istedi.
- **Ne yapıldı:** 8'er sayfalık üç broşür. Ortak PDF üretimi, karekod ve denetim `ortak.mjs`'e taşındı; ana katalog da onu kullanıyor. TimeArt ve VuoAI ekranları geçici yerel kopyadan, sahte veriyle çekildi; pbxtr panelleri pbxtr.com'dan. Canlı sistemlere kayıt açılmadı.
- **Dokunulan dosyalar:** `brosur-icerik.mjs`, `brosur.mjs`, `brosur.css`, `ortak.mjs`, `gorsel/urun/`, `cikti/{timeart,pbxtr,vuoai}.pdf`
- **Commit:** `4424191` (yalnız yerelde, remote yok)

### 5. Ana katalog 24 sayfa
- **Neden:** Kullanıcı see.vuotech.com'u "fabrikanızı tek yerden izleyin" fikriyle istedi, referanslara yeni işler ekledi.
- **Ne yapıldı:** 12-13 VuoSee, 14 kapasite planlama, 15 barkodlu parça işçilik. Kapakta dördüncü ürün. Yeni referans işleri: MFG parça işçilik ve kapasite planlama; Mito yıkama, sevkiyat ve kapasite planlama; Modasima yapay zekâ; Modfex kapasite planlama.
- **VuoSee ekranı:** `vuosee:latest` imajı geçici PostgreSQL ile yerelde açıldı (`APP_DB_PASSWORD` en az 16 karakter, `COOKIE_SECURE=off`), `vuosee ornek` ile örnek firma kuruldu, çekimden sonra kapsayıcılar silindi.
- **Komutlar:**
  ```bash
  npm run pdf
  npm run brosur
  ```
- **Sonuç / doğrulama:** Dört PDF'te taşma denetimi geçti, karekodlar PDF'ten okutuldu, yeni sayfalara ve broşürlere gözle bakıldı.
- **Commit:** `4424191` (yalnız yerelde, remote yok)

### Kararlar
- Kapasite sayfasının özellikleri yıkama planlama işinin günlük kayıtlarından yazıldı; grafik verisi uydurma ve sayfada "örnektir" yazıyor.
- VuoAI broşüründe çalışan, geliştirilen ve planlanan ayrı sütunlarda. Fiyat konmadı.
- TimeArt'ta 9 ülke "teyit gerekli" diye ayrıldı.

### Açık kalanlar
- GitHub deposu hâlâ yok: katalog yalnız bu diskte.
- Teyit: MAN "fabrika bant planlaması" ve Adidas entegrasyonunun Arık Bey işi olduğu.
- Firma adları için izin; yeni sayfaların metin onayı.

### 6. Tasarım denetimi bulguları
- **Neden:** Otomatik tasarım denetimi kontrast, iç boşluk ve küçük yazı uyarısı verdi.
- **Ne yapıldı:** Dört PDF'te her yazının kontrastı ve puntosu ölçüldü. Tek gerçek kusur 12. sayfadaki see.vuotech.com bağlantısıydı (4,39; sınır 4,5), rengi koyulaştırıldı. İç boşluk, küçük yazı ve Space Grotesk uyarıları yanlış alarm; istisnalar `.impeccable/config.json` içinde.
- **Sonuç:** Kontrast sınırının altında yazı kalmadı, en küçük yazı 8,6 punto.
- **Commit:** `f1e7a96` (yalnız yerelde, remote yok)

### 7. VuoAI durum sayfası
- **Neden:** Kullanıcı "Geliştiriliyor" maddelerinin "Çalışıyor"a alınmasını, hazır cevaplar ile ucuz modele yönlendirmenin "Planlanan"da kalmasını, program bağlantılarının özel geliştirme olarak yazılmasını istedi.
- **Ne yapıldı:** Broşür 7. sayfa: Çalışıyor (10 madde), Planlanan (2), Özel geliştirme ("Firmanızın kullandığı uygulamalarla anlık iletişim katmanları"). Ana katalog 18. sayfadaki alt satır da buna uyduruldu.
- **Not:** Taşınan beş işin kodu VuoAI'da var ama Sprint 4 kapanmadı. `VuoAI/docs/olcum-guvenlik.md`: isim %92,9, adres %90,7, saldırı tespiti %87,7 (hedef %90, kaldı). Dağıtmadan önce sprintin kapanması beklenmeli.
- **Dokunulan dosyalar:** `brosur-icerik.mjs`, `brosur.css`, `icerik.mjs`, `cikti/vuoai.pdf`, `cikti/vuotech-katalog.pdf`
- **Commit:** `3fb575d` (yalnız yerelde, remote yok)

### 8. İçindekiler görselleri
- **Neden:** 3. sayfada sekiz satır düz renkti, kullanıcı resim istedi.
- **Ne yapıldı:** VuoSee (ekrandan boyahane kırpması), kapasite, parça işçilik, TimeArt, pbxtr, VuoAI, diğer çözümler ve referanslara görsel. Satırlar `uret.mjs` içinde tek listeden üretiliyor; yeni Pexels numaraları README'de.
- **Sonuç / doğrulama:** Taşma denetimi geçti, sayfaya gözle bakıldı.
- **Commit:** `4c4726f` (yalnız yerelde, remote yok)
- **Karar:** Kullanıcı VuoAI broşürünü mevcut haliyle satışta kullanacak; eksikler Sprint 4'te kapatılacak.

### 9. E-posta sürümleri
- **Neden:** Ana katalog 13,3 MB'tı, kullanıcı görünür kayıp olmadan e-postayla göndermek istedi.
- **Ne yapıldı:** `posta.py`: fotoğraflar 170 dpi, JPEG 82; iki büyük 3D ekran 240 dpi, JPEG 90; yazı, çizim ve diğer ekranlar kayıpsız. Çıktı `cikti/eposta/`. Baskı için asıllar `cikti/` içinde değişmedi.
- **Komut:** `python posta.py`
- **Sonuç / doğrulama:** Katalog 13,3 → 5,4 MB, TimeArt 1,8, pbxtr 1,0, VuoAI 0,7. Sayfa sayısı, yazı ve bağlantılar aynı; en çok değişen sayfalar 300 dpi'de yan yana karşılaştırıldı, fark görünmedi (en düşük PSNR 35).
- **Commit:** `503e77e` (yalnız yerelde, remote yok)
