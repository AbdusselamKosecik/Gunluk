# VuoAI — 2027-01-01

## Bağlam
Şirketler için, her şirkete uyarlanabilen yapay zeka sistemi kurulacak. İlk istek: repository açmak.

## Yapılanlar

### 1. Repo açıldı
- **Neden:** Projenin başlangıç noktası; kapsam kaybolmasın diye uzak depoya yazıldı.
- **Ne yapıldı:** `vuo-app/VuoAI` private repo, kapsam README'si ve .gitignore. Kod yok.
- **Kapsam:** API üzerinden LLM seçimi, system prompt girişi, RAG eklentileri, MCP eklentileri, RBAC katmanı (guardrail, jailbreak tespiti, kişisel veri maskeleme), cache + routing (hazır cevaplar, düşük model, ana model), log + tracing + test (işlem süreleri, okunan RAG'lar, MCP'ler; kimlik, kaynak, yetki, saldırı testleri).
- **Dokunulan dosyalar:** `README.md`, `.gitignore`
- **Komutlar:**
  ```bash
  git init -b main
  gh repo create vuo-app/VuoAI --private --source . --remote origin --push
  ```
- **Sonuç / doğrulama:** main push edildi.
- **Commit:** `3da3e28` — VuoAI: proje kapsami

### 2. Plan ve kurul kararı
- **Neden:** Kullanıcı kararların sorulmadan verilmesini, yönetim paneli ve AD/LDAP ya da e-posta girişi istedi; sonra "başla" dedi.
- **Ne yapıldı:** 6 sprintlik plan kurula sunuldu: 5 EVET (şartlı), 1 HAYIR (müşteri: önce 3 şirket görüşmesi). Sprint 1-3 onaylı, 4-6 Sprint 3 sonundaki karara bağlı. LibreChat, Open WebUI, Dify, Onyx lisans ve kaynak düzeyinde karşılaştırıldı.
- **Dokunulan dosyalar:** `docs/plan.md`, `docs/sprint-01-sozlesme.md`, `yonetim/`
- **Commit:** `a48f1b6`

