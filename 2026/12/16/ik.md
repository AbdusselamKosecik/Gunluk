# ik — 2026-12-16

## Bağlam
Plan hazırdı (`docs/plan-tek-ik-uygulamasi.md`). Kullanıcı bütün aşamaların bitirilmesini, çok kolay kullanılmasını, kanun maddelerinin ilgili alanlarda görünmesini istedi. İSG uzmanı ve hekim çalışan da olabilir, dışarıdan da.

## Yapılanlar

### 1. Arka uç
- **Neden:** Sentez bağlantısı kalkacak, İK'nın tamamı tek uygulamada olacak.
- **Ne yapıldı:**
  - Kendi kullanıcı sistemi: PBKDF2 şifre, 8 rakamlı 7 günlük ilk giriş kodu, isteğe bağlı TOTP, kilitlenme, her istekte hesap kontrolü. Roller: calisan, isg, hekim, ik, yonetici; şef/müdür/vekil departman kartında.
  - Elle ilk giriş/son çıkış (`PuantajSaat`): PDKS kaydının yerine geçer, PDKS kaydı durur. Saati yazılmayan "elle tutulan" kişi varsa bordro kilitlenmez.
  - Talep ve onay zinciri, saatlik izin, mesai (270 saat, 18 yaş, kısmi süre denetimi), avans taksiti, masraf.
  - 31 defter tek tanımdan (`Veri/Modul.cs`): tablo, API, ekran, yetki, kanun kodu.
  - Eğitim: otomatik ders taslağı, yoklama; görüşme dilimleri + .ics; promosyon, hediye, yemek kartı, toplu zam, banka listesi; hatırlatma merkezi; hazır belgeler; rapor; KVKK.
- **Dokunulan dosyalar:** `src/ModasimaIk/{Api,Is,Hesap,Veri}`, `db/tablolar/003_tam_ik.sql`, `Program.cs`
- **Commit:** `412ccf1`

### 2. Ekranlar
- **Ne yapıldı:** Yönetim ekranı yenilendi ("Ne yapmak istiyorsun?" araması, bugün bakılacaklar). Çalışan telefon uygulaması (`calisan.html`): ekranda tek soru, sesli okuma, telefona eklenebilir. Kanun rozetleri ve Kanun rehberi (`Hesap/Kanun.cs`).
- **Commit:** `c48ac38`, `4fe7171`

### 3. Denemeler
- **Komutlar:**
  ```bash
  dotnet test tests/ModasimaIk.Tests     # 71/71
  bash tests/dene.sh                     # ornek-veri.py + tam-ik.py -> TAMAM
  ```
- Tarayıcıda 74 yönetim sayfası, isg/hekim/ik menüleri ve bütün çalışan ekranları gezildi; zararlı HTML metni çalışmadı. Eski sürümün veritabanından yükseltme ve sahte PDKS denendi.

### 4. Canlı kurulum (192.168.1.4)
- **Erişim:** VPN kapalı, WinRM.
- **Yedek:** SQL varsayılan yedek klasöründe `ModasimaIk-20261216-0032.bak`; uygulama `C:\ModasimaIk\yedek\app-20261216-0032`. `RESTORE VERIFYONLY` yetki olmadığı için çalışmadı, yedek CHECKSUM ile alındı.
- **Komut:** `servis-kur.ps1 -Kaynak C:\ModasimaIk\paket\ModasimaIk-20261216-0032`
- **Sonuç:** ms-ik açılıyor, 10 personel ve 310 puantaj günü yerinde. Yönetici hesabı henüz YOK; kurulum kodu sunucuda `C:\ModasimaIk\kurulum-kodu.txt` ve kullanıcının profil klasöründe.
- **Geri dönüş:** servisi durdur, yedek klasörü geri kopyala, başlat (yeni tablolar eski sürüme zarar vermez; Sentez girişi ayarları dosyada duruyor).

### 5. Kanun maddeleri alan alan, erişilebilirlik
- **Neden:** Ölçüm 15 ekranda kanun maddesi olmadığını, defterlerde yalnız sayfa başında durduğunu gösterdi.
- **Ne yapıldı:** Bütün menü ekranlarına ve bütün defter formlarının ilgili alanlarına kanun kodu kondu; 6331 md. 13 rehbere eklendi. 📖 düğmesi etiketi kendine bağladığı için alan adına dokununca kanun penceresi açılıyordu: etiketlere `for` verildi. Kontrast ve kontrol adları düzeltildi.
- **Sonuç / doğrulama:** 71/71 birim testi, iki senaryo TAMAM; Lighthouse erişilebilirlik 95 -> 100 (ana sayfa). Canlıya `ModasimaIk-20261216-0043` kuruldu; önceki sürüm `C:\ModasimaIk\yedek\app-once-ModasimaIk-20261216-0043`.
- **Commit:** `79a3bf1`

### 6. Çalışan uygulaması kullanım ölçümü
- **Neden:** "Çok kolay olsun" isteği ölçülmemişti.
- **Ne yapıldı:** 390 px telefon boyutunda 64 ekran adımı ölçüldü. Kanun düğmeleri 36 px'ti, 46 px oldu; 15 px altı yazılar büyütüldü; soru adımlarına eksik kanun maddeleri kondu.
- **Sonuç / doğrulama:** Taşma, düşük kontrast, 44 px altı düğme yok. Yıllık izin isteği 6 dokunuş. Lighthouse erişilebilirlik 100 (çalışan ana ekranı). Gerçek telefon ve gerçek kişiyle deneme YAPILMADI.
- **Commit:** `0dd1483`

