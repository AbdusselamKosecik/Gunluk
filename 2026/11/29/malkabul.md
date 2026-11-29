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
