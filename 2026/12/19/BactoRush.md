# BactoRush — 2026-12-19

## Bağlam
- Dünkü dosya: `2026/12/18/BactoRush.md` (kabuk ekranları + oynanışın görev görev kayıtları). Bu dosya,
  gece yarısından sonra biten **oynanış turunun kontrolcü özeti**dir: ne yapıldı, hangi sırayla, hangi
  kararlarla, nasıl doğrulandı.
- İstek: kabuk teslim edildikten sonra kullanıcı "tamam devam et" dedi. Sıradaki adım olarak gerçek
  oynanış seçildi (bakteriyi yerleştir, besin ye, büyü, çoğal, seviye geç). Kullanıcının kuralı: işi
  ajanlar yapar, kontrolcü yalnızca denetler; model işe göre seçilir.
- Başlangıç: `BactoRush` deposu `main` dalında `6d47c91`; oynanış sahnesi yer tutucuydu.

## Yapılanlar

### 1. Tasarım ve plan
- **Neden:** Kullanıcının elinde yalnızca tek cümlelik fikir vardı; ajanların yapabileceği kadar kesin
  kurallar gerekiyordu.
- **Ne yapıldı:** Oyun kavramı kontrolcü tarafından seçildi: petri kabına **bir** bakteri bırakılır; algı
  menzilindeki besine yüzer, yer, kütle eşiğinde bölünür; oyuncunun sınırlı sayıda "çağrı" dokunuşu vardır
  (koloniyi bir noktaya çeker); antibiyotik bölgeleri hasar verir; süre bitmeden hedef hücre sayısına
  ulaşılırsa kazanılır. Lab geliştirmeleri (hız, boy, bölünme, kalkan) benzetimi etkiler.
- **Dokunulan dosyalar:** `docs/superpowers/specs/2026-12-18-oynanis-design.md`,
  `docs/superpowers/plans/2026-12-18-oynanis.md` (3 görev).
- **Commit:** `3a01ec7`

### 2. Üç görev, her biri ayrı ajan + ayrı inceleme
| # | Görev | Yapan | İnceleyen | Commit |
|---|---|---|---|---|
| 1 | Motorsuz, belirlenimci benzetim (`BactoRush.Gameplay.Sim`), seviye üretici, `gameplay.json`, iki bot, denge testleri | Opus | Sonnet (onay) | `0223ac9` |
| 2 | Oyun sahnesi: kap görünümü, dokunma, üst bilgi, duraklat, kabuk bağlantısı | Opus | Sonnet (2 önemli bulgu) | `1f2f6b5` |
| 3 | Oyun hissi, okunurluk, denge, benzetim sağlamlaştırma + Görev 2 bulguları | Opus | Sonnet (2 önemli bulgu) | `7485b75` |
| — | Görev 3 düzeltme turu | aynı Opus | Sonnet (temiz) | `39512ed` |
| — | Tüm oynanışın genel incelemesi | — | Opus (0 kritik, 3 önemli, 8 küçük) | — |
| — | Son düzeltme dalgası (tek ajan) | Opus | Sonnet (temiz) | `4ee8df8`, `9cb03d1` |

- **Yöntem:** her görev için plan metninden bir "brief" dosyası, ajan raporu dosyaya, inceleme için
  yalnızca kod/veri farkını içeren paket (`git diff -U10 BASE HEAD -- '*.cs' '*.json' '*.asmdef' '*.md'`;
  sahne, prefab, PNG ve `.meta` hariç). Kontrolcü her görsel görevden sonra ekran görüntülerine baktı.
  Çalışma klasörü `.superpowers/sdd/2026-12-18-oynanis/` git dışındaydı ve iş bitince silindi; kalıcı
  kayıt bu günlük, commit'ler ve depodaki belgelerdir.

### 3. İncelemelerin bulduğu ve düzeltilen gerçek hatalar
- **Bozuk `gameplay.json` oyuncuyu sıkıştırıyordu** (iki yerde: oyun sahnesi ve seviye başlatma
  penceresi). Şimdi: pencerede düğmeler her şeyden önce bağlanır, hedef satırı gizlenir; sahne açılamazsa
  `GameplayLauncher.Abort()` ile cansız kayıpsız Ana Sayfa'ya dönülür.
- **Çağrı hakkı göstergesi beş yuvayla sabitti** → yuvalar seviyenin hak sayısından kurulur.
- **Olay teslimi:** adım sırasında olaylar kuyruğa alınır, kurallar bittikten sonra teslim edilir; işleyici
  içinden `Step/Quit/Rally` çağırmak sonucu değiştiremez, olaylar iki kez gelmez.
- **Bölünme iyileştiriyordu** (antibiyotikten kaçış yolu) → yavru, ananın canını devralır.
- **Kazanılamaz seviye saati bekletiyordu** → kalan besin iyimser hesapla bile hedefe yetmiyorsa seviye
  hemen "besin tükendi" ile biter. Sınır: `canlı + ⌊(Σ kalan besin + Σ(kütle − başlangıç kütlesi)) /
  (bölünme kütlesi − başlangıç kütlesi)⌋ < hedef`.
- **Bitiş anı koruması:** Won/Lost olayı bir hata yüzünden düşse bile denetleyici bitişi kendi görür.
- İki parmak tek çağrı harcar; sindiren hücre "çiğner"; süre her yerde `d:ss`.

