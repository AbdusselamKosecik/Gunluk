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
- Telefon, WhatsApp, e-posta, adres: `icerik.mjs` içindeki `iletisim`.
- Metin onayı. Matbaaya gidecekse taşma payı ve CMYK.
