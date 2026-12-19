# Sosyal — 2026-12-19

## Bağlam
`vuo-app/Sosyal` reposu boştu. Hedef: social.vuo.app üzerinde kendi şirketlerimiz için 9 platforma zamanlanmış post, yapay zekâyla yorum ve DM cevabı.

## Yapılanlar

### 1. Platform onay rehberi
- **Neden:** İşin en uzun süren kısmı platform onayları; kullanıcı önce bunu istedi.
- **Ne yapıldı:** `docs/ONAY-ADIMLARI.md`: her platformda açılacak uygulama, izinler, dönüş adresi, `.env` adı, denetim şartı, başvuru metni. Kurallar platformların kendi sayfalarından okundu.
- **Commit:** `313b749`

### 2. Uygulama
- **Ne yapıldı:** Go servisi + PostgreSQL + ikiliye gömülü React. `internal/platform` (9 istemci), `internal/worker` (gönderim, okuma, cevap), `internal/server` (API, OAuth, giriş), `internal/ai` (OpenAI uyumlu model), `web/`.
- **Çalıştırma:** `cp .env.example .env`, doldur, `docker compose up -d --build`
- **Sonuç / doğrulama:** Go testleri geçti; uçtan uca test gerçek PostgreSQL, sahte Bluesky ve sahte yapay zekâ ile. İmaj derlendi, arayüz tarayıcıda örnek veriyle denendi. **Hiçbir gerçek platforma bağlanılmadı, gerçek yapay zekâ denenmedi.**
- **Commit:** `10c51a3`, `8638a0c`

### 3. Sunucu hazırlığı (22:10), site henüz açık değil
- **Ne yapıldı:** `vuo@217.131.14.57:~/sosyal` klasörüne imaj (`sosyal.tar.gz`), `compose.yml`, `kur.sh` ve `.env` kondu. Veritabanı şifresi, `SECRET_KEY` ve ilk giriş şifresi sunucuda üretildi, yalnız oradaki `.env` içinde.
- **Engel:** `vuo` kullanıcısının Docker yetkisi yok, sudo şifre istiyor. Kullanıcıdan beklenen: `ssh -t vuo@217.131.14.57 "sudo sh ~/sosyal/kur.sh"`
- **Panel oturumları (yalnız bakıldı):** Meta, LinkedIn, Google Cloud açık. TikTok ve X'te giriş yok. Pinterest'teki hesap kişisel, işletme hesabı istiyor.
- **Dikkat:** `*.vuo.app` sertifikası 27 Ocak 2027'de bitiyor.
- **Commit:** `6c2607f`

## Kararlar
- Otomatik cevaplama sonraya bırakıldı; yapay zekâ ayarı boş.
- Yalnız kendi şirketlerimiz: üyelik ve ödeme yok; her kullanıcı bütün şirketleri görür.
- Webhook yerine aralıklı okuma (2-15 dk): kurulum basit, cevap biraz gecikir.
- Varsayılan kip "Öner": yapay zekâ yazar, insan onaylar. Şirket bazında "Otomatik" açılır.
- Hatalı veya yarıda kalan gönderim otomatik denenmez (iki kez çıkma riski).
- X'te okuma ücretli olduğundan kapalı başlar.
- TikTok ve Pinterest'te yorum/DM; LinkedIn, YouTube ve Threads'te DM yok.
- Sunucu 217.131.14.57 (kullanıcı kararı); `*.vuo.app` joker DNS kaydı zaten oraya gidiyor.

## Açık kalanlar / sonraki adım
- 217.131.14.57'ye kurulum: Traefik ağ adı, `.env` (SECRET_KEY yedeklenmeli), yapay zekâ modeli seçimi.
- Gizlilik ve şartlar metinlerinin kullanıcı tarafından okunması.
- Başvurular: önce LinkedIn, TikTok, YouTube. İlk gerçek deneme Bluesky ile yapılabilir.
