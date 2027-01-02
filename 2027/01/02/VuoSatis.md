# VuoSatis — 2027-01-02

## Bağlam
Kullanıcı satış için bir araç istedi: Apollo'daki Türkiye firmalarının sitelerini paralel okuyup her birine kısa, kibar tanışma maili yazsın, mailler bir tabloda dursun, sonra gün gün gönderilsin. Kime yazılacağı ve ne söyleneceği bana bırakıldı.

## Yapılanlar

### 1. Araç ve tablo
- **Neden:** yeni veritabanı gerekmedi; 192.168.250.5 üzerindeki `apollo` veritabanında yaklaşık 296 bin Türkiye firması zaten var.
- **Ne yapıldı:** Go ile tek exe. `hazirla` (tablo + aday seçimi), `calis` (site oku, yazdır, denetle), `planla` (günlere böl), `durum`, `dene`.
- **Dokunulan dosyalar:** `X:\GitHub\vuo-app\VuoSatis` içinde `main.go`, `db.go`, `site.go`, `mail.go`, `bilgi.md` (ürün, referans, üslup), `sema.sql`, `satis_test.go`, `derle.sh`, `README.md`. Bağlantı bilgisi yalnız `.env` içinde, git'e girmez.
- **Veritabanına eklenen:** `dbo.satis_mailleri`, `dbo.satis_ayar`, görünüm `dbo.satis_gonderim`. Mevcut Apollo tablolarına yazılmadı.
- **Komutlar:**
  ```bash
  sh derle.sh
  ./vuosatis.exe hazirla
  ./vuosatis.exe calis -n 365 -indir 50 -yaz 12
  ./vuosatis.exe planla -gunluk 40
  ```
- **Sonuç / doğrulama:** 3.232 aday. İlk 400 tekstil firması: 205 hazır, 135 uygun değil, 60 site yok. 365 firma 2 dk 49 sn. Referans cümlelerinin tamamı ve 55 rastgele mail okundu, yanlış iş yakıştırması yok. claude yokken ve oturum kapalıyken firmalar sıraya döndü. Künye boşken `satis_gonderim` 0 satır, doluyken 205 (deneme geri alındı).
- **Commit:** `99d3f7e`, `9d081bb` (yalnız bu diskte, depo yok)

## Kararlar
- **Hedef:** önce tekstil/giyim/deri, Apollo'da 20-2000 çalışan; diğer üretim 50-2000. Apollo sayısı LinkedIn'den geldiği için fabrikalarda düşük görünür.
- Mevcut müşteriler ve kendi sitelerimiz listeden çıkarıldı.
- **Model:** kurulu `claude` CLI, Sonnet 5.6. Haiku 5.5 çok daha ucuz ama Türkçesi yer yer bozuktu. Araçlar kapalı çalışır.
- Mailde fiyat, yüzde, tasarruf sözü yok. Kanıt cümlesi sitede birebir geçmek zorunda.
- MAN referansı maillerde kullanılmadı: iş kapsamı kullanıcıya soruldu, onay bekliyor.
- **Hız planı:** ilk 5 gün 20, sonra 40 mail; sitede bulunan adresler önce, tahmini info@ adresleri sonda.

## Açık kalanlar / sonraki adım
- Ticaret unvanı ve MERSİS `satis_ayar` tablosuna girilecek; girilmeden gönderim listesi boş.
- İYS: gönderen kaydı, alıcı adreslerinin yüklenmesi, ret kontrolü.
- Gönderici yazılmadı (SMTP hesabı ve İYS sonrası).
- GitHub deposu yok, kullanıcının onayı bekleniyor.
- Sırada 733 tekstil ve 2.099 diğer üretici var.
