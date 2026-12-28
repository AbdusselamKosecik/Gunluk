# generic — 2026-12-28

## RDP / VPN kopmaları teşhisi (yalnızca okuma, ayar değiştirilmedi)

- **Belirti:** 192.168.1.3 ve 192.168.1.4 RDP oturumları aynı saniyede düşüyor (Reason 4360). 28.12: 08:23, 08:44, 08:54, 09:03.
- **Ölçüm (saniyede 1 ping):**
  - PC → 1.1.1.1: tüm ölçümlerde 0 kayıp. PC → ev modemi (192.168.250.1): 537 pingde 0 kayıp.
  - PC → merkez sunucuları: 537'de 64 kayıp, 6–13 sn'lik bloklar.
  - PC → merkez genel IP'si (VPN dışı): tünelle aynı anda kesiliyor → sorun FortiClient değil.
  - Eşzamanlı 95 sn ölçüm: PC → merkez genel IP 15/94 kayıp; PC → Türk Telekom DNS 195.175.39.39 ve .40 aynı bloklarda 5/94 kayıp.
  - Aynı anda merkezin içinden (192.168.1.4): FortiGate, modem, 8.8.8.8, 195.175.39.39 → hepsi 0/95 kayıp.
- **Sonuç:** Kesinti, evdeki ISS ile Türk Telekom arasındaki güzergâhta. tracert 3 ms'den 72 ms'ye çıkıyor (67.220.149.93, 89.149.183.254, 212.222.126.9 üzerinden; muhtemelen yurt dışı).
- **Not:** Sunucu 1.4'ün saati PC'den ~108 sn ileride; log karşılaştırırken düşülmeli.
- **Ayrı konu:** 26.12 15:16, 15:43, 17:34, 18:26 kopmaları merkezde, Adao Wi-Fi'ında (PC 192.168.1.143) oldu. PC'de o anlarda Wi-Fi/sistem olayı yok; nedeni kanıtlanmadı.

### Açık kalanlar
- ISS'ye kayıt açmak; telefon hotspot'u ile karşılaştırma.
- Merkezde kablolu ve Wi-Fi eşzamanlı ping testi.

## Laptopta yerel kodlama modeli (llama.cpp + Qwen4-35B-A3B)

- **Neden:** Kullanıcı kodlama modelini kendi PC'sinde çalıştırmak istedi. Donanım: i9-14900HX, RTX 4080 Laptop 12 GB, 64 GB RAM.
- **Kurulum:** `C:\llama\bin` ← llama.cpp b13743 `llama-b13743-bin-win-cuda-13.5-x64.zip` + `cudart-llama-bin-win-cuda-13.5-x64.zip` (ggml-org/llama.cpp releases). Model `C:\llama\models\Qwen4-35B-A3B` ← HF `unsloth/Qwen4-35B-A3B-GGUF`, `UD-IQ4_NL` (2 parça, 30,8 GB). Hepsinin SHA-256'sı doğrulandı.
- **Ölçüm (8.942 token istem, 500 token üretim; `C:\llama\bench.ps1`):**
  - `--fit on`, 64K: istem 479 t/s, üretim 41,5 t/s
  - `--moe-cache-fit`, 64K: 2.131 / 55,7
  - `--moe-cache-fit`, 128K: 1.807 / 64,5 ← seçilen
  - aynı + MTP (`draft-mtp`, 2): 1.572 / 61,3 → kazanç yok, kapalı
  - GPU en fazla 70°C, VRAM ~11 GB. CPU sıcaklığı ölçülmedi.
- **Doğrulama (`C:\llama\kodla-test.ps1`):** üretilen Python fonksiyonu 4 testten geçti; tool calling ve Türkçe cevap çalıştı.
- **Başlatma:** `C:\llama\baslat.bat`; API `http://127.0.0.1:8180/v1`, model `qwen4-35b`. İçeriği:

```bat
@echo off
title Qwen4 Kodlama Modeli - 127.0.0.1:8180
rem Pencereyi kapatinca model durur, RAM ve VRAM bosalir.
start "" /min powershell -NoProfile -WindowStyle Hidden -Command "for($i=0;$i -lt 180;$i++){try{if((irm http://127.0.0.1:8180/health -TimeoutSec 2).status -eq 'ok'){if(-not $env:LLAMA_NO_BROWSER){start http://127.0.0.1:8180};break}}catch{};sleep 1}"
C:\llama\bin\llama-server.exe -m C:\llama\models\Qwen4-35B-A3B\Qwen4-35B-A3B-UD-IQ4_NL-00001-of-00002.gguf ^
 --alias qwen4-35b --host 127.0.0.1 --port 8180 -np 1 -c 131072 -fa on --jinja --lazy-mode on --moe-cache-fit ^
 --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0.0
pause
```

