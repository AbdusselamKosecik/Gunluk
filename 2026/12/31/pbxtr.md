# pbxtr — 2026-12-31

## Bağlam
Kullanıcı backend'in tamamen Rust'a geçişinin süresini sordu, ardından başka bir yapay zekâ modelinin
(ChatGPT) izleyebileceği ayrıntılı bir iş planı istedi. Uygulama başlamadı; yalnız plan yazıldı.

## Yapılanlar

### 1. Rust geçiş planı (taslak)
- **Neden:** Projeyi bilmeyen bir modelin neyi değiştireceğini ve neyi kontrol edeceğini tek dosyadan anlaması.
- **Ne yapıldı:** Kod ölçüldü (migration hariç ~379 bin satır C#, 524 uç, 416 migration dosyası). Aynı kalması
  gereken biçimler (parola özeti, AES-GCM, JWT, GUC, kilit numaraları) koddan çıkarıldı. 10 fazlı plan yazıldı.
- **Dokunulan dosyalar:** `yonetim/rust-gecis/PLAN.md`, `uc-envanteri.csv`, `uc-envanteri-uret.py`
- **Komutlar:**
  ```bash
  python yonetim/rust-gecis/uc-envanteri-uret.py
  ```
- **Sonuç / doğrulama:** Envanter 524/524 uç, satır numarası hatası 0. 18 uçta yetki otomatik çözülemedi.
- **Commit:** `9ed12054`

## Kararlar
- Canlı olay yayını süreç içi olduğundan yazma uçları, WebSocket, işler ve AMI/ARI birlikte geçer; önce yalnız GET.
- Öneri: tam geçiş yerine `pbxtr-shellbridge` pilotu. Kullanıcı henüz karar vermedi.

## Açık kalanlar / sonraki adım
- Kullanıcının "başla" demesi. Plan backlog'a kart olarak yazılmadı.
