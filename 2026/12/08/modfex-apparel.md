# modfex-apparel — 2026-12-08

## Bağlam
İstek: "Satın alma uygulaması ekleyip (desktop) Mal Kabul'deki tahsis, otomatik tahsis, mal kabul onayını oraya taşır mısın".
Kullanıcı soru istemedi ("devam et").

## Yapılanlar

### 1. Satın Alma masaüstü uygulaması (malkabul reposu)
- **Neden:** Karantina onayı ve tahsis işleri Mal Kabul'den ayrı bir uygulamada olsun.
- **Karar:** Ayrı repo/kopya DEĞİL; malkabul reposunda ikinci Windows başlatıcısı `SatinAlma.Desktop`
  (AssemblyName `SatinAlma`). Sebep: TahsisDeposu / KarantinaDeposu / TedarikHesabi* el terminalinin
  Üretime ver, Seri Değiştir, sayım akışlarıyla ortak; kopyalansa tahsis kuralları ayrışır.
- **Ne yapıldı:**
  - `MalKabul/UygulamaModu.cs`: `Tur {MalKabul, SatinAlma}`, `Gecerli`, `Uygula()` → UygulamaBilgisi.Kod
    ("malkabul"/"satinalma"), AdAnahtari ("UygulamaAdi"/"SatinAlmaAdi"), IlkSayfa (AnaMenu/TerminalMenu vs SatinAlmaMenu).
    `AyarKopyala(modfexKlasoru)`: satinalma\ayarlar.json yoksa malkabul\ayarlar.json kopyalanır (DPAPI aynı kullanıcı → şifre çözülür).
  - `App.axaml.cs`: sabit kimlik yerine `UygulamaModu.Uygula(UygulamaModu.Gecerli)`.
  - `SatinAlma.Desktop/Program.cs`: `Gecerli = SatinAlma`, `AyarKopyala`, sonra Avalonia.
  - Yeni `Ekranlar/SatinAlmaMenuView(.axaml/.cs)/ViewModel`: Karantina, Tahsis, Otomatik Tahsis düğmeleri
    (AnaMenuView'den taşındı). AnaMenuViewModel'den 3 komut silindi.
  - `UygulamaMetinleri`: SatinAlmaAdi, SatinAlmaMenuBaslik (TR/EN/AR).
  - `Views/MainWindow.axaml.cs`: pencere başlığı "Modfex — " + uygulama adı (önce sabit "Mal Kabul" idi).
  - `MalKabul.slnx`'e proje eklendi. Tasarım: `docs/superpowers/specs/2026-12-08-satinalma-uygulamasi-design.md`.
- **Testler:** `MalKabul.Tests/SatinAlmaUygulamasiTestleri.cs` (menü komutları, mod→kimlik/ilk sayfa, ayar kopyalama, metinler);
  ekran görüntüsü testine `satinalma-1-menu.png`. Önce RED (derleme hatası), sonra yeşil.
- **Komutlar:**
  ```bash
  dotnet test MalKabul.Tests                       # 325 geçti, 154 DB testi atlandı
  MODFEX_DB_TEST=1 dotnet test MalKabul.Tests      # 478 geçti, 1 başarısız (aşağıda)
  dotnet publish SatinAlma.Desktop -c Release -r win-x64 --self-contained -o dagitim/satinalma-masaustu-2026-12-08
  dotnet publish MalKabul.Desktop  -c Release -r win-x64 --self-contained -o dagitim/malkabul-masaustu-2026-12-08
  ```
  Zip'ler: `malkabul/dagitim/{satinalma,malkabul}-masaustu-2026-12-08.zip` (dagitim gitignore'da).
- **Sonuç / doğrulama:** Her iki exe açıldı, başlıklar "Modfex — Satın Alma" / "Modfex — Mal Kabul";
  Satın Alma ilk açılışta malkabul ayarını devraldı.
  Başarısız DB testi `TedarikHesabiDbTestleri.Uygula_stok_tahsislerini_temizler...` canlı veri ön koşulu
  ("Test aralığında stok tahsisi olmalı") — aralıkta artık stok tahsisi yok; bu değişiklikle ilgisiz (veri koduna dokunulmadı).
- **Commit:** `4cb1561` — Satin Alma masaustu uygulamasi: Karantina onayi, Tahsis, Otomatik Tahsis Mal Kabul'den tasindi

### 2. Doküman (Dokuman reposu) + Doküman Merkezi yayını
- **Ne yapıldı:** İş akışı adım 5/8/9 → Satın Alma masaüstü; Mal Kabul kılavuzu (menü tablosu, 1. bölüm, 5/6. bölüm notu,
  yeni resim `kilavuz/depo/img/satinalma-1-menu.png` → U0005, güncel `malkabul-4-anamenu.png`); inspection kılavuzu;
  Selvedge kılavuzu; README; rehber bolum D/E. Yalnız TR; EN/AR çeviri sonraki turda.
