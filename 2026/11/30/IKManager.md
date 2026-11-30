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
