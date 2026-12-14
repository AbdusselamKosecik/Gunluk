# sentezservis — 2026-12-14

## Bağlam
E-fatura mutabakatı (CRS ↔ Sentez) yalnızca CRS'ten yola çıkıyordu: "CRS'te var, Sentez'de yok" görülüyor, tersi
görülmüyordu. Kullanıcı: Sentez'de EInvoiceGuid'i olup CRS'te olmayanlar da listelensin; her gece 12'de bütün şirketlerin
son 15 günlük giden faturaları kontrol edilip üç kategoride mail atılsın. (Oturum `modasimaislemler` klasöründe açıldı,
iş `X:\Gitlab\Modasima\sentezservis` deposunda.)

## Yapılanlar

### 1. Önce ölçüm (canlı, yalnız okuma)
- 29.11–13.12 giden: 01 = 131, 03 = 2.205, 04 = 16.042 CRS kaydı. 04, 20.000'lik liste tavanına yakın.
- Yön kuralı: `ReceiptType >= 100` yalnız CRS giden kutusunda (120/122/126/138/139), `< 100` yalnız gelen kutusunda (1/3/22).
- `QueryOutboxInvoiceStatus` / `QueryInboxInvoiceStatus` ETTN ile tarihsiz sorulabiliyor. Öbekte hiçbirini tanımazsa CRS
  hata döner ("Durum bilgisi alınacak fatura bulunamadı"); bir kısmını tanırsa yalnız onları döndürür.

### 2. Yeni durum `crsteYok`
- `FaturaKarsilastirici`: Sentez'de aralıktaki, ETTN'i dolu, iptal/silinmiş olmayan faturalar çekilir; CRS listesinde
  olmayanlar `CrsIstemcisi.TaninanlarAsync` ile doğrudan sorulur. Başka tarihte duran belge "yok" sayılmaz, uyarıda sayısı yazar.
- Mevcut `DurumlariSorAsync` KULLANILMADI: bütün hataları yutuyor, kesintide her fatura "CRS'te yok" görünürdü.
- CRS listesi gün gün çekilir; gün sonu 23:59:59.999. Eşleştirme saf `Eslestir` metoduna ayrıldı.
- Ekran (`FaturaSayfasi.tsx`), Excel ve API'ye yeni sekme/sayaç/satır eklendi.

### 3. Gece işi `fatura-mutabakat`
- `FaturaMutabakatJob.cs` (cron `0 0 * * *`, parametreler `gun`=15 ve `alicilar`), `FaturaMutabakatMaili.cs` (konu + gövde),
  `BildirimServisi.FaturaMutabakatiAsync`, `Program.cs` kaydı.
- Bölümler: 1) farklılıklar (tutar/KDV + mükerrer), 2) Sentez'de olup CRS'te olmayanlar, 3) CRS'te olup Sentez'de olmayanlar.
  Bölüm başına 200 satır.

### Doğrulama
- .NET 896/896, web 110/110, tsc ve Host derlemesi temiz. 8 yeni test (`FaturaMutabakatTestleri.cs`).
- Gerçek kod canlı veriyle koşturuldu, mail gönderilmedi: 13 kayıt, hepsi kategori 2 (01: 3, 03: 10, 04: 0).
  01: 00000773, 00000780, 00002764. 03: 00000006-08 (tip 139), 00333062, 00333214-217, 00333230, 00333235.
- Süre: 01 3 sn, 03 13 sn, 04 86 sn.
- **Commit:** `81867e7` — CRS fis kontrolu: Sentez'de olup CRS'te olmayanlar + her gece 00:00 uc kategorili mail

### 4. Gece mailinin alıcıları
- **Neden:** kullanıcı dört alıcı verdi; kurulumdan sonra elle ayar gerekmesin.
- **Ne yapıldı:** `FaturaMutabakatJob.VarsayilanAlicilar` sabiti, `alicilar` parametresinin `DefaultValue`'su oldu. Zamanlanmış
  çalıştırma parametresiz koşar, `ParametreDogrulayici` varsayılanı doldurur. Arayüzden değiştirilebilir. API dokümanı güncellendi.
- **Doğrulama:** .NET 897/897 (yeni test: parametresiz doğrulamada dört adres geliyor).
- **Commit:** `61911a6` — CRS fis kontrolu: gece mailinin varsayilan alicilari tanimlandi

