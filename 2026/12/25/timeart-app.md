# timeart-app — 2026-12-25

## Bağlam
Kullanıcı: "Personel sayfasını açtığımda patlıyor, bir kontrol eder misin". Canlıdaki sürüm `19f094c`.

## Yapılanlar

### 1. Personel kartı açılınca beyaz sayfa (React #310)
- **Belirti:** `/employees` listesi açılıyor, bir personele tıklayınca (`/employees/:id`) bütün uygulama bembeyaz. API günlüğünde hata yok.
- **Kök neden:** `web/app/src/employee/card.tsx` içinde `const [extras, setExtras] = useState("")`, `if (!base || !saved) return …` satırından **sonra** duruyordu. İlk çizimde (veri yokken) bu hook çalışmıyor, veri gelince fazladan bir hook çalışıyor → React #310. Her personelde, her açılışta olur. `35c25e6` (22 Aralık, işten çıkış hesabı) ile girdi.
- **Neden yakalanmadı:** `tsc` hook sırasını denetlemez, smoke/e2e yalnız API'yi dener, projede eslint yok.
- **Ne yapıldı:** satır, `termination` state'inin hemen altına (erken return'den öncesine) taşındı.
- **Dokunulan dosyalar:** `web/app/src/employee/card.tsx`
- **Doğrulama:**
  - Hata canlıda deneme hesabıyla yeniden üretildi, düzeltme önce yerelde (`npx vite --mode app`, API canlıya vekil), sonra canlıda tarayıcıyla denendi: kart, 13 sekme, işten çıkış penceresi ve ek ödemeyle yeniden hesaplama; konsolda hata yok.
  - `eslint-plugin-react-hooks` / `rules-of-hooks` (depo dışında, geçici) web'in tamamında tarandı: tek gerçek ihlal buydu. `careers/page.tsx`'teki 2 uyarı yanlış alarm (`use` adlı yerel fonksiyon).
- **Komutlar:**
  ```bash
  cd web && npx tsc --noEmit
  bash deploy/deploy.sh web
  ```
- **Sonuç:** canlıda. Canlıdaki deneme şirketi ("Smoke Debug") silindi.
- **Commit:** `72457b5` — Personel kartı: açılınca beyaz sayfa düzeltildi (React #310)

## Açık kalanlar / sonraki adım (bulundu, dokunulmadı)
- **Hata sınırı (ErrorBoundary) yok:** bir ekrandaki tek hata menü dahil bütün sayfayı beyaza düşürüyor.
- **Yayın sonrası eski parçalar:** Caddy, olmayan `/assets/*.js` için 404 yerine `200 text/html` + bir yıl `immutable` dönüyor (`try_files … /index.html`). Yayın sırasında sekmesi açık olan kişi yeni bir ekrana geçince beyaz sayfa görebilir. Çözüm: `/assets/*` için try_files'sız ayrı `handle`, `vite:preloadError`'da sayfayı yenileme.
- **`rules-of-hooks` denetimi** `npm run build`'e eklenirse bu hata bir daha yayına çıkamaz.
