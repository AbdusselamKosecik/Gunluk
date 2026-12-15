# timeart-app — 2026-12-16

## Bağlam
Kullanıcı GitHub'da TimeArt için ayrı bir kuruluş ve içinde yeni bir proje istedi.

## Yapılanlar

### 1. Kuruluş ve boş proje
- **Kuruluş:** `TimeArt-app` (görünen ad TimeArt.app, ücretsiz plan). Kullanıcı web formundan açtı; GitHub adlarda noktaya izin vermiyor ve `gh` ile kuruluş açılamıyor.
- **Proje:** `TimeArt-app/timeart-app`, private, dal `dev`, yerelde `X:\GitHub\TimeArt-app\timeart-app`. İçinde yalnız README ve `.gitattributes` var.
- **Komut:** `gh repo create TimeArt-app/timeart-app --private --source . --push`

### 2. Dokümanlar klasörü ve logo seçenekleri
- **Neden:** Time Art, Türkiye için sıfırdan bir İK uygulaması olacak; kullanıcı önce doküman klasörü ve logo istedi. 11 dil olacağı için logo evrensel olmalı.
- **Ne yapıldı:** Üç harfsiz, simetrik logo (çember, onu on geçe, kum saati), her biri 4 SVG; 12 Material Symbols Rounded ikonu; karşılaştırma sayfası. Altı kişilik ilk üçüncü fikir, ortasında altı köşeli yıldız oluştuğu için elendi.
- **Dokunulan dosyalar:** `dokumanlar/README.md`, `dokumanlar/logo/`, `dokumanlar/ikonlar/`
- **Komutlar:**
  ```bash
  pip install fonttools
  python dokumanlar/logo/araclar/uret.py "GoogleSans[GRAD,opsz,wght].ttf"   # github.com/google/fonts ofl/googlesans
  ```
- **Sonuç / doğrulama:** Önizleme Chrome'da görüntülendi. Font dosyasında 11 dilin harfleri denetlendi, eksik yok.
- **Commit:** `694521f`

## Kararlar
- Time Art, `ik` ve `vuo-app/TimeArt` projelerinden bağımsız; onlardan marka ya da kod taşınmaz (kullanıcı).
- Diller: tr, en, fr, bg, ar, de, it, ka, az, hy, ur (kullanıcı).
- İkonlar Google'dan (kullanıcı): Material Symbols Rounded. Font önerisi: Google Sans, 11 dilin alfabelerini tek başına içeren tek Google Fonts ailesi.
- Mevcut mobil uygulama reposu `vuo-app/TimeArt` taşınmadı, yerinde duruyor (kullanıcı yeni boş proje seçti).

## Açık kalanlar / sonraki adım
- Logo seçimi kullanıcıda (`dokumanlar/logo/onizleme.html`).
- Hedef kullanıcı ve kapsam henüz konuşulmadı.