### 4. Okunurluk ve denge (Görev 3'ün özü)
- **Neden:** Görev 2 sonunda oyun çalışıyordu ama şema gibi görünüyordu (hücreler ~40 px, kap boş).
- **Ne yapıldı:** hücreler 1080 genişlikte ~99 px, gözlü/kirpikli karakter; besin boyu ayardan türetilir
  (küçük 30 px, büyük 51 px); çizilen her boy `gameplay.json`'dan gelir. Büyük hücrelerle seviye 1–8
  saniyede bitince üç kural eklendi: **sindirim süresi** (`digestSeconds` = 3), **hücreler bölgedeki besine
  kendiliğinden yönelmez**, **bölünme iyileştirmez**. Süre sınırı hedefle büyür (`timePerTarget`), küçük
  seviyelerde en az besin sayısı vardır (`minNutrients`).
- **Sonuç (bot ölçümü, seviye 1–150):** yetkin bot her zorlukta 150/150 kazanır; ortalama süre Kolay
  25,4 s, Normal 28,4 s, Zor 30,1 s; zayıf bot Kolay 97/150, Normal 54/150, Zor 73/150; Kolay 76–150
  arası 50/75; ilk beş seviyede 4/5. Seviye 151–400 (kabuğun verdiği zorlukla) ve 500/1000/2565: yetkin
  bot hepsini kazanır. Tüm sayılar ve payları: depoda `docs/gelistirme-notlari.md` → "Oynanış ayarları".

### 5. Kontrolcünün kendi doğrulaması
- **Komutlar:**
  ```bash
  unity close "X:/GitHub/Abdusselam/BactoRush"
  unity test "X:/GitHub/Abdusselam/BactoRush" --mode EditMode
  unity test "X:/GitHub/Abdusselam/BactoRush" --mode PlayMode -o test-results-play.xml
  git -C "X:/GitHub/Abdusselam/BactoRush" checkout -- "Assets/Game/Art/Fonts"   # testler yazı tipi varlıklarını kirletir
  ```
- **Sonuç:** `9cb03d1` üzerinde EditMode 182/182, PlayMode 100/100 (kontrolcü çalıştırdı). Ekran
  görüntülerine bakıldı: `Screenshots/tr/1080x1920/05-level-start`, `23`–`27-play-*`, `stress/…/24`,
  `en/1080x2400/24, 26, 27`.
- **Görülmeyen:** hareket (canlandırmalar yalnızca koddan ve durağan karelerden değerlendirildi), gerçek
  telefon, Android derlemesi.

## Kararlar
- Oyun kavramı kontrolcü tarafından seçildi (yerleştir → ye → bölün → sınırlı çağrıyla yönlendir → süre
  içinde hedef). Yanlışsa: benzetim ve görünüm `GameplayLauncher` arkasında yalıtılmış, kabuk etkilenmez.
- `main` üzerinde çalışıldı, ayrı dal/worktree yok (tek kişilik depo, tek Unity örneği, "her şey push").
- İnceleme bir sonraki görevle eşzamanlı; uygulayıcı ajanlar sıralı (aynı anda tek Unity).
- Performans testleri kare süresini değil, denetleyicinin kendi işini kronometreyle ölçer (Editor'da kararlı).
- `GameplayLauncher` düz statik sınıf kaldı.
- Denge hedefi: yetkin bot ortalama 25–40 s; zayıf bot Kolay 76–150'nin en çok %70'ini, ilk beşin en az
  4'ünü kazanır; bölünme iyileştirmez. Hepsi `gameplay.json` ile değişir.
- Okunurluk önce: hücre ~90–110 px, küçük besin ≥ 28 px, büyük ≥ 48 px; benzetim boyları çizilene göre.
- Görev 2 düzeltmeleri, aynı dosyalarda çalışan Görev 3 ajanına eklendi; Görev 3 incelemesi doğruladı.
- Üç yeni benzetim kuralı (sindirim, bölgedeki besine yönelmeme, iyileşmeme) ve yetkin botun "koloninin
  üçte biri bölgedeyse çağır" davranışı kabul edildi; tasarım belgesine "Kurallar (yapıldığı gibi)" eklendi.
- Son dalgaya alınanlar: 3 önemli + 6 küçük bulgu. Bırakılanlar: zamanlayıcıdaki zararsız kayan nokta
  sapması; 20:9 ekranda alt üçte birin boş kalması (zevk meselesi, sahibi görmeli).
- Yalnızca test için olan sürücü (`IGameplayDriver`) ve kancalar `#if UNITY_EDITOR || UNITY_INCLUDE_TESTS`
  arkasında; `Bots.cs` Sim derlemesinde kalır (oyuncu kodu çağırmaz).

## Açık kalanlar / sonraki adım
- **Sahibi oynamalı:** Unity'de `Assets/Game/Scenes` içindeki açılış sahnesinden Play; hareket, çiğneme
  canlandırması, Zor seviyelerin sıkılığı, kalabalık kolonide yüzlerin birbirini kapatması.
- Denge payları ince: Kolay ortalama 25,4 s (alt sınır 25), zayıf bot Kolay 76–150'de 50 (üst sınır 52),
  Zor'da zayıf bot kaybı 77 (alt sınır 75). `gameplay.json`'da küçük bir değişiklik denge testlerini
  kırabilir; hata mesajları hangi ayarın çevrileceğini söyler.
- "Her seviye kazanılabilir" bot kanıtıdır, üreticinin yapısal güvencesi değildir.
- Yapılmayanlar: Android derlemesi ve cihaz testi, ses, gerçek satın alma/reklam/sunucu, oyun içi öğretici
  (çağrı ipucu seviye başına gösterilir), ad "Bacto Rush" için marka kontrolü.
