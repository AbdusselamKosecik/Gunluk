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

---

## Akşam turu — yayın, Kamailio ekranları, görüşme linki

### 1. Yayın (`demo-05a009822b7d`)
- **Neden:** kullanıcı "yayınla" dedi (.NET yaması 10.0.16, BR-SEC-42).
- **Takılan yerler:** (a) `npm audit` — vite/ws/semver/parse5 → `npm audit fix` + `jsdom` 31; (b) sunucudaki Docker Hub girişi geçersiz → `yerel-yayin.sh` artık çekilemeyen imajı `docker save | ssh docker load` ile taşır, katman özetini iki tarafta karşılaştırır (BR-SYS-160; `docker login` yenilenmeli).
- **Komut:** `bash deploy/yerel-yayin.sh --yayinla --testsiz` (.NET SDK: `%LOCALAPPDATA%\Microsoft\dotnet` PATH'e).
- **sysagent/shellbridge:** ilk kurulum 10.0.10 gömdü (SDK varsayılanı), ikiliden okununca görüldü; csproj'a `RuntimeFrameworkVersion` 10.0.16 yazıldı, yeniden kuruldu. Yedek: `/usr/local/lib/pbxtr/*.onceki-20261231T193909Z`.

### 2. Bulunan iki canlı hata
- **BR-SEC-43 kaba kuvvet koruması delikti:** `$sht(authfail=>ip)+1` dize birleştiriyordu (1, 11, 111…); 2. hatada engel, sayaç taşınca hiç engel yok (4345 ve 5013 deneme). Düzeltme: `$shtinc` + `initval=0`. Kapalı ağda 6.0.8 kapsayıcısında ölçüldü.
- **`Permissions-Policy camera=()`** görüntülü aramayı her sayfada engelliyordu → `camera=(self)` (3 nginx dosyası).
- Kamailio trunk çağrılarını hiç izlemiyordu → `dlg_manage` + `dlg_var` yon/tenant/trunk.
- **Kamailio imajı:** 6.0.8 paketi üreticinin deposundan kalktı; imaj önbellekteki katmandan `pbxtr-kamailio:6.0.8-786eaf888866` olarak üretildi (BR-SYS-159). `.env` yedeği `/root/pbxtr-yedek/env-kamailio-*`.

### 3. BR-FE-152 — #80'e izleme/yönetim
- Yeni sekmeler Trafik / Çağrılar / Yönlendirme, Güvenlik'te başarısız denemeler. Uçlar: `GET /traffic`, `/calls`, `/routing`, `POST /maintenance/reload`; kod `TelephonyClusterMonitoring.cs|.tsx`, sözleşme `doc/mimari/api-telephony-cluster.md` §1.7-1.9, §3.8. RPC kapalı listesine yalnız okuma: `dlg.list`, `rtpengine.show`.
- **Test:** mimari 1027, ön yüz 2611, API'den ilgili 1420 geçti; canlıda deneme çağrısı açıkken ekran görüntüsüyle doğrulandı. **Entegrasyon takımı koşulmadı.**

### 4. Görüşme linki — öneri
- `doc/mimari/gorusme-linki-tasarimi.md` (BR-AST-173): kendi misafir sayfamız `/g/<jeton>`. Kod yok, onay bekliyor. Bilinen boşluk: TURN yok.

## Açık kalanlar
- `demo.sahip` ile 1042/1043 dahililerinde görüntü açılacak → BR-QA-136 gerçek arama → BR-AST-172 kayıt.
- Commitler: `786eaf88`, `05a00982` ve kapanış commit'i.
