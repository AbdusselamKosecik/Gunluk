# YazilimciEvi — 2026-12-20

## Bağlam
yazilimcievi.com canlıda (`rust-demo`, commit `1abd653`; kurulum ve önceki işler 2026-12-19 günlüğünde). Kullanıcı isteği: yönetim, yazılımcının ve müşterinin detay sayfasında evraklarını, projelerini ve yaptığı işlemleri görsün.

## Yapılanlar

### 1. Yazılımcı / müşteri detay sayfası
- **Neden:** Yönetimde kişi bazlı görünüm yoktu; müşteri listesi de yoktu.
- **Ne yapıldı:**
  - `backend/src/routes/people.rs`: `GET /api/people/clients`, `GET /api/people/{id}` (yalnız `COMPANY_ADMIN`). Listeleri PostgreSQL `row_to_json` ile üretir.
  - Evraklar: imzalı sözleşmeler, analiz dokümanları, proje dosyaları. `available` alanı dosyanın diskte olup olmadığını söyler (demo evraklarının dosyası yok).
  - İşlem geçmişi ayrı bir günlük tablosu değil; kayıtların kendi tarihlerinden çıkarılır (son 200). Giriş yapma, profil değiştirme gibi izi tutulmayan işlemler görünmez.
  - Arayüz: `PersonDetailPage.tsx` (`/people/:id`), `ClientList.tsx` ("Musteriler" sekmesi ve menüsü), havuzda "Detay" düğmesi.
- **Sonuç / doğrulama:** Yerel Docker'da yetki (403/401), olmayan kişi (404), yüklenen evrakın görünmesi, iki detay sayfası ve tüm sekmeler denendi. Migration yok. Canlıya 2. maddede alındı.
- **Commit:** `512c1e5` (`rust-demo`)

### 2. Canlıya alındı (00:07)
- **Ne yapıldı:** `pg_dump` yedeği `~/yazilimcievi/yedek-20261220-oncesi.sql`; önceki imaj `yazilimcievi:onceki`; `deploy/gonder.sh` + `kur.sh`.
- **Sonuç / doğrulama:** Site ve komşu siteler 200; 6 kişinin detay ucu yöneticiye 200, müşteri hesabına 403.
- **Geri dönüş:** Migration olmadığı için `onceki` imajını `latest` olarak etiketleyip `docker compose up -d` yeterli.

## Açık kalanlar / sonraki adım
- Canlıda hiçbir yazılımcıya uzmanlık verilmedi; verilene kadar kimse ilana başvuramaz.
- Kişiye ait evrak (kimlik, CV, vergi levhası) yükleme yok; istenirse eklenmeli.
- `/uploads` hâlâ oturumsuz; kişisel evrak eklenmeden önce kapatılmalı.
- Demo yönetici girişi herkese açık.
