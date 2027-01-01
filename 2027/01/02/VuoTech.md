# VuoTech — 2027-01-02

## Bağlam
Site https://www.vuotech.com/ adresinde Vercel'de yayında (1 Ocak 03:31 sürümü). Kullanıcı yeni logoyu istedi; "kayıpları ölçer" diye girilmesin, daha çarpıcı ve kurumsal olsun dedi.

## Yapılanlar

### 1. Logo, marka rengi ve kurumsal dil
- **Neden:** Logo paketi (`X:\GitHub\vuo-app\vuotech-logo-paketi.zip`) geldi; kayıp/ölçüm söylemi bütün sayfalardaydı.
- **Ne yapıldı:**
  - Logo üstteki çentikte, altlıkta boydan boya; favicon, telefon ikonu, Google için Organization verisi.
  - Renkler logodan: `#0a121a`, `#1f8fdb`, `#8fd3fb`. Sahneye göre değişen pastel renkler kalktı. Sahne geçişi logodaki E'nin üç çubuğu gibi yatay açılır.
  - Açılış: "Tekstilin yazılımını yazıyoruz."; ilk kelime sahneyle değişir. Sekiz sayfanın metni yenilendi, "Bu soruların cevabı sizde var mı?" bölümü kaldırıldı, yerine "Makineden yönetim katına tek sistem" geldi.
  - 9 paylaşım görseli (`public/og`) sayfaların kendisinden 1200x630 çekilerek yenilendi (playwright-core, menü ve alt şerit gizlenerek).
- **Dokunulan dosyalar:** `public/logo/`, `public/og/`, `public/favicon.*`, `src/veri/site.ts`, `src/components/`, `src/pages/`, `src/styles/`, `src/betik/sahne.ts`
- **Komutlar:**
  ```bash
  npm run build && npm run check && npm test
  ```
- **Sonuç / doğrulama:** Derleme ve tür denetimi temiz, 6/6 test. 360-1920 piksel arası 9 sayfada taşma ve konsol hatası yok.
- **Commit:** `b0ae3ac`

## Kararlar
- Sitede "kayıp ölçme" söylemi kullanılmaz; README'ye yazıldı.

## Açık kalanlar / sonraki adım
- Push sonrası site kendiliğinden güncellenmedi: GitHub'da Vercel bağlantısı/deployment kaydı yok. Vercel'de depo `dev` dalına bağlanmalı ya da elle yayınlanmalı.
- Form e-postası (Resend), telefon, unvan, adres, KVKK bilgileri hâlâ eksik.