- **Açık kalan:** VS Code / terminal ajanı bağlantısı seçilmedi.

### Global CLAUDE.md'ye yerel model eklendi
- **Neden:** Kullanıcı istedi; her projede Claude yerel modeli bilsin.
- **Ne yapıldı:** `C:\Users\abdus\.claude\CLAUDE.md` sonuna "3. Yerel kodlama modeli" bölümü eklendi (adres, model adı, başlatma, yalnızca istenince kullanma, tek istek sınırı). Yedek: `CLAUDE.md.bak-20261228`.

## Claude Code'u yerel modelle çalıştırma (`claude-local`)

- **Neden:** Kullanıcı yerel modeli Claude Code'da model olarak seçmek istedi.
- **Karar:** `ANTHROPIC_BASE_URL` oturum geneli; ana `settings.json`'a yazılırsa Claude modelleri de yerel sunucuya gider. Bu yüzden ayrı profil + komut.
- **Karşılaşılan hata:** `reasoning_effort "medium" is not supported` → genel `effortLevel: medium` ayarından. Profilde `effortLevel: high` ile çözüldü (model: low/high/xhigh).
- **Doğrulama:** Claude Code + Qwen, hatalı `stats.py`'yi okuyup düzeltti, test geçti (50 sn). Model kapalıyken `claude-local` ile açılış da denendi.
- **`~/.claude/local-qwen.json`:**

```json
{
  "model": "qwen4-35b",
  "effortLevel": "high",
  "env": {
    "ANTHROPIC_BASE_URL": "http://127.0.0.1:8180",
    "ANTHROPIC_AUTH_TOKEN": "local",
    "ANTHROPIC_MODEL": "qwen4-35b",
    "ANTHROPIC_DEFAULT_OPUS_MODEL": "qwen4-35b",
    "ANTHROPIC_DEFAULT_SONNET_MODEL": "qwen4-35b",
    "ANTHROPIC_DEFAULT_HAIKU_MODEL": "qwen4-35b",
    "ANTHROPIC_CUSTOM_MODEL_OPTION": "qwen4-35b",
    "ANTHROPIC_CUSTOM_MODEL_OPTION_NAME": "Qwen4 35B (yerel)",
    "ANTHROPIC_CUSTOM_MODEL_OPTION_DESCRIPTION": "llama.cpp, 127.0.0.1:8180, 128K",
    "CLAUDE_CODE_MAX_CONTEXT_TOKENS": "131072",
    "CLAUDE_CODE_AUTO_COMPACT_WINDOW": "100000",
    "CLAUDE_CODE_MAX_OUTPUT_TOKENS": "16000",
    "CLAUDE_CODE_ATTRIBUTION_HEADER": "0",
    "CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS": "1",
    "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
    "API_TIMEOUT_MS": "3600000"
  }
}
```

- **`~/.local/bin/claude-local.cmd`:**

```bat
@echo off
rem Claude Code'u yerel Qwen4 modeliyle acar. Model kapaliysa once onu baslatir.
curl -s -f -m 2 http://127.0.0.1:8180/health >nul 2>&1 && goto run
echo Yerel model baslatiliyor, 40-60 saniye surer...
set LLAMA_NO_BROWSER=1
powershell -NoProfile -Command "Start-Process C:\llama\baslat.bat -WindowStyle Minimized"
set /a N=0
:wait
ping -n 3 127.0.0.1 >nul
curl -s -f -m 2 http://127.0.0.1:8180/health >nul 2>&1 && goto run
set /a N+=1
if %N% lss 60 goto wait
echo Model acilmadi. Hata icin C:\llama\baslat.bat dosyasini elle calistir.
exit /b 1
:run
"%USERPROFILE%\.local\bin\claude.exe" --settings "%USERPROFILE%\.claude\local-qwen.json" %*
```

## Yerel Qwen4'e resim desteği
- **Neden:** Qwen, Chrome'dan ekran görüntüsü alınca `image input is not supported` (500) verip sohbeti tıkıyordu.
- **Ne yapıldı:** HF `unsloth/Qwen4-35B-A3B-GGUF` → `mmproj-F16.gguf` (0,84 GB, SHA-256 doğrulandı) `C:\llama\models\Qwen4-35B-A3B` altına indirildi. `baslat.bat`'a `--mmproj ... --no-mmproj-offload` eklendi (VRAM dolu olduğu için resim CPU'da). Yedek: `baslat.bat.bak`.
- **Yardımcılar:** `C:\llama\yeniden-baslat.ps1` (modeli yeniden açar), `C:\llama\resim-test.py`.
- **Doğrulama:** 1280x800 giriş sayfası görüntüsü 14,1 sn'de doğru okundu; metin üretimi ~65 t/s (1344 token / 20,8 sn).
- **Güncel `baslat.bat`:**

