# kontrolpanosu — 2026-12-08

## Bağlam
Pano iskeleti dün yayınlandı (8 sekme, tek örnek kontrol, "kim işini yapmamış" kişi listesi). Kullanıcı 9 bölüm için ~45 maddelik
liste verdi (Finans, İK, Satınalma, Kesim, Bantlar, Paketleme, Mamul Depo, Hammadde Depo, Sevkiyat). Hedef: maddeleri panoya almak.

## Yapılanlar

### 1. Keşif (canlı DB, salt okuma)
- **Neden:** Her maddenin hangi tablodan geleceği bilinmiyordu; sorgular diğer repolarda (bantdurumekrani, paketleme, kesimhane, malkabul, ik) dağınıktı.
- **Ne yapıldı:** 4 paralel araştırmacı ajan (Finans+Satınalma, İK+Bantlar, Kesim+Paketleme+Mamul, Hammadde+Sevkiyat); her madde için taslak SQL + bugünkü sayı + belirsizlikler.
- **Dokunulan dosyalar:** `docs/kesif/2026-12-08/<grup>/RAPOR.md` + `*.sql`
- **Bulgular (önemli):** muhasebe Sentez'de 28.11'den beri yeni; satınalma onayı kullanılmıyor; kesim başlangıç/bitiş saati yok; bant sonu okutma 29.11'den beri yok, bant hedefi ve güncel modellerde iş etüdü yok; günlük izin hiçbir sistemde girilmiyor; tezgâh adedi koli adedinin 2 katı (parça/takım); zkbiotime Türkçe collation `'LINE' LIKE 'line%'`'i bozuyor → `COLLATE Latin1_General_CI_AS`; zkbiotime1 eski kopya.
- **Commit:** `4f288eb` — Keşif: 9 bölümün maddeleri için canlı DB araştırması

### 2. Tasarım (brainstorming) ve plan
- **Kararlar (kullanıcı):** sekmeler listedeki gibi 9; yaklaşım A = kontrol türü **sayaç** (kart + ayrıntı) / **liste** (takılan iş, eşikli); 5 dk yenileme yeterli; okuma bağlantısı **uzman**, sunucuda yetki değişikliği yok; **sorumlu kaldırıldı**, ana sayfa bölüm bazlı; tezgâh/koli **takım ve adet ayrı**; beyaz/mavi yaka IKManager'da alan; bant hedefi `UZM_ProductLines` üzerinde, **Bant Durum monitöründen tabletle** girilir; karantina eşiği 48 sa → **1 hafta**; "Change izin" = بدل راحة.
- **Dokunulan dosyalar:** `docs/superpowers/specs/2026-12-08-sekme-icerikleri-design.md`, `docs/superpowers/plans/2026-12-08-sekme-icerikleri.md`
- **Commit:** `ec117da`, `7b31832` (onay), `29545d7` (plan)

### 3. Uygulama (alt ajanlarla, her görev ayrı gözden geçirme)
- **Çekirdek:** `1a4f4a4` okuyucu (`tur`, `not.*`, `etiket.*`, 9. sekme Paketleme, SentezServis) · `03cfecf`+`f6c5a40` çalıştırıcı (çoklu sonuç kümesi, liste ek sütunları, 4 paralel) · `eb0bd37` bölüm özeti, Sorumlular silindi · `b6033de` ekran (sayaç kartları, ayrıntı tablosu, CSV) · `c154852` okuma = uzman, `--dene <sekme>/<kod>` komutu.
- **Şema (canlı, kullanıcı onayıyla 10:18):** `db/001_bant_hedef.sql` → `ALTER TABLE dbo.UZM_ProductLines ADD SaatlikHedef decimal(9,2) NULL`; doğrulama `COL_LENGTH=5`, 9 satır NULL. Commit `9bdc866`.
- **Kontroller (40 dosya):** `ea28748` Finans+Satınalma · `754c251` Kesim · `4ef7b72` Paketleme+Mamul · `a19d729`+`914478d` Hammadde (karantina-48-saat → h4, eşik 168) · `60e86fa`+`f5377b2` Sevkiyat (geciken order alt sınırı 01.10.2026) · `c9ed1d2` Bantlar · `8375d09`+`3a2fb36` İK (yaka = IKManager `Personel.Yaka`, eşleme `Personel.PdksId = personnel_employee.id`).
- **Son genel gözden geçirme düzeltmeleri:** `15b20a4` — KHML öneki, silinmiş irsaliye başlığı, her kontrol **her zaman geri alınan işlem** içinde (uzman yazabildiği için güvenlik), JS sıralama/tarih/eşik 0, i1 en yeni gün önce.
- **Komutlar:**
  ```bash
  dotnet test tests/KontrolPanosu.Tests                       # 57/57
  dotnet run --project src/KontrolPanosu -- --dene <sekme>/<kod>
  dotnet run --project src/KontrolPanosu -- --deneme           # 40 kontrol, ~3 sn, hatasız
  powershell -ExecutionPolicy Bypass -File src\KontrolPanosu\yayinla.ps1
  ```

### 4. Yayın
- **Ne yapıldı:** `yayinla.ps1` → `C:\Server\KontrolPanosu`; sunucu `.env`'inde OKUMA_SQL_* uzman'a çevrildi; 40 SQL kopyalandı; `/api/saglik` → ok.
- **Canlı sayılar (08.12 sabah):** F1 4, F6 4; İK bugün gelmeyen beyaz 4 / mavi 77; mesai beyaz 80,9 / mavi 93 sa; i1 305; A3 4, A4 3; K1 12; tezgâhta 4.637 adet / 2.318,5 takım; depoda 512 koli; mamule alınmamış 276 koli; önümüzdeki ay 29 order / 230.720; geciken 39 order.

## Kararlar
- Test kayıtları: `TEST%`, **iş emri** `00000001`, `KHML%`; satınalma siparişi 00000001 gerçek, süzülmez.
- Takım/adet oranı yalnız veriden kanıtlanan orderlarda (tezgâh/koli = 2); bilinmeyende diğer birim boş, kart "—" (kullanıcıya "2 varsayalım mı" soruldu, cevap bekleniyor).
- Olay dökümleri (girilen izinler, PDKS düzenlemeleri, bu hafta gelecek) sayaç; açık iş sayısını şişirmez.

## Açık kalanlar / sonraki adım
- **Tarayıcıda ilk giriş kontrolü** (giriş bilgisi olmadığı için yapılamadı): ana sayfa, Bantlar "—", m3 500 satır notu, p3 sıralama + CSV, Arapça RTL, konsol temiz.
- Takım/adet için varsayılan 2 kararı.
- Günlük izin girişi, satınalma onayı, kesim saatleri, bant sonu okutma ve iş etüdü süreçleri başlamadıkça ilgili kartlar 0/"—" kalır (notlarla).
