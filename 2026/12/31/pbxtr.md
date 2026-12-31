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

---

## İkinci oturum — görüntülü görüşme ve kaydı

### 2. BR-SYS-151 — santral RTP aralığı 100 → 400 port
- **Neden:** bire bir görüntülü çağrı santralde 8 port yer; 100 port ~12 çağrıydı.
- **Ne yapıldı:** `rtp.conf` 20000-20399; compose'a ayrı `PBXTR_RTP_YAYIN_ARALIK` (Kamailio öndeyken `20000-20000`; docker port başına bir proxy süreci açıyor); RTCP yakalama şablonu + `system-commands.json` aynı aralığa. Sunucuda `/etc/asterisk/rtp.conf`, `.env`, `docker-compose.yml` değişti; yedek `/root/pbxtr-yedek/sys151-20261231T121153Z`; `docker compose -f docker-compose.yml -f docker-compose.vpn.yml --profile kamailio up -d --no-deps asterisk edge edge-fastagi`.
- **Sonuç:** `rtp show settings` 20000-20399, 31 uç, dispatcher AP; docker-proxy 160 → 63 süreç, 847 → 334 MB RSS.
- **Commit:** `bc81fd91`

### 3. .NET ortamı ve güvenlik uyarısı
- Makinede .NET 10 SDK yoktu; `dotnet-install.ps1 -Version 10.0.302 -NoPath` ile `%LOCALAPPDATA%\Microsoft\dotnet` altına kuruldu (PATH değişmedi).
- Derleme NU1903 ile kırıldı: GHSA-jhxf-6qff-p2jg / CVE-2026-128145 → `Microsoft.Bcl.Cryptography` 10.0.16. Sunucudaki uygulama çalışma zamanı 10.0.14, yayın gerekli (BR-SEC-42).
- **Ders:** ilk test koşusu kırık derlemenin ardından Kasım ikilisiyle koştu ve geçersiz sayıldı; derleme çıkış kodu testten önce kapı olmalı.

### 4. BR-AST-172 — görüntü kaydı ön denemesi
- Yerel Asterisk 22 + ConfBridge SFU + iki sahte kameralı tarayıcı + gizli izleyici: iki taraf yan yana tek MP4, ses var, ~%55 tek çekirdek, ~275 MB. Tuzaklar: mDNS adayı, SIP.js'in önceki görüntüyü durdurması, medya sırası. Belge: `doc/mimari/goruntu-kaydi-on-denemesi.md`. **Commit:** `fb726b98`

## Kararlar (ikinci oturum)
- Kullanıcı: görüntülü görüşme bire bir; kayıt sunucuda gizli izleyiciyle.
- `demo.sahip` parolası kullanıcı tarafından değiştirilmiş; dahili bayrağı için SQL veya parola sıfırlama kullanılmadı.

## Açık kalanlar (ikinci oturum)
- 1042/1043 dahili görüntü bayrağı (kullanıcı) → BR-QA-136 gerçek yol ölçümü → BR-AST-172 uygulaması.
- Uygulama imajı (10.0.16) + sysagent/shellbridge yayını. BR-SYS-158: yedekten geri yükleme tatbikatı 8 haftadır başarısız.
