# ik (Modasima İK) — 2026-12-15

## Bağlam
İstek: Modfex'teki IKManager gibi ama Türkiye kanunlarına göre İK; ayrıca Modfex benzeri ana sayfa ve kontrol ekranları. "Bana sorma, sırayla yap": İK → kontrol panosu → portal. Üçü de yeni depo.

## Yapılanlar

### 1. Türkiye İK ve bordro uygulaması
- **Neden:** Modasima'da personel, vardiya, puantaj, prim ve bordro için tek yer yoktu.
- **Ne yapıldı:** .NET 10 minimal API + Dapper + SQL Server + sade JS (IKManager yapısı). Personel, izin, vardiya planı, puantaj, parametrik prim, bordro (her satırda hesap açıklaması ve kanun maddesi), resmi bordroyla karşılaştırma, pusula, kıdem/ihbar, yasal değerler ekranı. 2026 değerleri tohumlandı; kaynaklar `docs/mevzuat.md`.
- **Dokunulan dosyalar:** `X:\Gitlab\Modasima\ik` (`src/ModasimaIk/{Hesap,Is,Api,Veri,wwwroot}`, `db/tablolar`, `tests`, `deploy`, `docs`)
- **Komutlar:**
  ```bash
  dotnet test
  bash tests/dene.sh < /dev/null > dene.txt 2>&1   # boruya bağlama: arka plandaki sunucu boruyu tutar, takılır
  powershell -File deploy/yayinla.ps1
  ```
- **Sonuç / doğrulama:** 62 birim testi; LocalDB'de uçtan uca senaryo; sahte PDKS ile puantaj; 25 ekran. Asgari ücret neti 28.075,50 ve işveren maliyeti resmi rakamlarla aynı.
- **Commit:** `4292bd7`, `9a019a9`

## Kararlar
- Bütün ödemeler resmi bordroda; maaş/prim ayrımı yalnız gösterim. Bordro dışı ödeme tutulmaz.
- 2027 değerleri girilmeden 2027 bordrosu hesaplanmaz.
- Sahte PDKS veritabanının adı `ModasimaPdks_Deneme`. İlk sürümde `zkbiotime` adını kullanmıştım; LocalDB klasöründe aynı adlı eski dosya olduğu için oluşmadı, dosya değişmedi.

## Açık kalanlar / sonraki adım
- Canlıya kurulmadı; canlı PDKS ve Sentez'e bağlanılmadı.
- İkinci PDKS (192.168.1.3:8095) okunmuyor.
- Mali müşavir teyidi: emekli SGDP işçi payı %7,5, SGDP işveren %24,75, yemek kartı istisnaları, Nisan 2026 yemek istisnası.
- 2027 asgari ücret ve dilimleri; 2027 dini bayramları tahmini.
- Yok: saatlik/yarım gün izin, denkleştirme, MUHSGK gönderimi; vardiya saati değişikliği tarihli değil.

### 2. Canlı kurulum: ik + kontrolpanosu + portal (192.168.1.4, MDSMHYPERV)
- **Neden:** Kullanıcı alan adlarını açıp "diğer yere kurar mısın" dedi. (Yukarıdaki "canlıya kurulmadı" artık geçersiz.)
- **Erişim:** Techtsio VPN KAPALI olmalı; WinRM + `hyperv04.cred`.
- **Ne yapıldı:**
  - Servisler (NetworkService): `ModasimaIk` C:\ModasimaIk\app :8090, `ModasimaKontrolPanosu` C:\ModasimaKontrolPanosu\app :8098, `ModasimaPortal` C:\ModasimaPortal\app :8099. Sunucuda .NET 10 yok → self-contained paket.
  - SQL 192.168.1.4: veritabanı `ModasimaIk` (SIMPLE); `modasima_ik` (ModasimaIk db_owner, zkbiotime okuma), `modasima_pano` (ikisini okuma).
  - SQL 192.168.1.3 (ADAMOSRV): `modasima_okur` (SentezCore2026 ve SentezServices okuma). Kullanıcı onayıyla SentezServis ayarındaki sa bir kez kullanıldı. Şifreler yalnız sunucudaki `appsettings.Production.json` ve `.env` içinde.
  - nginx: ms-p, ms-ik, ms-x blokları; yedek `C:\nginx\conf\nginx.conf.yedek-20261215`. `-s reload` "Access is denied" → `Restart-Service nginx` (5,5 sn).
  - Giriş artık Meta_UserRoles'a da bakar. Paketler: `C:\Kurulum\modasima-20261215`.
