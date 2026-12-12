# Saas_erp (VuoApp) — 2026-12-12

## Bağlam
Üretim sahası için "Üretim Paneli" istendi: Android ve UTS-32 cihazları, cihaza çoklu makine ve sensör, 8-12 karakter kodlu kart tanımları (demet, bant, operasyon, personel, hata, tamir). Örnek sistemler: `X:\Gitlab\fredericTr\localserver\TechtsioService` ve `X:\Gitlab\fredericTr\techioMES`.

## Yapılanlar

### 1. Üretim Paneli tanım katmanı
- **Neden:** Canlı sayım ve bant takibi için önce cihaz, sensör ve kartların tanımlı olması gerekiyor.
- **Ne yapıldı:** 5 yeni tablo (`ProductionDevice`, `ProductionDeviceMachine`, `ProductionDeviceSensor`, `ProductionBundle`, `ProductionCard`); Cihazlar, Kart Tanımları, Bantlar ekranları; Konfeksiyon > Kesim'de "Demetler" penceresi.
- **Dokunulan dosyalar:** `src/backend/VuoApp.Modules.Production/Features/ShopFloor/`, `Entities/Production*.cs`, `src/frontend/src/features/production/pages/shop_floor/`, migration `20261212072933_Sprint013_ProductionPanel`, `docs/architecture/adr-production-panel.md`
- **Sonuç / doğrulama:** 9830 birim, 4019 arayüz, 21 Postgres testi geçti. Migration atılacak bir Postgres'te uygulandı ve geri alındı.
- **Commit:** `7ff2f848f`

### 2. Güvenlik son kontrolü
- **Neden:** Kart uçları `production:manage` taşıyor; alt-modül işlem yasağı `manage` eylemini kapsamıyor, yasaklı kullanıcı demet kartı yazabiliyordu.
- **Ne yapıldı:** Demet kartında `production_garment:create/update` yasağı handler'da denetlenir; personel kartı `hrm:read` ister. Testleri eklendi. `7ff2f848f` içinde.

### 3. DEV yayınını durduran üç test
- **Neden:** Dev yayını kırmızı testler yüzünden düşüyordu (2 rtl-guard, 1 dokuma rapor sayısı).
- **Ne yapıldı:** Planlama Raporu yön bağımsız konumlandı, süreç planı zaman çizelgesi gerekçesiyle istisna listesine alındı, rapor sayısı 16 oldu.
- **Sonuç:** Testler yeşil, DEV Deploy `48950216002` imajları üretti (`1.0.2.541`). **DEV yine de güncellenmedi:** sunucuda `docker compose pull` rc=1 verdi, yayın betiği bunu yutup "ok" döndü. DEV 13 Kasım sürümünde.
- **Commit:** `ef3675e92`

### 4. Ekran kontrolü düzeltmeleri
- **Ne bulundu:** Üç listede sütun başlıkları ham anahtardı (`ShopFloor.columns.columns.code`): `ColumnBuilder` `.columns.` ekini kendi koyuyor, testte çeviri taklit edildiği için görülmedi.
- **Ne yapıldı:** Ön ek düzeltildi, gerçek sözlüğe bakan test eklendi; bağlı kayda göre kart arama; kayıt sonrası `generic-table` önbelleği yenilenir; silinen cihaz bandı bırakır. Kesim sayfası 390 px'te taşıyordu: `sr-only` öğeler konumsuz kaydırma kutusundan kaçıyordu, kutuya `relative` verildi.
- **Doğrulama:** Atılacak Postgres + Redis ile yerel ortam: `X:/GitHub/vuo-app/wt/throwaway-up.sh`, deneme verisi `wt/tw_seed.py`. Betikteki `Auth__Jwt__SigningKey` en az 64 bayt olmalı; betikte kısa kalmış, API elle uzun anahtarla açıldı.
- **Commit:** `0c5fabf73`

## Kararlar
- Kart kodu 8-12 karakter: eski 8 karakterli RFID kartlar çalışmaya devam eder. RFID'de ilk 8 karakter, barkodda tamamı.
- Tek kart tablosu, tipli hedef sütunları ve CHECK kısıtları. Tür ve hedef sonradan değişmez.
- Demet üretimi emir başına `pg_advisory_xact_lock` ile; demet numarası yeniden kullanılmaz.

## Açık kalanlar / sonraki adım
- **DEV sunucusu (.57) imaj çekemiyor.** Muhtemel neden root'un Docker Hub oturumunun düşmesi (doğrulanmadı, `vuo` kullanıcısının docker yetkisi yok). Root ile `docker login`, sonra yayın adresini yeniden çağır; yanıtta `pull_rc` 0 olmalı.
- Canlı veri alımı (kiracı cihazın API anahtarından), sayım, Android uygulaması, etiket basımı, bant kapatma ve arıza kartları.
- 9 dilde ekran metinleri İngilizce.
- Ortak DEV veritabanında deneme bandı `UXT-BANT1` kaldı.
- ClickUp: https://app.clickup.com/t/z8v9xnnpxh
