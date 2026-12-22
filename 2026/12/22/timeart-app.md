# timeart-app — 2026-12-22

## Bağlam
Kullanıcı "Modasima 360" adlı bir PRD yapıştırdı: belgeye göre eksiklerin eklenmesi, Görevler'e Kanban panosu, kullanıcı adresi sorusu.
20.12'deki üç ödeme düzeltmesi (`a4672b0`, `2789db0`, `449b3cf`) hâlâ canlıda değil.

## Yapılanlar

### 1. Görevler: Kanban panosu
- **Neden:** Görevler yalnız liste ve `done` kutusuydu; pano istendi.
- **Ne yapıldı:**
  - `016_task_status.sql`: `task.status` (`todo`, `doing`, `waiting`, `done`). Tetikleyici `done` ile `status`'u birbirine bağlı tutar; yalnız `done` yazan eski istemciler ve işe giriş şablonları bozulmaz.
  - `resources.rs`: `tasks` kaynağına `status`; bilinmeyen değer `invalid_value` (400).
  - `ui.tsx` `ResourcePage`: tablo yerine özel görünüm için `render`.
  - `advanced.tsx`: Liste/Pano düğmesi (seçim tarayıcıda hatırlanır), 4 sütun, sürükle-bırak ve kartta "Taşı" menüsü (klavye ve dokunmatik), geciken kart kırmızı, Tamamlandı'da son 30.
  - 11 dilde yeni metinler; `styles.css` `.kanban`.
- **Doğrulama:** smoke'a iki denetim (durum geçişleri, `done` uyumu, geçersiz durum). Başsız Chrome'da örnek verilerle geniş ekran ve telefon görüntüsü; taşma yok.
- **Commit:** `30c8371`. Canlıya alınmadı.

### 2. Zamana bağlı kalan smoke denetimi
- **Neden:** "dashboard: settlements open longer…" bugün kaldı: avanslar sabit 2026-11-20 tarihinde ödeniyor, 30 günlük varsayılan sınır 22.12'de aşıldı. Koddan değil testten.
- **Ne yapıldı:** denetim önce sınırı 365 güne ayarlayıp bakıyor (`server/smoke.sh`).
- **Sonuç:** smoke 648 geçti, yalnız beklenen iki iyzico denetimi kaldı. Not: makbuz numaraları yıla bağlı (`2026-…`); 2027'de başka denetimler de kalabilir.

## Açık kalanlar
- Modasima PRD'sine göre eksikler için öncelik kullanıcıdan bekleniyor.
- Canlıya alınmamışlar: `a4672b0`, `2789db0`, `449b3cf`, `30c8371` (migration 014, 015, 016; önce yedek).
