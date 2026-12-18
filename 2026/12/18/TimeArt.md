# TimeArt — 2026-12-18

Proje: `vuo-app/TimeArt` (zaman-tahmin antrenörü, React Native + SQLite, backend yok).
`TimeArt-app/timeart-app` (İK uygulaması) ile KARIŞTIRILMAMALI — o ayrı proje, günlüğü `timeart-app.md`.

## Bağlam
Yerel klasör `X:\GitHub\vuo-app\TimeArt` boştu (yalnız `.git`; yerel `dev` dalında commit yok, `origin/dev` çekilmiş).
Kullanıcı "eksik bir şey var mı, olsa iyi olur dediğin" diye genel denetim istedi. Kod değişikliği yapılmadı.
Son proje commit'i: `b93dce0` (Sprint 04 ekip tarafı kapanışı 2026-07-24, "yayına hazır, yayınlanmadı").

## Yapılanlar

### 1. Çalışma ağacını geri getirme ve doğrulama
- **Neden:** Belgelerdeki "yayına hazır" iddiasını temiz klondan yeniden üretmek.
- **Komutlar:**
  ```bash
  git checkout -B dev --track origin/dev
  cd app
  npm ci --cache .npm-cache --no-audit --no-fund     # 894 paket, ~10 sn (Node 24.19, npm 11.17)
  npx tsc --noEmit                                   # 0 hata
  npx eslint .                                       # 0 hata, 43 uyarı (baseline)
  npx jest --silent                                  # 99 suite / 1049 test / 77 snapshot yeşil, ~12 sn
  ```
- **Sonuç / doğrulama:** Sprint 04 raporundaki sayılarla birebir aynı. Android/iOS derlemesi ve cihaz denemesi bu turda YAPILMADI.
- **Commit:** yok (proje dosyası değişmedi).

### 2. Eksik denetimi (bulgular)

**Yayını engelleyenler**
1. **Ad/marka çakışması:** 16.12.2026'da aynı adla ayrı bir ürün (Time Art İK, `timeart.app`) açıldı. Bu uygulama da mağazada "TimeArt", paket `com.timeartapp`, geri bildirim adresi `geribildirim@timeart.app` (`app/src/constants/feedback.ts`). Karar gerekli: yeniden adlandır (tasarım sistemi zaten "Kalibre" adını taşıyor: `tasarim/_ds/kalibre-design-system-…`) ya da rafa kaldır.
2. **Uygulama ikonu yok:** `android/app/src/main/res/mipmap-*/ic_launcher*.png` RN şablonunun varsayılan Android robotu (görselle doğrulandı). iOS `AppIcon.appiconset` içinde yalnız `Contents.json`. `SplashScreen.tsx:79` "Logo placeholder".
3. **Release imzası yok:** `android/app/build.gradle` release tipi `signingConfigs.debug` kullanıyor; `signingConfigs.release` tanımlı değil; `enableProguardInReleaseBuilds = false`. `yayin-kontrol-listesi.md` §5'teki yapı koda girmemiş.
4. **Gizlilik politikası yok:** Sen > "Yasal not" satırı `disabled` (`YouScreen.tsx` ~449). Ş-10(b) ve hukuk E-2 açık. `yonetim/hukuk/` içinde metin yok.
5. **Cihaz kanıtları açık (5 aydır):** dogfood ≥1 gün, `adb bmgr` restore, iOS derleme + iCloud restore (TA-S22).
6. **iOS hazır değil:** bundle id `org.reactjs.native.example.$(PRODUCT_NAME…)`, `DEVELOPMENT_TEAM` yok, ikon yok, `Info.plist`te boş `NSLocationWhenInUseUsageDescription`, `CFBundleDevelopmentRegion = en`.

