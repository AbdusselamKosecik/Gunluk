# FredericModule — 2026-12-09

## Bağlam
Sentez FredericModule (`X:\GitHub\Sentez-Core\FredericModule`). İstek: "Modelde güncelleme yapıldıysa
otomatik gönderme gerekiyor. Sağ tuş gönder de diyebiliriz." Model = Sentez model kartı
(Erp_Inventory, InventoryType=6, InventorySubType=1). Gönderim hedefi Tecsio API
(Parametre: `TechsioApiServer`).

## Yapılanlar

### 1. Otomatik gönderim neden çalışmıyordu — bulundu ve düzeltildi
- **Neden:** `Models/Extensions/InventoryExtension.cs` → `OnAfterSucceededPost` zaten kayıttan sonra
  `BulkTransfer.GetSentezModels(r)` + `InserOrUpdateModels` çağırıyordu, ama `r` =
  `CurrentRow[KeyColumn]` yani **RecId**. `GetSentezModels` ise `i.InventoryCode=@code` ile filtreliyor →
  liste boş → hiçbir şey gönderilmiyordu. Hatalar da `Task.Factory.StartNew` içinde sessizce yutuluyordu.
- **Ne yapıldı:** `row["InventoryCode"]` gönderiliyor; silinmiş/detached satırda çıkılıyor; arka plan
  görevi `try/catch` ile sarılıp hata olursa `MessageBox` ile "sağ tuş > Tecsio'ya Gönder ile tekrar
  dene" mesajı gösteriliyor. Extension hem `InventoryBO` hem `StyleCardsBO` için kayıtlı (FredericModule.cs RegisterPM).
- **Dokunulan dosyalar:** `Models/Extensions/InventoryExtension.cs`

### 2. Ortak gönderim sınıfı `Bussines/ModelSender.cs`
- `IsConfigured()` — TechsioApiServer dolu mu.
- `SendByCode(code)` — GetSentezModels + InserOrUpdateModels; model yoksa false.
- `SendByRecIds(ids)` — RecId → InventoryCode (`in (1,2,3)`, long olduğu için string join güvenli;
  DapperLite liste açılımı desteklemeyebilir), her model için ayrı try/catch, özet metni döner.

### 3. Sağ tuş "Tecsio'ya Gönder"
- `FredericModule.cs` RegisterModuleCommands: `StyleCardsList` > Uzman Adres altına
  `SendModelToTecsio` komutu (BO: StyleCardsBO) → `SendModelToTecsioCommand`.
- Seçili satırlar (`arg.SelectedFields`) varsa onları, yoksa açık kartın (`arg.BoObj` KeyColumn) RecId'sini gönderir;
  bekleme imleci + sonuç özeti mesajı.
- Eski `GetModelCodeListCommand` ("Modelleri Aktar", Erp_InventoryModelCodeList) aynı akışa yönlendirildi
  (önceden sonuç/hata göstermiyordu).
- **Komutlar:**
  ```bash
  dotnet build FredericModule.csproj -nologo -v q   # Build succeeded
  ```
- **Commit:** `db5e6b1` — Model Tecsio gonderimi: otomatik gonderim duzeltildi, sag tus "Tecsio'ya Gonder" eklendi

## Kararlar
- Otomatik gönderim arka planda kalsın (kaydetmeyi bekletmesin), başarıda sessiz, hatada mesaj.
- Kullanıcının commitlenmemiş `FredericModule.csproj` (DLL HintPath → `..\Dlls\x64`), `UPC yeni.xlsx`, `doc/` değişikliklerine dokunulmadı.

## Açık kalanlar / sonraki adım
- Sentez içinde canlı test: model kartı kaydet → Tecsio'da güncellendi mi; listede sağ tuş menüsü görünüyor mu
  (`StyleCardsList` context adı CopyEtut komutlarıyla aynı, oraya eklendi).
- Etüt satırı silinince Tecsio tarafında operasyon silinmesi `InserOrUpdateModels` put mantığına bağlı — kontrol edilmedi.