- **Sonuç / doğrulama:** ms, ms-p, ms-ik, ms-x → 200. Pano 22/22 canlıda çalıştı. Gerçek kullanıcıyla giriş DENENMEDİ: Sentez'de 01 rolü yoktu, kullanıcı ekliyor.
- **Geri dönüş:** üç servisi durdur/sil, nginx yedeğini geri koy, nginx'i yeniden başlat.
- **Commit:** ik `dccf5dc`, kontrolpanosu `2076691`, portal `f905a11`

### Açık (kurulum sonrası)
- `ModasimaIk` veritabanının yedek planında olup olmadığına bakılmadı.
- ms-ik ve ms-x internete açık; Cloudflare Access önerildi.

### Plan: elle puantaj ve tek İK uygulaması (kod yazılmadı)
- **Neden:** Kullanıcı puantajda ilk giriş/son çıkışı görüp elle düzenlemek, İK'nın tamamını tek uygulamada toplamak istiyor; önce plan ve araştırma istedi.
- **Ne yapıldı:** Puantaj kodu, veritabanı şeması ve Modfex IKManager README'si okundu; mevzuat ve İK yazılımlarının kapsamı web'den araştırıldı. Plan yazıldı: puantaj tasarımı, A-I arası özellik listesi (durum, gerek, aşama), 6 aşama, kaynak tablosu.
- **Dokunulan dosyalar:** `docs/plan-tek-ik-uygulamasi.md`, `README.md`
- **Bulgular:** KVKK 2026/921: parmak izi/yüz ile mesai takibi uygun değil, PDKS yöntemi kontrol edilecek (`verify_type`; VPN açık olduğu için bakılamadı). 7578 sayılı Kanun: doğum 24 hafta, babalık 10 gün; programda süre denetimi yok.
- **Kararlar:** Elle saat PDKS'nin yerine geçer ama PDKS kaydı görünür kalır; dakika değil saat girilir. Zimmet yeniden yazılmaz, SentezServis'tekine bağlanır.
- **Açık:** Kullanıcının aşama 1 onayı; çalışan girişi yöntemi; tehlike sınıfı ve çalışan sayısı.
- **Commit:** `217c4f6`

### Plan genişletildi (kod yazılmadı)
- **Neden:** Kullanıcı Sentez bağlantısının kalkmasını ve çalışan uygulaması, departman bazlı/genel eğitim planı, otomatik ders planı (bitişe 30 gün kala, X kişilik), banka promosyonu, görüşme planlama, ramak kala, öneri yarışması, yemek kartı, şef/müdür onayı, mesai talebi istedi.
- **Ne yapıldı:** Plana bölüm 3 (ayrıntılar) eklendi, liste ve aşamalar güncellendi. Koddan doğrulandı: Sentez'e tek bağ giriş ekranı (`Api/Oturum.cs`).
- **Kararlar:** Kendi kullanıcı sistemi 1. aşamada; önce ilk yönetici hesabı denenir, sonra Sentez girişi kapanır. Zimmet SentezServis'e bağlanmaz, İK içinde olur (önceki karar değişti). Ders planı taslak üretir, İK onaylar. Çalışan uygulaması ayrı adreste, telefonda tarayıcıdan.
- **Dokunulan dosyalar:** `docs/plan-tek-ik-uygulamasi.md`
- **Açık:** 1. aşama için kullanıcı onayı; onay yolu, eğitim listesi, çalışan sayısı ve tehlike sınıfı.
- **Commit:** `4cc00ec`

### Plana İSG paneli eklendi (kod yazılmadı)
- **Neden:** Kullanıcı İSG sorumlusuna da panel gerektiğini söyledi; ramak kala, kaza ve eğitimi o takip edecek.
- **Karar:** Ayrı program değil, aynı uygulamada rol. Ücret ve bordro görmez; sağlık ayrıntısını yalnız işyeri hekimi görür. Panel 2. aşamada, ramak kala ve saha kullanımı 3. aşamada.
- **Dokunulan dosyalar:** `docs/plan-tek-ik-uygulamasi.md` (bölüm 3.9)
- **Commit:** `06f52f6`
