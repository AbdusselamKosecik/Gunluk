# Dokuman — 2026-12-01

## Bağlam
Kullanıcı (01:04): "Uçtan uca mal kabul, sevkiyat, kesimhane, bant sonu, paketleme — mobil ve desktop uygulamalarının ekran ekran neler olduğunu detaylı resim çekip dokümanlarını güncelle."

## Yapılanlar

### 1. Yöntem
- **Neden:** Ana makine ekran görüntüsü yasak + canlı DB'ye dokunmamak → her uygulamanın test projesinde `EkranGoruntusuTestleri.cs` (Avalonia Headless + Skia, örnek veri, DB'siz; yalnız `MODFEX_TEST_CIKTI=<klasör>` verilince PNG yazar).
- **Nasıl:** 5 paralel alt ajan (ortak kurallar: scratchpad `kilavuz-ortak-kurallar.md`): her biri testi genişletti/oluşturdu, PNG'leri `Dokuman/kilavuz/<grup>/img/`'e koydu, kılavuzu koddan yazdı; uygulama deposuna commit+push, Dokuman'ı ana oturum topladı.
- **Komut örneği:** `MODFEX_TEST_CIKTI=<tmp> dotnet test <X>.Tests --filter "FullyQualifiedName~EkranGoruntusu"`

### 2. Uygulama depoları (main, push)
- malkabul `f2dd9a6` — test genişletildi (serisiz ekle, seri oluştur al serisiz, karantina serisiz, seri değiştir, spot sayım…).
- sevkiyatmobil `cb5ffb2`; sevkiyat `60c4b39` (yeni `Sevkiyat.Tests` projesi).
- kesimhane `4a10014` (eski DbFact'li test → DB'siz).
- bantsayim `7a45259`, tezgahekrani `a8ecaf7`, bantdurumekrani `ef1b904` (son ikisine yeni test + Headless/Skia paketleri).
- paketleme `f81e1d9` (yeni test + Headless/Skia) ve `8879893` — **ürün düzeltmesi:** okutma orta alanı + ağırlık uyarı listesi kaydırılabilir (1366×768'de 3+ uyarı sığmıyordu; ekran görüntüsünde bulundu). Suite 264/264.

### 3. Dokuman `df76456`
- depo: 00, 01, 02 güncel; 04 yeniden; **05-sevkiyat-masaustu.md yeni**; resimler yenilendi/eklendi (eski `sevkiyatmobil-*-tr.png` silindi).
- **uretim/ yeni grup:** 01-kesimhane.md (22 resim), 02-bant-sonu.md (28 resim: bant terminali, tezgah ekranı, bant durum), 03-paketleme.md (33 resim, tek tek okuma bölümü dahil).
- `html-olustur.py` grup başına HTML (GRUPLAR): `Depo-Kullanma-Kilavuzu.html` (3,4 MB), `Uretim-Kullanma-Kilavuzu.html` (7,0 MB). README'ye Üretim tablosu.
- Doğrulama: md'lerdeki her `img/...png` dosyası mevcut.

## Ajanların bulduğu ürün tutarsızlıkları (düzeltilmedi)
- malkabul: Seri oluşturarak al'da son seri kutusu renk almıyor; bazı sayılar "5,000"/"52.5" biçiminde; boş sipariş metni "serili satır yok" yanıltıcı.
- sevkiyat masaüstü: DB'ye yazmayan demo (bellekte); dar ekranda üst çubuk taşıyor.
- kesimhane: pastal formunda Kalan = Kesilecek − Kesilen − Planlanan → kesilen iki kez düşüyor olabilir (30.11 değişikliğinden sonra); ListeAltBaslik "pastal girmez" eski; README eski.
- bantsayim: spec "başka iş emri okutulunca box kapanır" der, kod reddediyor; rapor varsayılanı 7 gün (spec: bugün); etiket tekrar yazdır listesinde kolon kayması; tezgahekrani README "Android yok" eski.
- paketleme: etiket sekmesinde Basılacak adedi 100 px sütuna sığmıyor; set uyarısı model kodu `-rakam` ile biten her ürüne düşüyor; ipucu yoksa kırmızı kutuda boş satır.

## Açık kalanlar
- Yukarıdaki tutarsızlıklar için kullanıcı kararı (özellikle kesimhane Kalan hesabı).
