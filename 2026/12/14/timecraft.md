# timecraft — 2026-12-14

## Bağlam
Şikâyet: beden, SPI ve makine kesme sistemi doldurulup kaydediliyor, etüde geri girilince alanlar boş.

## Yapılanlar

### 1. Beden/SPI/kesme kaybı — inceleme (kod değişmedi)
- **Neden (güçlü bulgu, canlıda doğrulanmadı):** tabletteki v1.1 uygulama bu alanları gönderiyor; canlı 81'e en son kurulan sunucu
  sürümü `cf914ec`, alanlar ise `ced2b4a` ile geldi ve canlıya kurulmadı. Eski sunucu bilmediği JSON alanlarını hatasız yok sayıyor,
  dönen kayıtta alanlar olmadığı için tablet formu boşalıyor.
- **Kanıt:** 81'e kurulan `timecraft-publish-20261213/TimeCraft.dll` içinde `CutSystem`, `PanelMode`, `EtutPanel` yok, `OperationSeries` var.
  Güncel kodda alanlar tablet → API → servis → yanıt boyunca taşınıyor; `EtutSewingTests` 18/18 geçti.
- **Yapılamayan:** 192.168.3.228 bu makineden erişilemedi (81/84 ve ping zaman aşımı); canlı sürüm ve DB kolonlarına bakılamadı.

## Açık kalanlar / sonraki adım
- Onay + ağ erişimi gelince sırayla: `doc/sql/etut_schema.sql` → 81 ve 84 siteleri (`ced2b4a` / `8ea611e`) → kaydet/aç denemesi.
- O zamana kadar girilen beden/SPI/kesme değerleri sunucuda yok; yeniden girilmeleri gerekir.

### 2. Canlı kurulum: timecraft (81) `ced2b4a` + timecraft_Washing (84) `8ea611e`
- **Neden:** madde 1 doğrulandı: canlı DB'de yeni 7 kolon yoktu, 81 ve 84 `sizes` adresini tanımıyordu. Kullanıcı VPN'e bağlanıp onay verdi.
- **DB:** `doc/sql/etut_schema.sql` içinden yalnız 2026-12-13 bölümü tek işlemde çalıştırıldı (Study: Size, Spi, CutSystem, PanelMode,
  PanelFactor; Measurement: Panel; Media: Label). Makine/işlem tanımı bölümleri çalıştırılmadı. 313 etüt, 1.828 ölçüm, 566 medya aynı.
