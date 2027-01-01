# VuoTech — 2027-01-01

## Bağlam
vuotech.com için Astro + Tailwind, Türkçe, statik kurumsal site istendi. Tek amaç "Keşif talep et" formu. Repo boştu. Kodlamadan önce görsel yön seçilecek.

## Yapılanlar

### 1. İlk üç yön (beğenilmedi)
- Demet kartı, eksik atkı, bant planı: düz renk ve çizim ağırlıklı eskizler. Kullanıcı referans verdi: https://dribbble.com/shots/27893156-Insurance-Agency-Website-Design-Animation (Nixtio)

### 2. Sinematik prototip
- **Neden:** Referansın gücü tam ekran gerçek görüntü, sahne değiştikçe değişen başlık ve az metin.
- **Ne yapıldı:** Tam ekran video; İplik, Dokuma, Boyahane, Konfeksiyon sahneleri. Başlığın ilk kelimesi ve vurgu rengi sahneyle değişir. Geçiş, çözgü telleri gibi 20 dikey şeritle açılır (CSS mask + @property). Form sağdan açılır, seçili bölüm hazır gelir.
- **Dokunulan dosyalar:** `tasarim/sinematik/index.html`, `README.md` (video kaynakları), `media/`
- **Komutlar:**
  ```bash
  ffmpeg -t 9 -i ham.mp4 -an -vf "scale=1920:1080,fps=25" -c:v libx264 -crf 27 -movflags +faststart cikti.mp4
  # marka kırpma: dokuma crop=2624:1476:600:0, boyahane crop=1408:792:490:288
  python -m http.server 4173
  ```
- **Sonuç / doğrulama:** Playwright ile 1440 ve 390 pikselde bakıldı; sahne geçişi, durdurma, form doğrulaması çalışıyor. Form bir yere göndermiyor.
- **Commit:** `f56ba1d` — Tasarim: sinematik ana sayfa prototipi

## Kararlar
- Referans kopyalanmadı; fiyat, rakam ve müşteri fotoğrafı alanları alınmadı (uydurma veri yasak).
- Görüntüler Pexels lisanslı.

## Açık kalanlar / sonraki adım
- Yön onayı; form alıcısı ve barındırma; satıştaki ürünler; keşif süreci; iletişim/KVKK bilgileri; logo.
- Onaydan sonra Astro + Tailwind ile 8 sayfa.

---

## İkinci tur — sekiz sahne

