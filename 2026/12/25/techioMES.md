# techioMES — 2026-12-25

## Bağlam
Kullanıcı bildirimi: Veri Girişi > "Toplu Değiştir" operasyon değişiminde her şeyi değiştiriyor. İstenen: sipariş seçilsin, yalnız o sipariş değişsin; ayrıca tamirler mi sağlamlar mı değişecek seçilsin.
Başlangıç: `829c3ec`.

## Yapılanlar

### 1. Toplu Değiştir: sipariş ve sağlam/tamir seçimi
- **Neden:** `BulkChange` yalnız gün + personel + operasyona göre süzüyordu; tüm siparişler, sağlam ve tamir birlikte değişiyordu.
- **Ne yapıldı (API):** `POST api/TransectionsFrederic/BulkChange` isteğine `SourceOrderId` (Guid?) ve `IsRepair` (bool?; true = tamir, false = sağlam) eklendi. `TargetOperationId` doluysa ikisi de zorunlu, yoksa 400 + mesaj. Süzgeç: `OrderVariant.OrderItem.OrderId` ve `Transections.IsRepair`.
- **Ne yapıldı (UI):** `BulkChangeModal.vue`'ya "Sipariş" ve "Sağlam mı, tamir mi?" alanları. Etiket hedef operasyon seçilince "(zorunlu)" oluyor. Onay metninde sipariş ve kayıt türü yazıyor.
- **Ek düzeltme:** `SelectInput`, `changeMethod`'u yalnız `@option:selected`'da çağırıyor; alan X ile temizlenince önizleme eski kapsamla kalıyordu. Sıfırlama artık kapsamı izleyen tek `watch` (`scopeKey`) ile.
- **Dokunulan dosyalar:** `TransectionsListResponse.cs`, `TransectionsFredericController.cs`, `ui/.../frederic-productivity-entries/components/BulkChangeModal.vue`, `docs/Techio-MES-ve-LocalServer-Bilgi-Dosyasi.md`
- **Doğrulama:** backend ve UI derlemesi hatasız. Gerçek controller geçici LocalDB'de (`BulkChangeTest_Gecici`, silindi) 11/11 senaryo geçti. Pencere, sahte API ile başsız Chrome'da tıklanarak denendi, hepsi geçti. Canlı DB'ye dokunulmadı.
- **Commit:** `b9cb379` — Toplu Degistir: operasyon degisiminde siparis ve saglam/tamir secimi zorunlu

## Kararlar
- Yalnız personel değişiminde iki seçim isteğe bağlı (boş = hepsi): kişi gün boyu yanlış kartla çalıştıysa siparişler tek tek seçilmesin.
- "Hepsi" seçeneği operasyon değişiminde yok; ikisi de değişecekse iki kez yapılır.
- Sağlam = `IsRepair=0`. O siparişteki kayıp zaman ve kaçak satırları da sağlam tarafında değişir.

## Açık kalanlar / sonraki adım
- 192.168.1.69'a (`UZM_WEB`) kurulmadı. API ve UI birlikte kurulmalı; tarif 2026/12/21 "69'a kurulum".
- Eski ekranla fazladan değişmiş kayıtlar düzeltilmedi (izi `ChangedExp` = "TOPLU: ...", ama eski operasyon saklanmıyor).

## Kurulum (13:12-13:33) — kullanıcı: "69 ile Sürme'yi güncelle"
- **Paket:** `b9cb379`, tarif 2026/12/09 "Paket" ile aynı (publish self-contained single-file, wwwroot=ui/dist). exe SHA256 `04899ec0…6207`. Yerelde `console` ile denendi: `/` 200, `/api/Shifts` 401, `BulkChange` 401.
- **Sürme (192.168.10.58) KURULDU:** servis `UZM Web Service` → `C:\Uzm\service\Techtsio.Presentation.exe`, port 81. Önceki sürüm 9 Aralık paketi (`c46e1dc`). Erişim: `srv69.cred` (aynı etki alanı), SMB + `sc.exe`.
  - Yedek `C:\Uzm\service-yedek-20261225` (exe, endpoints.json, appsettings.json, web.config, wwwroot); eski exe `Techtsio.Presentation.exe.old-20261225`.
  - Sıra: yedek + `.exe.new` yükle (servis açıkken) → durdur → adları değiştir, endpoints.json ve wwwroot kopyala → başlat. Kesinti ~58 sn. appsettings.json'a dokunulmadı.
  - Doğrulama: exe hash = paket, wwwroot tam, `/` 200, `/api/Shifts` 401, yayındaki js'te `SourceOrderId` var.
  - 9 Aralık'tan beri birikenler de geldi: Excel ondalık (`bbe6ecd`), rota SZ ondalık (`0bd5a7b`), aynı demet no'da eski kartları ez (`1c39d9c`). SQL değişikliği gerekmedi.
  - **Geri dönüş:** servisi durdur, `.old-20261225` exe'yi ve yedekteki wwwroot + endpoints.json'u geri koy, başlat.
- **69 (192.168.1.69) KURULMADI:** yedek (`C:\Techsio\Web-yedek-20261225`) ve `Techtsio.Presentation.exe.new` hazırlandı; geçişten hemen önce sunucu ağdan düştü (81/445/1433/3389/5985 ve ping yok). Servise dokunulmamıştı, eski sürüm (`1c39d9c`) duruyor. Aynı anda Sentez 192.168.1.22 de erişilemez; 1.3, 1.4, 1.10 açık. Sebep bilinmiyor.

### 69 KURULDU (13:43) — sunucu 13:38'de geri geldi
- Kesinti sonrası: 69 ve Sentez (1.22) ikisi de açık, `UZM_WEB` ve SQL çalışıyordu, dosyalar yerindeydi. Kesintinin sebebi bilinmiyor.
- **Yöntem (Sürme'dekinden iyi, kesinti ~2 sn):** exe → `.exe.new`, wwwroot → `wwwroot.new`, endpoints.json → `endpoints.new` servis çalışırken yüklenir; servis durunca yalnız ad değişir (eskiler `.old-20261225`), sonra başlatılır.
- **İlk deneme başarısız:** betikteki fonksiyonun adı `Ren` idi; PowerShell'de `ren` = `Rename-Item` takma adı ve fonksiyondan önce gelir. Hiçbir dosya değişmedi, servis eski sürümle yeniden açıldı (fazladan bir kısa kesinti). Ad `Rename-LiveItem` yapıldı, yerelde geçiş + geri dönüş provası yapıldı.
- **Doğrulama:** servis Running, `/` 200, `BulkChange` 401 (oturumsuz), yayındaki js'te `SourceOrderId` var, appsettings.json değişmedi.
- **Geri dönüş:** `UZM_WEB` durdur, `.old-20261225` adlı exe, wwwroot ve endpoints.json'u eski adlarına çevir, başlat. Ayrıca `C:\Techsio\Web-yedek-20261225`.
- **Açık:** iki sunucuda da oturum açılıp ekrandan denenmedi.
- **69 günlüğünde görülen (kurulumdan önce, düzeltilmedi):** 09:08:59 ve 09:10:17'de kart gönderiminde `UPDATE Cards SET IsDeleted` iki kez hata verdi (~3,5-4 sn sonra; logda exception metni yok, sebep bilinmiyor). İkincisi 21.12'de eklenen "aynı demet no'da eski kartları ez" sorgusu. 16-24 Aralık günlüklerinde yok. Sabahki gönderimin kartları kontrol edilmeli.
- Uygulama günlüğü girişte jwtToken ve refreshToken'ı açık yazıyor (`Authenticate Start` satırları); kapatılmalı.
