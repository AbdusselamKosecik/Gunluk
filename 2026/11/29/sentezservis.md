# sentezservis — 2026-11-29

## Bağlam
Kullanıcı `X:\Gitlab\modfex-apparel\EXPORT 26.xlsx` (paketleme listesi, 770 koli / 102.308 parça) verdi. İstek: önce koli
raporu; onaylanırsa Sentez'de sipariş + koliler, koliler fiş 10 ile mamule, sonra yalnız okutma kalsın; etiket basılabilsin;
paketleme etiketinden / WorkOrder'dan bağlayan bir ekran.

## Yapılanlar

### 1. EXPORT 26 koli raporu (salt okuma, Sentez'e yazım YOK)
- **Neden:** Koli açmadan önce Excel ↔ Sentez siparişleri tutuyor mu görmek.
- **Ne yapıldı:** Excel satırları CTNS SEQ'e göre koliye açıldı (aynı seq'li satırlar = karma renk koli). Set kartı =
  `STYLE-<QTY Lots PER CTN>` (6201→6201-1, 2073→2073-7…; 6211 tekil). Beden hücresi = set adedi. Koli kodu önerisi
  `EXP26` + 5 hane CTN (önceki EXP2600001–709 listesiyle aynı). Renk eşleşmesi Türkçe harf katlamalı; ters yazılmış iki renk
  (SIYAH-BORDO ↔ BORDO-SİYAH) parça kümesiyle eşlendi.
- **Dokunulan dosyalar:** `docs/analiz/export26/koli_raporu.py`, `docs/analiz/export26/sorgular.sql`;
  çıktı `X:\Gitlab\modfex-apparel\EXPORT 26 - koli raporu.xlsx` (repo dışı).
- **Komutlar:** `sorgular.sql` → sqlcmd (`-W -s '|'`) ile `siparis2.txt`, `varyant.txt`; sonra
  `python -I -X utf8 koli_raporu.py "EXPORT 26.xlsx" siparis2.txt varyant.txt "EXPORT 26 - koli raporu.xlsx"`
- **Sonuç:** 770 koli, 46.754 set, 102.308 parça; Excel iç tutarlılığı temiz. 8 karma renk koli (253, 373–377, 708, 709),
  26 karma beden. 705 koli hazır, 65 sorunlu: 61 koli 6211 (PZR-P/PZR-F) siparişi yok; 4 koli (655–657, 659) 00000020'de
  6825-2 SİYAH-EKRU 90B satırı yok. İş emri uyumsuz: 4284-4 (Sentez 00000018 ↔ 4284-6), 4836-2 (Excel 6813 / sipariş
  00000016 ↔ 4558/4559; Sentez'de 4836-2 00000015'e 6816 ile bağlı). Sipariş fazlası: 00000018 SBT 38 +39, 40 +219;
  00000021 SİYAH-EKRU 90B +17; 00000019 36 +4; 00000014 LACİVERT 80B +1. Sentez'de bu siparişlerde hiç koli yok,
  UZM_PaketKoli kaydı yok.
- **Commit:** `bc92b89` — analiz: EXPORT 26 koli raporu betigi

## Kararlar
- Mevcut siparişler 00000012–21 kullanılacak (yeniden sipariş açılmayacak) — kullanıcı onayı bekliyor.

## Açık kalanlar / sonraki adım
- Kullanıcı kararları: 6211 için yeni sipariş (marka ayrımı?), 6825-2 SİYAH-EKRU 90B, 4284-4/4836-2 iş emri bağları,
  sipariş fazlası, "paketleme etiketinden içeri sokma" ekranının tarifi.
- Onaydan sonra: koli açma + fiş 10 + etiket + okutma ekranı.

### 2. Tasarım: paketleme listesinden sipariş + koli + fiş 10 (taslak)
- **Neden:** Kullanıcı: eski siparişler (00000012–16, 18–21) silinsin, listeden tek yeni sipariş açılsın, müşteri ekrandan
  seçilsin, satırlar iş emrine bağlansın (eski bağ kalksın), sonra koli aç + fiş 10. Seçimler: sil/iptal, 6813-2 iş emrisiz,
  6211 Order yap, yaklaşım A (Koli listesi sayfasında "Paketleme listesi" sekmesi).
