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

## Kararlar
- Kod iskeleti kurulmadı: teknoloji, uygulamanın ne yapacağına bağlı ve bunu kullanıcı seçecek.

## Açık kalanlar / sonraki adım
- Kapsam ve teknoloji seçimi, ardından kurul ve iskelet.
