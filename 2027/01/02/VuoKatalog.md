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
