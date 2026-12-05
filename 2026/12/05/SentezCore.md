# SentezCore — 2026-12-05

## Hizmet kartları İngilizce + TR/AR alanları (GLAccount'taki gibi)
- **İstek:** "10.250.1.1'de hizmetlere GLAccount'ta yaptığımız gibi İngilizce yapıp yanına 2 alan açıp (meta tabloları dahil) çevirilerini yap."
- **Örnek alınan:** Erp_GLAccount: AccountName İngilizce; UD_Turkce ve UD_Arabic (UdtName = nvarchar(50)); Meta_DataField 224/229.
- **Ne yapıldı:** `X:\Gitlab\modfex-apparel\yedek\hizmet-ceviri\uygula.py`, tek transaction:
  1. `ALTER TABLE Erp_Service ADD UD_Turkce dbo.UdtName NULL, UD_Arabic dbo.UdtName NULL`.
  2. Meta_DataField 224/229 kopyalandı (TableName = Erp_Service) → RecId 236/237.
  3. 360 kartta `UD_Turkce = eski ServiceName`, `ServiceName = EN`, `UD_Arabic = AR` (UpdatedBy = 1).
- **Çeviri:** alt ajan → `ceviri.tsv`. Alan 50 karakter olduğu için 4 donanım adı kısaltıldı.
- **Belirsiz çeviriler:** ÜST → TOP, Reklamasyon → CLAIMS, Boya Bedeli → DYEING FEE, Yansıtma Bedeli → RECHARGE FEE.
- **Doğrulama:** ROLLBACK denemesi geçti, sonra `--onayla` ile COMMIT. COL_LENGTH = 100; Erp_Service için meta kaydı 3; 360/360 güncel.
- **Yedek:** `yedek-20261205-111349.json` (eski ServiceName'ler; önceki iki dosya başarısız/deneme çalıştırmalarından).
  Geri alma: `ServiceName = UD_Turkce`.
- **Açık:** SentezCore_test'te bu alanlar yok (eşitlemek gerekirse aynı ALTER + meta 236/237). Sentez ekranında alanların görünmesi istemci yeniden açılınca kontrol edilecek.

## Gelir/gider kartları (Erp_Expense) — aynı işlem (12:50)
- Erp_Expense: 51 kart (ExpenseType 1 gider: 50, 2 gelir: 1 — Shopify kargo). Ad alanı `Explanation` (UdtExpShort, nvarchar(50)).
- Çeviriler elle yazıldı: `X:\Gitlab\modfex-apparel\yedek\gelir-gider-ceviri\ceviri.tsv`.
- `uygula.py` hizmet betiğinden uyarlandı: ALTER ADD UD_Turkce/UD_Arabic (UdtName) + Meta_DataField 238/239 (224/229 kopyası) + 51 kartta Explanation → EN, eski ad UD_Turkce, AR UD_Arabic.
- ROLLBACK denemesi sonra COMMIT. Yedek: `yedek-*.json` (onaylı çalıştırmanınki en son). Geri alma: `Explanation = UD_Turkce`.
