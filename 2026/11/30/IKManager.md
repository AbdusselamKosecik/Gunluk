# IKManager — 2026-11-30

## Bağlam
Kullanıcı: "yeni bir repository oluştur, IKManager". Seçim: GitLab modfex-apparel grubunda, boş (yalnız README); içerik sonra planlanacak.

## Yapılanlar

### 1. Depo açıldı
- **Ne yapıldı:** `X:\Gitlab\modfex-apparel\IKManager` → `git init -b main`, README (kapsam henüz yok; ilgili depo `modfex-apparel/ik`), commit, `git push -u origin main` ile GitLab'ın push-to-create özelliğiyle `gitlab.com/modfex-apparel/IKManager` oluştu (push-to-create varsayılanı özel).
  ```bash
  git remote add origin git@gitlab.com:modfex-apparel/IKManager.git
  git push -u origin main
  ```
- **Sonuç:** `git ls-remote origin` main'i gösteriyor.

## Açık kalanlar
- Kapsam/tasarım: `ik` iskeletiyle ilişkisi (birleşme mi, ayrı ürün mü).
