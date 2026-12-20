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

## Kararlar
- Önce yeni abonelik başlar, sonra eskisi iptal edilir: yeni ödeme tamamlanmazsa eski abonelik bozulmaz.
- Eski planın kalan süresi yanmaz, yeni ay üzerine eklenir.

## Açık kalanlar / sonraki adım
- `a4672b0` ve `2789db0` canlıya alınacak (migration 014 öncesi yedek al).
- Gerçek iyzico aboneliğiyle deneme: eklenti üye işyerinde kapalı. Açılınca iptal ve abonelik sorgusu yanıtları sandbox'ta doğrulanmalı.
- `IYZICO_SUBSCRIPTION=1` öncesi Caddyfile'daki güvenlik politikası iyzico formunun satır içi betiğine izin vermeli (dosyadaki nota bak).
