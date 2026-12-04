# Dokuman — 2026-12-04

## Kart kod önerisi Excel'i (kart-kod-semasi.md §7.2 adım 1)
- **İstek:** Sentez'deki tüm Inventory listesi + önerilen kod (TR/EN) + eski kod + kullanıldığı 3 örnek model.
- **Betik:** `Dokuman/sentez/kart-kod-onerisi.py` (salt okuma; fortilog/.env'deki SENTEZ_SQL_* ile 10.250.1.1).
  - Ad içi anahtar kelime kuralları → TÜR-ALTTÜR; sıra eski koda göre.
  - Mamul kodu aynen kalır; KP- kapları tip 5 → SFG-CUP, tip 4 → TRM-CUP.
- **Örnek modeller:** Erp_WorkOrder.InventoryId boş, Erp_Recipe boş. Model bilgisi `Erp_Requirement → Erp_WorkOrder → Erp_WorkOrderItem.InventoryId` (tip 6) yolundan alındı, en yeni iş emri önce.
- **Çıktı:** `X:\Gitlab\modfex-apparel\Kart-Kod-Onerisi.xlsx`.
  - Sayfalar: Kartlar, Özet, Açıklama.
  - 4.205 kart: 1.694 mamul, 2.511 malzeme/demirbaş. 1.364 malzemede örnek model var. 99 kart eşleşmedi (elle atanacak).
- **Önerilen yeni alt türler (★, onay bekler):** FAB-WVN, TRM-BON çubuk balen, TRM-PAD, PKG-GBX ürün kutusu/kapak (370 kart), PKG-INS insert, CNS-PPR pastal altı kağıdı.
- **Commit:** bu tur.

### Düzenleme turu (11:40, yalnız Excel; kullanıcı: "db'den bir şey değiştirme")
- 99 eşleşmeyen kart `ELLE` sözlüğüyle atandı. Kodsuz kalan 15 kart:
  - Stok kartı olmamalı: iade, fiyat farkı, kalıp bedeli, kira geliri, kazan boyama, para bandı.
  - Test / kullanılmayan kartlar.
  - DFC1/6-21 (ne olduğu belirsiz).
- Yeni önerilen alt türler: PKG-PIN kılçık, PKG-TSU pelür.
- Eski genel ürün kartları (00002…06) → TRD.
- İngilizce ad: alt tür baş kelimesi + özellikler + ölçüler (kural 4). Sözlüğe ~150 kelime eklendi; marka/model adları aynen kalır.
- "SÜS HARİÇ … LASTİK" → TRM-ELS düzeltildi.
- Sonuç: 4.205 kart, 15 kodsuz.
# Dokuman — 2026-12-04

## Yapılanlar
### 1. Yayın (13:45)
- 10.250.1.1:8095'e yeniden yayın (47 sayfa): FortiGate Logları kılavuzu + İK BioTime eksik okutma bölümü (`ec2d14b`).

### 2. İş akışı ve sistem topolojisi (13:45–14:05)
- **Neden:** Kullanıcı "dokümana göre iş akışı ve topoloji çıkar, ekle".
- **Ne yapıldı:** Yeni grup "Süreç ve Sistem" (`olustur.py` KILAVUZ['genel']):
  - `kilavuz/genel/01-is-akisi.md`: 22 adım (Modfex_Workflow.pdf v1.0) + bizim uygulamalar + Sentez fişleri + kontroller + depolar + kişiler + etiketler; Mermaid akış şeması.
  - `kilavuz/genel/02-topoloji.md`: sunucu, web uygulamaları (port/dış adres/DB/giriş/servis adı; servis adları sunucudan doğrulandı), arka plan servisleri, saha cihazları, ağ notları; Mermaid şema.
- **Mermaid:** `site/web/mermaid.min.js` (11.4.1, yerel, CDN yok). `app.js semaCiz()` ```mermaid bloklarını çizer (useMaxWidth:false, yatay kaydırma, sol hizalı). `yolCevir()` yol satırını menüden çevirir.
- EN/AR: `site/veri/ceviri/{en,ar}/genel/*.md` (alt ajan). AR şemalarda ← → olarak düzeltildi.
- **Doğrulama:** Edge headless ekran görüntüleri (TR, AR); canlıda `u-genel-01.json` ve `mermaid.min.js` 200.
- **Commit:** `0cbd3a4`, `8904376`.

## Açık kalanlar
- PDF'teki [TBC] sorumlular (adım 7, 20, bazı yöneticiler); Paketleme 130+10 bilgisi kılavuzda yok; mfr.uzmanadres.com → 192.168.0.62.

### 3. mfr.uzmanadres.com → 10.250.1.1 (14:25)
- **Neden:** Kullanıcı "mfr.uzmanadres.com'u 10.250.1.1'e yönlendir". mfr = PDKS (ZKBioTime :8088), eski 192.168.0.62'ye gidiyordu.
- **Ne yapıldı:** Canlı `C:\Server\Nginx\conf\nginx.conf` (depodakiyle aynıydı), önce `nginx.conf.yedek-<tarih>`. `proxy_pass http://192.168.0.62:8088` → `http://127.0.0.1:8088`.
  - Yerelde kopya nginx ile `-t` testi başarılı.
  - WinRM bu PC'den kapalı (TrustedHosts); servis `sc \10.250.1.1 stop/start nginx` ile yeniden başlatıldı.
- **Doğrulama:**
  - Host başlığıyla: mfr 302 → BioTime /login; mf-s, mf-selvedge, mf 200; mf-ik, mf-service 302 giriş.
  - Dışarıdan https://mfr.uzmanadres.com → 302 /login/?next=/.
- **Commit:** portal `6da344b`; topoloji sayfası güncellendi (`5cf3570` + EN/AR).

### 4. Süreç ve Sistem görünür yapıldı (16:10)
- **Kullanıcı:** "topoloji ve iş akışını neden ekleyemedin" — sayfalar canlıdaydı (13:45'ten beri) ama Uygulamalarımız altında gömülüydü, ana sayfada görünmüyordu.
- `olustur.py`: 'genel' grubu MENU başına ayrı kök (açık), yol ['Süreç ve Sistem']; ana sayfada ilk kart. `app.js`: yolCevir MENU[0] özel durumu kaldırıldı; resim kartı "R · U".
- Not: dün gece "rica edeceğim" ifadesi ileride istenecek diye yorumlandı, iş bugün 13:45'te yapıldı.