**Hatalar (kodda)**
7. **Geri bildirim Android 11+'da büyük olasılıkla çalışmaz:** `feedbackEmail.ts` `Linking.canOpenURL('mailto:…')` çağırıyor; `AndroidManifest.xml`'de `<queries>` yok (targetSdk 36). Paket görünürlüğü kuralı gereği `false` döner → "E-posta uygulaması bulunamadı". Testlerde `Linking` mock'lu. iOS'ta da `LSApplicationQueriesSchemes` yok. Cihazda DENENMEDİ.
8. **Sürüm üç yerde farklı:** `package.json` `0.0.1` (geri bildirim e-postasına bu yazılıyor), `YouScreen.tsx` sabit `'1.0'`, gradle `versionName "1.0"`.
9. **Ölçüm çıkmaz sokak:** opt-in soruluyor, olaylar yerel kuyrukta; `exportTelemetryEvents` yalnız testlerden çağrılıyor, hiçbir ekrandan değil. Ş-8'in "≥3 iş bitirenler ≥%25" eşiği ölçülemez (indirme ve D30 Play Console'dan gelir).
10. **JSON geri yükleme yapıştırma ile:** dışa aktarım dosya veriyor, içe aktarım JSON metnini `TextField`'a yapıştırtıyor (`YouScreen.tsx` içe aktarım modalı). Dosya seçici bağımlılığı yok.
11. **CSV "özel aralık" yok** (TA-S26 kabul kriterinde var; yalnız 30/90/Tümü).
12. **Belge–kod uyumsuzluğu:** minSdk kodda 24 (belgede 26), targetSdk 36 (belgede 35), APK 68 MB (belgede 120-150). Manifestte `INTERNET`; notifee çekirdeği ayrıca `INTERNET`, `ACCESS_NETWORK_STATE`, `SCHEDULE_EXACT_ALARM`, `FOREGROUND_SERVICE`, `RECEIVE_BOOT_COMPLETED`, `POST_NOTIFICATIONS` ekliyor (AAR manifesti açılarak doğrulandı).

**Olsa iyi olur**
13. `ErrorBoundary` yok, çökme raporu kanalı yok (yalnız Play Console vitals).
14. İş sonradan düzenlenemiyor (`JobDao`'da başlık/kategori/tahmin güncelleme yok); kategori yeniden adlandırma/silme DAO'da var, ekranı yok.
15. Tema seçici yok (yalnız sistem). FlatList geçişi (S4'ten YÜKSEK devir). R8/minify kapalı.
16. Yalnız Türkçe; metinler bileşenlere gömülü.

**Depo / süreç**
17. Kök README yok; `app/README.md` RN şablonu. Kurulum tarifi (JDK 17 yolu vb.) sprint raporlarına dağılmış ve `C:\sources\TimeArt` yolunu gösteriyor.
18. CI yok (`.github/` yok). Etiket yok. Tek dal `dev`.
19. `backlog.md` durum sütunu bayat (S2–S4 story'leri hâlâ "Bekliyor").
20. Artıklar: kökte `TimeArt Project Setup.zip`, `tasarim/.thumbnail`, `app/yonetim/sprintler/s3-denetim-envanteri.md` (kökteki ile farklı kopya), kullanılmayan `@react-native/new-app-screen` bağımlılığı.

## Kararlar
- Bu turda kod değiştirilmedi; bulgular kullanıcıya sunuldu. Ad kararı (madde 1) diğer işlerin çoğunu etkilediği için önce o bekleniyor.

## Açık kalanlar / sonraki adım
- Kullanıcı kararı: ad/marka (yeniden adlandır / rafa kaldır / aynen devam).
- Küçük düzeltmeler (kurul gerektirmez): `<queries>` + `LSApplicationQueriesSchemes`, sürüm tek kaynak, boş konum izni metninin silinmesi, artık dosyalar, kök README.
- Kurul gerektirenler: ölçüm kanalının akıbeti (uç nokta ya da opt-in ekranının kaldırılması), dosyadan içe aktarım, iş düzenleme.