```bat
@echo off
title Qwen4 Kodlama Modeli - 127.0.0.1:8180
rem Pencereyi kapatinca model durur, RAM ve VRAM bosalir.
start "" /min powershell -NoProfile -WindowStyle Hidden -Command "for($i=0;$i -lt 180;$i++){try{if((irm http://127.0.0.1:8180/health -TimeoutSec 2).status -eq 'ok'){if(-not $env:LLAMA_NO_BROWSER){start http://127.0.0.1:8180};break}}catch{};sleep 1}"
C:\llama\bin\llama-server.exe -m C:\llama\models\Qwen4-35B-A3B\Qwen4-35B-A3B-UD-IQ4_NL-00001-of-00002.gguf ^
 --alias qwen4-35b --host 127.0.0.1 --port 8180 -np 1 -c 131072 -fa on --jinja --lazy-mode on --moe-cache-fit ^
 --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0.0 ^
 --mmproj C:\llama\models\Qwen4-35B-A3B\mmproj-F16.gguf --no-mmproj-offload
pause
```

## Yerel model: uyku, sade profil, kapatma, Tailscale, kod tamamlama
- **Neden:** Kullanıcı önerilen eklerin hepsini istedi.
- **Uyku:** `--sleep-idle-seconds 1800`. Ölçüm: VRAM 10,9 → 0,8 GB, ~20 GB RAM boşaldı, uyanma 30 sn.
- **Sade başlangıç:** ilk istek 32.948 → 11.873 token. Kazanç `--tools` listesi ve chrome-devtools'u kapatmaktan; Unity/Unreal eklentileri ~1.000 token.
- **Şifre:** `C:\llama\api-key.txt` (rastgele; git'e yazılmadı). Yeni kurulumda yeniden üret, `local-qwen.json` içindeki `ANTHROPIC_AUTH_TOKEN` ile aynı olmalı.
- **Tailscale:** `tailscale serve --bg --tcp 8180 tcp://127.0.0.1:8180`; kapatma `tailscale serve --tcp=8180 off`. Yerel ağdan kapalı, tailnet'ten şifresiz istek 401 (PC'nin kendisinden denendi).
- **Kod tamamlama:** HF `ggml-org/Qwen2.5-Coder-1.5B-Q8_0-GGUF` (SHA-256 doğrulandı), CPU, port 8012, `/infill` 0,2-0,35 sn. VS Code eklentisi `ggml-org.llama-vscode`; ayar `llama-vscode.endpoint`. VS Code içinde denenmedi.
- **Doğrulama:** claude-local hatalı `fatura.py`'yi düzeltti; claude-local-web giriş sayfasını açıp butonu okudu.
- **Not:** `claude-local-web` ayrı Chrome kullanır (`--isolated`); ortak profil başka oturumca kilitlenebiliyor.

`C:/llama/baslat.bat`:

```
@echo off
title Qwen4 Kodlama Modeli - 127.0.0.1:8180
rem Pencereyi kapatinca model durur, RAM ve VRAM bosalir.
start "" /min powershell -NoProfile -WindowStyle Hidden -Command "for($i=0;$i -lt 180;$i++){try{if((irm http://127.0.0.1:8180/health -TimeoutSec 2).status -eq 'ok'){if(-not $env:LLAMA_NO_BROWSER){start http://127.0.0.1:8180};break}}catch{};sleep 1}"
C:\llama\bin\llama-server.exe -m C:\llama\models\Qwen4-35B-A3B\Qwen4-35B-A3B-UD-IQ4_NL-00001-of-00002.gguf ^
 --alias qwen4-35b --host 127.0.0.1 --port 8180 -np 1 -c 131072 -fa on --jinja --lazy-mode on --moe-cache-fit ^
 --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0.0 ^
 --mmproj C:\llama\models\Qwen4-35B-A3B\mmproj-F16.gguf --no-mmproj-offload ^
 --api-key-file C:\llama\api-key.txt --sleep-idle-seconds 1800 %*
pause
```

`C:/llama/tamamla.bat`:

```
@echo off
title Kod tamamlama - 127.0.0.1:8012
C:\llama\bin\llama-server.exe -m C:\llama\models\Qwen2.5-Coder-1.5B\qwen2.5-coder-1.5b-q8_0.gguf --device none -ngl 0 -t 8 --host 127.0.0.1 --port 8012 -np 1 -c 8192 -b 1024 -ub 1024 --cache-reuse 256 --sleep-idle-seconds 1800
pause
```

`C:/llama/kapat.ps1`:

