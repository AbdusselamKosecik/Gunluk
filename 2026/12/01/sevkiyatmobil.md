# sevkiyatmobil — 2026-12-01

## Yapılanlar

### 1. Dar ekranda üst bar ve mod seçimi
- **Neden:** Kullanıcı: "sevkiyatta ayarlara giremiyorum, ekrana sığmıyor" (PM66 480×800 @240 dpi = 320 dp). Üst barda dil seçici
  ⚙/Çıkış'ı ekran dışına itiyordu; "FINISHED GOODS" kesiliyordu. İlk deneme (dil seçiciyi ikinci satıra stil ile taşımak) tutmadı:
  XAML'deki yerel Grid.Column değeri stil setter'ını ezer. Kullanıcı: "çok yer kaplıyor, küçült", "üst bar çok kötü".
- **Ne yapıldı:** `Ortak/Kabuk/KabukView.axaml(.cs)`: genişlik < 560 → `dar` sınıfı; dar'da alt başlık, ayraç, kullanıcı adı gizli,
  marka 14, sayfa başlığı 13, dil düğmeleri küçük (6,2 / 11), bar MinHeight 40. Varsayılan değerler stillere taşındı (yerel değer stili ezmesin).
  `Ekranlar/ModSecimView.axaml`: mod başlıkları Viewbox (DownOnly) ile sığar.
- **Kurulum:** release APK → PM66 1ed69882 ve 39916cf0 (`adb install -r`). İkinci düzenin ekran görüntüsü kontrol edilmedi (kullanıcı durdurdu).
- **Not:** Ortak dosyası; diğer repolardaki KabukView farklı sürümde, bu değişiklik henüz onlara taşınmadı.
- **Not:** Cihazdaki ayarlarda SQL hâlâ 192.168.0.2 — yeni sunucu 10.250.1.1.
- **Commit:** `3231701`

### 2. Mal Kabul PM66 (39916cf0) kurulumu
- malkabul main `3f8f933` release APK kuruldu; kod değişikliği yok.
- Mal Kabul aynı APK ile PM66 1ed69882'ye de kuruldu (önceki sürüm 23.11).
