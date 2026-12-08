# techioMES — 2026-12-08

## Bağlam
Techio'nun güncel hali (`.NET 10` backend + `Vue 3` UI) `X:\Techio` altında git'siz duruyordu.
Hedef: GitLab'daki `techtsio-core` / `techtsio-ui` ile farkı görmek ve işi yeni bir repoya taşımak.

## Yapılanlar

### 1. X:\Techio ↔ techtsio-core / techtsio-ui fark analizi
- **Neden:** Hangisinin güncel olduğunu ve GitLab'a nelerin gitmediğini görmek.
- **Ne yapıldı:** `diff -rq` (bin/obj/node_modules/dist/logs/png hariç), ardından `diff --strip-trailing-cr -w` ile sadece-CRLF farkları elendi.
- **Sonuç:** backend 25 dosya gerçek fark (tüm csproj net7→net10, ReportController/ReportManager LocationId, BulkInstallController, Program/Startup,
  appsettings test DB 192.168.1.69/TechtsioMerkezTest vs GitLab canlı 192.168.10.58/TechtsioMerkez). UI 230 dosya fark (Vue2→Vue3,
  bootstrap-vue→bootstrap-vue-next, `$v`→`v$`, pinia, chart.js 4, axios 1.x, syncfusion 33; raporlarda Location/Hat seçimi).
  GitLab klonlarında X:\Techio'da olmayan yeni iş yok (son commit 2026-08-27, remote ile eşit).

### 2. techioMES reposu oluşturuldu ve GitLab'a push edildi
- **Neden:** "Bundan sonra buradan gidelim" — iş diskte kalmasın.
- **Ne yapıldı:** `X:\Gitlab\fredericTr\techioMES` altına `backend/`, `ui/`, `docs/` robocopy ile; `Dikim-QC-ciftleme-2026-11-12`,
  `Fashion-harici-durum-2026-11-04`, `Techio-paket-2026-11-12-sql` → `sql/` altına. 59 MB'lık paket zip'leri alınmadı.
  Kök `.gitignore` (zip/rar, bin/obj, node_modules, ui/dist, logs, *.user, .vs) ve `README.md` yazıldı.
- **Komutlar:**
  ```powershell
  robocopy X:\Techio\backend X:\Gitlab\fredericTr\techioMES\backend /E /MT:16   # ui, docs için de aynı
  ```
  ```bash
  git init -b main && git add .gitignore README.md backend ui docs sql && git commit
  git remote add origin git@gitlab.com:fredericTr/techioMES.git && git push -u origin main   # push-to-create, private
  ```
- **Sonuç / doğrulama:** 2092 dosya, pack 16 MB. `git ls-remote origin main` = `f05881e`. https://gitlab.com/fredericTr/techioMES
- **Commit:** `f05881e` — techioMES: Techio backend (.NET 10) + UI (Vue 3) tek repoda ilk kayit

## Kararlar
- Tek repo (monorepo): backend + ui + docs + sql birlikte.
- techtsio-core (FiredEric) / techtsio-ui (FiredEric2) dokunulmadan net7/Vue2 referans olarak kaldı.
- `appsettings*.json` ve `.pubxml` (sa şifresi içeriyor) eski repolarda da takipli olduğundan repoya alındı; proje private.
- X:\Techio silinmedi (paket zip'leri orada).

## Açık kalanlar / sonraki adım
- appsettings şifrelerini user-secrets / ortam değişkenine taşımak (öneri, karar kullanıcıda).
- Önceki açıklar devam: RunSql/Post/InsertTransection yetkisiz endpointler, Kestrel MinRequestBodyDataRate, QC SP R2/R4 düzeltmesi.
