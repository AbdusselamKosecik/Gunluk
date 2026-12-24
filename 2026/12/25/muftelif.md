# muftelif — 2026-12-25

## Bağlam
SentezPlaning Yıkama Planı. Asiye Hanım'ın 24.12 22:03 maili (`Yıkama Planı Güncellemeleri hk. (5).eml`): oran etiketi ve Data sayfası düzelmiş ("doğruluğunu kontrol edeceğim"). Yeni tek istek, PP SPONGE örneğiyle: ekranda her haftada tekrarlanan kapasite kalksın, yerine Excel'deki eleman ihtiyacı satırı gelsin. "Neredeyse bitmiş olacak."
Canlıda `a3a6fd9` vardı (24.12 20:48).

## Yapılanlar

### 1. Ekranda haftalık eleman ihtiyacı
- **Neden:** kapasite (855) bütün haftalarda aynı ve soldaki "Mevcut Kapasite" kolonunda zaten var; Excel'deki "Weekly Operators Requirement" satırı ekranda yoktu.
- **Ne yapıldı:**
  - API: `YikamaOzetSatirDto.ElemanIhtiyaci` (hafta başına yük ÷ kişi başı haftalık saat; vardiyalı 43,5, normal ve karma 45). `YikamaOzetKurucu.Eleman`, yuvarlanmamış yükten; böylece en yüksek haftası sağdaki "Operatör" kolonuyla hep aynı.
  - Plan çıktısındaki satır da artık bu alanı yazıyor (önceden kendi hesaplıyordu), ekran ile Excel ayrışamaz.
  - Ekran (`YikamaOzetTablo.tsx`), satır altı: kişi grubunda `eleman ihtiyacı` + `yük / kapasite %`; DYE/WHITE'ta `yük (adet)` + `%`; makine satırlarında yalnız `%`. Yük var ama kapasite girilmemişse `—`.
- **Kapsam:** makine satırlarına (1ST/2ND WET, DRYING, OZON, SIKMA) haftalık makine ihtiyacı eklenmedi, istenmedi; Excel'de de yok. "Excel'e aktar" dosyası değişmedi.
- **Commit:** `6b0fda3`

### 2. Doğrulama
- 2 yeni test ve alan adı testi önce düştü, sonra geçti; toplam 398/398, `tsc`/`eslint` temiz.
- Canlı DB kopyasıyla yeni paket (5302): özet satırları yeni alan dışında canlıyla birebir; Plan çıktısı ve Excel'e aktar 0 hücre farkı; 9 kişi grubunda ekran = Excel satırı ve en yüksek hafta = Operatör kolonu. PP SPONGE: 17,9 · 26,6 · 19,6 · 24,9 · 19,1 · 9,8 · 9,5 · 6,1 · – · 0,2 · 1,2.
- Kopyalar silindi.

### 3. Durum
- **Paket:** `X:\Gitlab\fredericTr\SentezPlaning-paket-2026-12-25-6b0fda3.zip`. **Canlıya kuruldu (01:27, kullanıcı onayıyla):** adımlar `2026/12/24/muftelif.md` §7, DB göçü yok, kapalı kalma 3 sn. Yedek: `C:\Deploy\SentezPlaning-yedek-20261225-0127` (DB dahil).
- **Canlı doğrulama:** uçlar 200, 9 kişi grubunda ekran = Excel satırı, yeni arayüz paketi yayında. Kullanıcı hesabıyla giriş yapılıp ekran gezilmedi.

## Gözlem
- Müşteri Gruplar ve Operasyonlar ekranını kullanmaya başlamış: `WSH-CLOSE POCKET BAG` satırını açıp 5293-1 ve 5357-1'i atamış. `TERS ÇEVİRME` satırını da açmış (grup adı "5180", 2 vardiyalı kişi) ama 5179 ve 5180'i atamamış; yükleri (10,4 sa) hâlâ "Eşlenmeyen"de. Program hatası değil, cevapta hatırlatıldı.

## Açık kalanlar / sonraki adım
- Müşteriye cevap metni verildi, gönderilmesi kullanıcıda.
- `feature/sentez-planing-gruplar` hâlâ `main`'e alınmadı.
