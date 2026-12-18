# BactoRush — 2026-12-18

## Bağlam
Boş repo (yalnızca docs + .gitignore). Hedef: kabuk ekranlar planının Görev 1'i, Unity projesi kurulumu.

## Yapılanlar

### 1. Unity projesi ve depo
- **Neden:** Sonraki 9 görev derlenen, testli bir proje üzerinde yürür.
- **Ne yapıldı:** 2D URP şablonu (`--template 2d`) geçici kardeş klasörde (`BactoRushTmp`) üretildi, içeriği repo köküne taşındı. productName `Bacto Rush`, companyName `Kosecik`, yalnızca Portrait, paket `com.kosecik.bactorush` (script eval ile). Newtonsoft-json 3.2.2 `package add` ile; TMP Essentials `TMP_PackageResourceImporter.ImportResources(true,false,false)` yansıma çağrısıyla. Beş asmdef (Core, UI, Editor, Tests.EditMode, Tests.PlayMode).
- **Yazı tipi:** Lilita One'da ğ Ğ ş Ş İ yok (test kırmızı oldu) → Paytone One (başlık) + Poppins Bold (gövde); `FontAssetBuilder.cs` ile dinamik TMP atlası, kaynak TTF atlasa referanslı (build'e girer).
- **Dokunulan dosyalar:** `Assets/Game/Art/Fonts/*`, `Assets/Game/Editor/FontAssetBuilder.cs`, `Assets/Tests/EditMode/SetupTests.cs`, asmdef'ler, `.gitignore`, `README.md`
- **Komutlar:**
  ```bash
  unity projects create BactoRushTmp --path "X:/GitHub/Abdusselam" --editor-version 6000.6.7f1 --template 2d --no-cloud --non-interactive
  unity command package add --name com.unity.nuget.newtonsoft-json --confirm true --wait true --project-path <proje>
  unity run <proje> -- -executeMethod BactoRush.Editor.FontAssetBuilder.Build
  unity test <proje> --mode EditMode   # Editor kapalı olmalı (unity close)
  gh repo create BactoRush --private --source . --push
  ```
- **Sonuç / doğrulama:** EditMode 2/2 geçti, PlayMode 0 test ile tamamlandı, git temiz, private repo oluştu.
- **Commit:** `301321a` — Unity projesi kurulumu: 2D URP, asmdef'ler, TMP dinamik yazi tipleri, SetupTests

## Kararlar
- Başlık yazı tipi Paytone One (Türkçe glifler tam, statik, OFL).
- `unity test` açık Editor'u reddeder; test öncesi `unity close`.

## Açık kalanlar / sonraki adım
- Şablon artıkları (Welcome, iet-framework, SampleScene) duruyor; Görev 2'den devam.
