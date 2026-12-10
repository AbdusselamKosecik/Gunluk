# techioMES — 2026-12-10

## Bağlam
Kullanıcı: "192.168.10.58'de Yapılan İşler raporunda yukarı yuvarlıyor."
Dünkü paket (`c46e1dc`, Excel tipli hücre değişikliği `f441f44`) sahaya kurulmuş varsayımıyla incelendi.

## Yapılanlar

### 1. Excel ondalık hücrelerin 2 haneye yuvarlanması
- **Neden:** `f441f44` ile Excel'e değerler sayı olarak yazılmaya başlandı; ondalıklar için
  `NumberFormat = "0.00"` verildi. Hücre değeri tam ama görünen değer 2 haneye yuvarlanıyor.
  Yapılan İşler raporunda `StandartTime = ModelRoutes.StandartTime/60` (sn→dk) → örn. 0,41666 → "0,42".
  Eskiden `ToString()` ile tam hassasiyet yazılıyordu.
- **İncelenen ve elenen:** SP'de `convert(int, Sum(...))` aşağı keser (yukarı değil); UI grid ham değer gösterir.
- **Ne yapıldı:** `ExcelCellWriter.DecimalFormat` `"0.00"` → `"General"`. Tamsayı biçimi `"0"` aynı.
  Tüm Excel raporlarını (GetListExcel + toplamlar `SetTotalValue`) etkiler.
- **Dokunulan dosyalar:** `backend/Techtsio.Business/ExcelCellWriter.cs`
- **Sonuç / doğrulama:** `dotnet build Techtsio.Presentation` 0 hata. Canlı (192.168.10.58) ve test
  (192.168.1.69) DB'lere bu sırada ağdan erişilemedi (ping kayıp) → canlıda Excel ile doğrulanmadı.
- **Commit:** `bbe6ecd` — Excel: ondalik hucreler 2 haneye yuvarlanmasin

## Açık kalanlar / sonraki adım
- Yeni API paketi sahaya kurulmalı.
- Şikayet ekrandaki grid içinse (Excel değil) ayrıca bakılmalı: grid ham değer gösteriyor, SP'deki
  `StandartTime` sütun tipi canlıdan kontrol edilmeli (int ise /60 tamsayı bölmesi aşağı keser).

---

## Devam (09:30) — Asıl kök neden: SZ girişte tam saniyeye kesiliyor

### 2. "Excel değil" geri bildirimi → zincir uçtan uca incelendi
- **Neden:** Kullanıcı Excel'le ilgili olmadığını söyledi; örnek: model `2149-3065`, op `5206-1`
  raporda 1,05000 dk, Sentez'de 1,06360 dk.
- **İnceleme (canlı 192.168.10.58, sadece SELECT/OBJECT_DEFINITION):**
  - `REPORT_F_YapilanIslerRaporu`: 05 düzeltmesi canlıda uygulanmış; SZ tam hassasiyet (`.9833333333333`).
  - `FC_New_Transection_Group_View`, `New_Transection_View`: ROUND/CEILING yok.
    Yan bulgu: view'da kullanılmayan `left join ModelRoutes m` var, çoklu aktif rota satırında
    işlem satırını çoğaltıyor (canlıda 21 çift, 30 günde 1 fazla satır) — dokunulmadı.
  - API JSON ve Syncfusion grid ham değer gösteriyor.
  - `ModelRoutes` satırı: `StandartTime = 63.0000000000` (tek aktif satır, 2026-11-16 kullanıcı girişi).
  - Canlıda 2026-06'dan beri girilen ~24 bin aktif rotanın **hiçbirinde ondalıklı SZ yok** → giriş kesiyor.
  - ModelRoutes'a yazan job/aktarım SP yok (sadece replikasyon `sp_MSins/upd_dboModelRoutes`).
- **Kök neden:** `ModelDetailTabs.vue` `convertValuesToNumber()` → `parseInt(StandartTime)`: 63,816 → 63.
  (Kullanıcının "yukarı yuvarlıyor" dediği aslında aşağı kesme.)
- **Ne yapıldı:** `parseInt` → `parseFloat`; `ModelRoute.vue` SZ input'una `step="any"`.
  Backend zaten `decimal` (ModelOperation/ModelRoutes), değişiklik gerekmedi.
- **Dokunulan dosyalar:** `ui/src/views/app/definitions/model/components/ModelDetailTabs.vue`,
  `ui/src/views/app/definitions/model/components/ModelRouteTab/components/ModelRoute.vue`
- **Komutlar:**
  ```bash
  sqlcmd -S 192.168.10.58 -d TechtsioMerkez -U sa -P *** -W -s "|" -Q "SELECT ... FROM ModelRoutes WHERE ..."
  cd ui && npm run build
  ```
- **Sonuç:** UI build temiz. Canlıda ekrandan kayıt denemesi yapılmadı.
- **Commit:** `0bd5a7b` — Model rotasi: standart zaman ondalik kaydedilsin

## Açık kalanlar (güncel)
- Mevcut kesilmiş SZ'ler düzelmez: ilgili modeller yeniden kaydedilmeli ya da Sentez'den toplu
  güncelleme yapılmalı (Sentez kaynak tablosu belirlenmeli, kullanıcı kararı).
- Yeni UI/API paketi sahaya kurulmalı (`bbe6ecd` Excel + bu commit).
