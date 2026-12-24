# Saas_Erp_Desktop — 2026-12-24

## Bağlam
Kullanıcı VuoApp ERP için `Saas_Erp_Desktop` adında bir proje ve reposunun açılmasını istedi. Kapsam ve teknoloji belirtilmedi; Saas_erp dokümanlarında ve eski günlüklerde bu uygulama için kayıtlı bir karar bulunamadı.

## Yapılanlar

### 1. Proje klasörü ve GitHub reposu
- **Neden:** Masaüstü istemcisi, mobil uygulamalar gibi (`Saas_mobile*`) `Saas_erp`'in yanında ayrı repo olarak duracak.
- **Ne yapıldı:** `X:\GitHub\vuo-app\Saas_Erp_Desktop` klasörü, `main` dalı ve private GitHub reposu açıldı.
- **Dokunulan dosyalar:** `README.md` (durum, sunucu adresleri), `CLAUDE.md` (backend tek kaynak, veriye yalnız API'den erişim, git kuralları), `.gitignore` (gizli bilgiler ve yerel dosyalar)
- **Komutlar:**
  ```bash
  git init -b main
  git add README.md CLAUDE.md .gitignore && git commit
  gh repo create vuo-app/Saas_Erp_Desktop --private --description "VuoApp ERP masaustu uygulamasi" --source . --remote origin --push
  ```
- **Sonuç / doğrulama:** Repo PRIVATE, varsayılan dal `main`, uzak `main` = `4ea1b2b`. <https://github.com/vuo-app/Saas_Erp_Desktop>
- **Commit:** `4ea1b2b` — chore: Saas_Erp_Desktop reposu acildi - README, CLAUDE.md, .gitignore

### 2. Tauri masaüstü uygulaması, ilk sürüm
- **Neden:** Kullanıcı kararı: masaüstü Tauri + Rust, COM port desteğiyle.
- **Ne yapıldı:** Pencere ERP web uygulamasını sunucudaki adresinden açar (ekranlar kopyalanmaz). `crates/vuo-serial`: port açma/okuma/yazma, satır ayırma, terazi satırından ağırlık. Yerel **Cihazlar** penceresi: port ve ayar tanımı, canlı deneme. `window.vuoDesktop`: ERP sayfası yalnız tanımlı cihazı adıyla açar.
- **Dokunulan dosyalar:** `crates/vuo-serial/`, `src-tauri/`, `ui/`, `README.md`, `CLAUDE.md`
- **Komutlar:**
  ```bash
  npm install
  VUO_SERVER_URL=https://app-dev.vuo.app cargo build -p vuo-desktop   # DEV sunucusuyla
  npm run build                                                       # canlı kurulum paketi (NSIS)
  cargo test --workspace && cargo clippy --workspace --all-targets -- -D warnings
  ```
- **Sonuç / doğrulama:** 23 birim testi yeşil. Canlı deneme (DEV adresi, gerçek COM3): açma, meşgul port, sayfa yenilenince portun boşalması, yazdırma penceresi; izinsiz komutların hepsi reddedildi. Kurulum paketi üretildi: `target/release/bundle/nsis/VuoApp_0.1.0_x64-setup.exe` (2 MB, DEV adresi içermiyor), kurulup denenmedi. Linux sanal port testi (`tests/pty.rs`) henüz koşmadı.
- **Commit:** `cd019a3` ve sonraki `chore` commit'i

## Kararlar
- Sunucu adresi derlemede sabitlenir (`VUO_SERVER_URL`).
- Port seçimi yalnız yerel pencerede; uzak sayfa port seçemez, serbest bayt gönderemez (kurul şartı).
- Rust GNU araç zinciri kullanıldı: makinede Windows SDK yok.

## Açık kalanlar / sonraki adım
- Web tarafı: koli kapatmada teraziden ağırlık alma; masaüstünde `/` adresi tanıtım yerine girişe gitmeli; harici giriş düğmeleri gizlenmeli.
- Kurulum paketini kurup denemek; imza sertifikası yok, Windows uyarı gösterebilir.

### 3. Sunucu adresi seçimi
- **Neden:** Ürün Docker'sız, yerel kurulumla çalışacak; masaüstü yerel ağdaki sunucuya bağlanabilmeli.
- **Ne yapıldı:** Menü **Sunucu…**, `server_get` / `server_set` komutları (yalnız yerel açılış sayfası çağırabilir). Adres `%APPDATA%\app.vuo.desktop\server.txt`'de; değişince uygulama yeniden başlar. İnternette yalnız https, yerel ağda http.
- **Dokunulan dosyalar:** `src-tauri/src/{server,commands,main}.rs`, `src-tauri/capabilities/launcher.json`, `ui/index.html`, `ui/launcher.js`
- **Sonuç / doğrulama:** 26 test yeşil. Canlı: masaüstü → Rust `vuo-server` → boş PostgreSQL, .NET olmadan giriş yapıldı, ERP menüsü açıldı. Başka bilgisayardan http ile bağlanma (gerçek yerel ağ) denenmedi.
