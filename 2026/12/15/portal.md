# portal (Modasima) — 2026-12-15

## Bağlam
Modfex portalının Modasima uyarlaması (üçüncü adım).

## Yapılanlar

### 1. Uygulama portalı
- **Neden:** Şirket içi web uygulamalarına tek giriş.
- **Ne yapıldı:** Statik sayfa + küçük .NET servisi (nginx gerekmesin diye), port 8099. Kartlar `site/uygulamalar.json`: SentezServis, Sipariş planlama, Kontrol Panosu, İK, PDKS (192.168.1.3).
- **Dokunulan dosyalar:** `X:\Gitlab\Modasima\portal`
- **Komutlar:** `dotnet run` · `deploy\yayinla.ps1` · sunucuda `servis-kur.ps1`
- **Sonuç / doğrulama:** Tarayıcıda kartlar ve durum noktaları doğru.
- **Commit:** `8f066e4`

## Açık kalanlar / sonraki adım
- Sunucuya kurulmadı; uygulamaların 192.168.1.4'te olacağı varsayıldı.
- 192.168.1.4'teki PDKS'nin web portu bilinmediği için kartı yok.

### 2. Alan adları
- **Neden:** Uygulamalar internetten de açılacak; portal dışarıdan `alanadı:port` bağlantısı üretiyordu.
- **Ne yapıldı:** `uygulamalar.json`'a `alan`. Önerilen adlar: ms-p → 8099 (portal), ms-ik → 8090, ms-x → 8098; ms zaten SentezServis :81. DNS/Cloudflare kayıtlarını kullanıcı açacak.
- **Dokunulan dosyalar:** `site/app.js`, `site/uygulamalar.json`, `README.md`
- **Sonuç / doğrulama:** Node ile iki ana makine adı için üretilen adresler doğru; alan adları henüz açılmadığı için canlı denenmedi.
- **Commit:** `1ef853e`

### 3. Canlı kurulum denemesi (yapılamadı) ve kart düzeltmesi
- **Neden:** Kullanıcı alan adlarını açtı, 192.168.1.4'e kurulum istedi.
- **Bulgu:** Techtsio Forti SSL VPN açıkken 192.168.0.0/16 oraya gidiyor; 192.168.1.4 ping'e cevap veriyor ama BAŞKA makine (yalnız 443 açık; 81 ve 5985 kapalı). Hiçbir şey kurulmadı. Erişim yolu: VPN kapalı/Modasima VPN'i açık, WinRM, `hyperv04.cred`.
- **Ne yapıldı:** "Sipariş Planlama" kartı kaldırıldı (ekran canlıda yok, 14.12 kararı).
- **Commit:** `68d81cf`

### 4. Canlıya kuruldu
- `ModasimaPortal` :8099, ms-p.uzmanadres.com → 200. Ayrıntı `ik.md` madde 2. **Commit:** `f905a11`