- **Komutlar:** `python site/olustur.py` → yerel 266 dosya / sunucu 265 karşılaştırıldı (robocopy /MIR güvenli) →
  `powershell -ExecutionPolicy Bypass -File site\yayinla.ps1`; :8095 200, u-depo-01/03 JSON'da "SatinAlma.exe" var.
- **Commit:** `86557b4` — Kilavuz: karantina onayi, tahsis, otomatik tahsis Satin Alma uygulamasina tasindi
- Not: `site/resimler.csv` önceden gelen değişiklik, commit edilmedi.

## Kararlar
- Tek kitaplık + iki exe (ayrı repo yok). Ekran dosyaları MalKabul/Ekranlar'da kaldı (namespace değişmedi).
- Satın Alma = aynı Sentez girişi, ek yetki filtresi yok.

## Açık kalanlar / sonraki adım
- Kurulum: `satinalma-masaustu-2026-12-08.zip` ilgili PC'lere (depo müdürü / satın alma) + Mal Kabul PC'lerine yeni malkabul zip'i.
- TedarikHesabi DB testinin canlı veri ön koşulu (test kendi tahsisini kurmalı) düzeltilmeli.
- Kılavuz EN/AR çevirisi.

---

## Ek tur — "Dokümanı da günceller misin" (08:40–08:50)

### 3. Satın Alma kılavuzu + EN/AR çeviriler
- **Neden:** İlk turda yalnız TR'de yer adları değişmişti; Otomatik Tahsis / Toplu Tedarik hiç anlatılmamıştı, EN/AR eskiydi.
- **Ne yapıldı:**
  - Yeni `kilavuz/depo/06-satin-alma-masaustu.md`: 1 ne işe yarar, 2 kurulum/giriş/menü (SatinAlma.exe, Mal Kabul ayarını devralır),
    3 Karantina onayı ve 4 Tahsis (Mal Kabul kılavuzunun eski §5/§6'sı aynen taşındı), 5 Otomatik Tahsis (tablo sütunları, renkler,
    filtre sözdizimi `>0`, `10-20`…, Seri ata, Fiş oluştur — aynı stok+renk tek satır, termin sırasıyla dağıtım, fiyat 0, WI01 —,
    Toplu tedarik hesaplama — önizleme, Uygula'da stok tahsisleri temizlenir, alım siparişi bağları ve 129/29 kalır), 6 SSS.
  - `01-mal-kabul-masaustu.md`: §5/§6 yerine yönlendirme bölümü, 7–12 → 6–11 yeniden numara, "Bölüm 12/9" atıfları 11/8, 3 SSS maddesi taşındı.
  - `00-genel-akis.md` (uygulama tablosu, akış 3/4, fiş 17/122), README satır 6, inspection kılavuzuna bağlantı, `site/olustur.py` KILAVUZ'a 06.
  - Rehber: kök `X:\Gitlab\modfex-apparel\Genel.md` (git dışı; yedek scratchpad'de) 4 cümle → `rehber/birlestir.py` ile `rehber/Genel.md`;
    `ceviri-parca1/2.{tr,en,ar}.md` aynı cümleler.
  - EN/AR: `site/veri/ceviri/{en,ar}/…` 5 dosya güncellendi + 06 oluşturuldu (iki paralel ajan; karantina/tahsis kısımları eski
    çeviriden aynen alındı, etiketler UygulamaMetinleri.cs'den).
  - Karantina "Dikkat" maddesi netleşti: "Onayla gelen kendiliğinden tahsiste…" (yeni Otomatik Tahsis ekranıyla karışmasın).
- **Resimler:** `malkabul/MalKabul.Tests/EkranGoruntusuTestleri.cs`'e örnek veriyle Otomatik Tahsis tablo / seri ata / fiş oluştur;
  `MODFEX_TEST_CIKTI=<klasör> dotnet test --filter EkranGoruntusu` → `kilavuz/depo/img/satinalma-4/5/6-*.png`.
- **Yayın:** `PYTHONIOENCODING=utf-8 python site/olustur.py` (51 sayfa) → yerel 270 / sunucu 266 dosya kontrolü → `site\yayinla.ps1`;
  `u-depo-06.json` TR/EN/AR içeriği sunucuda doğrulandı, :8095 200.
- **Commit:** malkabul `a316ade` (ekran görüntüleri), Dokuman `111a009`.

### Notlar
- `rehber/birlestir.py` print'i Windows konsolunda UnicodeEncodeError verir (dosya yine yazılır); `PYTHONIOENCODING=utf-8` ile çalıştır.
- EN/AR'da uygulama adı yazımı dosyadan dosyaya farklı (her dosyanın mevcut kalıbı korundu).
