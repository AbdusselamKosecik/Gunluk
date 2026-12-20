# generic — 2026-12-20

## Bağlam
İki ayrı iş: yeni SpeedFace-V5L cihazının BioTime'a bağlanması; Graphiti ve MiroFish'in bu bilgisayara kurulması.

## Yapılanlar

### 1. Yeni yüz cihazı YON (10.250.1.32, SN SYZ8253600165)
- **Belirti:** HTTP açılmıyor, BioTime cihazla iletişim kuramıyor.
- **Tespit:** Ping var; 80 ve 4370 reddediliyor, çalışan Yuz1/Yuz2'de ikisi de açık. MAC 00:17:61 (ZKTeco). BioTime'da `real_ip`/`last_activity` boş, cihaz sunucunun 8088 portuna hiç bağlanmıyordu.
- **Çözüm (cihaz ekranından, sahadaki kişi yaptı):** Cloud Server = ADMS, 10.250.1.1:8088, proxy/alan adı kapalı; COMM → PC Connection → **HTTPS kapalı** (8088 yalnız düz HTTP); yeniden başlatma.
- **Sonuç:** 14:27 (sunucu saati) itibarıyla BioTime'a bağlı, 4370 açık. Port 80 kapalı, gerekmiyor.
- **Açık:** Cihazda 0 kişi; bölge (Area) ayarı ve personel gönderimi yapılacak.

### 2. Graphiti + MiroFish kurulumu (Docker, bu PC)
- **Kaynak:** `X:\Yazilim\graphiti` (getzep/graphiti `4c32cfe`, Apache-2.0), `X:\Yazilim\MiroFish` (666ghj/MiroFish `7657031`, AGPL-3.0); `git clone --depth 1`.
- **Graphiti:** hazır imaj `zepai/knowledge-graph-mcp:latest`; `mcp_server/docker/docker-compose.override.yml`: yalnız 127.0.0.1, panel 3001 (3000 MiroFish'in), telemetri kapalı, `restart: unless-stopped`. MCP: http://localhost:8000/mcp/
- **MiroFish:** hazır imaj 9 aylık olduğu için güncel koddan `mirofish-yerel:7657031` derlendi; `docker-compose.override.yml`: yalnız 127.0.0.1, FLASK_DEBUG=False. http://localhost:3000, API 5001.
- **Komutlar:**
  ```bash
  cd /x/Yazilim/graphiti/mcp_server/docker && docker compose up -d --no-build
  cd /x/Yazilim/MiroFish && docker compose build && docker compose up -d
  ```
- **Doğrulama:** dört adres de HTTP 200. Anahtar olmadığı için asıl işlevler denenmedi.
- `.env` dosyalarında örnek değerler var, anahtarları kullanıcı girecek. Override dosyaları üçüncü taraf klonlarda, commit edilmedi (içerikleri yukarıda).

### 3. MiroFish Zep Cloud yerine Graphiti'ye uyarlandı
- **Karar (kullanıcı):** "Graphiti'ye uyarlayalım". PR 276/696 güncel kodla çakıştığı ve çok dosyaya dokunduğu için alınmadı.
- **Yapılan:** `graphiti_kopru/kopru.py`: MiroFish'in kullandığı Zep API uçlarını karşılayan FastAPI servisi; arkada graphiti-core 1.0.1 + Graphiti kurulumunun FalkorDB'si (`docker_default` ağı). İş kuyruğu SQLite (`kopru_data` volume), yeniden başlatmada sürer. Arama sıralaması RRF (Zep'in cross_encoder'ı yerine, ek model çağrısı yok).
- **MiroFish değişikliği:** yalnız `backend/app/utils/zep.py` ve `backend/app/config.py` (`GRAPHITI_BRIDGE_URL`, `INGESTION_WAIT_TIMEOUT_SECONDS`=14400).
- **Yedek kod:** `generic-scripts/mirofish-graphiti/` (köprü, testler, `mirofish.patch`, override dosyaları).
- **Yeniden kurma:** iki depoyu klonla; py dosyaları + Dockerfile → `MiroFish/graphiti_kopru/`, `docker-compose.override.yml` → `MiroFish/`, `git apply mirofish.patch`; önce graphiti'yi, sonra `docker compose up -d --build` ile MiroFish'i başlat.
- **Doğrulama:** sahte yapay zekâ sunucusuyla uçtan uca test hepsi geçti (yükleme, tür/ilişki, arama, sayfalama, silme, geçersiz anahtar); iş sırasında `docker kill` sonrası kaldığı yerden sürdü; MiroFish'in 129 testi geçti.
- **Denenmedi:** gerçek model, gerçek simülasyon ve rapor (anahtar yok). Bölümler sırayla işlendiği için uzun belgede süre uzar.

## Kararlar / açık kalanlar
- `X:\Yazilim\MiroFish\.env` → `LLM_API_KEY` kullanıcı girecek, sonra `docker compose up -d` ve küçük gerçek deneme.
