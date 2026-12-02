# muftelif — 2026-12-02

## Bağlam
Kullanıcı isteği: Sentez sunucusundaki HATA kataloğuna İngilizce karşılıkları girmek ve İngilizce adların PDF'e gelip gelmediğini kontrol etmek.

## Yapılanlar

### 1. İngilizce PDF'te hata adı Türkçe basılıyordu — düzeltme
- **Neden:** Mobil `defectNameEn` gönderiyor ama API modeli (`KkModeller`) ve `UZM_Selvedge_QaDefect` yalnız `DefectName` (TR) tutuyor. `RaporServisi` en=true'da da `h.DefectName`'i basıyordu → İngilizce PDF'te hata adı Türkçe.
- **Ne yapıldı:** PDF üretilirken hata adı koda göre katalogdan (`UZM_Selvedge_Defect.NameEn`) alınıyor. Şema değişikliği yok; eski raporlar da düzelir, katalogda EN girildiği an PDF'e yansır. Karşılık yoksa (katalogda yok / NameEn boş / kodsuz serbest hata) Türkçe ad kalır. Sipariş (MFG) PDF'inde çeviri gruplamadan ÖNCE yapılıyor.
  - `RaporServisi.HataAdi(kod, ad, enAdlar, ingilizce)` — saf fonksiyon (test edilebilir)
  - `RaporServisi.HataAdlariEnAsync` — `SELECT Code, NameEn FROM UZM_Selvedge_Defect WHERE IsDeleted=0 AND NameEn dolu` (yalnız ingilizce=true iken)
- **Dokunulan dosyalar:** `SentezSelvedge/api/Rapor/RaporServisi.cs`, `SentezSelvedge/tests/SentezSelvedge.Tests/HataAdiIngilizceTests.cs`
- **Komutlar:**
  ```bash
  cd SentezSelvedge/tests/SentezSelvedge.Tests && dotnet test   # 554/554
  ```
- **Sonuç / doğrulama:** 554/554 test geçti. Canlı DB'de çalıştırılmadı.
- **Commit:** `4658aaf` — fix(sentez-selvedge/rapor): Ingilizce PDF'te hata adi katalog NameEn'den

### 2. Katalogdaki İngilizce adlar — zaten dolu
- **Ne yapıldı:** Kullanıcı `sa` verdi (yalnız `SQLCMDPASSWORD` ortam değişkeni, komut başına; dosyaya yazılmadı). `sqlcmd -S 192.168.1.22 -d SentezLive -U sa`.
- **Sonuç:** `UZM_Selvedge_Defect` 193 satır, 193'ü aktif, **NameEn boş = 0** (eski MFG'den aktarımda gelmiş). Tekrar eden kod yok. Girilecek veri yoktu.
- Canlı `UZM_Selvedge_QaDefect`: 530 hata kaydı, yalnız 2'si katalogda yok (`D01 Dikis atlamasi`, `D02 Leke` — test girişi gibi) → bunlar İngilizce PDF'te Türkçe kalır.
- Uygulamanın `HataAdlariEnAsync` sorgusu canlıda birebir çalıştırıldı → 193 satır.

### 3. Hata fotoğraf başlıkları da İngilizce PDF'te Türkçe kalıyordu
- **Neden:** Mobil fotoğraf `Caption`'ını `<kod> · <TR ad> · <adet>` yazıyor (canlı örnek: `624 · IPLIK TEMIZLIGI KÖTÜ · 1`); şablon (`OrderQaDocument.cs:99`) bunu başlık olarak basıyor.
- **Ne yapıldı:** `RaporServisi.FotoBasligi(baslik, enAdlar, ingilizce)` — ilk parça katalog kodu ise ikinci parça NameEn olur. Her iki PDF'te hata fotoğraflarına uygulanır (anket fotoğrafları ayrı listeden, etkilenmez; Caption yalnız görüntüde kullanılıyor).
- **Dokunulan dosyalar:** `SentezSelvedge/api/Rapor/RaporServisi.cs`, `SentezSelvedge/tests/SentezSelvedge.Tests/HataAdiIngilizceTests.cs`
- **Sonuç / doğrulama:** `dotnet test` 560/560.
- **Commit:** `149e53d` — fix(sentez-selvedge/rapor): Ingilizce PDF'te hata foto basliklari da NameEn

## Kararlar
- EN ad QC kaydına kolon olarak eklenmedi; render anında katalogdan okunuyor (tek doğruluk kaynağı = katalog).

## Açık kalanlar / sonraki adım
- API sunucuya (192.168.3.228:91) yeni paketle deploy edilmeli; sonra bir QC raporunun `?en=true` PDF'inde hata adları kontrol.
