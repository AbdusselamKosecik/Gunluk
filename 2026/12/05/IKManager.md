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

### Vardiya kuralları: 16:40, çıkış okutma toleransı, gece 18:00, tek okutma tam gün
- **Neden:** Kullanıcı: tek okutmalı (girişi ya da çıkışı olmayan) gün tam mesai sayılsın; mesai 16:30 değil 16:40
  (Cumartesi çalışılmıyor, saatleri hafta içine dağıtıldı); 16:40 sonrası mesai ama çıkış kuyruğu için 17:00'ye kadar
  20 dk okutma penceresi; gece çalışması var.
- **Veri incelemesi (BioTime Kasım):** ilk okumalar 07:10-07:30, son okumalar 16:40-16:50 yoğun; 19:20 ve 01:15 civarı
  gece çıkışları var. Maaş tablosunda gündüz mesaisi 1,33 saat katları (16:40-18:00) + gece saati → gece başlangıcı 18:00.
- **Ne yapıldı:**
  - `PuantajMotoru`: `VardiyaKurali.TekOkumaTamGun`; tek okuma vardiya ortasından önceyse giriş (geç sayılır, çıkış vardiya
    bitişi), sonraysa çıkış (giriş vardiya başı, mesai sayılır). Kayıtta yalnız okunan saat kalır. Mesai koşulu `fm > FazlaMesaiAsgariDk`
    (alan artık "çıkış okutma toleransı").
  - `db/tablolar/009_vardiya_kurallari.sql`: `Vardiya.TekOkumaTamGun bit DEFAULT 1`; GUNDUZ yalnız 07:30-16:30 iken
    → 16:40, tolerans 20, yuvarlama 10. `002_tohum.sql` yeni kurulum için aynı değerler.
  - `Mevzuat.GeceBaslangic` varsayılanı 18:00; canlı `YasalParametre` 2026 ve 2027 kayıtları PUT `/api/parametre/{yil}` ile
    18:00'e çekildi (2025'e dokunulmadı).
  - Tanımlar ekranı: "Çıkış okutma toleransı (dk)" ve "Tek okutma tam gün" alanları; README.
- **Komutlar:** `dotnet test` (74 geçti); yerelde `POST /api/bordro/202611/hesapla?puantajDa=true`; `deploy/guncelle.ps1`.
- **Sonuç / doğrulama:** Kasım: eksik_okuma 0 (415 gün tam mesai). Mesai saatleri tabloya yakın (000365 gündüz 2,67 /
  tablo 2,66, gece 2,5 / 3; 000162 gece 7,17 / 7). Kasım bordrosu değişmedi: 367 + 339, toplam 3.041.420 (tablo ayı).
  Devamsızlık karşılaştırması yine 323/367; kalan 44 fark okutmanın hiç olmadığı günler / çıkış tarihleri.
  Canlı yedek `IKManager-20261205-0932`.
- **Commit:** `58890cd` — Puantaj: mesai 16:40, 20 dk çıkış okutma toleransı, gece mesaisi 18:00, tek okutma tam gün

### Ödeme listesi Excel (bordro ekranında buton)
- **Neden:** Kullanıcı: bordrodan Excel'e brüt maaş, gece / gündüz / hafta sonu mesaisi, kesintiler, gelirler, net brüt, avans,
  net verilen, elden (prim) verilen, toplam ödenecek — bir butonla.
- **Ne yapıldı:** `BordroUclari.cs`: `GET /api/bordro/{donem}/odeme-excel` → `OdemeSayfasi`; maaş ve prim bordrosu kişi başına
  tek satır, detay JSON'daki kalem kodlarından (TEMEL, FM_GUNDUZ, FM_GECE, FM_CIFT/HAFTA/RESMI, AVANS). Ayni ulaşım ve
  SGK_SIRKET/SGK (net etkisiz) gösterilmez; yuvarlama ayrı sütun. TOPLAM satırı SUM formülü. `bordro.js`: "Ödeme listesi (Excel)" butonu.
- **Sonuç / doğrulama:** Kasım: 367 satır; brüt 2.758.322, gündüz 34.887, gece 28.827, avans 115.983 + 354.717,
  net verilen 2.768.081,67, elden 273.338,33, toplam 3.041.420 (tabloyla aynı); her satır net = gelir − kesinti − avans + yuvarlama.
  Canlı yedek `IKManager-20261205-1808`.
- **Commit:** `2533cf8` — Bordro: ödeme listesi Excel (maaş + prim kişi başına tek satır)

### Bordro nakit / banka süzgeci, banka transfer listesi
- **Neden:** Kullanıcı: bordroda "Nakit"e basınca nakit ödenecekler, "Banka"da bankaya yatacaklar listelensin; departman ve İngilizce isimler lazım.
- **Ne yapıldı:** `bordro.js`: Tümü / Nakit / Banka sekmesi (rota `#bordro/{donem}/{tur}/{odeme}`), tablo + özet kartları süzülür,
  banka seçiliyken "Hesap no" sütunu; tüm çıktı bağlantılarına `odeme=` eklenir, bankada para dökümü gizli.
  `yazdir.js`: `bordroApi` `?odeme=` ile süzer; imza listesi İngilizce Name + Arapça ad ayrı sütun; `odeme=banka` → "Banka transfer
  listesi" (hesap no, net, imza/parmak yok), `odeme=nakit` → "Cash payment list"; para dökümüne İngilizce ad ve departman.
  `BordroUclari.cs`: `/excel` ve `/odeme-excel` `odeme` parametresi; ödeme listesine Arapça ad, hesap no. `BordroIsi`: `HesapNo`,
  departman `COALESCE(s.DepartmanId, p.DepartmanId)`.
