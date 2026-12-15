# VuoSell — 2026-12-15

## Bağlam
WhatsApp satış botu PC'de (`VuoSell/pc/`) herkese açık çalışıyordu. Sabah kullanıcı "aktif eder misin" dedi.

## Yapılanlar

### 1. Bot yeniden açıldı (10:56)
- **Neden:** Docker Desktop kapanmıştı (WSL `docker-desktop` dağıtımı durmuş), iki container da duruyordu. Köprü (`kopru.mjs`) açık kalmıştı.
- **Ne yapıldı:** `C:\Users\abdus\AppData\Local\Programs\DockerDesktop\Docker Desktop.exe` başlatıldı, `docker compose --env-file pc/.env -f pc/compose.yml up -d`. Container'ların yeniden başlatma ayarı `unless-stopped` olarak doğrulandı.
- **Sonuç:** `/health` 200, `agy` girişi (ikinci Google hesabı) duruyor, haftalık ve 5 saatlik kota %100. Gece 00:01'de gelen tek mesaj Docker kapanmadan cevaplanmıştı.

## Açık kalanlar / sonraki adım
- Docker Desktop'ın Windows açılışında başlaması ve PC uykusu kontrol edilmeli; yoksa bot yine durur.
- Groq anahtarı (`pc/.env` `LLM_KEY`) girilmedi.
- Gizlilik sayfasına yapay zekâ ve Google aktarımı eklenmedi.
