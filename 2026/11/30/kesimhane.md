# kesimhane — 2026-11-30

## Bağlam
Kullanıcı: "TEST01 için tüm kesim hareketlerini temizleyebilir misin?" (canlı SentezCore, CompanyId 2).

## Yapılanlar

### 1. TEST01 kesim hareketleri silindi (canlı)
- **Tespit (salt okunur):** İş emri TEST01 = Erp_WorkOrder 81574 (kalemler 94479–94481). Kesim hareketleri
  `Erp_WorkOrderProduction` (ProcessId 167; WorkOrderId boş, WorkOrderItemId ile bağlı): 194912 (tip 1, 700), 195044 (tip 1, 560),
  195045 (tip 1, 70), 195041 (tip 5 planlanan, 140) + 28 `Erp_WorkOrderProductionVariant`. Allocation / SerialTransaction /
  ProductionEmployee / Invoice / Item / UZM_UretimOkutma bağlı satırı 0. UZM_KesimGiris boş.
- **Ne yapıldı:** scratchpad `sqldene/test01sil.cs` — deneme ROLLBACK → `--onayla` ile JSON yedek + COMMIT → tekrar çalıştırınca 0 satır.
  Yedek: `X:/Gitlab/modfex-apparel/yedek/sentez-test01-kesim-20261130-113147.json` (tüm kolonlar).
- **Dokunulmayan:** Pastal tanımı UZM_Pastal 310002 (6328-4731001-EKRU-D) + revizyonlar 100026/150031 (PDF'ler), iş emri, kalemler, Erp_Requirement.
- **Kod değişikliği yok.**
