# timecraft — 2026-12-14

## Bağlam
Şikâyet: beden, SPI ve makine kesme sistemi doldurulup kaydediliyor, etüde geri girilince alanlar boş.

## Yapılanlar

### 1. Beden/SPI/kesme kaybı — inceleme (kod değişmedi)
- **Neden (güçlü bulgu, canlıda doğrulanmadı):** tabletteki v1.1 uygulama bu alanları gönderiyor; canlı 81'e en son kurulan sunucu
  sürümü `cf914ec`, alanlar ise `ced2b4a` ile geldi ve canlıya kurulmadı. Eski sunucu bilmediği JSON alanlarını hatasız yok sayıyor,
  dönen kayıtta alanlar olmadığı için tablet formu boşalıyor.
- **Kanıt:** 81'e kurulan `timecraft-publish-20261213/TimeCraft.dll` içinde `CutSystem`, `PanelMode`, `EtutPanel` yok, `OperationSeries` var.
  Güncel kodda alanlar tablet → API → servis → yanıt boyunca taşınıyor; `EtutSewingTests` 18/18 geçti.
- **Yapılamayan:** 192.168.3.228 bu makineden erişilemedi (81/84 ve ping zaman aşımı); canlı sürüm ve DB kolonlarına bakılamadı.

## Açık kalanlar / sonraki adım
- Onay + ağ erişimi gelince sırayla: `doc/sql/etut_schema.sql` → 81 ve 84 siteleri (`ced2b4a` / `8ea611e`) → kaydet/aç denemesi.
- O zamana kadar girilen beden/SPI/kesme değerleri sunucuda yok; yeniden girilmeleri gerekir.
