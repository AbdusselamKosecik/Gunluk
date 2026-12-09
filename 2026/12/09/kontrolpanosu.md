# kontrolpanosu — 2026-12-09

## Bağlam
Pano 40 kontrolle canlıda (dün). Kullanıcı Finans'a haftalık özet istedi: kasa kaydı, fatura, muhasebe fişi (GLReceipt) toplamı — geçen hafta / bu hafta.

## Yapılanlar

### 1. Finans f7 — haftalık belge sayısı
- **Neden:** Muhasebe girişinin haftadan haftaya ritmini tek kartta görmek.
- **Ne yapıldı:** `sayac` kontrol; 6 sayaç (Kasa/Fatura/Fiş × geçen/bu hafta) + 3 satırlık ayrıntı (Tür, GecenHafta, BuHafta, Dönem). Hafta **cumartesi** başlar (IKManager `Vardiya.HaftaTatili` = '5' cuma), `DATEDIFF(day,'19000106',@gun) % 7` ile @@DATEFIRST'ten bağımsız. Bu hafta = cumartesi→bugün; geçen hafta tam cmt–cuma. Belge tarihi (ReceiptDate) bazlı; silinmiş/iptal hariç. Kasa = Erp_CurrentAccountReceiptItem+Erp_Cash (f4 tanımı), fatura = Erp_Invoice tüm tipler, fiş = Erp_GLReceipt. Tutar değil **adet** (para birimleri karışık). CTE ikinci SELECT'te görünmediği için ara sonuç `@s` tablo değişkeninde.
- **Dokunulan dosyalar:** `src/KontrolPanosu/kontroller/finans/f7-haftalik-belge-sayisi.sql`
- **Komutlar:**
  ```bash
  dotnet run --project src/KontrolPanosu -- --dene finans/f7-haftalik-belge-sayisi
  dotnet test   # 57/57
  powershell -ExecutionPolicy Bypass -File src\KontrolPanosu\yayinla.ps1
  ```
- **Sonuç / doğrulama:** 09.12: Kasa 2→7, Fatura 1→2, Muhasebe fişi 2→10 (geçen→bu). --deneme 41 kontrol hatasız; sunucu sağlık `ok`.
- **Commit:** `3285a23` — Kontroller: Finans — haftalık kasa/fatura/muhasebe fişi sayısı

## Kararlar
- Hafta başı cumartesi; adet gösterilir, tutar gösterilmez (istenirse para birimi bazlı ayrı sütun).

## Açık kalanlar / sonraki adım
- Vardiya (çok bölümlü, tarihli) + günlük bant hedefi tasarımı: kullanıcının mola/geç kalma sorusuna cevabı bekleniyor.
- Takım/adet varsayılan çarpan 2 onayı bekliyor.
