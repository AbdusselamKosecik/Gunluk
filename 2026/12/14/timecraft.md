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
