# IKManager — 2026-12-06

## Bağlam
Dün (05.12) vardiya kuralları, ödeme listesi Excel, nakit/banka süzgeci, engelli işaretleme ve engelli kısa gün canlıya alındı.
Bugün kullanıcı: pusuladaki "primden karşılanamadı" notunu kaldır; engellileri listeden süzme ve Excel çıktılarına ekleme.

## Yapılanlar

### 1. "primden karşılanamadı" notu kaldırıldı
- **Neden:** Kullanıcı: bordroda / pusulada avansın primden yetmediğini belirten not görünmesin.
- **Ne yapıldı:** `Hesap/PrimMotoru.cs`: maaşa aktarılan kesintinin açıklamasına "primden karşılanamadı" eklenmiyor (kesinti aynen maaştan düşülüyor).
  Kasım ve Aralık bordrosu yeniden hesaplandı (`POST /api/bordro/{donem}/hesapla?puantajDa=false`).
- **Sonuç:** `BordroSatir.Detay` içinde notlu satır 0. Kasım toplam 3.041.420 (değişmedi), Aralık taslak 3.671.525.

### 2. Engelli süzgeci ve Excel sütunu
- **Ne yapıldı:**
  - Personel listesi (`personel.js`, `PersonelUclari.cs` SELECT'e `p.Engelli`): "Yalnız engelliler / Engelli olmayanlar" seçimi, adın yanında ♿.
  - Bordro (`bordro.js`): "♿ Yalnız engelliler" kutusu (sessionStorage `bordroEngelli`), nakit/banka sekmeleriyle birlikte; tablo, özet kartları
    ve tüm çıktı bağlantılarına `engelli=1`. `yazdir.js` `bordroApi` süzer.
  - `BordroUclari.cs`: `/excel` ve `/odeme-excel` `engelli` parametresi (string; `bool?` "1"i bağlamıyor → 400 hatası alındı, düzeltildi).
    Bordro, ödeme listesi (Departman'dan sonra) ve puantaj Excel'ine "Engelli" sütunu. `BordroListeSatiri.Engelli`.
- **Sonuç / doğrulama:** engelli=1 ile ödeme listesi ve bordro Excel'i 21 satır; puantaj Excel'inde 21 "Evet"; tarayıcıda Aralık
  bordrosu yalnız engelliler: 21 kişi, net 170.960. 75 test geçti. Canlı yedek `IKManager-20261206-1035`.
- **Commit:** `46d280f`

### 3. Cumartesi çalışması ×1,35 (gündüz mesaisi)
- **Neden:** Kullanıcı kararı: "Cumartesi tablodaki gibi 1,35 olsun" (Kasım tablosunda Cumartesi saatleri FmGunduz'da).
- **Ne yapıldı:** `PuantajOzeti.CumartesiCalismaDk` (hafta tatili çalışmasının Cumartesi kısmı); `BordroIsi` şirket bordrosunda bu süre
  FM_GUNDUZ'a eklenir, FM_CIFT'ten (×2) düşülür. Cuma ve resmi tatil ×2 kalır. Test `Cumartesi_calismasi_ozette_ayrica_sayilir` (76 geçti).
- **Sonuç:** Aralık bordrosu yeniden hesaplandı: FM_GUNDUZ 20 kişi 5.630, FM_CIFT 7 kişi 6.552 (Cuma 4 Aralık), toplam net 3.669.350.
  Kullanıcı "paket çıkartıp güncelle" dedi → `deploy/guncelle.ps1` (publish + kopya), canlı yedek `IKManager-20261206-1039`, site 200.
- **Commit:** `87341bc`

## Kararlar
- Cumartesi çalışması gündüz mesaisi ×1,35 (kullanıcı kararı); Cuma / resmi tatil ×2.
- Not yalnız metinden kaldırıldı; primden karşılanamayan kesinti maaştan düşülmeye devam ediyor (hesap aynı).

## Açık kalanlar / sonraki adım
- 14 ayrılan kişinin çıkış tarihi; 000376 departmansız; departman tablosundaki eski/yeni kod karmaşası.
