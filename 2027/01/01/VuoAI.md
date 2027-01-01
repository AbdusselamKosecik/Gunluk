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

## Kararlar
- Ad VuoAI: VuoSee/VuoSell/VuoTech düzenine uygun, Claude'un seçimi; kullanıcı henüz onaylamadı.

## Açık kalanlar / sonraki adım
- Tasarım görüşmesi, kurul onayı, sprint planı.
