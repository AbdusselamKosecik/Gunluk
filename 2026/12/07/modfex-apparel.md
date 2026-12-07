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