### 5. Sipariş planlama: yalnız açık ve 01.12.2026 sonrası
- **Neden:** Kullanıcı: "siparis-planlama da sadece acik siparisler ve 01.12.2026 dan sonrakiler gelsin".
- **Ölçüm (salt okuma):** canlı SentezCore2026'da kurala uyan 145 sipariş (01: 2, 03: 56, 04: 87); tam sevkli ya da satırı kapalı
  olan yok, yani mevcut açık koşulu (`IsClosed/IsCancelled/IsDeleted = 0`) doğru. SentezCore2026Test'te son sipariş 24.09.2026.
- **Ne yapıldı:** `PlanlamaSql.IlkSiparisTarihi = "20261201"` (dahil) ortak `AcikSiparis` koşuluna girdi; liste, sayaç, otomatik aday ve
  yazım aynı kurala uyar. Eski sipariş yazılmak istenirse atlama nedeni "Sipariş planlama başlangıç tarihinden eski."
- **Dokunulan:** `SiparisPlanlama/PlanlamaSql.cs`, `PlanlamaDeposu.cs`, `PlanlamaKurallari.cs`, `SiparisPlanlamaSayfasi.tsx` (açıklama), doküman, test.
- **Doğrulama:** .NET 898/898, web 110/110, Host derlemesi temiz. Ekran tarayıcıda denenmedi.
- **Commit:** `ae22980` — Siparis planlama: yalniz 01.12.2026 ve sonrasi acik siparisler

### 6. Canlı kurulum: CRS fiş kontrolü (192.168.1.4, ms.uzmanadres.com)
- **Neden:** Kullanıcı: "crs fis kontrolu calissin, siparis planlama olmasin."
- **Ne yapıldı:** Paket planlama commit'inden ÖNCEKİ `61911a6`'dan ayrı worktree'de alındı (`git worktree add --detach`, appsettings kopyası,
  `npm ci`, `powershell -File deploy/yayinla.ps1`). Servis klasörü `C:\Program Files\SentezServis` (`sc qc`). Yedek → exe yan adla kopyala →
  `sc stop` → dosyalar → `sc start`. Kesinti 23 sn. `appsettings.json` değişmedi. `d7bf2ac` (fiş karşılaştırma tipleri) de birlikte gitti.
