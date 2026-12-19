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

## Açık kalanlar / sonraki adım
- İlk giriş, `SECRET_KEY` yedeği, gizlilik ve şartlar metinlerinin okunması.
- "Platform anahtarları" sayfası önerildi, kullanıcı cevabı bekleniyor.
- Geliştirici uygulamalarının açılması; ilk gerçek deneme Bluesky.
- Sunucudaki `vuoapp-api` konteyneri kurulumdan önce de "unhealthy" idi; dokunulmadı.
