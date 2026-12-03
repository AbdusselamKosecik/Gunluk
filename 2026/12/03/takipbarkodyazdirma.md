# takipbarkodyazdirma — 2026-12-03

## Bağlam
Sahadan gelen etiket fotoğrafı (WhatsApp Image 2026-12-03 at 08.48.04): etikette demet numarası çıkmıyor, `LOT 1 \ ` satırı boş bitiyor.

## Yapılanlar

### 1. Demet no yer tutucusu eklendi
- **Neden:** "Demet No" = `Erp_WorkOrderProduction.UD_SerialNumber` (ExtraBarcodePrint grid başlığı). Sorgular bu alanı `VariantDetail.UD_SerialNumber`'a çekiyor ama `Form1.print()` hiçbir yer tutucuda onu değiştirmiyordu.
- **Ne yapıldı:** `print()` içine `{UD_SerialNumber}` ve `{DemetNo}` → `item.UD_SerialNumber` değişimi eklendi.
- **Dokunulan dosyalar:** `Form1.cs`
- **Sonuç / doğrulama:** MSBuild Debug derlemesi başarılı. Sahada test edilmedi.
- **Commit:** `6810bbd` — Etikete demet no yer tutucusu eklendi

## Kararlar
- Şablon (`kart.prn`) repoda yok, üretim makinesinde. Hangi yer tutucunun `\` sonrasında olduğu bilinmiyor; iki isim de desteklendi.

## Açık kalanlar / sonraki adım
- Üretim makinesindeki `kart.prn`'de `LOT ... \` satırına `{UD_SerialNumber}` (veya `{DemetNo}`) yazılmalı; şablon repoya eklenmeli.
- `\` sonrası şu an `{PartiNo}` ya da `{Exp}` ise o alanın DB'de neden boş olduğu kontrol edilmeli.

### 2. Release paketi
- **Neden:** Demet no düzeltmesini sahaya götürmek.
- **Komut:** `MSBuild TakipBarkodYazdirma.csproj /t:Rebuild /p:Configuration=Release /p:SignManifests=false` (ClickOnce sertifikası 52DC2AE9… bu makinede yok)
- **Çıktı:** Masaüstü `TakipBarkodYazdirma_2026-12-03.zip` → `TakipBarkodYazdirma.exe`, `.exe.config`, `Newtonsoft.Json.dll`. Kaynak commit `6810bbd`.
- **Not:** `kart.prn`, `bos.prn`, `Frederic\parameter.json` pakette yok; sahadakiler korunmalı.

### 3. Demet no değişikliği geri alındı
- **Neden:** Kullanıcı isteği. Sorun veri tarafında olabilir; teşhis için SQL sorgusu verildi (etiket kaydı, aynı emirdeki tüm demetler, ProcessId=12 kesim kaydı. `{Exp}` kesim kaydının Explanation1'inden geliyor).
- **Komut:** `git revert 6810bbd` → push
- **Commit:** `c7bc8c2` — Revert: Etikete demet no yer tutucusu eklendi
- **Sonuç:** Kod `57a52ee` ile aynı. bin\Release yeniden derlendi. Masaüstündeki `TakipBarkodYazdirma_2026-12-03.zip` geri alınan kodu içeriyor; kullanılmamalı.

## Açık kalanlar (güncel)
- SQL sonuçları gelince dolu ve boş demet karşılaştırılacak.

### 4. Exp alt sorgusunda PartiNo NULL kayıtlar atlandı
- **Neden:** Şablon satırı `{PartiNo} \ {Exp}`. Bir demette etikette `LOT 1 \ ` çıkıyordu, Exp boştu. Exp = `select top 1 Explanation1 ... ProcessId=12 and UD_SerialNumber eşit`, ORDER BY yok. Demetin birden fazla kesim kaydı olunca PartiNo'su NULL (açıklaması boş) kayıt seçilebiliyordu. Kullanıcı kararı: PartiNo NULL olanlar getirilmesin.
- **Ne yapıldı:** Üç Exp alt sorgusuna `and pp.PartiNo is not null` eklendi.
- **Dokunulan dosyalar:** `Form1.cs` (queryId satır 320, query satır 350), `ExtraBarcodePrint.cs` (satır 88)
- **Sonuç:** Release derlemesi başarılı. Masaüstündeki `TakipBarkodYazdirma_2026-12-03.zip` bu sürümle yenilendi (17:49). Sahada test bekleniyor.
- **Commit:** `d62fa9c` — Exp: PartiNo NULL olan kesim kayitlari atlaniyor

## Açık kalanlar (güncel)
- PartiNo dolu ama açıklaması boş birden fazla kesim kaydı olursa TOP 1 yine boş seçebilir. Gerekirse `and isnull(pp.Explanation1,'')<>''` ve ORDER BY eklenmeli.