- **Canlı bulgular (salt okuma):** sipariş kolon kalıbı 00000012'den okundu (fiyat 0, depo 177, onaylı); iş emri ↔ sipariş bağı
  yalnız UZM_SiparisWorkOrder'da (kalem düzeyi, kalemsiz bağ 0); eski 9 siparişe bakan başka tablo kaydı 0 (Erp_Box*,
  InventoryReceipt*, WorkOrderItemVariant, Allocation, Requirement, Expo, EInvoice, UZM_Paket*, SevkIrsaliye, Tezgah,
  Hammadde, SiparisPlan); EXP26% koli yok. Order yap sipariş düzeyinde reddediyor → kalem düzeyine inecek.
- **Dokunulan dosyalar:** `docs/superpowers/specs/2026-11-29-paketleme-listesi-siparis-design.md`
- **Sonuç:** builder kontrolü yapıldı, 5 soru veriyle cevaplanıp belgeye işlendi; kullanıcı onayı bekliyor.
- **Commit:** `8d6014a`

### 3. Tasarım onaylandı, uygulama planı yazıldı
- **Ne yapıldı:** kullanıcı tasarımı onayladı ("Onaylıyorum"). Plan: `docs/superpowers/plans/2026-11-29-paketleme-listesi-siparis.md`
  — 8 görev: ayrıştırıcı, eşleştirme, sipariş aç/sil/bağ taşı, kalem düzeyi Order yap, koli satırı dönüşümü + siparişe göre
  iş emri ana model kuralı, API, web sekmesi, yayın + kullanıcıyla ilk canlı çalıştırma. Koli aç / stoğa al mevcut koli
  listesi uçlarından (yeniden yazılmıyor).
- **Bulgu:** "siparişe göre" doğrulayıcı set kartını (2073-7) iş emri mamulüyle (2073) eşleştiremiyor → iş emri kolide düşerdi;
  Task 5'te ana model kuralı eklenecek. Kalem Excel ORDER NO → `Erp_OrderReceiptItem.CustomerOrderNo`.
- **Commit:** son plan commit'i (sentezservis main).

### 4. Uygulama (görev 1–6) ve EXPORT 26'nın CANLI Sentez'e yazılması
- **Neden:** Kullanıcı 13:13'te "Excel'i Sentez'e ekler misin" dedi; MODASIMA (120.02.004) onaylandı.
- **Kod (dal `paketleme-listesi`, worktree `X:\Gitlab\modfex-apparel\sentezservis-pl`, push edildi):**
  `1ac6154` ayrıştırıcı · `8f4c5de`/`e5ae79b` eşleştirme · `2c3759e`/`14dee38` sipariş aç/sil/bağ taşı ·
  `e71f4cd` kalem düzeyi Order yap · `f741feb`/`fa88b06` koli satırları + siparişe göre iş emri ana model ·
  `825997e` API uçları. Her görev ayrı ajanla yazıldı, ayrı ajanla incelendi (3. ve 5. görevde birer düzeltme turu).
- **Canlı yazım yöntemi:** scratchpad'de `canli/run` konsol uygulaması, Core'un incelenmiş commit'inden (`git archive`)
  derlendi; önce `kuru`/`koliprova` (salt okuma), sonra yazım. Bağlantı paketleme ayarlarındaki DPAPI şifresinden.
- **Sonuç (SQL ile doğrulandı):**
  - Sipariş **00000022** (RecId 585627), DocumentNo `EXPORT 26`, 11 kalem, 46.754 set; 8 kalem iş emrine bağlı
    (4284-4, 4837-2, 4294, 4312, 4115, 4366, 4295-4, 4296-4), 6813-2 iş emrisiz.
  - Eski 00000012–16, 18–21 `IsDeleted=1`, eski bağlar silindi (00000017 TEST dokunulmadı).
  - Order yap: **4315** (PZR-P, 3510) ve **4321** (PZR-F, 2970), kalemlere bağlı.
  - 770 koli `EXP2600001–EXP2600770` (KLY), 46.754 set, 81 koli iş emrisiz (6813-2); karma renk koliler doğru.
  - Mamul giriş fişi **00000057** tip 10, depo 41, 770 kalem; 770 kolide MamulFisId dolu.
- **Kalan:** QR etiket paketleme "Koli QR etiketi" ekranından; okutma sevkiyatmobil. Görev 7 (web sekmesi), 8 canlı test
  yenilemesi (bugünkü canlı değişiklik eski ID'li 8 testi kırdı), son inceleme, main'e birleştirme ve sunucu kurulumu.
