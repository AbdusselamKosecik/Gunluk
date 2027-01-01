# VuoSee — 2027-01-01

## Bağlam
Yeni proje. Firmaların kendi fabrikasını 3D kurup üretim, stok ve görevleri canlı izlediği çok firmalı sistem; yayın adresi see.vuotech.com. Görsel referans: https://www.behance.net/gallery/260232865 (TEAM-SI).

## Yapılanlar

### 1. Referans incelemesi, depo ve tasarım dokümanı
- **Neden:** Kod yazmadan önce kapsam ve kararlar yazılı olsun.
- **Ne yapıldı:** Referanstan yalnız "durumu rozetle anlat" fikri alındı. Private depo açıldı, tasarım dokümanı yazıldı, ayrı bir ajan eksik/çelişki kontrolü yaptı (10 soru), altısı dokümana işlendi.
- **Dokunulan dosyalar:** `README.md`, `.gitignore`, `docs/superpowers/specs/2027-01-01-vuosee-design.md`
- **Komutlar:**
  ```bash
  git init -b main VuoSee
  gh repo create vuo-app/VuoSee --private --source . --push
  ```
- **Sonuç / doğrulama:** Push edildi. Kod yok.
- **Commit:** `ddd90a3` — tasarım taslağı; `9b381d8` — kurallar netleşti

### 2. Kullanıcı kararları dokümana işlendi
- **Neden:** Kontrolden kalan dört soru kullanıcının kararıydı.
- **Ne yapıldı:** Görev, departmanlar arasında gezen rotalı iş emri oldu; darboğaz görev sayısı veya stok miktarına bakıyor; çalışan rolü ve sade telefon ekranı eklendi (firma kodu + kullanıcı adı + PIN); TV modu ertelendi.
- **Dokunulan dosyalar:** `docs/superpowers/specs/2027-01-01-vuosee-design.md`
- **Sonuç / doğrulama:** Push edildi, kullanıcı onayı bekleniyor.
- **Commit:** `16016c9`

### 3. Tıklanabilir örnek tasarım
- **Neden:** Kullanıcı dokümanı onayladı, kurula gitmeden önce çocukça olmayan bir örnek görmek istedi.
- **Ne yapıldı:** Three.js 0.180 ile tek sayfa: canlı 3D fabrika (7 bölüm), bölüm paneli, iş emrinin rotasını sahnede çizme, kanban, kuşbakışı düzenleyici (duvar, kapı, 10 nesne, taşı/döndür/sil/geri al, taslak ve yayın ayrı). Modeller kod ile üretildi.
- **Yön:** bina boyasız maket, renk yalnız malda ve işte; çivit #2b3a8c, amber #e39a00, kırmızı #d23a24; Archivo.
- **Dokunulan dosyalar:** `tasarim/README.md`, `tasarim/ornek/` (`index.html`, `style.css`, `data.js`, `scene.js`, `app.js`)
- **Komutlar:**
  ```bash
  python -m http.server 4188 --directory tasarim/ornek
  ```
- **Sonuç / doğrulama:** Chrome'da 1440 ve 390 pikselde denendi, konsol temiz. Intel UHD'de kare süresi 11 ms, ince köşe gölgesiyle (GTAO) 34 ms; yavaş cihazda gölge kendiliğinden kapanır. Dikkat: arka plandaki test penceresi kareyi 2/sn'ye kısıyor, FPS yerine `readPixels` ile süre ölçüldü.
- **Commit:** `f1b5584`

### 4. Makine, bant, kişi ve çok kat
- **Neden:** Kullanıcı örneği beğendi; makine makine ve bant bant görev girmek, hangi makinede kimin ne yaptığını görmek ve birden fazla kat tasarlamak istedi. Düzenleyicide nesnenin sağ tuşla oynamasını istemedi.
- **Ne yapıldı:** Hiyerarşi tesis, kat, bölüm, bant, makine oldu. Görev formu bölüme, banda veya makineye iş verir; makine ve bant aynı anda tek iş çalışır, gerisi sıraya girer. Bölüm, bant ve makine panelleri kişi ve işlemi gösterir. Görev panosuna makineye göre düzen eklendi. Düzenleyiciye kat ekle/sil, bölüm çiz, makine kodu/bant/çalışan geldi. Yalnız sol tuş taşır, sağ tuş görünümü kaydırır. Modeller `models.js`'e ayrıldı.
- **Dokunulan dosyalar:** `tasarim/ornek/*`, `tasarim/README.md`, `docs/superpowers/specs/2027-01-01-vuosee-design.md`
- **Sonuç / doğrulama:** Chrome'da 1440 ve 390 pikselde denendi, konsol temiz: sağ tuş oynatmıyor, sol tuş taşıyor, geri al çalışıyor, dolu makine yeni işi reddediyor, yeni kattaki makineye görev verilebiliyor. İki kat birlikte Intel UHD'de kare 22 ms, ince gölgeyle 59 ms (kendiliğinden kapanır).
- **Commit:** `6f7e841`

## Kararlar
- Kullanıcı: ayrı depo; ana kullanıcı müdür/şef; çalışan da girer; TV modu sonraya kaldı; tarayıcıda gerçek 3D (Three.js).
- Öneri (onay bekliyor): Go + PostgreSQL (RLS) + React SPA, SSE, ERP'den bağımsız API, üç aşama.

## Açık kalanlar / sonraki adım
- Doküman onaylandı. Örnek tasarımın onayı, sonra `/kurul VuoSee`, `/sprint-planla`, "başla".
- see.vuotech.com DNS kaydı yok; sunucu belli değil.