### 7. Kullanılmayan kanun maddeleri
- **Neden:** 4857 md. 34, 49, 57 ve 6098 md. 426 yalnız rehberdeydi, ekran başlığı ya da alanında yoktu.
- **Ne yapıldı:** İlgili ekranlara kondu. Birim testi artık iki yönü de denetler: ekrandaki her kod rehberde, rehberdeki her kod ekranda. 67 yönetim ekranında kontrast ölçüldü, yıldız rengi koyulaştı.
- **Commit:** `ad45182` (canlıya kuruldu)

### 8. Çalışan adresi: ms-ikc.uzmanadres.com
- **Neden:** Kullanıcı alan adını açtı; çalışanlar yönetim ekranını hiç görmesin.
- **Ne yapıldı:** nginx'e ms-ik bloğunun eşi eklendi (8090), `CalisanAlanAdi` ayarı yazıldı. Bu adreste yönetim ekranı ve API'si 404. Giriş kodu kâğıdında çalışana bu adres yazar; ilk kurulum bu adreste kapalı.
- **Sonuç / doğrulama:** ms-ikc/ → calisan.html, /api/personel 404; diğer adresler 200.
- **Geri dönüş:** `C:\nginx\conf\nginx.conf.yedek-20261216-005941`, `C:\ModasimaIk\yedek\appsettings-once-ikc.json`.
- **Commit:** `3f5b945`

### 9. Canlıda ilk yönetici hesabı
- **Neden:** Kullanıcı hesabı benim açmamı istedi.
- **Ne yapıldı:** `POST /api/oturum/kurulum` ile `abdus` hesabı açıldı; şifre rastgele üretildi, yalnız kullanıcının Windows hesabının okuyabildiği yerel dosyada (burada yazılmaz). Kullanılmış kurulum kodu dosyaları silindi.
- **Sonuç / doğrulama:** Canlıda çıkış + giriş çalıştı, personel/meta/hesap/denetim 200; girişsiz 401; `kurulumGerekli:false`.

### 10. Şirket şeması: hiyerarşi, şef/müdür, tehlike sınıfı
- **Neden:** Kullanıcı departman hiyerarşisini ve işe göre tehlike sınıfını uygulamadan girmek istedi.
- **Ne yapıldı:** `db/tablolar/004_sema.sql` (Departman.UstId, IsKodu, IsAdi, TehlikeSinifi, AyriIsyeri; `vw_DepartmanZincir`, `vw_DepartmanYetki`), `js/sema.js` ekranı, `GET /api/sema`. Tanımlar'daki departman sekmesi ve ayarlardaki tehlike sınıfı buraya taşındı.
- **İş listesi:** `https://www.mevzuat.gov.tr/mevzuatmetin/yonetmelik/9.5.16909-Ek.xlsx` → `wwwroot/veri/isler.json` (6 haneli 2141 iş; RG 1/4/2026-33211 dahil, mülga satırlar hariç). Tebliğ değişirse yeniden üretilir.
- **Kurallar:** Boş şef/müdür üstten gelir; müdürün kendi isteği bir üst müdüre gider. Ayrı işyeri işaretli değilse departmanın sınıfı şirketinkinin altına inmez (6331 md. 9, Tebliğ md. 2). Muayene tarihi kişinin departmanına, İSG eğitimi uyarısı katılan departmanların en yükseğine bakar. Önceden kaydedilmiş muayene tarihleri değişmez.
- **Sonuç / doğrulama:** 71/71 birim testi, iki senaryo TAMAM, ekran tarayıcıda denendi. Canlı: `ModasimaIk-20261216-0115`, veritabanı yedeği `ModasimaIk-20261216-0118.bak`, 10 personel korundu.
- **Commit:** `4d4b8e3`

### 11. Deneme çalışanı ve kullanım kılavuzu
- **Neden:** Kullanıcı ms-ikc'ye girip denemek ve örnek verili bir HTML doküman istedi.
- **Ne yapıldı:** Canlıda sicil `DENEME`, kullanıcı `deneme` (personel Id 11; gerçek kişi değil, şifre burada yazılmaz). İşe giriş 01.12.2025, ücret girilmedi. `docs/kullanim-kilavuzu.html`: yerel örnek veriden 36 resimli, tek dosya.
- **Dikkat:** Deneme kaydı ücretsiz olduğu için bordroya alınmaz ama puantajda ve çalışan sayısında görünür. Deneme bitince işe giriş tarihi silinir ve hesap kapatılır.
- **Commit:** `25ef4b7`

## Kararlar
- Dışarıya (banka, kart firması, SGK) hiçbir şey otomatik gitmez. E-posta özeti varsayılan kapalı.
- Adsız ramak kalada kişi, saat ve dosya sahibi hiçbir yere yazılmaz.
- Anket sonucu 5 cevaptan önce görünmez.

## Açık kalanlar / sonraki adım
- Kullanıcı ilk yönetici hesabını açacak, kod dosyalarını silecek.
- Departman şef/müdürleri, tehlike sınıfı, 2027 yasal değerleri girilecek.
- Belge metinleri avukata, hediye/promosyon vergisi mali müşavire sorulacak.
- **PDKS yüz tanıma kullanıyor görünüyor:** son 60 günün 358 okutmasının hepsi `verify_type=15` (bildiğim ZKTeco kodunda yüz). Cihazdan teyit edilecek; KVKK 2026/921 gereği avukata sorulup karta geçiş düşünülecek.
- Yedek planı ve ikinci PDKS (192.168.1.3:8095) açık.
