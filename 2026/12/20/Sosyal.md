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

### 3. Meta uygulaması
- **Ne yapıldı:** "Uzman Adres Sosyal" (ID 2426008838200244) oluşturuldu, şartları kullanıcı kabul etti. Doğrulanmış "Abdusselam Kosecik" portföyüne bağlı. Gizlilik/şartlar/veri silme adresleri, Threads, sayfa, Messenger ve Instagram izinleri, dönüş adresleri girildi.
- **Giriş yapılandırmaları:** Facebook `1104821155903088` (kullanıcı anahtarı, 7 sayfa izni), Instagram `1877392773276343` (Unified login, 4 izin; reklam izinleri çıkarıldı). Sunucudaki `.env` içinde `*_CONFIG_ID`.
- **Değişen yöntem:** Meta "Instagram Login"i yeni uygulamalara kapatmış. Kod Unified Login'e çevrildi: Facebook anahtarı, `graph.facebook.com`, `/me/assigned_instagram_accounts`, süresiz anahtar.
- **Ek:** Threads için imza doğrulamalı `/oauth/threads/uninstall` ve `/delete`.
- **Sonuç / doğrulama:** Testler geçti, canlıya kuruldu. Gerçek hesap bağlanmadı. `/{ig-id}/conversations` Unified Login belgesinde açıkça yazmıyor (başka projeler çalıştığını bildiriyor), DM okuma gerçek hesapla denenmeli.
- **Commit:** `64d57ce`, `1a83740`

### 4. Meta uygulaması yayında (02:25)
- **Ne yapıldı:** Facebook anahtarını kullanıcı siteye girdi; kullanıcının onayıyla uygulama yayınlandı (Published).
- **Sonuç / doğrulama:** Facebook ve Instagram bağlanma ekranları hatasız açılıyor; izin verilmedi, hesap bağlanmadı. Threads anahtarı henüz kayıtlı değil.

### 5. Meta uygulaması Uzman Adres hesabında yeniden açıldı (03:00)
- **Neden:** Uzman Adres'in sayfası başka bir Facebook hesabında; o hesabın ilk uygulamada rolü olmadığı için bağlanırken "Özellik Kullanılmıyor" çıktı. Seçenekler anlatıldı, kullanıcı Uzman Adres'le devam kararı verdi.
- **Ne yapıldı:** Uygulama ID 2215887605978446 (portföy Uzman Adres, **doğrulanmamış**), Threads ID 1034796099064033. İzinler, adresler ve yapılandırmalar aynı: Facebook `1174616304949344`, Instagram `1197748346061871`; sunucudaki `.env` bunlara çevrildi.
- **Sonuç / doğrulama:** Ayarlar panelde kaydedildi, site çalışıyor. Yeni anahtar girilmedi, uygulama yayınlanmadı. Eski uygulama (2426008838200244) yayında ama kullanılmıyor.

### 6. "config_id gerekli" hatası (03:30)
- **Neden:** Siteye ilk uygulamanın (2426008838200244) anahtarı kaydedilmişti, sunucudaki yapılandırma ise Uzman Adres uygulamasınındı.
- **Ne yapıldı:** Tek `*_CONFIG_ID` yerine `META_CONFIGS=uygulama:facebook:instagram,...`; site kayıtlı anahtara uyan yapılandırmayı seçer. İki uygulama da sunucudaki `.env` içinde.
- **Sonuç / doğrulama:** Testler geçti, canlıya kuruldu. 03:09'daki bağlanma denemesi "yönettiğin bir Facebook sayfası bulunamadı" vermişti. Dsi hesabında yalnız "By Kösecik" sayfası var; Uzman Adres sayfasının hangi hesapta olduğu kullanıcıya soruldu.
- **Commit:** `f611317`

## Açık kalanlar / sonraki adım
- İlk giriş, `SECRET_KEY` yedeği, gizlilik ve şartlar metinlerinin okunması.
- Meta: yeni uygulamanın Facebook ve Threads anahtarları siteye girilecek (kullanıcı), yayınlama onayı, Threads Tester daveti, gerçek bağlantı denemesi. Sayfa listesi eksik gelirse yapılandırmaya `business_management` eklenir.
- Geliştirici uygulamalarının açılması; ilk gerçek deneme Bluesky.
- Sunucudaki `vuoapp-api` konteyneri kurulumdan önce de "unhealthy" idi; dokunulmadı.