- **Sonuç / doğrulama:** Kasım maaş: nakit 81 kişi toplam ödenecek 557.905; banka 286 kişi 2.483.515; toplam 3.041.420.
  Tarayıcıda ekran ve banka transfer listesi kontrol edildi. Canlı yedek `IKManager-20261205-1818`.
- **Commit:** `50f64c8`

### 16 kişi engelli işaretlendi (veri)
- **Neden:** Kullanıcı listesi: 000049, 000058, 000082, 000091, 4521, 000118, 000208, 000255, 000283, 000286, 5436, 5457, 5488, 5504, 000332, 5520 "engelli".
- **Ne yapıldı:** Canlı DB: `UPDATE dbo.Personel SET Engelli = 1` (16/16, öncesinde hepsi 0) + her biri için `dbo.Denetim` kaydı
  (Kullanici 'claude'). `SET QUOTED_IDENTIFIER ON` gerekli (filtreli indeks). Aktif engelli toplam 21.
- **Etkisi:** yıllık izin hakkı 45 gün (md. 124), panoda engelli oranı; bordro tutarı değişmez.
- **Dikkat:** DENDATA içe aktarımı Engelli'yi dosyadaki değerle ezer (`Dendata.cs`).

### Fazla mesai sıfır çıkıyordu: "Fazla mesai ödensin" 341 kişide kapalı
- **Neden:** Kullanıcı: "Fazla mesailerin hepsi sıfır". PDKS ayı (Aralık) bordrosunda hiç FM kalemi yoktu.
- **Kök neden:** 03.12 DENDATA içe aktarması `FazlaMesaiOde`'yi Salary sayfası sütun 5'ten (1 evet / 2 hayır) yazmış; 378 aktifin 341'i 0.
  Kasım maaş tablosunda bu 0'lılardan 43'üne mesai ödenmiş → işaret güvenilmez. (Kasım tablo ayı olduğu için etkilenmemişti.)
- **Ne yapıldı:** Canlı DB: aktiflerde `FazlaMesaiOde = 1` (341 kişi, `dbo.Denetim` kaydı). `Dendata.cs`: içe aktarma artık
  FazlaMesaiOde'ye dokunmaz (yeni kart DB varsayılanı 1); `Engelli` yalnız 1 yapılabilir, dosyada yok diye silinmez.
- **Commit:** `d7dc33e`

### Engelli: vardiya 1 saat erken biter
- **Neden:** Kullanıcı: engelliler 1 saat erken çıkmalı; normal saatte çıktıysa 1 saat mesai yazılacak.
- **Ne yapıldı:** `YasalParametreler.EngelliKisaltmaDk = 60` (Yasal parametreler ekranı). `PuantajIsi.Kural(v, k, p)`: Engelli ise
  `Bitis −60` (16:40 → 15:40); toplu hesap, elle düzeltme ve elle puantaj tipi bu kuralı kullanır. 20 dk tolerans yeni bitişe uygulanır.
  Test: `Engelli_vardiyasi_bir_saat_erken_biter_normal_cikis_mesai` (75 test geçti).
- **Sonuç:** Kasım + Aralık puantaj/bordro yeniden hesaplandı. Kasım engelli 21 kişi 176 saat mesai (puantajda; Kasım bordrosu tablo
  ayı, değişmedi: 3.041.420). Aralık bordrosunda FM: gündüz 8 kişi 1.113, gece 3 kişi 533, hafta tatili (FM_CIFT) 19 kişi 13.245.
  Canlı yedek `IKManager-20261205-1828`.
- **Commit:** `64f2229`

## Kararlar
- Cumartesi çalışması tabloda gündüz mesaisi (×1,35) olarak ödeniyor, PDKS ayında ise hafta tatili çalışması çarpanıyla; henüz değiştirilmedi (kullanıcıya soruldu).
- Gece mesaisi 18:00 şirket uygulaması (yasal parametre ekranından değiştirilebilir).
- Çıkış tarihleri İK kaydı olduğu için otomatik girilmedi; liste kullanıcıya verildi.
- Eski çakışan kartlar (Shahd, Sabha, Mahmoud Massad, Amira, Hossam, Heba, Abdullah, Basma) silinmedi; PDKS bağlantıları kaldırıldı.

## Açık kalanlar / sonraki adım
- 14 ayrılan kişiye çıkış tarihi; 8 çakışan eski kartın durumu (ayrıldı mı, gerçek kodu ne).
- 16 Kasım PDKS verisi kontrolü (cihaz aktarımı).
- 000173 PDKS'de okutmuyor (idari personel muafiyeti mi?).
- Cumartesi çalışması: hafta tatili çarpanı mı, gündüz mesaisi (×1,35) mi? Kullanıcı kararı bekleniyor.
- Erken çıkış toleransı 5 dk: 16:30-16:35 çıkanlar erken sayılıyor (134 gün); gerekirse ekrandan artırılır.
- Departman tablosunda eski (Bant x / Line x) ve DENDATA (DENxx) kayıtları karışık; birleştirme kullanıcıya bırakıldı. 000376 departmansız.
