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

## Kararlar
- Not yalnız metinden kaldırıldı; primden karşılanamayan kesinti maaştan düşülmeye devam ediyor (hesap aynı).

## Açık kalanlar / sonraki adım
- Cumartesi çalışması: hafta tatili ×2 mi, gündüz mesaisi ×1,35 mi (Kasım tablosu ×1,35)? Kullanıcı kararı bekleniyor.
- 14 ayrılan kişinin çıkış tarihi; 000376 departmansız; departman tablosundaki eski/yeni kod karmaşası.
