# timeart-app — 2026-12-18

## Bağlam
Son commit `f87b56d` (tanıtım sayfası, telefondan kullanım kartı); çalışma ağacı temiz, `dev` dalı.
Kullanıcı "eksik bir şey var mı, olsa iyi olur dediğin" diye genel denetim istedi. Kod değişikliği yapılmadı; yalnız okuma.

## Yapılanlar

### 1. Genel eksik denetimi (depo + yayın ayarı + canlı site)
- **Neden:** Satışa çıkmadan önce neyin eksik olduğunu tek listede görmek.
- **Ne yapıldı:** `docs/scope.md`, `README.md`, `deploy/` (Caddyfile, docker-compose.yml, backup.sh), `server/api/src/main.rs` yol listesi (245 yol),
  `accounts.rs`, `billing.rs`, `mail.rs` kullanımı, `countries/*.json` dönem tarihleri, `web/landing/index.html` ve alt bilgi, kayıt ekranı okundu.
  Canlıda yanıt başlıkları ve DNS kayıtları sorgulandı; web ve mobil bağımlılık denetimi çalıştırıldı.
- **Dokunulan dosyalar:** yok.
- **Komutlar:**
  ```bash
  node -e "for(const f of require('fs').readdirSync('countries')){const p=require('./countries/'+f);console.log(f,p.periods.map(x=>x.effective_from).join(' '))}"
  curl -sS -o /dev/null -D - https://timeart.app/privacy          # 200, tanıtım sayfasının kendisi döner (ayrı sayfa yok)
  curl -sS -o /dev/null -D - https://timeart.app/sitemap.xml      # 200, text/html (site haritası yok)
  nslookup -type=TXT _dmarc.timeart.app                           # kayıt yok
  cd web && npm audit --omit=dev                                  # 0 açık
  cd mobile && npm audit --omit=dev                               # 3 orta (minimatch, expo zinciri)
  ```
- **Sonuç / doğrulama (bulgular):**
  1. `countries/TR.json` dönemleri: `2026-01-01`, `2026-07-01` (yalnız kıdem tavanı). 2027 ücret/vergi dönemi yok; 1 Ocak'tan sonra eski değerle hesaplar (uyarı verir). 2027 tatilleri pakette var.
     2027 dönemi olmayan diğerleri: AM, GE (PK Temmuz, GB Nisan mali yılı).
  2. Yasal metin yok: `timeart.app` alt bilgisinde yalnız © satırı; gizlilik, kullanım koşulları, mesafeli satış, iade, KVKK aydınlatma sayfası yok.
     Kayıt formunda (`web/app/src/pages/auth.tsx`) koşulları kabul kutusu yok. iyzico canlı anahtar başvurusu bu sayfaları ister.
  3. Yedek yalnız aynı sunucuda (`/opt/timeart/backup`, 14 gün). Dosyalar (CV, özlük, fotoğraf) veritabanında `file_blob.content` içinde, yani döküm kişisel veriyi şifresiz taşır.
     Sunucu dışı kopya yok. Geri yükleme denemesinin kaydı yok.
  4. İzleme yok: `/api/health` var ama onu yoklayan bir servis, hata bildirimi yok.
  5. E-posta yalnız şifre sıfırlama, davet ve aday postasında kullanılıyor. Deneme süresi bitiyor / ödeme günü geldi postası yok
     (`IYZICO_SUBSCRIPTION=0` iken kendiliğinden çekim de yok: müşteri habersiz salt okunura düşer). İzin/onay postası yok; mobilde anlık bildirim (push) yok. DMARC kaydı yok.
  6. Saatlik işlerde (`main.rs` 416–425) yalnız zam, izin hakedişi, konum temizliği, oturum kapama ve kapı olayları var; hatırlatma gönderen iş yok.
  7. Güvenlik ince ayarı: Content-Security-Policy başlığı yok; hatalı giriş sınırı yalnız e-postaya göre (adrese göre değil); sunucu yalnız Ctrl+C dinliyor,
     SIGTERM dinlemiyor (`docker compose up -d api` 10 sn bekleyip keser, süren istekler yarıda kalır).
  8. Şirket kendi verisini toptan indiremez, hesabını kendisi kapatamaz (silme yalnız `/platform/tenants/{id}`).
  9. Tanıtım sayfası: `sitemap.xml` yok, `og:image` yok, bilinmeyen her adres 200 döner.
  10. Kendiliğinden deneme yok (`.github/` yok); 647 denetimlik `e2e.sh` elle çalıştırılıyor.
  11. `docs/scope.md` ve `README.md` eski: "e-posta yok", "onay zinciri yok", `web/uygulama`, `mobil/`, "98 denetim" yazıyor.
  12. 16–17 Aralık günlüklerinden hâlâ açık: `/me` altında saatlik izin, zaman bankası, borç uçları yok; LinkedIn tam akış ve gerçek CV denemesi; sohbette geçen anahtarların yenilenmesi.
- **Commit:** yok (kod değişmedi).

## Kararlar
- Bu turda hiçbir şey değiştirilmedi; sıra kullanıcının seçimine bırakıldı.

## Açık kalanlar / sonraki adım
- Önerilen sıra: (1) TR 2027 dönemi (asgari ücret açıklanınca), (2) sunucu dışı şifreli yedek + bir kez geri yükleme denemesi,
  (3) yasal sayfalar ve kayıtta kabul kutusu, (4) deneme/ödeme hatırlatma postası ve dışarıdan sağlık yoklaması.
