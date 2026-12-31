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