### 3. Yeni sahneler, yavaş ve küçük videolar
- **Neden:** Kullanıcı pamuk, TimeArt ve pbxtr sahneleri, daha yavaş video ve arka plan olduğunu belli eden katman istedi. "İplik" denen görüntü aslında örme makinesiydi.
- **Ne yapıldı:** Sahneler: Pamuk, İplik (yeni bobin makinesi), Örme, Dokuma, Boyahane, Konfeksiyon, TimeArt (İK'cı kadın), pbxtr (kulaklıklı kadın). TimeArt ve pbxtr kendi sitelerine link verir. Videolar 1,6-2,2 kat yavaş, dikişsiz döngülü; üstte koyu lacivert katman.
- **Dokunulan dosyalar:** `tasarim/sinematik/index.html`, `video-hazirla.sh`, `README.md` (Pexels kaynakları), `media/`
- **Komutlar:**
  ```bash
  bash tasarim/sinematik/video-hazirla.sh <ham klasör> [ad...]
  ```
- **Bulunan hatalar:** ffmpeg'de `-map 0:v:0` ile `-filter_complex` birlikte ham 4K akışı da yazıyordu (pamuk 13 MB); `-map` kaldırıldı. Kaynak 25 fps iken `framerate` süzgeci takıldı, `minterpolate` (blend) kullanıldı. Sekme arkadayken `animationend` gelmeyince geçiş şeritleri kalıyordu, zamanlayıcı yedeği eklendi.
- **Sonuç / doğrulama:** AV1 toplam 4,1 MB (yedek H.264 ayrıca). Playwright ile 390 ve 1440 pikselde 8 sahne, hızlı tıklama, otomatik geçiş ve form doğrulaması geçti.
- **Commit:** `c287283`

### Açık kalanlar
- Sahne cümlelerinin onayı; önceki maddedeki sorular (form alıcısı, barındırma, ürünler, keşif süreci, iletişim/KVKK).

---

## Üçüncü tur — başlık düzeni

### 4. Referans düzeninde başlık
- **Neden:** Kullanıcı, referans Dribbble işindeki düzeni istedi: menü solda, logo ortada, sağda WhatsApp, telefon ve "Keşif talep et". Pamuk sahnesi kaldırıldı.
- **Ne yapıldı:** Beyaz çerçeve ve ortada SVG çentik içinde logo; hap menü; yeşil WhatsApp; ok simgeli keşif butonu (simge sahne rengini alır). 1260 pikselin altında menü açılır listeye iner; telefonda keşif butonu altta tam genişlik.
- **Dokunulan dosyalar:** `tasarim/sinematik/index.html` (numara tek yerde: `TELEFON` sabiti), `video-hazirla.sh`, `README.md`, `media/`
- **Sonuç / doğrulama:** Playwright ile 360-1440 arası 7 genişlikte taşma yok; 7 sahne, menü ve form doğrulaması geçti.
- **Commit:** `cacdf4e`

### Açık kalanlar
- Telefon/WhatsApp numarası bekleniyor; gelene kadar "Telefon eklenecek" yazar, bağlantılar kapalı. Başlık metinleri sonra değişecek.

### 5. Menü
- **Ne yapıldı:** Menü: Danışmanlık, Özel yazılım, Tekstil, İK, Santral ("Ürünler" çıktı). İK, TimeArt sahnesini; Santral, pbxtr sahnesini açar. Diğer üçü sayfalar kurulunca bağlanacak. Menü 1340 pikselin altında düğmeye iner.
- **Dokunulan dosyalar:** `tasarim/sinematik/index.html`
- **Sonuç / doğrulama:** 390-1440 arası 4 genişlikte Playwright ile denendi.
- **Commit:** `7c885fc`

---

## Dördüncü tur — site kuruldu

### 6. Astro + Tailwind site, Vercel'e hazır
- **Neden:** Kullanıcı ana sayfanın altını, iç sayfaları ve Vercel yayınını istedi.
- **Ne yapıldı:** 9 sayfa (ana, danismanlik, ozel-yazilim, tekstil, ik, santral, hakkimizda, iletisim, kvkk) + 404. Ana sayfada "Bilmiyorum" diye işaretlenen sorular keşif formunun notuna geçer. "Ürünler" yerine İK ve Santral sayfaları. Form `api/kesif.js` Vercel işlevi, Resend ile e-posta; talep saklanmaz. Prototip kaldırıldı (git geçmişinde `7c885fc`), medya `public/media`.
- **Dokunulan dosyalar:** `src/`, `api/kesif.js`, `test/`, `arac/`, `public/`, `vercel.json`, `README.md`
- **Komutlar:**
  ```bash
  npm install && npm run build && npm test && npm run check && npm run eksik
  ```
- **Sonuç / doğrulama:** 6/6 işlev testi, tür denetimi temiz. Playwright: 9 sayfa 390 ve 1440 pikselde, form (hata, sunucu hatası, başarı) uçtan uca, e-posta servisi taklit edilerek. Lighthouse (yerel, ana sayfa): 98/100/100/100.
- **Commit:** `2d23feb`

## Kararlar
- Boş telefon/WhatsApp yayında gizlenir. KVKK, firma bilgileri tamamlanana kadar taslak ve noindex.
- npm audit: 5 uyarı, hepsi astro > svgo derleme zinciri; düzeltme Astro 5'e dönüş istediği için yapılmadı.

### Açık kalanlar
- Vercel'e yayın yapılmadı. Resend hesabı ve ortam değişkenleri, firma bilgileri (unvan, adres, e-posta, MERSİS, saklama süresi, telefon), logo, metin onayı.