- **Paket:** temiz `git archive` kopyasından, canlıdaki çalışma zamanına sabitlenerek (bu PC'de SDK 11 gelmiş; sabitlenmezse 10.0.16 çıkar):
  ```bash
  dotnet publish TimeCraft.csproj -c Release -r win-x64 --self-contained true -p:RuntimeFrameworkVersion=10.0.12 -o <çıktı>
  ```
  → `X:\Gitlab\fredericTr\timecraft-publish-20261214`, `X:\Gitlab\fredericTr\timecraft_Washing-publish-20261214`
- **Kurulum:** WinRM; app_offline → havuz durdur → yalnız `TimeCraft.dll/.exe/.pdb` → başlat. Ayarlar ve App_Data'ya dokunulmadı.
- **Doğrulama:** iki sitede giriş 200, `sizes` 401 (yeni adres var), DLL özeti pakettekiyle aynı, olay günlüğünde kurulum sonrası yeni hata yok.
  Canlıda kaydet/aç denemesi YAPILMADI (kayıt bir kullanıcı adına geçmişe işlenirdi); kullanıcı tabletten deneyecek.
- **Geri dönüş:** `C:\Deploy\timeCraft-yedek-20261214-1219` ve `C:\Deploy\timeCraftWashing-yedek-20261214-1219` içindeki 3 dosya site klasörüne
  kopyalanır, havuz yeniden başlatılır. Yeni kolonlar kalabilir.

## Açık kalanlar (güncel)
- Kurulum maddesi kapandı. Etüt #313'te beden/SPI/kesme yeniden girilecek ve kalıcılığı kontrol edilecek.
- Sunucuda DataProtection anahtarları kalıcı değil: her yeniden başlatmada web oturumları düşer.

### 3. Dikim: gönderilen süre model kartlarında eski kalıyordu — kod hazır, CANLIYA KURULMADI
- **Neden:** 13.12 tasarımı onayda yalnız operasyon kartını (`Erp_Process`) yazıyordu. Kullanıcı kararı (14.12): süre işlemin geçtiği bütün modellere de yazılsın.
- **Canlı tespit (salt okunur):** 189.543 dikim rota satırının hepsinde `Erp_InventoryWorkStudy.StandartTime1` = kart (bizim dışımızda bir program taşıyor;
  SQL job/trigger/SP değil, `UpdatedAt`'i değiştirmiyor, bulunamadı). Eski kalan alan `StandartTimeActual`: 118.127 satırda karttan farklı.
  Etütten bugüne kadar tek gönderim var: 1293-6 (0,5814; 8 modelin 7'sinde 0,6632, birinde 0,1548).
- **Ne yapıldı:** `EtutSentezSync.WriteRoutesAsync`: `StandartTime1` = `StandartTimeActual` = SMV, `UD_SMV/UD_SMVF` = SMV × oran; onayla aynı transaction.
  Eski değerler aynı UPDATE'in OUTPUT'u ile yeni `UZM_ETUT_RouteTimeLog` tablosuna (geri dönüş). Web onay ekranı kaç modelin değişeceğini gösterir.
- **Tek seferlik:** `doc/sql/2026-12-14-gonderilen-dikim-surelerini-modellere-yaz.sql` (`@Uygula=0` listeler) → daha önce gönderilenler (1293-6).
- **Kapsam dışı:** Sentez ekranından ya da web Operasyon Düzenle/GSD'den değişen kartlar modellerdeki Actual'a taşınmaz.
- **Etkisi:** mobileverimlilik hedef süreyi `StandartTimeActual*60`'tan okur; kurulumdan sonra gönderilen işlemlerde hedef hemen değişir.

### 4. Tablet: fotoğrafı yakınlaştırıp işaretleme (1.2.0)
- **Neden:** küçük parçada sabit fotoğrafta iki noktayı tutturmak mümkün değildi.
- **Ne yapıldı:** `domain/PhotoZoom.kt` (koordinat hesabı), `MediaTabs.kt`: iki parmakla %100–%800 yakınlaştır/kaydır, − / + / Sığdır düğmeleri, tek parmak
  eskisi gibi işaretler; %200 üstünde 4096 px kopya yüklenir. İşaretler normalize koordinatla saklandığından sunucu ve eski kayıtlar değişmez.
- **Doğrulama:** iki projede 125/125 (5'i gerçek LocalDB'de), tablet birim testleri; LocalDB + emülatör uçtan uca: %633'te 60 px'lik parçanın uçları
  1–2 px sapmayla kaydedildi. Gerçek tablette denenmedi. Deneme DB'si silindi.
- **Commit:** timecraft `e533cbb`, timecraft_Washing `a23db5c`
- **Çıktılar:** `X:\Gitlab\fredericTr\EtutVision-debug-20261214-v1.2.apk`, `EtutWashing-debug-20261214-v1.2.apk`, `timecraft-publish-20261214b`
- **Derleme notu:** `jdk-21.0.8` bozuk; `JAVA_HOME="/c/Program Files/Android/openjdk/jdk-21.0.13.1"`.

## Açık kalanlar (14.12 öğleden sonra)
- Canlı kurulum onay bekliyor. Sıra: 1) `etut_schema.sql` içinden yalnız `UZM_ETUT_RouteTimeLog` (tablo yoksa onay hata verir)
  2) 81'e `timecraft-publish-20261214b` (TimeCraft.dll/.exe/.pdb) 3) tek seferlik betik 4) APK. 84'ün güncellenmesi gerekmez (davranışı aynı).

### 5. Madde 3 ve 4 yeniden istendi — kontrol (kod değişmedi, canlıya yazılmadı)
- 81 hâlâ `ced2b4a`, `UZM_ETUT_RouteTimeLog` yok. 1293-6: 8 modelin hepsinde StandartTime1 = 0,5814, StandartTimeActual eski (7'si 0,6632, biri 0,1548).
- `e533cbb` temiz kopyada: sunucu 125/125, tablet 47/47. Not: testler `--artifacts-path` ile proje dışına derlenirse `EtutRouteSyncTests` düşer (`Kok()` csproj arar).
- Kurulum kullanıcının onayını bekliyor (sıra: madde "Açık kalanlar (14.12 öğleden sonra)").

### 6. Dikim aralığı 1000–4999 — kod hazır, CANLIYA KURULMADI
- **Neden:** kullanıcı talebi (14.12): dikim yalnız 1000'ler değil, 1000'den 4999'a kadar. Yıkama 5000–5999 aynı.
- **Ne yapıldı:** `Etut/Domain/EtutScope.cs`: ilk hane aralığı (dikim 1–4, yıkama 5); Sentez deseni `[1-4][0-9][0-9][0-9]%`; DB süzgeci `'1' <= kod < '5'`.
  `Etut:OperationSeries` artık yalnız 1000 ya da 5000 kabul eder; canlı ayar (1000/5000) değişmez. Uyarı metinleri ve işlem kodu etiketi güncellendi.
- **Etkisi:** 2000–4999 etütleri 81'de listelenir/düzenlenir; onayda süre o işlemin kartına ve geçtiği bütün model rotalarına yazılır.
  Web Operasyon Düzenle/GSD de bu kartlarda Actual ve parçaları günceller.
- **Tablet:** liste sunucudan geldiği için APK değişmedi.
- **Doğrulama:** `dotnet test tests/TimeCraft.Tests` iki depoda 136/136.
- **Yapılamayan:** 192.168.1.22'ye bağlanılamadı; Sentez'de 2000–4999 arasında hangi ve kaç kart olduğu görülmedi.
- **Commit:** timecraft `d9e644a`, timecraft_Washing `0fe6136`

## Açık kalanlar (madde 6 sonrası)
- Canlı sıra aynı, ama `timecraft-publish-20261214b` ESKİDİ (e533cbb): 81 için `d9e644a`'dan yeni paket alınmalı. 84'ün güncellenmesi yalnız uyarı metni için, acil değil.
- Kurulumdan önce VPN açıkken 2000–4999 kartlarını listele (dikim dışı işlem var mı).

### 7. 2000–4999 kartları kontrol edildi, kurulum paketi hazır — CANLIYA KURULMADI
- **Canlı sayım (salt okunur):** 1xxx 2843 kart, 2xxx 763, 3xxx 65, 4xxx 0. 2xxx ceket/gömlek/üst, 3xxx astar. Ütü adlı kartlar ara kırım ütüsü;
  anahtar kelime aramasında paket/kesim bölümü işlemi görülmedi. Rota: 2xxx 3047 satır / 50 model, 3xxx 360 satır / 46 model. 2–4 serisinde etüt yok.
- `UZM_ETUT_RouteTimeLog` canlıda hâlâ yok.
- **Paket:** `d9e644a` temiz kopyasından `-p:RuntimeFrameworkVersion=10.0.12` ile `X:\Gitlab\fredericTr\timecraft-publish-20261214c`;
  canlıdaki `timecraft-publish-20261214`'ten kök DLL'lerde tek fark `TimeCraft.dll` (sha256 `64c8f32e…`).
- **Kalan:** kullanıcı onayı + sunucu şifresi → 1) RouteTimeLog tablosu 2) 81'e TimeCraft.dll/.exe/.pdb.