```
$h = Get-CimInstance Win32_Process | Where-Object { ($_.Name -eq 'llama-server.exe' -and $_.CommandLine -match '--port (8180|8012)') -or ($_.Name -eq 'cmd.exe' -and $_.CommandLine -match 'C:\\llama\\(baslat|tamamla)\.bat') }
if (-not $h) { 'Yerel model zaten kapali.'; exit }
$h | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
'Yerel modeller kapatildi.'
```

`C:/llama/chrome-mcp.json`:

```
{"mcpServers":{"chrome":{"command":"cmd","args":["/c","npx","-y","chrome-devtools-mcp@latest","--isolated"]}}}
```

`~/.local/bin/claude-local.cmd`:

```
@echo off
setlocal
if not defined QWEN_PROFIL set QWEN_PROFIL=local-qwen.json
rem Claude Code'u yerel Qwen4 modeliyle acar. Model kapaliysa once onu baslatir.
curl -s -f -m 2 http://127.0.0.1:8180/health >nul 2>&1 && goto run
echo Yerel model baslatiliyor, 40-60 saniye surer...
set LLAMA_NO_BROWSER=1
powershell -NoProfile -Command "Start-Process C:\llama\baslat.bat -WindowStyle Minimized"
set /a N=0
:wait
ping -n 3 127.0.0.1 >nul
curl -s -f -m 2 http://127.0.0.1:8180/health >nul 2>&1 && goto run
set /a N+=1
if %N% lss 60 goto wait
echo Model acilmadi. Hata icin C:\llama\baslat.bat dosyasini elle calistir.
exit /b 1
:run
"%USERPROFILE%\.local\bin\claude.exe" --tools "Bash,PowerShell,Read,Edit,Write,Glob,Grep,Skill,TodoWrite,TaskCreate,TaskUpdate,TaskList,TaskGet,AskUserQuestion,ToolSearch" --settings "%USERPROFILE%\.claude\%QWEN_PROFIL%" %*
```

`~/.local/bin/claude-local-web.cmd`:

```
@echo off
rem claude-local + kendi ayri Chrome'u (ekran goruntusu, sayfa kontrolu).
call "%~dp0claude-local.cmd" --mcp-config=C:\llama\chrome-mcp.json %*
```

`~/.local/bin/claude-local-kapat.cmd`:

```
@echo off
rem Yerel modelleri (8180 sohbet, 8012 kod tamamlama) kapatir.
powershell -NoProfile -ExecutionPolicy Bypass -File C:\llama\kapat.ps1
```

`~/.local/bin/kod-tamamla.cmd`:

```
@echo off
rem VS Code kod tamamlama modelini acar (islemcide, 127.0.0.1:8012).
curl -s -f -m 2 http://127.0.0.1:8012/health >nul 2>&1 && echo Zaten acik. && exit /b 0
powershell -NoProfile -Command "Start-Process C:\llama\tamamla.bat -WindowStyle Minimized"
echo Kod tamamlama aciliyor, VS Code icinde birkac saniyeye hazir olur.
```

`~/.claude/local-qwen.json`:

```
{
  "model": "qwen4-35b",
  "effortLevel": "high",
  "env": {
    "ANTHROPIC_BASE_URL": "http://127.0.0.1:8180",
    "ANTHROPIC_AUTH_TOKEN": "<C:/llama/api-key.txt>",
    "ANTHROPIC_MODEL": "qwen4-35b",
    "ANTHROPIC_DEFAULT_OPUS_MODEL": "qwen4-35b",
    "ANTHROPIC_DEFAULT_SONNET_MODEL": "qwen4-35b",
    "ANTHROPIC_DEFAULT_HAIKU_MODEL": "qwen4-35b",
    "ANTHROPIC_CUSTOM_MODEL_OPTION": "qwen4-35b",
    "ANTHROPIC_CUSTOM_MODEL_OPTION_NAME": "Qwen4 35B (yerel)",
    "ANTHROPIC_CUSTOM_MODEL_OPTION_DESCRIPTION": "llama.cpp, 127.0.0.1:8180, 128K",
    "CLAUDE_CODE_MAX_CONTEXT_TOKENS": "131072",
    "CLAUDE_CODE_AUTO_COMPACT_WINDOW": "100000",
    "CLAUDE_CODE_MAX_OUTPUT_TOKENS": "16000",
    "CLAUDE_CODE_ATTRIBUTION_HEADER": "0",
    "CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS": "1",
    "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
    "API_TIMEOUT_MS": "3600000"
  },
  "enabledPlugins": {
    "unreal-engine-skills-for-claude-code@claude-plugins-official": false,
    "unity@unity-agent-plugin": false,
    "learning-output-style@anthropic-plugin-directory": false,
    "chrome-devtools-mcp@claude-plugins-official": false
  }
}
```
