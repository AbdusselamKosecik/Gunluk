# IKManager — 2026-12-05

## Bağlam
Bir önceki tur (2026-12-04) şirket formu pusulası (EMPLOYEE PAY SLIP) yapılmıştı. Kullanıcı: "eski pusula varsayılan
olsun, yeni formu boşver, alanları ondan anlaman yeterli". Ardından: "Excel'deki gelmeyen günlerle PDKS'den aldığımız
günler bir mi kontrol eder misin".

## Yapılanlar

### 1. Eski pusula varsayılan, şirket formu kaldırıldı
- **Neden:** Kullanıcı isteği; formdan yalnız alan bilgisi alınacaktı.
- **Ne yapıldı:** `yazdir.js` içindeki `formPusula`, `F_KAZ/F_MKES/F_DKES` ve `yazdir.html` içindeki `.form*` CSS'i silindi.
  Klasik pusulaya medeni hal (`MEDENI` sözlüğü) ve `detay.gunler` varsa gün dökümü (ödenen gün, çalışılan gün,
  ücretli çalışılmayan gün, eksik saat, mesai saati) eklendi. Satır etiketleri tek satır (Arapça + sağda küçük İngilizce),
  `.pusula td` dolgusu küçültüldü, imza alanı 13 mm, "net anlaşma" notu yalnız esas ≠ net anlaşmada.
  `SGK_SIRKET` Arapça adı kısaltıldı.
- **Doğrulama:** Tarayıcıda 367 maaş + 339 prim pusulası, hiçbiri 136 mm kutudan taşmıyor (scrollHeight ölçümü).

### 2. Excel (maaş tablosu) gelmeme günleri ↔ PDKS karşılaştırması
- **Yöntem:** `AylikGirdi` (Donem 202611) ↔ `dbo.Puantaj` (1–30 Kasım, güncel). Tablo "gelmedi" = DevamsizGun + UcretsizIzinGun
  + Yıllık/Bedel/Görev/Mazeret/Hastalık; PDKS "gelmedi" = Durum='devamsiz' (İzin tablosunda Kasım için kayıt yok, izinler
  PDKS'de devamsız görünür). Sorgu scratchpad'de `q.sql`.
- **Önemli not:** Bordro detayındaki `puantaj` özeti bordro anındaki kopyadır; karşılaştırma güncel `Puantaj` tablosuyla yapılmalı.
- **Bulgu (hata):** 8 sicil iki kartta: tablodaki kişi (yeni kod) + tabloda olmayan eski DENDATA kartı (aynı kod).
  PDKS bağlantısı eski kartta kalmıştı (PDKS adları tablodaki kişiyle aynı: Waled mamdoh, Hassan Smail, ...).
  İlk düzeltme (eski kartın PdksId'sini NULL yapmak) yetmedi: `BioTime.EslestirAsync` aynı kodlu iki karttan ilkini bağlıyor.
  Son düzeltme `MaasTablosu.IceAktarAsync`: `@tasi` tablo değişkeni ile PdksId doğrudan eski karttan tablodaki karta taşınır,
  her biri `hatalar` listesine "Kod çakışması" uyarısı olarak yazılır.
- **Komutlar:**
  ```bash
  curl -X POST -F "dosya=@X:/novmber salaries 2026.xlsx" http://localhost:8089/api/bordro/202611/maas-tablosu   # 7+1 bağlantı taşındı
  curl -X POST "http://localhost:8089/api/bordro/202611/hesapla?puantajDa=true"                                 # puantaj + bordro
  ```
- **Sonuç:** Gelmeme günü 323/367 kişide aynı (önce 317). Bordro hâlâ 367/367 tabloyla aynı, toplam 3.041.420.
  Kalan 44 fark:
  - 14 ayrılan / ay ortası çıkan (kartta çıkış tarihi yok; PDKS çıkıştan sonrasını devamsız sayıyor):
    000058, 000091, 000208, 000255, 000283, 000286, 000332, 000362, 4521, 5436, 5457, 5488, 5504, 5520.
  - 6 uzun devamsızlık/izin: tablo bu sürede hafta tatilini de gelmedi sayıyor (000049, 000082, 000116, 000118, 000122, 000229) — aynı gerçek, farklı sayım.
  - 1 hiç okutmasız: 000173 (PDKS emp 764'te Kasım'da okutma yok; tablo 22 gün çalıştı).
  - 10 tek okutma (eksik okuma) günü tablo çalıştı saymış: 000022, 000052, 000072, 000084, 000121, 000180, 000246, 000251, 000263, 000370.
  - 6 tablo izinli/gelmedi diyor ama PDKS'de o gün tek okutma var: 000023, 000071, 000146, 000165, 000174, 000234.
  - 7 PDKS'de okutma yok, tablo çalıştı diyor: 000093, 000094, 000131, 000198, 000224, 000261, 000262 — 5'i 16 Kasım
    (o gün PDKS'de 60 devamsız; diğer günler 45–50) → cihaz/aktarım sorunu olabilir.
- **Commit:** `f3e6256` — Pusula: eski düzen varsayılan; maaş tablosu: kod çakışmasında PDKS bağlantısı taşınır
- Canlı yedek `C:\Server\_yedek\IKManager-20261205-0124`.

## Kararlar
- Çıkış tarihleri İK kaydı olduğu için otomatik girilmedi; liste kullanıcıya verildi.
- Eski çakışan kartlar (Shahd, Sabha, Mahmoud Massad, Amira, Hossam, Heba, Abdullah, Basma) silinmedi; PDKS bağlantıları kaldırıldı.

## Açık kalanlar / sonraki adım
- 14 ayrılan kişiye çıkış tarihi; 8 çakışan eski kartın durumu (ayrıldı mı, gerçek kodu ne).
- 16 Kasım PDKS verisi kontrolü (cihaz aktarımı).
- 000173 PDKS'de okutmuyor (idari personel muafiyeti mi?).
