# IKManager — 2026-11-30

## Bağlam
Kullanıcı: "yeni bir repository oluştur, IKManager". Seçim: GitLab modfex-apparel grubunda, boş (yalnız README); içerik sonra planlanacak.

## Yapılanlar

### 1. Depo açıldı
- **Ne yapıldı:** `X:\Gitlab\modfex-apparel\IKManager` → `git init -b main`, README (kapsam henüz yok; ilgili depo `modfex-apparel/ik`), commit, `git push -u origin main` ile GitLab'ın push-to-create özelliğiyle `gitlab.com/modfex-apparel/IKManager` oluştu (push-to-create varsayılanı özel).
  ```bash
  git remote add origin git@gitlab.com:modfex-apparel/IKManager.git
  git push -u origin main
  ```
- **Sonuç:** `git ls-remote origin` main'i gösteriyor.

## Açık kalanlar
- Kapsam/tasarım: `ik` iskeletiyle ilişkisi (birleşme mi, ayrı ürün mü).

---

## Bağlam (2. oturum)
Hedef: Mısır fabrikası için İK + bordro uygulaması — takvim, departman, vardiya, Mısır resmi kuralları (vergi, sigorta,
İş Kanunu 14/2025), resmi/gayriresmi (sigorta onayı ~3 ay gecikir), eğitim, referans, haritadan ev adresi + servis durağı,
tutanak/ceza, yardım ve ekstra ödemeler; PDKS 192.168.0.2 (ZKBioTime); kişi veya toplu bordro, imzalı pusula.
Gün içinde kullanıcı ekledi: "DENDATA Employee Information Transfer Template.xlsx doc altında, DENDATA'ya aktaracaklarımız,
buna göre ayarla. PDKS'den sadece giriş-çıkışları alalım."

## Yapılanlar

### 2. Mevzuat araştırması ve hesap motorları
- **Neden:** Bordro Mısır kanunlarına göre doğru hesaplanmalı; motorlar veritabanından bağımsız ve test edilebilir olmalı.
- **Ne yapıldı:** Araştırma ajanlarıyla Kanun 91/2005 (+7/2024 dilimleri, 20.000 indirim, yüksek gelirde dilim atlama),
  148/2019 sigorta (%11/%18,75, 2025–27 alt/üst sınırlar), İş Kanunu 14/2025 (fazla mesai %35/%70 md.121, resmi tatil md.129,
  ceza listesi md.139, süreler md.144, devamsızlık md.166, kesinti sınırları %10/%25/5 gün), asgari ücret, 2026 tatilleri.
  Saf motorlar: `GelirVergisi`, `BordroMotoru`, `PuantajMotoru`, `MilliKimlik`, `IzinHakki`, `CezaMotoru`, `YasalParametreler`.
- **Dosyalar:** `src/IKManager/Hesap/*.cs`, `tests/IKManager.Tests/HesapTests.cs`, `docs/mevzuat.md` (kurallar + maddeler)
- **Sonuç:** 42 birim testi geçiyor. **Commit:** `9aa7daf` — Mısır bordro/puantaj hesap motorları ve testleri

