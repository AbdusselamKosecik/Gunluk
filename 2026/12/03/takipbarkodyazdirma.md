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
