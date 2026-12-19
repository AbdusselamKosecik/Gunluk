# Sosyal — 2026-12-20

## Bağlam
Dosyalar sunucuda hazırdı, site Docker yetkisi olmadığı için kapalıydı.

## Yapılanlar

### 1. social.vuo.app yayına alındı (00:33)
- **Ne yapıldı:** Kullanıcı `vuo` hesabını docker grubuna ekledi (root'a denk yetki, kullanıcıya söylendi). `kur.sh` çalıştırıldı.
- **Engel ve çözüm:** `vuo` altında kayıtlı Docker Hub girişi geçersiz, `postgres:17-alpine` inmedi. Herkese açık imaj boş `--config` klasörüyle girişsiz indirildi; kayıtlı girişe dokunulmadı. Betik artık bunu kendisi yapıyor.
- **Komutlar:**
  ```bash
  ssh vuo@217.131.14.57 "sh ~/sosyal/kur.sh"
  # yetkiyi geri almak: sudo gpasswd -d vuo docker
  ```
- **Sonuç / doğrulama:** `/health`, `/`, `/gizlilik`, `/kosullar` 200; `/api/me` girişsiz 401; veritabanında 1 kullanıcı. Canlıda giriş ve gerçek platform bağlantısı denenmedi.
- **Commit:** `dbb9d5a`

### 2. Platform anahtarları sayfası
- **Neden:** Anahtarlar SSH ile `.env` düzenlemeden, tarayıcıdan girilsin.
- **Ne yapıldı:** `app_keys` tablosu (gizli anahtar AES-GCM ile şifreli), `GET/PUT /api/keys`, arayüzde sayfa. Yalnız ilk kullanıcı (yönetici) görür; gizli anahtar geri gösterilmez; yeniden başlatma gerekmez. Yönetici silinemez.
- **Dokunulan dosyalar:** `internal/store`, `internal/platform/platform.go`, `internal/server/auth.go`, `web/src/Settings.jsx`, `web/src/main.jsx`, `docs/ONAY-ADIMLARI.md`
- **Sonuç / doğrulama:** `go vet` ve testler geçti (yetkisiz kullanıcı, yeniden yükleme dahil); canlıya kuruldu, `/api/keys` girişsiz 401. Sayfa tarayıcıda denenmedi.
- **Commit:** `c1af82c`

### 3. Meta uygulaması (yarım)
- **Ne yapıldı:** "Uzman Adres Sosyal" formu dolduruldu: Threads, Instagram, Pages ve Messenger kullanım durumları, doğrulanmış "Abdusselam Kosecik" portföyü. Şartları kabul eden "Create app" düğmesi kullanıcıya bırakıldı.

## Açık kalanlar / sonraki adım
- İlk giriş, `SECRET_KEY` yedeği, gizlilik ve şartlar metinlerinin okunması.
- Meta uygulaması oluşunca: izinler, dönüş adresleri, test hesapları, yayına alma.
- Geliştirici uygulamalarının açılması; ilk gerçek deneme Bluesky.
- Sunucudaki `vuoapp-api` konteyneri kurulumdan önce de "unhealthy" idi; dokunulmadı.
