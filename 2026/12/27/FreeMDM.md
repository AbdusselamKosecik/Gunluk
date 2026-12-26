# FreeMDM — 2026-12-27

## Bağlam
v0.1.2 sonrası istek: TimeArt'taki diller panele ve uygulamaya, ana dizine `llm.md`, resimli `README.md`,
Linux/Windows/macOS agent'ları için "yakında" notu.

## Yapılanlar

### 1. 11 dil (v0.2.0)
- **Neden:** Kullanıcı istedi. Liste canlı timeart.app'in `hreflang` kayıtlarından alındı:
  tr, en, de, fr, it, bg, az, hy, ka, ar, ur.
- **Panel:** Metinler `app.js` içinden `server/web/lang/<kod>.json` dosyalarına ayrıldı (97 anahtar, `{yer_tutucu}`, sayı alan
  metinlerde `Intl.PluralRules` biçimleri). `web.rs` bunları ikiliye gömüp `/lang/<kod>.json` ile sunar. Üstte ve girişte dil
  menüsü; ilk açılışta tarayıcı dili. ar/ur için sağdan sola düzen. `/enroll` sayfası aynı dosyaları kullanır (ES5).
- **Uygulama:** `values-<kod>/strings.xml`, dil seçici (`Language.java`: seçim yoksa Android'in dili), bildirimler de seçilen
  dilde. Düğmelerde otomatik büyük harf kapatıldı ("ŞIMDI", "DIL" hatası). Agent 0.2.0 / versionCode 3, 88 KB.
- **Komutlar:**
  ```bash
  cd server && cargo test && cargo build --release
  cd agent && ./gradlew assembleRelease lintRelease   # FREEMDM_KEYSTORE_PROPERTIES gerekli
  gh release create v0.2.0 dist/freemdm.exe dist/freemdm-agent.apk dist/SHA256SUMS.txt
  ```
- **Doğrulama:** 9 test (yeni: `every_language_is_complete`), lint. Panelin 5 sayfası 11 dilde tarandı: eksik metin/taşma yok.
  Android 14 ve 4.4 emülatör: kayıt, dil değiştirme, sistem dilini izleme; 14'te kurulum. 4.4'ün tarayıcısında `/enroll`.
- **Commit:** `564e57c` — Add nine languages, screenshots and llm.md

### 2. README ve llm.md
- `README.md`: 6 görsel (`docs/images/`), diller, "Coming soon: Windows, Linux, macOS". Görseller kurgusal verili yerel
  sunucudan alındı; canlı sunucunun verisi yok.
- `llm.md`: mimari, iş akışı, bozulmaması gereken kurallar, dil ekleme adımları, komutlar.

## Kararlar
- Sürüm GitHub'da yayınlandı; canlı sunucu (192.168.1.4) istenmediği için güncellenmedi, orada sunucu 0.1.1 ve agent 0.1.1 var.

## Açık kalanlar / sonraki adım
- Yeni 9 dilin çevirisi anadil konuşanlarca kontrol edilmedi.
- Canlı sunucuyu 0.2.0'a yükseltmek; PM67'de "Session relinquished" düzeltmesini denemek.
- Windows/Linux/macOS agent'ları henüz yok, yalnızca duyuruldu.
- 2026-12-26'dan: panel şifresi, imza anahtarı ve `C:\ProgramData\FreeMDM` yedeği.
