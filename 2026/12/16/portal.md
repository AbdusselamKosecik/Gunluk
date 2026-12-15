# portal — 2026-12-16

## Bağlam
`ms` portal, `ms-p` SentezServis olacaktı; betik hazırdı, VPN yüzünden bekliyordu.

## Yapılanlar

### 1. Adres geçişi canlıda
- **Neden:** Kullanıcı ana adresin portal olmasını istedi.
- **Ne yapıldı:** Önce nginx kayıtlarına bakıldı (ms'e yalnız tarayıcılar bağlanıyor). Portal paketi `portal-20261215-1757.zip` kuruldu, `deploy/adres-degistir.ps1` çalıştırıldı.
- **Sonuç / doğrulama:** ms → portal, ms-p → SentezServis, ms/raporlar → ms-p'ye yönleniyor; ms-ik, ms-x, msr 200.
- **Geri dönüş:** `C:\nginx\conf\nginx.conf.yedek-20261216-003822` geri konur, `Restart-Service nginx`.
- **Commit:** `6b5d186` — Adres geçişi canlıda yapıldı

## Açık kalanlar / sonraki adım
- `ms/api/` SentezServis'e gitmeye devam ediyor (bilerek).
