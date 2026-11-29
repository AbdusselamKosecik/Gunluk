# kamerakontrol — 2026-11-29

## Bağlam
KameraKontrol 192.168.0.2:8090'da servis olarak çalışıyor: insan algılama, bölge çizelgesi, %80 güven eşiği. Kullanıcı yüz tanıma istedi ("yüzler sunucuda C:\ZKBioTime1\auth_files\biophoto'da"). Seçimler: amaç **geçiş kaydı** (kim, hangi kamerada, ne zaman); kameraları kullanıcı panelden seçecek.

## Yapılanlar

### 1. Keşif
- **Fotoğraflar:** biophoto (1170), photo (376) ve register (845) klasörlerinin hepsi diskte şifreli (`eav101$`). BioTime web `http://192.168.0.2:8088/auth_files/biophoto/<kod>.jpg` aynı dosyaları **şifresiz ve oturumsuz** veriyor (FF D8 JPEG). Şifre kırılmadı, web'in verdiği dosya kullanıldı. **Güvenlik notu:** ağdaki herkes personel fotoğraflarını indirebilir, kısıtlanması önerildi.
- **Personel:** BioTime DB `zkbiotime.personnel_employee`. `status=0` çalışan (355 kişi), `100` ayrılmış (566). `first_name` ad soyad, `last_name` görev; bölüm `personnel_department.dept_name`.
- **Kameralar:** 64 kanalın hepsi tavandan geniş açı. NVR anlık görüntüsü 704x576, ana akış 2560x1440 H.265. ISAPI `picture?videoResolutionWidth=1920&videoResolutionHeight=1080` ile 1920x1080 alınabiliyor. Görece uygun kanallar: 244 D18/D19 (kapılar), D24 (resepsiyon), D27.

### 2. Modeller (kullanıcı onayıyla indirildi)
- YuNet `face_detection_yunet_2023mar.onnx` (MIT, sha256 `8f2383e4…2fa4`) ve SFace `face_recognition_sface_2021dec.onnx` (Apache-2.0, sha256 `0ba9fbfa…4e79`), kaynak OpenCV Zoo. InsightFace ticari kullanıma kapalı olduğu için seçilmedi.
- YuNet IO: `input [1,3,640,640]` BGR 0-255. Çıkışlar `cls/obj [1,N,1]`, `bbox [1,N,4]`, `kps [1,N,10]`, adım 8/16/32. Skor = √(cls·obj). Kutu: cx = (gx+dx)·s, w = exp(lw)·s. Noktalar: (gx+k)·s.
- SFace IO: `data [1,3,112,112]` RGB 0-255, çıkış `fc1 [1,128]`. ArcFace şablonuna 5 noktalı benzerlik dönüşümüyle hizalanır (en küçük kareler, a/b/tx/ty; SKCanvas.SetMatrix).

### 3. Kod
- `db/tablolar/006_yuz.sql`: `Kanal.YuzTanima`, `Personel` (Kod, AdSoyad, Bolum, FotoOzet sha256, Vektor, Yuz jpeg, Durum, Aktif), `Gecis` (Zaman, SonGorulme, KanalId, PersonelKod NULL = tanınmayan, Benzerlik, KareSayisi, YuzKare).
- `Yuz/YuzBulucu.cs`, `Yuz/YuzTanici.cs`, `Yuz/BioTimeKaynagi.cs` (DB + web; önce biophoto, yoksa photo), `Yuz/YuzIscisi.cs`:
  - Galeri: açılışta, 6 saatte bir ve panelden yenilenir. Fotoğraf hash'i değişmediyse vektör yeniden hesaplanmaz.
  - Kanal döngüsü: 1 fps.
  - Ayıklama: genişlik ≥ 40 px ve yana bakış ≤ 0.3 (|burun − göz ortası| / göz arası).
  - Eşleşme: en yakın kişi, benzerlik ≥ 0.45 ise tanınmış sayılır.
  - Tekrarları birleştirme: aynı kişi aynı kanalda 5 dk içinde görülürse süren geçiş uzatılır. Tanınmayanlar vektör benzerliğiyle birleştirilir.
- `Veri/YuzDeposu.cs`, `Api/YuzUclari.cs` (`/api/gecis`, `/api/gecis/{id}/yuz`, `/api/personel`, `/api/personel/{kod}/yuz`, `/api/yuz/durum`, `POST /api/yuz/galeri/yenile`, `PUT /api/kanal/{id}/yuz`).
- Panel: kanal ekranında "Yüz tanıma" anahtarı; **Geçişler** sekmesi (kameradaki yüz ile BioTime yüzü yan yana, süzgeçler, galeri durumu); kanal kartında "yüz" etiketi.
- Ayarlar: `KameraKontrol:Yuz`. Sunucuda `appsettings.Production.json`'a BioTime bağlantısı (ServisPlanlama'nınkiyle aynı, localhost zkbiotime) ve `BioTimeWebAdres=http://localhost:8088` eklendi (yedek `.yedek-<tarih>`).

### 4. Doğrulama
- 70/70 test geçti. Gerçek model testi: aynı kişi > 0.40, farklı kişi < 0.363 (`KK_YUZ_KLASOR`, `KK_YUZ_MODEL_KLASOR`).
- Yerel çalıştırma (8091, algılama ve bildirim kapalı):
  - Galeri: 337/355 personel hazır, 21 sn (17 kişinin fotoğrafı yok, 1 fotoğrafta yüz bulunamadı).
  - D18/D19/D24/D27 açıkken ilk turda 0.42'lik bir yanlış eşleşme görüldü, çoğu kayıt yandan bakan yüzdü. Bunun üzerine yana bakış süzgeci eklendi ve eşik 0.45'e çıkarıldı.
  - İkinci turda 4 tanınan kişi çıktı (0.47–0.65), görsel karşılaştırmada makul. Aşağı bakanlar "tanınmayan" kaldı.
- Deneme kanalları kapatıldı. Deneme geçişleri (11 adet) panelde örnek olarak duruyor.
- Sunucu güncellendi: onnxruntime yüklü, olay günlüğünde uyarı/hata yok.
- **Commit:** `639ddf9` — Yüz tanıma: BioTime personeliyle geçiş kaydı

## Kararlar
- BioTime şifresi çözülmez; web'in şifresiz verdiği fotoğraf kullanılır.
- Lisans nedeniyle InsightFace yerine YuNet + SFace seçildi.
- Eşik 0.45; tanınmayan yüzler de kaydedilir (`TaninmayaniKaydet`).

## Açık kalanlar
- Kullanıcı yüz tanımayı kanal ekranından açmalı (öneri 244 D18, D19, D24).
- BioTime 8088'in fotoğrafları oturumsuz vermesi bir güvenlik açığı.
- Kapı/turnike önüne göz hizasında kamera konursa sonuç çok iyileşir.
- RTSP ana akış (2560x1440) ve "tanınmayan kişi bölgede" alarmı sonraki iş.