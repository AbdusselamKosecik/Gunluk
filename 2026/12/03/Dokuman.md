# Dokuman — 2026-12-03

## Bağlam
Kullanıcı (/goal): Y:\Sentez\Books\SentezLIVE ve SenVogue (eski sürüm, işlevler aynı) dokümanlarından, Genel.md başlıklarına göre
aranabilir, TR/EN/AR web sitesi; resimler numaralı (kullanıcı yeni resim verecek); her başlıkta sorumlu departman; bizim
uygulamaların kılavuzları uygulama uygulama; 10.250.1.1 (Tailscale 100.119.104.122) boş bir porta kurulum.

## Yapılanlar
### 1. Site üreteci `Dokuman/site/`
- **Kaynak analizi:** SentezLIVE 1.115 HTML (TOC1.HTM IE-dönemi açılır menü; ağaç olarak ayrıştırıldı, CRM/İş akış yanlış iç içe → köke taşındı), 1.224 jpg; SenVogue 42 htm + gif; İngilizcesi `SenEngVogue.zip` (dosya adı eşlemesi `VOGUE_EN`).
- **olustur.py:** Genel.md H1/H2 → "Modfex Rehberi" sayfaları (EN/AR çeviriler pozisyonla eşlenir), kılavuz md → "Uygulamalarımız", SentezLIVE/SenVogue HTML → beyaz listeli temiz HTML. Resimler numaralanır S/V/U + 4 hane; `resim-yeni/<no>.*` varsa onu kullanır; `resimler.csv`. Departman: Genel.md "Departman" tablosu, yoksa `DEP_KURAL` regex. Rehber→Sentez ilgili sayfalar `ILGILI_HARITA` (otomatik kelime eşleme isabetsizdi, elle grup eşlemesine geçildi).
- **Tuzak:** `'İ'.lower()` 2 karakter → `t.lower().find()` indeksi kayıyordu ("ockquote>" artığı); regex ile düzeltildi.
- **web/**: tek sayfa uygulama (hash yönlendirme, menü ağacı, departman filtresi, istemci tarafı arama TR/EN/AR katlamalı, RTL, resim büyütme, resim listesi sayfası).
- **Çeviriler (6 alt ajan, sonnet):** 1.391 başlık EN/AR, Genel.md EN/AR, 9 kılavuz EN ve AR → `site/veri/ceviri/`. Sentez yardım gövde metinleri TR (SenVogue'da EN de var).
- **sunucu/**: .NET 10 statik sunucu (Brotli/Gzip, /saglik, Windows servis), `yayinla.ps1`.
- **Sonuç:** 1.179 sayfa; resim S 1.033, V 643, U 152. Yerelde (127.0.0.1:8095) TR/EN/AR, arama ("pastal onay" 4 sonuç), RTL tarayıcıda doğrulandı.
- **Commit:** `739d79a`, yayinla.ps1 commit'i.

### 2. Kurulum — engelli
- Bu makine ofis dışında (192.168.90.x); 10.250.1.1'e erişim yok. Tailscale 100.119.104.122: 80/8086/8088/8090 açık, 8095 boş → port 8095 seçildi. Ama `\100.119.104.122\c$` ve `sc \…` "Access denied" (kimlik bilgisi yok). Kullanıcıdan kimlik/ofis ağı gerekiyor.

## Açık kalanlar
- Sunucuya kurulum (`pwsh site/yayinla.ps1` ofiste ya da `-Sunucu 100.119.104.122` + cmdkey), güvenlik duvarı kuralı 8095.
- Sentez yardım gövde metinlerinin EN/AR çevirisi (yalnız başlıklar çevrili).

### 3. Canlı kurulum (08:30)
- Kullanıcı ofis ağına geldi ve `cmdkey /add:10.250.1.1 /user:modfextr\administrator` kaydetti (bu makinede yalnız 192.168.0.2 için kayıt vardı).
- `powershell -ExecutionPolicy Bypass -File site\yayinla.ps1` → `C:\Server\DokumanMerkezi` (DokumanSitesi.exe, appsettings.json, icerik\ 1.179 sayfa, 1.828 resim), servis **DokumanMerkezi** (delayed-auto, çökmede restart), port **8095**.
- Doğrulama: http://10.250.1.1:8095 ve http://100.119.104.122:8095 → index/ara.json/resim 200; tarayıcıda "Malzeme (stok kartı)" sayfası departman + 12 ilgili bağlantıyla açıldı. Güvenlik duvarı kuralı gerekmedi (dışarıdan erişim çalışıyor).