### 3. Sprint 1 backend
- **Ne yapıldı:** Go + PostgreSQL. Şirket izolasyonu RLS ile (`vuoai_app` NOBYPASSRLS, bağlam işlem içinde), (tenant_id, id) çiftli yabancı anahtarlar. E-posta girişi (argon2id, davet, sıfırlama, TOTP), AD/LDAP girişi (LDAPS/StartTLS, iç içe ve birincil grup → rol, 5 dk'da bir yeniden doğrulama), roller, sistem alanı, denetim kaydı, AES-256-GCM sır saklama, SSRF korumalı çıkış istemcisi.
- **Dokunulan dosyalar:** `backend/`, `deploy/`, `Dockerfile`
- **Komutlar:**
  ```bash
  bash deploy/dev.sh     # ortam: postgres, OpenLDAP, Samba AD, Mailpit, uygulama
  sh deploy/test.sh      # testler, yaklaşık 35 sn
  ```
- **Güvenlik incelemesi:** 1 yüksek (yavaş AD sunucusu diğer şirketlerin oturumlarını düşürüyordu), 2 orta ve düşükler düzeltildi. LDAP paket sınırı 2 GB'dan 256 KB'a indirildi.
- **Ders:** `go test` gerçek servis testlerini önbellekten gösteriyordu; `-count=1` şart.
- **Commit:** `e6d30a1`, `1833393`

### 4. Sprint 1 web
- **Ne yapıldı:** React 19 + TypeScript + Vite. Giriş, davet, sıfırlama, 2 adım; yönetim paneli (genel bakış, kullanıcılar, roller, dizin, denetim); sistem alanı (şirketler, izinli adresler, denetim). Açık/koyu tema, yazı tipleri pakette.
- **Dokunulan dosyalar:** `web/`
- **Sonuç / doğrulama:** 13 test ve gerçek imajda 20 tarayıcı akışı geçti (`web/e2e/akis.mjs`).
- **Commit:** `001a9c6`, ardından davet düzeltmesi (`mail_failed` kodu, girişe şirket koduyla yönlendirme)

### 5. Sprint 2: sohbet
- **Ne yapıldı:** Her LLM çağrısı tek çıkış kapısından geçer (`backend/internal/gate`): TCKN, IBAN, kart, telefon, e-posta `[TCKN_1]` gibi takma ada çevrilir, cevapta geri açılır; bağlantı içinde hiç açılmaz. Bağlayıcılar `backend/internal/llm` (Anthropic Go SDK, OpenAI uyumlu, sahte). Akan cevap, yedek model, kota, iz, saklama süresi, prompt sürümleri. Web: sohbet, Asistan, Modeller, İzler, Kullanım, Ayarlar.
- **Neden böyle:** Modele giden yolu tek yere toplamak maskelemenin unutulmasını derleme hatasına çevirir. Geçmiş yalnız metin olarak gider; yeni Claude modelleri değiştirilmiş düşünme bloklarını reddediyor.
- **Komutlar:** `sh deploy/test.sh`, `bash deploy/dev.sh`, tarayıcı akışları `web/e2e/akis.mjs`.
- **Sonuç / doğrulama:** Testler ve 27 tarayıcı akışı geçti. Güvenlik incelemesi: 1 yüksek, 2 orta, 3 düşük düzeltildi.
- **Ders:** Ara sıra kalan tarayıcı akışı gerçek hataydı (silinen konuşma yeniden yükleniyordu); kararsız test sayılıp geçilmemeli.
- **Commit:** `89ed41f`, `dec1385`, `1ed1f42`, `8b7d0b3` ve silme düzeltmesi

### 6. Gerçek modelle deneme (yerel Qwen)
- **Neden:** Sahte model, modelin gizlilik etiketlerine nasıl tepki verdiğini gösteremez.
- **Ne yapıldı:** Sistem alanında izinli adres `host.docker.internal:8180` (acme şirketi), panelde sağlayıcı `openai` türü, adres `http://host.docker.internal:8180/v1`, model `qwen4-35b`, ücret 0. Anahtar `C:\llama\api-key.txt` içinden girildi, git'e yazılmadı.
- **Sonuç / doğrulama:** Çalıştı, ilk parça 0,7-3,9 sn. Model etiketleri "boş alan" sanıyordu; `gate.go` içindeki `tokenNote` sistem istemine eklendi. İlk metin modeli "Ad Soyad" yerine TCKN yazmaya itti; etiket türleri açıklanınca 8/8 deneme doğru.
- **Ders:** Sızıntı testi 4 haneli "4539" arıyordu, rastgele kimliklerle çakışıp ara sıra kalıyordu; tam kart numarası aranıyor.
- **Commit:** `2a4618d`

## Kararlar
- Ad VuoAI: diğer repoların düzenine uygun, Claude'un seçimi.
- Hazır ürün yerine kendi çekirdeğimiz: şirket başına AD, belge yetkisi ve yetkiye bağlı cache için. Bedeli sohbet arayüzünün bakımı.
- Maskeleme her LLM çağrısından önceki tek çıkış kapısında olacak (RAG ve MCP içeriği dahil), Sprint 2'ye alındı.
- Sistem yöneticisi, etkin yöneticisi olan şirkete panelden yönetici davet edemez; kurtarma yalnız sunucuda `vuoai yonetici-davet`.

## Açık kalanlar / sonraki adım
- Kod temizliği incelemesi bitti (`74d7210`): ölü kod silindi, yapı önerileri `yonetim/backlog.md` içinde Sprint 2 girişine yazıldı.
- Denenmedi: gerçek Windows AD, gerçek SMTP, ayrı temiz makine, Chrome dışı tarayıcı.
- Sprint 2 bitti. Sprint 3 (belgelerden cevap) için "başla" bekleniyor; giriş düzenlemeleri `yonetim/backlog.md` içinde.
- Gerçek Claude API'si denenmedi.
- Sprint 3 sonuna kadar 3 aday şirket.
- Yayın yapılmadı (`ai.vuo.app` Sprint 6).
