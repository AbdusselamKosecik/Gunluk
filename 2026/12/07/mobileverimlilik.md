# mobileverimlilik — 2026-12-07

## Bağlam
Sahadan "bu QR okunmuyor" diye bir etiket fotoğrafı geldi (`Doc/Okutamiyorlarmis.jpeg`, repoya eklenmedi).
Hedef: Sorunun uygulamada mı, etikette mi olduğunu bulmak.

## Yapılanlar

### 1. Okunmayan QR etiketinin teşhisi
- **Neden:** Operatörler bir pantolon etiketindeki QR'ı okutamıyor.
- **Ne yapıldı:** Fotoğraf zxing-cpp (Python `zxingcpp`) ile ham, kırpılmış, 2-3 kat büyütülmüş,
  eşiklenmiş (90/110/130/150) ve bulanıklaştırılmış hâlleriyle, try_rotate/try_invert açıkken
  okutuldu → **hiçbirinde okunmadı.** Sonra etiket büyütülüp gözle incelendi.
- **Bulgu (kök neden — etiket baskısı):**
  1. Etiketteki bütün siyah bantlarda ("2372-3090", "287", "96186") **aynı x konumunda ince, dikey
     beyaz bir çizgi** var. Bu, termal transfer yazıcının **kafasında ölü (yanmış) bir nokta** olduğunu
     gösterir. Çizgi QR'ın sol tarafındaki iki konum işaretinin (finder pattern) sağ kenarından
     geçiyor; okuyucunun kodu bulmak için aradığı 1:1:3:1:1 oranı bozuluyor.
  2. Kod yıkamadan geçmiş saten etikette: kırışık, alt satırları dikey yönde esnemiş/kaymış
     (sol alt finder uzamış görünüyor), sol tarafta sessiz bölge (boş kenar) dar.
  - Uygulama kaynaklı değil: bağımsız bir okuyucu (zxing-cpp) da ham fotoğrafı çözemiyor.
- **Uygulama tarafı kontrolü:** `production_service.dart:177` barkodu virgülle ayrılmış 3 alan
  olarak bekliyor. Etiketin altında `?931058062,287` / `122606` yazıyor → manuel girişte
  (sonradan çözüldü: `822931058062,287,122606`, bkz. madde 2).
- **Dokunulan dosyalar:** yok (sadece teşhis; kod değişmedi)
- **Komutlar:**
  ```bash
  python dec.py Doc/Okutamiyorlarmis.jpeg   # zxingcpp ile çoklu ön işleme denemesi
  ```
- **Sonuç / doğrulama:** Hiçbir ön işlemeyle çözülemedi; ölü nokta çizgisi bantlarda net görülüyor.

### 2. QR'ı fotoğraftan elle onarıp çözme
- **Neden:** Kullanıcı "altındaki yazılarla okutmaya çalış" dedi; içerik doğrulanmak istendi.
- **Ne yapıldı:** QR v2 (25x25) varsayıldı. Finder köşeleri + hizalama merkezi + sağ alt köşe
  (14 nokta) fotoğrafta 4x büyütülmüş koordinat ızgarasında elle ölçüldü. Homografi ve kuadratik
  eşleme kırışıklık yüzünden yarım modül kaydı; **thin-plate spline** ile modül merkezleri
  örneklendi. Finder/zamanlama/hizalama/dark module standart değerleriyle yeniden yazıldı
  (ölü noktanın bozduğu yerler bunlar), temiz PNG üretilip zxingcpp ile çözüldü.
- **Sonuç:** `822931058062,287,122606` — ECC seviyesi M. Veri bölgesi sağlam; okunamamanın sebebi
  sadece finder'ların bozulması + kırışıklık. Etiket altındaki yazıda baştaki `822` parmak
  altında kalmıştı (ilk tahmin `2931058062,...` eksikti).
- Format uygulamanın beklediği 3 alanlı yapıya uyuyor → elle girilirse işlenir.

## Kararlar
- Uygulamada kod değişikliği yapılmadı; sorun etiketin basılmasında.

## Açık kalanlar / sonraki adım
- Etiket yazıcısının kafası temizlenmeli/değiştirilmeli (ölü nokta). Geçici çözüm: QR'ı
  etiket üzerinde kaydırıp ölü noktanın finder'lara denk gelmemesini sağlamak, modül boyunu büyütmek,
  hata düzeltme seviyesini (ECC) M/Q'ya çıkarmak.
- Basılmış olanlar için: altındaki metinden barkodu elle girmek.
