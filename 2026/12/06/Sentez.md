# Sentez (canlı veri) — 2026-12-06

## Yapılanlar

### 1. Alt hesabı olmayan xxx / xxx.xx GL hesapları silindi (15:10)
- **İstek:** "gl accountlarda alt hesabı olmayan xxx ve xxx.xx leri yedeğini alıp siler misin"
- **Ne yapıldı:**
  - `X:\Gitlab\modfex-apparel\yedek\gl-yaprak-sil\uygula.py` ile Erp_GLAccount (CompanyId 2) tablosunda `xxx` ya da `xxx.xx` kodlu ve `kod.%` ile başlayan alt hesabı olmayan hesaplar seçildi: 203 hesap (197 xxx, 6 xxx.xx: 180.01, 195.01, 226.01, 329.01, 331.01, 760.01).
  - Bütün FK tablolarında kullanım kontrol edildi: yalnız 137'nin tamamı sıfır olan 1 Erp_GLAccountTotal satırı vardı, o da birlikte silindi.
  - Önce deneme (ROLLBACK), sonra COMMIT.
- **Sonuç:** 816 → 613 hesap.
- **Yedek:** `yedek\gl-yaprak-sil\yedek-20261206-151024.json` (tüm kolonlar; geri yüklemede INSERT ile RecId korunmalı).

### 2. Masraf kartları (Erp_Expense) gider hesaplarına bağlandı (15:11)
- `yedek\masraf-gl\eslesme.tsv` + `uygula.py`: 33 eşleşme (32 güncelleme, 10 zaten 770.05.022). Yalnız `GLAccountId` değişti; `ReflectionGLAccountId` boş bırakıldı.
- **Yedek:** `yedek\masraf-gl\yedek-20261206-151116.json`.
- **Bekleyen (kullanıcı kararı):** 02, 04, 07, 13, 14, 17, 25, 31, 36, 37, 39, 40, 41, 44, 47, 49, 50, KR01 (bölüm/hesap seçimi belirsiz).
- **Not:** `X:\Gitlab\modfex-apparel\yedek` bir git deposu değil; yedekler yalnız diskte.
