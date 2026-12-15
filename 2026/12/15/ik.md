# ik (Modasima İK) — 2026-12-15

## Bağlam
İstek: Modfex'teki IKManager gibi ama Türkiye kanunlarına göre İK; ayrıca Modfex benzeri ana sayfa ve kontrol ekranları. "Bana sorma, sırayla yap": İK → kontrol panosu → portal. Üçü de yeni depo.

## Yapılanlar

### 1. Türkiye İK ve bordro uygulaması
- **Neden:** Modasima'da personel, vardiya, puantaj, prim ve bordro için tek yer yoktu.
- **Ne yapıldı:** .NET 10 minimal API + Dapper + SQL Server + sade JS (IKManager yapısı). Personel, izin, vardiya planı, puantaj, parametrik prim, bordro (her satırda hesap açıklaması ve kanun maddesi), resmi bordroyla karşılaştırma, pusula, kıdem/ihbar, yasal değerler ekranı. 2026 değerleri tohumlandı; kaynaklar `docs/mevzuat.md`.
- **Dokunulan dosyalar:** `X:\Gitlab\Modasima\ik` (`src/ModasimaIk/{Hesap,Is,Api,Veri,wwwroot}`, `db/tablolar`, `tests`, `deploy`, `docs`)
- **Komutlar:**
  ```bash
  dotnet test
  bash tests/dene.sh < /dev/null > dene.txt 2>&1   # boruya bağlama: arka plandaki sunucu boruyu tutar, takılır
  powershell -File deploy/yayinla.ps1
  ```
- **Sonuç / doğrulama:** 62 birim testi; LocalDB'de uçtan uca senaryo; sahte PDKS ile puantaj; 25 ekran. Asgari ücret neti 28.075,50 ve işveren maliyeti resmi rakamlarla aynı.
- **Commit:** `4292bd7`, `9a019a9`

## Kararlar
- Bütün ödemeler resmi bordroda; maaş/prim ayrımı yalnız gösterim. Bordro dışı ödeme tutulmaz.
- 2027 değerleri girilmeden 2027 bordrosu hesaplanmaz.
- Sahte PDKS veritabanının adı `ModasimaPdks_Deneme`. İlk sürümde `zkbiotime` adını kullanmıştım; LocalDB klasöründe aynı adlı eski dosya olduğu için oluşmadı, dosya değişmedi.

## Açık kalanlar / sonraki adım
- Canlıya kurulmadı; canlı PDKS ve Sentez'e bağlanılmadı.
- İkinci PDKS (192.168.1.3:8095) okunmuyor.
- Mali müşavir teyidi: emekli SGDP işçi payı %7,5, SGDP işveren %24,75, yemek kartı istisnaları, Nisan 2026 yemek istisnası.
- 2027 asgari ücret ve dilimleri; 2027 dini bayramları tahmini.
- Yok: saatlik/yarım gün izin, denkleştirme, MUHSGK gönderimi; vardiya saati değişikliği tarihli değil.
