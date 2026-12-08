# IKManager — 2026-12-08

## Bağlam
Kullanıcı "yaka kartı eklenmiş bakar mısın" dedi; kodda, IK DB'de, BioTime'da ve canlıda "yaka" geçen hiçbir şey yoktu
(en yakını Güvenlik giriş kaydındaki "Kartsız giriş"). Ardından istek netleşti: "beyaz yaka mavi yaka; yaka kartı için bir şey
çıkar; resimleri PDKS'den al, ekrana".

## Yapılanlar

### 1. Beyaz / mavi yaka
- **Ne yapıldı:** `db/tablolar/012_yaka.sql`: `Personel.Yaka varchar(5) NOT NULL DEFAULT 'mavi' CHECK (beyaz|mavi)`.
  İlk dolum yalnız sütun eklenirken (EXEC içinde UPDATE): Administration departmanı (şoför/temizlik/büfe/güvenlik/yardımcı hariç),
  PRODUCTION MGMT, ya da görev Manager/Specialist/Officer/Accountant/Planning/Lawyer/Data Entry/Follow Up/Hr/Engineer → beyaz.
  Sonuç 24 beyaz, 354 mavi. Supervisor'lar mavi bırakıldı (İK karttan değiştirir).
- Kart (İstihdam sekmesi) "Yaka" seçimi; PUT `Yaka = ISNULL(@Yaka, Yaka)` (yalnız beyaz|mavi kabul).
- Personel listesi: "Yaka" sütunu (rozet) ve süzgeç. Bordro: yaka seçimi (sessionStorage `bordroYaka`), `&yaka=` tüm çıktılara;
  `BordroListeSatiri.Yaka`; bordro, ödeme listesi (Departman'dan sonra, toplam sütunu 11'den başlar) ve puantaj Excel'lerine "Yaka".

### 2. Fotoğraf PDKS'den
- **Neden:** BioTime diskteki fotoğrafları şifreli (`eav101$`) tutuyor; BioTime web `:8088/auth_files/photo|biophoto/<emp_code>.jpg`
  şifresiz JPEG veriyor (bkz. 2026-11-17 / 11-29 günlükleri). Şifre çözülmedi.
- **Ne yapıldı:** `Veri/PdksFoto.cs` (typed HttpClient, 8 sn): Personel.PdksId → BioTime `personnel_employee.emp_code` → önce photo,
  sonra biophoto; FF D8 kontrolü; bellekte 6 saat (yoksa 30 dk). Uç `GET /api/personel/{id}/foto` (oturum gerekli, private max-age 3600).
  Ayar `IKManager:BioTimeWebAdres` varsayılan `http://127.0.0.1:8088` (canlı aynı sunucu); geliştirmede `http://10.250.1.1:8088`
  (appsettings.Development.json, git dışı). Liste: 28px küçük resim (lazy); kart başlığı avatar.

### 3. Yaka kartı
- `yazdir.html?tur=yaka&ids=1,2,3` → `yakaKartlari()` (yazdir.js): CR80 dikey 54×85,6 mm; üst bant şirket adı (AR+EN),
  fotoğraf (yoksa baş harfler), ad (EN büyük harf), Arapça ad, görev, "ID <sicil>", alt bantta departman.
  Renk yakaya göre: beyaz yaka #17324f lacivert, mavi yaka #1565c0. A4'e 9'lu (kesme çizgili) ya da `kagit=kart` → kart yazıcısı
  (`@page 54mm 85.6mm`), araç çubuğunda geçiş bağlantısı. Personel listesinde "🪪 Yaka kartı" (süzülmüş liste), kişi kartında tek kart.
- Barkod konmadı (PDKS kart okutmuyor: Aralık okumaları yüz/parmak/avuç, kart no hiç yok).

- **Doğrulama:** yerelde (canlı DB) 012 uygulandı; foto 3 kişi 200 image/jpeg; kart sayfası ve liste ekran görüntüsüyle kontrol;
  karttan yaka mavi→beyaz kaydet/geri al doğru. `dotnet test` 102/102.
- **Commit:** `886c0a4` — Beyaz / mavi yaka, yaka kartı baskısı, personel fotoğrafı PDKS'den
- **Canlı:** `deploy/guncelle.ps1` (WinRM yok → paylaşım + sc.exe), yedek `\10.250.1.1\c$\Server\_yedek\IKManager-20261208-0941`;
  site açık, `/api/personel/{id}/foto` oturumsuz 401. Bu yüklemeyle 6 Aralık'taki Güvenlik giriş kaydı ve Şoför takibi de canlıya çıktı.

## Kararlar
- Yaka kişi bazında (departman/pozisyon varsayılanı yok); ilk dolum tek seferlik.
- Fotoğraf IK DB'ye kopyalanmaz, her seferinde BioTime'dan (önbellekli).

## Açık kalanlar / sonraki adım
- Canlıda fotoğrafın geldiği kullanıcı girişiyle görülmeli (sunucuda 127.0.0.1:8088 erişimi 11-17'de doğrulanmıştı).
- Beyaz yaka listesi İK'ya gösterilip düzeltilmeli (özellikle Supervisor / Responsible / Senior / Training).
- Kartın arka yüzü (iade metni, acil telefon) istenirse eklenebilir. Fotoğrafsız aktif ~11 kişi (PDKS'de eşleşmesi/yüzü yok).

### Tam kullanıma geçiş için eksik analizi (15:20)
- **Kullanıcı:** "Bu aydan itibaren tam hizmetli kullanmak istiyorum, neler eksik, İK'ya ne sormak lazım?"
- **Canlı veritabanında (yalnız okuma) bulunanlar, 378 aktif kart:**
  - İzin 0, tutanak 0, borç/avans 0, taranmış evrak 0.
  - Ayrılan 0: 14 ayrıldığı bilinen kişiye çıkış tarihi girilmemiş.
  - Acil kişi telefonu 378'de de boş, adres 19 kişide boş, medeni hal 19 kişide boş.
  - Sigorta: 53 kişi "yok", 2 aktif kişinin sigorta numarası boş.
  - Ödeme: 87 kişi nakit ödeniyor.
  - Sözleşme: 56 kişinin sözleşmesi 60 gün içinde bitiyor.
  - Engelli 5 (gereken 19).
  - Vardiya ataması 0.
  - Kasım ve Aralık bordroları hâlâ taslak (kilitli değil).
  - Kullanım: denetim kayıtlarında İK'dan yalnız "Sentez" (33 kayıt) var.
- **Kodda olmayanlar:**
  - İşten çıkışta son hesap / ibraname.
  - Otomatik veritabanı yedeği.
- **Sonuç:** Kullanıcıya İK'ya sorulacak karar listesi ve veri tamamlama listesi verildi. Kod değişikliği yok.
