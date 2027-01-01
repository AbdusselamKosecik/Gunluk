# VuoSee — 2027-01-01

## Bağlam
Yeni proje. Firmaların kendi fabrikasını 3D kurup üretim, stok ve görevleri canlı izlediği çok firmalı sistem; yayın adresi see.vuotech.com. Görsel referans: https://www.behance.net/gallery/260232865 (TEAM-SI).

## Yapılanlar

### 1. Referans incelemesi, depo ve tasarım dokümanı
- **Neden:** Kod yazmadan önce kapsam ve kararlar yazılı olsun.
- **Ne yapıldı:** Referanstan yalnız "durumu rozetle anlat" fikri alındı. Private depo açıldı, tasarım dokümanı yazıldı, ayrı bir ajan eksik/çelişki kontrolü yaptı (10 soru), altısı dokümana işlendi.
- **Dokunulan dosyalar:** `README.md`, `.gitignore`, `docs/superpowers/specs/2027-01-01-vuosee-design.md`
- **Komutlar:**
  ```bash
  git init -b main VuoSee
  gh repo create vuo-app/VuoSee --private --source . --push
  ```
- **Sonuç / doğrulama:** Push edildi. Kod yok.
- **Commit:** `ddd90a3` — tasarım taslağı; `9b381d8` — kurallar netleşti

### 2. Kullanıcı kararları dokümana işlendi
- **Neden:** Kontrolden kalan dört soru kullanıcının kararıydı.
- **Ne yapıldı:** Görev, departmanlar arasında gezen rotalı iş emri oldu; darboğaz görev sayısı veya stok miktarına bakıyor; çalışan rolü ve sade telefon ekranı eklendi (firma kodu + kullanıcı adı + PIN); TV modu ertelendi.
- **Dokunulan dosyalar:** `docs/superpowers/specs/2027-01-01-vuosee-design.md`
- **Sonuç / doğrulama:** Push edildi, kullanıcı onayı bekleniyor.
- **Commit:** `16016c9`

## Kararlar
- Kullanıcı: ayrı depo; ana kullanıcı müdür/şef; çalışan da girer; TV modu sonraya kaldı; tarayıcıda gerçek 3D (Three.js).
- Öneri (onay bekliyor): Go + PostgreSQL (RLS) + React SPA, SSE, ERP'den bağımsız API, üç aşama.

## Açık kalanlar / sonraki adım
- Doküman onayı, sonra `/kurul VuoSee`, `/sprint-planla`, "başla".
- see.vuotech.com DNS kaydı yok; sunucu belli değil.
