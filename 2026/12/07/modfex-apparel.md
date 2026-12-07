# modfex-apparel — 2026-12-07

## Yapılanlar

### Kontrol Panosu (yeni uygulama, mf-x.uzmanadres.com)
- **Neden:** Proje yöneticisi tek ekranda "kim işini yapmamış" görmek istedi; ana pano + 8 sekme (Finans, İK, Satınalma, Kesim, Bantlar, Hammadde Depo, Mamul Depo, Sevkiyat), sekmeler birlikte tek tek doldurulacak.
- **Kararlar (kullanıcı):** ayrı uygulama, ayrı port, Portal'a kart, mf-x yönlendirmesi; şimdilik yalnız Sentez rol 01 girer; yaklaşım A (FortiLog yapısı).
- **Ne yapıldı:** gitlab modfex-apparel/kontrolpanosu. .NET 10 minimal API + wwwroot. Kontroller `src/KontrolPanosu/kontroller/<sekme>/<kod>.sql` (başlıkta baslik.tr/en/ar, sorumlu, esik_saat, veritabani, sira); 5 dk'da bir çalışır, 30 sn/500 satır sınırı; renk gri/yeşil/sarı/kırmızı; kişi toplamı `kontroller/sorumlular.json` eşlemesiyle (Türkçe İ/ı farkı yok sayılır). Örnek kontrol: hammadde/karantina-48-saat (WI01+K, serili; UZM_Ayar okur kullanıcısına DENY olduğu için depo koduyla).
- **Dikkat:** kod klasörü `Cekirdek/` — `Kontroller/` ile `kontroller/` NTFS'te aynı klasör oluyordu.
- **Yayın:** `src\KontrolPanosu\yayinla.ps1` → C:\Server\KontrolPanosu, servis KontrolPanosu, port 8097; .env ilk kurulumda FortiMac .env (SENTEZ_*) + C:\Modfex\Vanna\ayar.json odbc (modfex_yz_okur) ile üretildi. nginx: portal/nginx.conf'a mf-x bloğu (yedek nginx.conf.yedek-20261207; nginx yerelde `nginx.exe -t` ile denendi; yeniden başlatma PowerShell'den `sc.exe \10.250.1.1 stop/start nginx`). Portal uygulamalar.json kartı. Kılavuz Dokuman/kilavuz/web/10-kontrol-panosu.md (u-web-10).
- **Doğrulama:** 41/41 test; mf-x/api/saglik ok, yetkisiz 401; diğer alan adları etkilenmedi; ekran sahte API ile görüntülendi (TR/EN/AR); --deneme canlıda 0 satır (karantinada seri yok, doğrudan sayımla tutarlı). Son gözden geçirme (opus): 0 kritik, 5 önemli düzeltildi, 9 küçük ertelendi.
- **Commit:** kontrolpanosu 4d5716d; portal "Kontrol Panosu: mf-x..."; dokuman 1e9731a + başlık düzeltmesi.

## Açık kalanlar
- Rol 01'li tek Sentez kullanıcısı `Sentez`; kullanıcıya 01 rolü verilmeden giremez.
- Sekmeler tek tek doldurulacak (İK/PDKS/Selvedge okuma yetkisi o turda, onayla).
- Ertelenen küçükler: SQL CompanyId filtresi, 500 satırda Cancel, kilitli dosya, negatif eşik, CSV formül, yayın betiği kopyalama hatası, 8 saat çerez.
- Kılavuz EN/AR çevirisi yok.

### Sentez özel raporları: koli ve seri (yeni repo sentezraporlar)
- **Neden:** Kullanıcı Sentez içinden 4 rapor istedi: koli yer (koli başına satır), koli renk/beden, parçalı koli, seri son durum.
- **Kararlar (kullanıcı):** Sentez özel rapor yöntemi (örnek `\10.250.1.1\SentezLive\Raporlar\Sipariş Listesi.xml`, menü `InventoryMenu.xml` > ÖZEL RAPORLAR > Özel Raporlar); yalnız stoktaki koliler (A); yer fiş satırlarından: giriş deposu/yeri +, çıkış deposu/yeri −, fiş 17 ve 200 dahil.
- **Bulgular:** BoxType URT/PK ayrımını tutmuyor (tür 1 içinde 13.812 rakam kodlu, 1.540 EXP/N20, 367 PK) → Tür koli kodu önekinden. Kolili fiş satırlarında raf hiç yok, fiş 200 hiç yok → Lokasyon şimdilik boş. Paketleme 130 çıkışı PK koli BoxId'siyle → eksi bakiyeler yok sayılır. Seri hareketinde TransactionType = fiş tipi (sayım 16) → ilk giriş = giriş deposu dolu en eski hareket. Rafsız çıkışın rafı kapatması için yer ancak depo toplamı > 0 ise sayılır.
- **Ne yapıldı:** gitlab modfex-apparel/sentezraporlar: `raporlar/*.xml` (4 rapor, CTE yok, yer tutucular WHERE'den sonra), `menu/ozel-raporlar.xml`, `yayinla.ps1` (her çalıştırmada saniyeli yedek `\10.250.1.1\SentezLive\_yedek\`, idempotent menü ekleme, hata olursa rapor+menü geri, menü .tmp ile yazılır, `-Hedef`/`-YalnizMenu` test parametreleri), `testler/` (pytest, canlı SentezCore salt okunur, bağımsız hesaplarla karşılaştırma + sentetik #ri tablosu).
- **Komutlar:** `python -m pytest testler -q` (35 geçti, 1 atlandı); `powershell -ExecutionPolicy Bypass -File yayinla.ps1`.
- **Sonuç:** Canlıda Koli Yer 941 satır, Parçalı 0, Seri 358 (273 sayım, 24 mal kabul, 61 hareketsiz). Rehber Genel.md + Dokuman/rehber/Genel.md (fba889f) güncellendi, Doküman Merkezi yayında.
- **Olay:** aynı dakikada iki yayın orijinal menü yedeğinin üzerine yazdı; orijinal eklenen 4 blok çıkarılarak geri oluşturuldu (`_yedek\20261207-1607`), betik düzeltildi.
- **Commit:** sentezraporlar 039d852.

## Açık kalanlar (raporlar)
- Raporların Sentez'de menüden açılıp filtreyle denenmesi (bu bilgisayarda Sentez yok).
- Ertelenen küçükler: R1/R2 depo filtresi ana yere bakar; BoxType filtresi yanıltıcı; Depo Kabul ilk giriş; fiş başlığı IsDeleted; küsurlu fark (+0); gerçek filtre testi.
