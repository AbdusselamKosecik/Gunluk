# generic — 2026-12-29

## Yerel model (8180) ev ağına açıldı
- **Neden:** Kullanıcı 8180'in güvenlik duvarında açılmasını istedi.
- **Karar:** Laptop müşteri ağlarına da bağlandığı için izin yalnızca ev ağına (192.168.250.0/24).
- **Ne yapıldı:** `C:\llama\baslat.bat` içinde `--host 127.0.0.1` → `--host 0.0.0.0`; yönetici olarak `C:\llama\firewall-ac.ps1` çalıştırıldı:

```powershell
# 8180'i yalnizca ev agina (192.168.250.0/24) acar. Yonetici olarak calistir.
$n = 'Qwen yerel model 8180 (ev agi)'
Get-NetFirewallRule -DisplayName $n -ErrorAction SilentlyContinue | Remove-NetFirewallRule
New-NetFirewallRule -DisplayName $n -Direction Inbound -Action Allow -Protocol TCP -LocalPort 8180 -RemoteAddress 192.168.250.0/24 -Program 'C:\llama\bin\llama-server.exe' -Profile Any | Out-Null
```

- **Doğrulama:** PC'nin kendisinden 127.0.0.1, 192.168.250.3 ve 100.84.6.73: sağlık 200, şifresiz istek 401. Başka cihazdan denenmedi.
- **Geri alma:** yönetici PowerShell'de `Remove-NetFirewallRule -DisplayName 'Qwen yerel model 8180 (ev agi)'` ve `baslat.bat`'ta host'u 127.0.0.1 yap.