### 8. Canlı kurulum: timecraft (81) `d9e644a`
- **Onay:** kullanıcı 14.12 17:57'de şifreyi vererek onayladı.
- **DB (192.168.1.22 / SentezLive):** `doc/sql/etut_schema.sql` içinden yalnız `UZM_ETUT_RouteTimeLog` oluşturuldu (boş). Başka bölüm çalıştırılmadı.
- **Kurulum:** WinRM; `timecraft-publish-20261214c` → `C:\Deploy\timecraft-d9e644a`; app_offline → havuz durdur → yalnız `TimeCraft.dll/.exe/.pdb` → başlat. Ayarlar ve App_Data aynı.
- **Doğrulama:** 81 giriş 200, DLL özeti paketle aynı; canlı `api/etut/operations` 3671 işlem (1xxx 2843, 2xxx 763, 3xxx 65); olay günlüğünde yeni hata yok. 84 açık.
  Onay (karta + modellere yazma) canlıda DENENMEDİ: gerçek süreleri değiştirir.
- **Geri dönüş:** `C:\Deploy\timeCraft-yedek-20261214-1758` içindeki 3 dosya site klasörüne kopyalanır, havuz yeniden başlatılır. Tablo kalabilir.

## Açık kalanlar (güncel, madde 8 sonrası)
- Tek seferlik `doc/sql/2026-12-14-gonderilen-dikim-surelerini-modellere-yaz.sql` çalıştırılmadı: 1293-6 modellerde hâlâ eski StandartTimeActual.
- Tabletlere v1.2 APK (fotoğraf yakınlaştırma) kurulmadı. 84 `8ea611e`'de (yalnız uyarı metni farkı).
- İlk gerçek 2000'li/1000'li onaydan sonra `UZM_ETUT_RouteTimeLog` ve model süreleri kontrol edilecek.
