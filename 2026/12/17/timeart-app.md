# timeart-app — 2026-12-17

## Bağlam
Demo veri, Servis ve yasal değer sekmeleri önceki gün yayına alındı. Kullanıcı işe alım (ATS), CV okuma ve LinkedIn bağlantısı istedi.

## Yapılanlar

### 1. İşe alım modülü
- **Neden:** Yalnız yedi alanlı bir aday defteri vardı; ilan, başvuru ve CV okuma yoktu.
- **Ne yapıldı:**
  - İlanlar, aday panosu, görüşme ve puan kartı, kaynak raporu, toplu CV ve Excel/CSV aktarma, işe al → personel kartı.
  - CV okuma (PDF, DOCX, TXT) tamamen kendi sunucumuzda; ayrı süreçte, süre ve bellek sınırıyla. Taranmış PDF okunmaz.
  - Herkese açık sayfa: `/careers/{şirket kodu}/{ilan no}-{başlık}`; varsayılan kapalı. Başlık, önizleme ve JobPosting verisi sunucudan gelir.
  - "LinkedIn ile devam et": yalnız ad ve e-posta doldurur.
  - Eski `candidate` defteri kayıtları göç 011 ile yeni tablolara taşındı.
  - Şirket kodu herkese açık olduğu için şoför etkinleştirme kilidi değişti: 5 yanlış kod yalnız gönderen adresi, toplam 30 yanlış kod numarayı 15 dakika kilitler. Eski kodlar yönlenir, başka şirkete verilmez (`issued_company_code`).
- **Dokunulan dosyalar:** `server/api/migrations/011_recruiting.sql`, `server/api/src/recruiting*`, `cv_read.rs`, `pdf_text.rs`, `server/core/src/{cv,recruiting}.rs`, `web/app/src/recruiting/`, `web/app/src/careers/`, `deploy/Caddyfile`, `deploy/docker-compose.yml`
- **Komutlar:**
  ```bash
  bash deploy/remote.sh bash e2e.sh all
  bash deploy/deploy.sh all
  ssh vuo@217.131.14.60 "cd /opt/timeart && docker compose restart caddy"   # Caddyfile değişti
  BASE=https://app.timeart.app bash server/smoke.sh
  ```
- **Sunucu `.env`:** `LINKEDIN_CLIENT_ID`, `LINKEDIN_CLIENT_SECRET` eklendi (değerleri yalnız sunucuda).
- **Sonuç / doğrulama:** Derleme ortamında 647 denetim geçti, 2 beklenen iyzico hatası. Canlıda 561 geçti, 2 fark testin kendisindendi (yinelenen başlık, Windows satır sonu); düzeltildi, düzeltilmiş hali canlıda yeniden koşulmadı. Başvuru sayfası canlıda görüldü. LinkedIn istemciyi tanıdı ama "redirect_uri does not match" dedi: dönüş adresi LinkedIn'de tanımlı değil. Yedek `backup/before-011.sql.gz`.
- **Commit:** `3f0af22` ve ardından gelen smoke düzeltmesi.

## Kararlar
- CV ve aday verisi dış servise gönderilmez; program kimseyi kendiliğinden elemez.
- Ortaklık isteyen iş ilanı siteleri (LinkedIn ilan yayınlama, Indeed, Kariyer.net) kullanıcı kararıyla iptal.

## Açık kalanlar / sonraki adım
- LinkedIn'de dönüş adresi: `https://app.timeart.app/api/careers/linkedin/callback`; sonra gerçek girişle deneme ve secret'ın yenilenmesi.
- Rıza metni hukukçu onayı; gerçek CV'lerle deneme; Mailjet anahtarları.

### 2. E-posta gönderimi (Mailjet)
- **Neden:** Doğrulama, şifre sıfırlama, davet ve aday postaları gitmiyordu.
- **Ne yapıldı:** Sunucu `.env` dosyasına `MAILJET_API_KEY`, `MAILJET_SECRET_KEY`, `MAIL_FROM=no-reply@timeart.app` kondu (değerler yalnız sunucuda). Mailjet'e `*@timeart.app` göndereni API ile eklendi; sahiplik `https://timeart.app/421fd78017cfca8b8df9a43666a36e7c.txt` dosyasıyla sağlandı, durum Active. DKIM OK.
- **Dokunulan dosyalar:** `web/landing/public/421fd78017cfca8b8df9a43666a36e7c.txt`
- **Açık:** SPF kaydında Mailjet yok. Olması gereken: `v=spf1 include:spf.onlarksuite.com include:spf.mailjet.com -all`. DMARC kaydı yok.

### 3. Tanıtım sayfasının güncellenmesi
- **Neden:** timeart.app yeni modülleri anlatmıyordu.
- **Ne yapıldı:** Dört özellik kartı (işe alım ve CV okuma, personel servisi, yol parası ve harcırah, birden çok şirket), karşılaştırmaya işe alım satırı, giriş metni; 11 dil.
- **Dokunulan dosyalar:** `web/landing/src/main.tsx`, `web/landing/src/locales/*.json`, `web/landing/index.html` (simge listesi)
- **Komutlar:** `bash deploy/deploy.sh web`
- **Sonuç / doğrulama:** Türkçe sayfa canlıda görüldü. SPF kaydı düzeldi (Mailjet + Lark). LinkedIn dönüş adresi artık kabul ediliyor, giriş sayfası açılıyor; gerçek hesapla tam akış denenmedi.
- **Ek:** Uygulama mağazalarda olmadığı için "Çalışan için mobil uygulama" kartı "Telefondan kullanım" oldu (11 dil, yayında). Mağazaya çıkınca geri alınabilir.
