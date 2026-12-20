# timeart-app — 2026-12-20

## Bağlam
Dün otomatik ödemede ilk ayın iki kez sayılması düzeltildi (`a4672b0`). Açık kalan: plan değiştiren şirketin eski aboneliği iyzico'da sürüyor, kart iki abonelikten çekilebiliyordu.

## Yapılanlar

### 1. Plan değişince eski abonelik iptal edilir
- **Neden:** Form dönüşü `tenant.subscription_ref` alanının üzerine yazıyordu; eski aboneliğin numarası kayboluyor, iyzico'ya iptal gitmiyordu.
- **Ne yapıldı:**
  - `014_subscription_cancellation.sql`: iptal edilecek abonelikler tablosu. Şirket tamamen silinse de satır kalır (`on delete set null`).
  - `callback`: şirket satırı kilitlenir, eski numara yeni abonelikle aynı transaction'da listeye yazılır. Aynı form ikinci kez gelirse kilit altında yeniden bakılır.
  - `cancel_replaced`: dönüşten hemen sonra ve saatte bir koşar. İptal reddedilirse abonelik sorulur; `CANCELED`/`EXPIRED` ise bitmiş sayılır, değilse listede kalır ve loga hata yazılır.
  - Yerine yenisi geçmiş abonelikten yine de çekim bildirilirse loga "refund it" hatası düşer; süre uzatılmaz, iade elle yapılır.
  - `cancel`: ödemesi başarısız (`unpaid`) abonelik iptal edilince de numara temizlenir (önce yalnız `active` iken temizleniyordu).
- **Dokunulan dosyalar:** `server/api/src/{billing,main,demo,tenant_data}.rs`, `server/e2e.sh`, `docs/scope.md`, migration 014.
- **Komutlar:** `bash deploy/remote.sh cargo build -p api`, `bash deploy/remote.sh bash e2e.sh billing`, `bash deploy/remote.sh cargo test --workspace`
- **Sonuç:** Yeni 6 denetim düzeltmeden önce kaldı, sonra geçti (billing 14/14). Birim testleri ve migration geçti; smoke'ta 646 geçti, yalnız beklenen iki iyzico denetimi kaldı.
- **Commit:** `2789db0`. Canlıya alınmadı.

### 2. iyzico kart formu için güvenlik kuralı
- **Neden:** Abonelik formu satır içi betik olarak gelir; uygulamanın CSP'si onu engelliyordu.
- **Ne yapıldı:** Uygulamanın kuralı gevşetilmedi. Form ayrı sayfada açılır: `GET /api/billing/form/{token}` (`form_page`), her açılışta yeni nonce, yalnız `*.iyzipay.com`; `form-action`/`frame-src` `https:` (3D Secure sayfası bankanın). Form içeriği `checkout_attempt.content` alanında (migration 015), ödenince ya da bir saat sonra geçersiz. `/billing/checkout` artık yalnız `page_url` döner, web oraya yönlendirir.
- **Nasıl denendi:** Sandbox'tan alınan gerçek ödeme formu aynı kuralla yerelde sunuldu, başsız Chrome ile test kartı (5528790000000008, SMS 283126) 3D Secure dahil ödendi; canlıya dönüş `result=ok`. Engellenen yalnız iyzico'nun Sentry hata izlemesi (bilerek). Deneme, canlıdaki Smoke I3 test şirketine sandbox ödemesi yazdı.
- **Dokunulan dosyalar:** `server/api/src/{billing,main}.rs`, `web/app/src/pages/admin.tsx`, `deploy/Caddyfile` (yalnız açıklama), `docs/api.md`, `server/e2e.sh`.
- **Sonuç:** billing e2e 17/17, birim testleri, migration ve web derlemesi geçti; smoke'ta yalnız beklenen iki iyzico denetimi kaldı.
- **Commit:** `449b3cf`. Canlıya alınmadı.

## Kararlar
- Önce yeni abonelik başlar, sonra eskisi iptal edilir: yeni ödeme tamamlanmazsa eski abonelik bozulmaz.
- Eski planın kalan süresi yanmaz, yeni ay üzerine eklenir.

## Açık kalanlar / sonraki adım
- `a4672b0` ve `2789db0` ve `449b3cf` canlıya alınacak (migration 014 ve 015 öncesi yedek al).
- Gerçek iyzico aboneliğiyle deneme: eklenti üye işyerinde kapalı. Açılınca iptal ve abonelik sorgusu yanıtları sandbox'ta doğrulanmalı.
