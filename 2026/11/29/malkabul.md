# malkabul — 2026-11-29

## Bağlam
Kesimhane'de "tek katlı pastal" kuralı gevşetildi (kullanıcı: "gevşetelim"). Malkabul de kumaş verirken aynı kuralı (`NumberOfPlies > 1`) uyguluyordu.

## Yapılanlar

### 1. Pastal hazır: kat ≥ 1
- **Neden:** Kesimhane kat 1'i geçerli sayıyor. Malkabul `> 1` ararsa kat 1 ile onaylanan pastalın kumaşı verilmez.
- **Ne yapıldı:** `UretimDeposu.PastalHazirAsync` sorgusu `ISNULL(p.NumberOfPlies,0) >= 1` oldu; özet açıklaması güncellendi.
- **Test (önce kırmızı):** `Kesim_kaydi_yoksa_kumas_verilmez_planlanan_kayitla_verilir`. Kat 0 hazır sayılmıyor; pastal no "P-1" ve kat 1 ile kumaş veriliyor.
- **Dokunulan dosyalar:** `MalKabul/Ekranlar/Veri/UretimDeposu.cs`, `MalKabul.Tests/UretimTestleri.cs`
- **Komutlar:**
  ```bash
  MODFEX_DB_TEST=1 dotnet test   # 327/327
  ```
- **Commit:** `cee5142` — Pastal hazır: tek katlı pastal da geçerli (NumberOfPlies >= 1), kesimhane ile aynı kural

## Açık kalanlar
- **Güvenlik yaması:** `Directory.Packages.props` hâlâ SqlClient 6.1.4 kullanıyor; geçişli Pkcs 9.0.11 güvenlik açığı (CVE-2026-84008) burada da var. Kesimhane'deki gibi SqlClient 6.1.8 + Pkcs 10.0.15 sabitlemesi yapılabilir.

### Raf (depo yeri) etiketi: konteyner kodları açıklamanın üstüne biniyordu
- **Neden:** Kullanıcı: "depo yeri basımında konteynerleri basarken üst üste biniyor".
- **Kök neden:** Konteyner yerleri (`CT01..CT23-Z05-IN/OUT`, 11–12 karakter; canlı `Erp_WarehouseLocation`, 19.11'de açılmış) `RafEtiketi.Zpl` basamak tablosunda ≤12 karakter → 110 nokta. 12 karakter ≈ 800 nokta, iç genişlik 735 → `^FB…,1,…` tek satırda taşan metin alttaki açıklamanın (y=300) üstüne basılıyordu. ZebraSimulator `ZplCizici` ile PNG'de yeniden üretildi.
- **Ne yapıldı:** `RafEtiketi.SigdigiBoy(karakter, genislik)` = genislik / (karakter × 0,62); tek satır boyu = min(basamak boyu, SigdigiBoy). CT23-Z05-OUT 98, CT23-Z05-IN 107, WH01-Z00 148 nokta.
- **Test (önce kırmızı):** `Tek_satir_kod_ic_genislige_sigar` (CT23-Z05-OUT/IN, WH01-Z00, 15×W, M-01). Tüm suite 189 geçti / 143 atlandı (DB testleri).
- **Doğrulama:** scratchpad `zpltest` (RafEtiketi.cs + ZebraSimulator referansı) ile PNG yeniden çizildi: kod tek satır, açıklamayla çakışma yok.
- **Dokunulan dosyalar:** `MalKabul/Ekranlar/Veri/RafEtiketi.cs`, `MalKabul.Tests/RafEtiketiTestleri.cs`
- **Komutlar:**
  ```bash
  dotnet test MalKabul.Tests
  dotnet publish MalKabul.Desktop -c Release -r win-x64 --self-contained -p:PublishSingleFile=true -o dagitim/malkabul-masaustu-2026-11-29
  ```
- **Çıktı:** `dagitim/malkabul-masaustu-2026-11-29.zip` (78,7 MB)
- **Commit:** `7772a36` — Raf etiketi: tek satir kod ic genislige sigacak boya kucultulur
- **Açık:** gerçek Zebra'da basım teyidi kullanıcıda.