### 3. Arka uç (ASP.NET Core 10 minimal API + Dapper + SQL Server)
- **Neden:** ServisPlanlama ile aynı yığın; aynı sunucu, Sentez kullanıcılarıyla giriş.
- **Ne yapıldı:** Kendi DB `IKManager` (Arabic_100_CI_AS, açılışta `db/tablolar/*.sql` GO'ya bölünerek idempotent çalışır).
  Tablolar: personel ve ekleri (eğitim, referans, belge, ücret geçmişi, sabit kalem), vardiya + atama, tatil, izin, puantaj
  (Elle bayrağı yeniden hesapta korunur), aylık kalem, borç/avans, tutanak→soruşturma→karar, bordro + satır (Detay JSON,
  imza), denetim. Tohum: 4 vardiya, 11 izin türü, 26 kalem (vergi/sigorta bayrakları), 14 belge türü, 23 ceza tanımı (Arapça),
  2026–27 tatilleri. Puantaj: vardiya başı−4 saat penceresi, ilk okuma giriş / son okuma çıkış. Bordro: günlük=aylık/30,
  saatlik=günlük/8, sigorta `basvuru` durumunda kesilmez, sonradan `SGK_FARK` taksitleri. ServisPlanlama DB'sine `Konum` ve
  `PersonelServis` yazımı.
- **Komutlar:** `IK_ENTEGRASYON=1 dotnet test` (gerçek veriyle uçtan uca)
- **Sonuç:** 354 kişi × 30 gün puantaj 4–8 sn; bordro hesaplandı. **Commit:** `56b78c3`

### 4. Arayüz, çıktılar, DENDATA, PDKS yalnız giriş-çıkış
- **Neden:** Kullanıcı DENDATA'ya personel aktarıyor; personel ana verisi IK'da olmalı, PDKS yalnız okuma kaynağı.
- **Ne yapıldı:**
  - `wwwroot`: TR/EN/AR SPA (`L("TR|EN|AR")`), personel kartı sekmeleri, Leaflet harita (i18n `L` Leaflet'i ezdiği için
    `window.Leaflet`), izin, tutanak, puantaj ızgarası (varsayılan ilk departman — tümü tek seferde ağırdı), bordro.
  - `yazdir.html`: Arapça/İngilizce pusula A4'e 2 (imza + parmak izi), departman imza listesi, para dökümü, tutanak formları,
    ceza yönetmeliği.
  - `003_dendata.sql`: PdksId, PacsNo, DENDATA alanları (adres 1-3, servis güzergâhı, sağlık karnesi, çalışma belgesi,
    ilk iş, prim/izin başlangıcı, devreden izin, UcretTipi net|brut, OdemePeriyodu, PuantajTipi sistem|elle), DendataIs.
  - `Veri/Dendata.cs`: şablon içe aktarma (SSN>0 → sigorta aktif; banka≠0 → banka ödemesi; kod eşlemeleri) ve dışa aktarma.
  - `Veri/BioTime.cs`: eşitleme kaldırıldı → `EslestirAsync` (PACS no ↔ emp_code, baştaki sıfırlar önemsiz) + okumalar.
  - `BordroMotoru.BrutBul`: net anlaşılmış ücret → brüt, ikili arama + kuruş düzeltme; `BordroIsi` UcretTipi='net'te kullanır.
  - Elle puantaj tipi: iş günü "çalıştı" sayılır. İzin bakiyesine devreden gün eklendi. Yeni personel ucu (Id ≥ 10.000.000).
  - `deploy/yayinla.ps1`, `servis-kur.ps1` (servis IKManager, port 8087), `appsettings.Production.ornek.json`.
- **Doğrulama:** Entegrasyon: DENDATA 23 yeni + 336 güncellenen, 175 iş, 0 hata; PDKS 362 eşli, 15 eşleşmeyen;
  puantaj 11.310 gün 8,6 sn; bordro 377 kişi (brüt 3,14 M, net 2,64 M). 000001: net 10.500 → esas brüt 13.088,39.
  Dışa aktarılan dosya orijinal şablonla python/openpyxl ile karşılaştırıldı: Working Data ve Salaries sayfaları 0 fark,
  Jobs List 177 satır aynı (ilk sürümde adı 35 karaktere kesiyordum → 64 fark; kesme kaldırıldı).
- **Commit:** `31c1cb1` — IK arayüzü, pusula/imza çıktıları, DENDATA aktarımı, PDKS yalnız giriş-çıkış

### 5. Gerçek DB'deki tarayıcı test verisi temizlendi
- `sqlcmd ... -d IKManager`: BorcKesinti, TutanakKesinti, BordroSatir, Bordro, Borc, Tutanak, AylikKalem, Izin, PersonelKalem,
  UcretGecmisi silindi; elle puantaj silindi. Sonra DENDATA içe aktarımı gerçek ücret/sigorta bilgilerini doldurdu.

## Kararlar
- Personel ana verisi IK'da; PDKS'den yalnız `iclock_transaction` okunur, kişi PACS no ile eşlenir (kullanıcı isteği).
- DENDATA "Net" ücret = tam ay net esas ücret; bordro brütü kendisi bulur.
- Sigorta onayı beklenirken prim kesilmez (varsayılan); onay sonrası fark taksitle.
- **DENDATA xlsx git'e eklenmedi**: 359 kişinin kimlik, banka ve sigorta numaraları var. `docs/` altında yerelde duruyor.
- `appsettings.Development.json` (DB parolası) git-ignore'da; dev girişi yalnız Development + `GelistirmeGirisi`.

## Açık kalanlar / sonraki adım
- Sunucuya kurulum (192.168.0.2): `deploy\yayinla.ps1` → `servis-kur.ps1`, appsettings.Production.json doldurulmalı.
- 15 IK personeli PDKS'de eşleşmedi (PACS no kontrol); 18 aktif kart şablonda yok (ayrıldıysa çıkış tarihi).
- Mevzuat: sağlık sigortası (İskenderiye) ve 2027 dini bayram tarihleri doğrulanmalı; mali müşavir teyidi.
- `.remember/` hafıza, istenirse.

### 6. Canlı kurulum: servis + nginx mf-ik.uzmanadres.com (21:15)
- **Neden:** Kullanıcı: "0.2'ye servis olarak yükleyip mf-ik.uzmanadres.com yönlendirebilir misin nginx'den"; giriş diğer projeler gibi Sentez'den.
- **Bulgu:** Sunucu MODFEXSRV 192.168.0.2, WinRM (`Import-Clixml ~\srv02.cred`). Servisler NSSM ile `C:\Server\<Ad>`. nginx `C:\Server\Nginx` (servis `nginx`, LocalSystem). DNS `mf-ik` zaten Cloudflare'de (172.67.205.48 / 104.21.66.145). **8087 OnayMerkezi.exe'de** → IKManager **8089**.
- **Ne yapıldı:**
  - Yerelde `dotnet publish -c Release -o publish/ikmanager` (appsettings.Development.json silindi), zip → `Copy-Item -ToSession` → `C:\Server\IKManager`.
  - `appsettings.Production.json` sunucuda ServisPlanlama'nın bağlantılarından türetildi (DB IKManager, BioTime, ServisPlanlama, SentezCore; YoneticiKodlari aynı: Sentez, ADM-01..03). Parola sunucudan çıkmadı.
  - NSSM: `nssm install IKManager C:\Server\IKManager\IKManager.exe`, AppDirectory, otomatik başlangıç, log `C:\Server\IKManager\log` (10 MB döndürme). Güvenlik duvarı `IKManager HTTP 8089` (LocalSubnet).
  - nginx.conf yedek `C:\Server\_yedek\nginx.conf-20261130-2017`; `server_name mf-ik.uzmanadres.com` → `proxy_pass http://127.0.0.1:8089`, X-Forwarded-Proto https, client_max_body_size 20m, proxy_read_timeout 300s. `nginx -t` başarılı; `nginx -s reload` "Access is denied" (servis LocalSystem) → `Restart-Service nginx`.
  - Kod: `UseForwardedHeaders` (XForwardedFor|Proto, yalnız loopback) → çerez Secure; port 8089; servis-kur.ps1 BOM.
- **Doğrulama:** Açılışta 001/002/003 betikleri uygulandı, Production. `https://mf-ik.uzmanadres.com/giris.html` 200; Sentez/1 → 200 `rol: yonetici`, çerez `secure; samesite=strict; httponly`; pano 377 aktif; yanlış parola 400; `/api/oturum/gelistirme` 404 (üretimde yok). mf-service ve mf-s nginx yeniden başlatma sonrası 200.
- **Commit:** `101507c` — Canlı kurulum: port 8089, nginx arkası forwarded başlıklar

## Açık kalanlar (güncel)
- Güncelleme akışı: yerelde publish → zip → `C:\Server\_guncelleme` → Stop-Service IKManager → robocopy (appsettings.Production.json hariç) → Start-Service.

### 7. Tek komut güncelleme betiği (21:20)
- **Neden:** Kullanıcı: "sen yapar mısın, üst dizindeki biliyordu bilgileri" → üst dizinde `onaymerkezi/yzsorgu/kur.ps1` aynı yolu kullanıyor (WinRM + `$env:USERPROFILE\srv02.cred`).
- **Ne yapıldı:** `deploy/guncelle.ps1` (BOM'lu, PS 5.1): yerelde publish → zip → `Copy-Item -ToSession` `C:\Server\_guncelleme` → yedek `C:\Server\_yedek\IKManager-<zaman>` → Stop-Service → robocopy (/XF appsettings.Production.json nssm.exe /XD log) → Start-Service → `127.0.0.1:8089/giris.html` 90 sn sağlık kontrolü; başarısızsa yedeği geri kopyalar ve hata günlüğünü gösterir. Son 5 paket/yedek tutulur. `-PublishYok` seçeneği.
- **Komut:** `powershell -ExecutionPolicy Bypass -File deploy\guncelle.ps1`
- **Doğrulama:** Canlıya gerçekten çalıştırıldı: "TAMAM ... yedek C:\Server\_yedek\IKManager-20261130-2120", genel adres 200, Sentez/1 girişi 200.
- **Commit:** `208aaee` — deploy/guncelle.ps1

### 8. Sözleşme geçmişi, taranmış evrak, değişmez geçmiş (22:00–22:25)
- **Neden:** Kullanıcı: "Geçmiş sözleşmelerini görmemiz lazım, maaşlar ona göre. Her zaman history'yi ve taranmış evrakları tutmamız lazım." Ardından: "net maaş sözleşmeyle belirleniyor."
- **Tespit:** Sözleşme yalnız kartta tek alan (üstüne yazılıyordu); bordro her zaman güncel ücreti kullanıyordu (geçmiş ay yeniden hesapta yanlış ücret); belgede yalnız "teslim" işareti vardı, dosya yoktu. SQL Server 2022 Developer → temporal tablo var, 10 GB sınırı yok, C: 600 GB boş.
- **Ne yapıldı:**
  - `db/tablolar/004_tarihce.sql`: `Sozlesme` (Neden ilk|yenileme|zam|terfi|degisiklik, Tur, Baslangic=yürürlük, Bitis, DenemeBitis, Gorev, DendataIsKodu, DepartmanId, TemelUcret, UcretTipi net|brut, SigortaUcreti, Fesih*, Iptal+IptalNedeni); `UcretGecmisi` + Gecerlilik/UcretTipi/SozlesmeId; `Dosya` + `DosyaIcerik` (varbinary(max), Sha256, Silindi/Silen/SilmeNedeni); temporal (HIDDEN GecerliBas/GecerliBit, geçmiş `tarihce` şeması): Personel, PersonelKalem, PersonelBelge, Sozlesme, UcretGecmisi. Geçiş: 377 kartın mevcut sözleşme+ücreti "ilk" sözleşme (Giren='gecis'); eski ücret satırları bu sözleşmeye bağlandı.
  - `Hesap/UcretDonemi.cs`: dönemi sözleşme dilimlerine böler (ay içinde zam → takvim günü; aynı gün iki kayıtta sonraki; ay içinde işe giriş → ilk kayıt baştan). 8 test.
  - `Is/BordroIsi.cs`: ücret sözleşmeden; her dilim net ise BrutBul ile brüte, gün ağırlıklı esas ücret; birden çok dilimde uyarı; sözleşmesiz eski kartta karttaki ücret + uyarı.
  - `Is/SozlesmeIsi.cs`: Ekle/Düzelt/İptal/Fesih (+isteğe bağlı işten çıkış); denetim: deneme ≤ 3 ay (md. 90) hata, brüt < asgari, ücret düşüşü, kilitli bordro dönemi etkileniyor uyarısı. `KartEsitleAsync`: kart = bugün yürürlükteki sözleşme; yalnız farklıysa (EXCEPT) günceller; açılışta ve personel listesinde de çalışır (ileri tarihli zam günü gelince karta geçer). Guncelleyen = "sözleşme: <kullanıcı>".
  - `Api/ArsivUclari.cs`: sözleşme uçları (yazma yalnız yönetici), dosya yükle (imza baytlarından PDF/JPEG/PNG/TIFF/WEBP, 20 MB, aynı SHA tekrar yok, bağlı kaydın kişiye aitliği kontrolü, belge taraması teslim sayılır), görüntüle (no-store, nosniff, CSP sandbox, denetime yazılır), sil = işaret + neden (yönetici), `/tarihce` (FOR SYSTEM_TIME ALL farkları; İK'ya ücret alanları gizli), `/tarihce/{an}` (AS OF).
  - `PersonelUclari` PUT artık sözleşme/ücret alanlarını yazmaz (eski p ile ezme riski); yalnız ödeme bilgileri.
  - `Veri/Dendata.cs`: ücret/sözleşme farkı sözleşme kaydı (ilk/yenileme/değişiklik); `KosulluGuncelle` → yalnız değişen kart UPDATE (temporal gürültüsü yok).
  - Arayüz `js/arsiv.js`: Sözleşmeler sekmesi (durum rozeti, bitişe kalan gün, yeni kayıt yürürlükteki sözleşmeden dolu, düzelt/feshet/iptal, imzalı tarama), Değişiklik geçmişi sekmesi, `dosyaKutusu` (sürümler, silinenleri göster); belgeler tablosunda 📎 tarama, eğitimde sertifika, tutanakta imzalı evrak. Kartta ücret ve sözleşme alanları salt okunur.
  - nginx `client_max_body_size 25m` (yedek `C:\Server\_yedek\nginx.conf-20261130-22xx`).
- **Doğrulama:**
  - Birim testleri 51/51.
  - Yerelde 000001: 15.11 zam 12.000 net → bordro uyarısı "01.11–14.11 10.500; 15.11–30.11 12.000", net anlaşma 11.300 = (10500×14+12000×16)/30 ✓; 4 aylık deneme reddedildi.
  - Evrak: tekrar yükleme aynı Id, sahte .pdf reddedildi, başka kişinin sözleşmesine yükleme reddedildi, kimlik taraması KIMLIK teslim=1, nedensiz silme reddedildi, silinen yalnız "silinenleri göster"de.
  - Entegrasyon: DENDATA 2. aktarım "0 yeni, 0 güncellenen, 359 değişmeyen, 0 sözleşme kaydı", tarihce.Personel büyümedi; bordro toplamları önceki çalıştırmayla aynı (brüt 3.140.402,66 / net 2.642.593,29).
  - Test kayıtları gerçek DB'den silindi (sözleşme 378, dosya 1-2, KIMLIK satırı, 202611 taslak, gelistirici denetim); temporal geçmişten de: `SYSTEM_VERSIONING = OFF` → DELETE tarihce.* → ON. Not: OFF ve DELETE aynı batch'te olamaz (Msg 13560) → GO; filtreli indeks için `sqlcmd -I`.
  - Canlı (`deploy\guncelle.ps1`, yedek `C:\Server\_yedek\IKManager-20261130-2222`): giriş 200, 000001 sözleşme 1 kayıt (ilk 01.01.2026 10.500 net), ücret geçmişi, tarihce, dosyalar, arsiv.js 200.
- **Commit:** `8e99880` — Sözleşme geçmişi (ücretin kaynağı), taranmış evrak arşivi, temporal geçmiş

## Kararlar (ek)
- Net maaşın tek kaynağı sözleşme (kullanıcı). Zam/terfi/yenileme = yeni sözleşme kaydı; kart salt okunur.
- Evrak DB içinde (varbinary): DB yedeğiyle birlikte gider, ayrı klasör kaybolamaz.
- "Hiç silme": sözleşme iptal, dosya işaret; temporal ile her eski hal DB'de.
- Kilitli aya geriye dönük zam: bordro yeniden hesaplanmaz, uyarı → fark aylık kalemle.

## Açık kalanlar (ek)
- **Veritabanı yedeği:** sunucuda .bak bulunamadı (Program Files altında). Evrak artık DB'de → IKManager için düzenli tam yedek + yedeğin başka diske/buluta kopyası kurulmalı.
- 18 kartın sözleşme ücreti 0 (DENDATA şablonunda yoklar) → ilk sözleşmeleri girilmeli.
- Ücret geçmişi zaman damgaları: tarihce UTC → tarayıcı saati; sözleşme Kayit sunucu saati (Mısır). Mısır'da ikisi aynı görünür.

### 9. Pano: cinsiyet ve engelli oranı grafikleri, son 30 günde ayrılanlar (22:45)
- **Neden:** Kullanıcı: "Dashboard'da kadın/erkek oranı, engelli/sağlam oranı grafik şeklinde olabilir; son 30 gün çıkanları da ekler misin."
- **Ne yapıldı:**
  - dataviz skill: tek bütünün 2-3 parçaya bölünmesi → pasta değil "tall segmented bar" (28px, 4px köşe, 2px yüzey boşluğu, oran blok başında beyaz; sığmazsa lejantta; hover/focus ipucu; aria-label; tablo görünümü). Renkler `scripts/validate_palette.js` ile: mavi #257de0 / turuncu #f47230 açık #ffffff, koyu #338ced / #e76624 #1a2029 → PASS (açıkta turuncu kontrast 2.88 WARN → görünür etiket + tablo). İki grafik farklı renk kullansın diye sarı ve mor denendi: turuncu↔sarı ΔE 3.5 (deutan), mavi↔mor ΔE 1.4 (protan) FAIL → her kart kendi lejantıyla kategorik 1-2. Bilinmeyen cinsiyet nötr gri.
  - `RaporUclari` pano: Erkek, CinsiyetYok, Engelli sayıları; `Ayrilan` (IstenCikis son 30 gün: kişi, görev, giriş, çıkış, kıdem günü, neden).
  - `pano.js`: `bolmeliCubuk`, `kidem`, "<%1" (1/377 "%0" görünüyordu), engelli kotası Kanun 10/2018 md. 22 (%5, 20+ çalışan: gereken 19, mevcut 5 → kırmızı), aylık devir oranı, "Son 30 gün ayrılan" sayaç kartı.
  - CSS: `.kart + .kart { margin-top }` ızgarada yan yana kartları 14px kaydırıyordu (uyarı kartları dahil) → `.izgara > .kart + .kart, .sayac > .kart + .kart { margin-top: 0 }`.
- **Doğrulama:** Yerelde açık/koyu ekran görüntüsü; kartlar aynı hizada (top 260/260); ayrılan listesi yalnız tarayıcıda sahte 2 satırla çizildi (DB'ye yazılmadı) — gerçekte son 30 günde ayrılan 0. Canlı (`guncelle.ps1`, yedek `IKManager-20261130-2249`): pano 377 aktif, 173 K / 203 E / 1 boş, engelli 5.
- **Commit:** `4d479a1`

## Açık kalanlar (ek)
- Engelli kotası: 377 çalışanda en az 19 engelli gerekli, kayıtlı 5 (DENDATA Status=1). Kartlardaki "Engelli" işaretleri kontrol edilmeli.
- Ayrılanlar listesi kartta "İşten çıkış" tarihi girilince dolar (DENDATA'da çıkış alanı yok).