- **Doğrulama:** `/api/surum` → `1.0.0+61911a6`, arayüz 2026-12-14 21:31; app.js'te `crsteYok` var; `fatura-mutabakat` aktif, sıradaki çalışma
  14.12 21:00 UTC = 15.12 00:00. Açılış uyarısı: `FisAktarim` bağlantısı sunucuda tanımlı değil (bt@'ye mail gitti); kalem aktarma çalışmaz.
- **Geri dönüş:** servisi durdur, `yedek-2026-12-14-77ea6af` içindeki exe + wwwroot'u geri kopyala, başlat.

### 7. Soru: Trendyol fatura ekranı tüm şirketlere bakıyor mu?
- Evet: 01, 03, 04; şirket filtresi yok, üç Trendyol hesabı sunucuda tanımlı. Ama `MarketPlaceOrderNo` boş faturalar listeye girmiyor.
- Aralık, EGUID'li: giren 69 / 278 / 4.339; girmeyen 8 / 77 / 8.608. Girmeyenlerin biri hariç hepsi satırdan (`OrderReceiptItemId`) Trendyol siparişine bağlı.
  Trendyol'a başka yoldan gidip gitmediği bilinmiyor. Kod değiştirilmedi, kullanıcıya soruldu.

### 8. Canlı ayar: `SentezServis:Baglantilar:FisAktarim`
- **Neden:** Açılışta "tanımlı değil" uyarısı veriyordu; kullanıcı eklenmesini istedi.
- **Ne yapıldı:** Sunucudaki `C:\Program Files\SentezServis\appsettings.json`'a eklendi: Entegrasyon cümlesinin aynısı, Database=**SentezCore2026Test**,
  Application Name=SentezServis-FisAktarim. Canlıya çevrilmedi: 18.11 günlüğündeki koşulun (test faturasını Sentez'de açıp kaydet, toplam değişmesin)
  yapıldığına dair kayıt yok. Önceki ayar dosyası: `yedek-2026-12-14-77ea6af\appsettings.once-fisaktarim.json`.
- **Doğrulama:** Servis yeniden başlatıldı (8 sn); açılışta bağlantı uyarısı yok, yani Logo ve PDKS dahil bütün roller açılıyor.
  Kalem aktarma ekranda denenmedi.

## Kararlar
- Aralık dünde biter: 00:00'da bugün boştur; gündüz elle çalıştırmada gönderilmemiş günlük faturalar eksik görünmesin.
- Fark olmasa da mail gider (mahsup/PDKS ile aynı kural). Bir şirkete bakılamazsa konuda yazar; hiçbirine bakılamazsa iş tekrar denenir.
- Alıcılar (kullanıcı kararı): yagmur.demir, naciye.akkaya, sibel.tasdelen, bt @modasima.com.tr. Alan boşsa genel liste değil bu dörtlü.

## Açık kalanlar / sonraki adım
- İlk gece maili 15.12.2026 00:00'da bekleniyor; sabah kontrol edilmeli (`bildirim_kutusu`, işin çalıştırma kaydı).
- 13 faturanın CRS'e neden gitmediği araştırılmadı.
- Sipariş planlama tarih sınırı (`ae22980`) canlıda DEĞİL; kullanıcı "sipariş planlama olmasın" dedi. Sonraki kurulum main'den alınırsa o da gider: önce sor.
- Sipariş planlama `EntegrasyonBaglantiCumlesi`'ni okur; sunucuda da SentezCore2026Test (doğrulandı). Tarih sınırı kurulursa liste BOŞ gelir.
  Kullanıcı canlıya bağlamayı durdurdu ("senteze bağlama daha dur").
  Bağlantıyı pazaryeri sipariş/cari aktarımı da kullanıyor: canlıya çevirmek onları da canlıya yazdırır.
- Canlıda `Erp_WarehouseLocationTotal` 0 satır (testte 15.384): depo yerleri kurulana kadar "Depo yeri" boş kalır.

---

## Stok Devir Hızı · canlı kurulumun tamamlanması (23:00)

### Bağlam
5 Kasım'daki Superset devir hızı işi yarım görünüyordu (bkz. 2026/11/05/sentezservis.md). Kullanıcı kalan adımların
hepsinin yapılmasını istedi. Kontrol: 01/02 SQL ve EXEC'ler 5 Kasım 02:13'te çalıştırılmış, DB'deki üç nesne repo ile aynı;
ama tablolar o günden beri yenilenmemiş, `superset_okur` ve haftalık iş yok.

### 1. Yenilemede yetki kaybı düzeltildi
- **Neden:** `sp_RefreshInventoryTurnoverWeekly` tabloyu DROP edip kuruyor; `superset_okur` SELECT yetkisi her hafta silinirdi.
- **Ne yapıldı:** `sql/02_InventoryTurnoverViews.sql` prosedürü, kullanıcı varsa GRANT'i aynı transaction'da geri verir. Canlıya uygulandı.

### 2. superset_okur açıldı
- `superset_okur.sql`, yeni 24 karakter rastgele şifreyle çalıştırıldı. Şifre repoda/günlükte yok: `C:\Users\abdus\superset_okur_sifre.txt`.
- Doğrulama (kendi girişiyle): `InventoryTurnoverWeekly` okunuyor; `Erp_CurrentAccount` ve `InventoryWeeklyStock` engelli.

### 3. Tablolar yenilendi + haftalık iş
- `EXEC sp_RefreshInventoryWeeklyStock` (27 sn), `EXEC sp_RefreshInventoryTurnoverWeekly` (47 sn).
- `sql/03_HaftalikIs.sql`: SQL Agent işi "Stok Devir Hizi - Haftalik Yenileme", Pazartesi 03:00, sahibi sa. Yalnız iş yoksa oluşturur.
- Doğrulama: iş Agent'tan bir kez çalıştırıldı, iki adım başarılı, yetki duruyor, sonraki çalışma 21.12.2026 03:00.
- Sonuç: 607.577 satır; satış 410.385, iade 17.222. Son tam hafta 07.12: stok 1.040.991, negatif varyant 1.347,
  devir 13h 0,14 / 52h 0,23, sevk bazlı 0,92 (yıllık).
- Dağıtım: pyodbc ile `ErpBaglantiCumlesi` (sa) üzerinden, dosyalar GO'lardan bölünerek.
- **Commit:** `5899558` — Stok devir: haftalik SQL Agent isi, yenilemede superset_okur yetkisi korunur
- **Paket:** `superset-stok-devir-hizi-paket-2026-12-14.zip`

## Kararlar
- Fiş tipi 128: bu depodaki çıkışların tamamı VIUMA/VIUMOD (hariç cariler); SATIS kalması sonucu etkilemiyor.
- Eylül'den beri satış iadesi 0: hata değil, bu depoya giren iadelerin tümü hariç carilerden.

## Açık kalanlar / sonraki adım
- `modasima_stok_devir_hizi.zip` Superset'e import edilmedi: adres/giriş bilgisi yok (192.168.1.3:8088 ve localhost:8088 kapalı).
