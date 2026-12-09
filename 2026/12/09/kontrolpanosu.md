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

---

### 2. Tarihli vardiya dönemi + günlük bant hedefi (tasarım, plan, uygulama)
- **Neden:** Bkz. IKManager.md / bantdurumekrani.md aynı gün. Tasarım `docs/superpowers/specs/2026-12-09-vardiya-donem-gunluk-hedef-design.md`, plan `docs/superpowers/plans/2026-12-09-vardiya-donem-gunluk-hedef.md` (8 görev, alt ajanlarla; her görev ayrı inceleme).
- **Sentez tablosu:** `db/002_bant_gunluk_hedef.sql` → `dbo.UZM_BantHedef` (Id, BantId, GecerliBaslangic date, GunlukHedef decimal(9,2) NULL CHECK>0, Giren, Zaman; UNIQUE BantId+GecerliBaslangic). Kullanıcı onayıyla 09.12 23:12 canlıya uygulandı: `sqlcmd -b -S 10.250.1.1 -d SentezCore -U uzman -i db/002_bant_gunluk_hedef.sql` (şifre SQLCMDPASSWORD ile .env'den). Commit `9a35527`.
- **Pano:** `kontroller/bantlar/bant-durum.sql` — UZM_Calendars / UZM_Ayar BantSaatlikHedef / SaatlikHedef kalktı; GUNDUZ'un bugünkü dönemi + molaları IKManager'dan, iş günü (Tatil, HaftaTatili, `DATEDIFF(day,'19000107',@gun) % 7`), `AnlikHedef = ROUND(GunlukHedef * calisma / toplam, 0)`. `--dene` canlıda: çalışma 505 / toplam 505, hedef boş olduğu için "—". Commit `00e5b46`; yayınlandı, sağlık `ok`.

### 3. Pano telefon görünümü
- **Neden:** Kullanıcı kontrol ekranlarını mobilde görmek istedi.
- **Ne yapıldı:** `site.css` `@media (max-width:700px)`: tablo satırları kart (her `td` solda `data-l` sütun adı, sağda değer), thead gizli, boşluklar daralır, bölüm kartları 2 sütun, sayaçlar tek sütun, giriş formu tam genişlik. `app.js`: tablo `.tablo-kap` içinde; `etiketle()` her çizim/aramada hücrelere sütun adını yazar; sıralama yeniden çiziminde sarmalayıcı değiştirilir.
- **Doğrulama:** sahte `fetch` ile scratchpad'de headless Chrome; 360 px iki çerçeve (ana pano, Finans sekmesi) ve 1280 px masaüstü ekran görüntüsü — masaüstü değişmedi. Telefonda başlığa dokunarak sıralama yok (thead gizli); arama ve Excel var.
- **Commit:** `86a4e97`; yayınlandı, sağlık `ok`.
