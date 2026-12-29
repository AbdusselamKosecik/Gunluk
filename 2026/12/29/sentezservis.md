# sentezservis — 2026-12-29

## Yapılanlar

### 1. Erp_Invoice 120/121 tekrar eden DocumentNo düzeltmesi (SentezCore2026, canlı)
- **Neden:** (CompanyId, DocumentNo) filtreli unique index (ReceiptType IN (120,121)) kurulabilsin. Kullanıcı kararı: cari anahtarda olmasın (perakende), boşlar filtreyle dışarıda, ilk kayıt (en küçük RecId) aynen kalır, sonrakilere -1, -2 eklenir.
- **Yedek:** `dbo.zz_Invoice120_121DocNoYedek` (140 satır: RecId, eski DocumentNo vb.).
- **Sonuç:** 74 fatura güncellendi (120: 23, 121: 51), kalan tekrar 0. Erp_Invoice'ta trigger yok. UpdatedBy=1.
- **Tuzak:** pyodbc autocommit=False iken batch içi BEGIN/COMMIT iç içe kalır, bağlantı kapanınca rollback olur. İlk deneme bu yüzden hiç yazmadı; `autocommit=True` ile tekrarlandı.
- **Geri alma:** `UPDATE i SET DocumentNo=y.DocumentNo FROM Erp_Invoice i JOIN dbo.zz_Invoice120_121DocNoYedek y ON y.RecId=i.RecId`
- **Sıradaki (onay bekliyor):**
  ```sql
  CREATE UNIQUE INDEX UX_Erp_Invoice_Company_DocumentNo ON dbo.Erp_Invoice (CompanyId, DocumentNo)
  WHERE ReceiptType IN (120,121) AND DocumentNo IS NOT NULL AND DocumentNo <> '';
  ```

### 2. Unique index kuruldu
- `UX_Erp_Invoice_Company_DocumentNo` (CompanyId, DocumentNo) WHERE ReceiptType IN (120,121) AND DocumentNo dolu. Tüm SET seçenekleri ON (NUMERIC_ROUNDABORT OFF) ile.
- **Test:** RecId 858058'i tekrar MOD2026000095802 yapmayı denedim, transaction içinde, sonra ROLLBACK → engellendi (hata 2601). Değer -1 olarak kaldı.
- Geri alma: `DROP INDEX UX_Erp_Invoice_Company_DocumentNo ON dbo.Erp_Invoice`
- Not: Sentez güncellemesi tanımadığı indexleri silerse yeniden kurulmalı.

### 3. Kesilmiş faturaları hesaplatan iş (`fatura-hesapla`)
- **Neden:** Terminalin kestiği, hesaplanmayan faturada cari hareket fişi (`CurrentAccountReceiptId`) eksik kalıyor.
- **Ne yapıldı:** Her saat :05 ve :35'te, 26.12.2026 ve sonrasının işaretsiz satış faturaları sırayla `POST http://192.168.1.4:3132/ReceiptCalculator` ucuna gönderilir (LiveServer `C:\Api`). Her faturadan sonra işaret ve tutar veritabanından doğrulanır; tutar değişirse tur durur.
- **Dokunulan dosyalar:** `src/SentezServis.Core/Fatura/FaturaHesaplaJob.cs`, `Program.cs`, `docs/fatura-hesapla.md`, testler
- **Sonuç / doğrulama:** 1090 test geçti; canlıya kuruldu. Tek fatura (03 / 00334699) alan alan karşılaştırıldı: tutar aynı, cari fişi oluştu. İlk tur JOB-137835: 20 fatura, 0 hata, fatura başına ~4 sn. Kalan ~1.320 fatura zamanlanmış turlarla işlenecek.
- **Commit:** `36d1dd9`

### 4. E-arşiv gönderimi düzeltildi, onay sorgusu eklendi (kurulum bekliyor)
- **Neden:** 28.12 faturalarının 1.253'ü "Gönderiliyor" (18) durumunda kaldı, CRS'te yok; iş yine de "1285/1285 gönderildi" yazdı. LiveServer İngilizce bölge ayarıyla `IssueTime`'ı `9:41:49 AM` yazıyordu.
- **Ne yapıldı:** Modül: `Run` boyunca kültür tr-TR `HH:mm:ss`; durum 1/18 olan faturanın dosyası yeniden oluşturulur (UUID aynı kalır); `SendEInvoiceFromServer` ile pencere açılmaz; hata sebebi `CreateError`'da döner. Servis: 18'de kalanlar CRS tanımıyorsa yeniden gönderilir, gönderimden sonra dakikada bir en çok 5 tur durum sorgulanır, sayılar veritabanından okunur.
- **Sonuç / doğrulama:** Servis 1096 test geçti, modül derlendi. Canlıda denenmedi; modülü ve servisi kullanıcı kuracak. "Yeni gönderim gerçekten CRS'e ulaşıyor mu" ilk tek faturayla görülmeli.
- **Commit:** modül `bd33e67`, servis `e73d9a0`

### 5. LiveServer oturum sızıntısı (modül, kurulum bekliyor)
- **Neden:** Toplu hesaplama 523 faturadan sonra durdu; LiveServer hiçbir hesaplamaya cevap vermedi. Veritabanında LiveServer'a ait tam 600 açık bağlantı vardı: `LoginToOtherCompany` istek başına yeni, kapanmayan oturum açıyor.
- **Ne yapıldı:** `Services/SirketOturumu.cs` — şirket başına tek oturum, istekler sırayla, hata olunca oturum yenilenir. `ReceiptCalculator` ve `EArsiv/Run` buna geçti. `EFautraController` hâlâ istek başına oturum açıyor.
- **Sonuç / doğrulama:** Derlendi, 26 test geçti; canlıda denenmedi. Kalan 816 fatura LiveServer yeni modülle açılınca hesaplanacak.
- **Commit:** modül `cd0bcf5`

### 6. Modül kuruldu, sistem Cumartesi 12:00 sonrasıyla sınırlandı
- **Neden:** Kullanıcı kararı: hesaplama, e-arşiv gönderimi ve durum sorgusu yalnız 26.12.2026 12:00 ve sonrasındaki faturalara baksın.
- **Ne yapıldı:** `EArsiv:Baslangic` ayarı (varsayılan 26.12.2026 12:00, canlı appsettings'e yazmak gerekmez), `EArsivKapsami.cs`; üç iş de bunu kullanır. Modül DLL'i (`cd0bcf5`) `C:\Api`'ye kopyalandı, eskisi `ModaSimaModule.dll.yedek-20261228-2321`.
- **Sonuç / doğrulama:** 1097 test geçti. LiveServer yeni modülle: 5 hesaplamada bağlantı 15'te sabit, fatura ~2,4 sn. Tek e-arşiv denemesi 04 / 00590988 (RecId 1362963): CRS'te yoktu, gönderildi, "Onaylandı" (7). Kapsamda gönderilmeyi bekleyen 1.280 fatura var; toplu gönderim için kullanıcı onayı bekleniyor.
- **Commit:** `72adc00`

### 7. Hesapla → gönder → durum sorgula zinciri canlıda çalıştı
- **Ne yapıldı:** `earsiv-oto-gonder` işi (`docs/earsiv-oto-gonder.md`); hesaplama bitince başlar, belge gittiyse `earsiv-kontrol`'ü başlatır. LiveServer'a aynı anda tek istek gider (`LiveServerSirasi`).
- **Sonuç / doğrulama:** 26.12 12:00 sonrası 1.339 faturanın hepsi hesaplandı, siparişle tutar farkı 0, hepsinde cari fişi var. 1.280 e-arşivden 1.252'si gitti.
- **Gitmeyen 28 fatura:** hepsi 03 / Shopify / kargo masraflı. `KR01` masraf kartında KDV oranı 1,18 (üç şirkette de; eski %18'in çarpanı). Böyle oran KDV tanımında olmadığından Sentez dosyayı oluşturmuyor. Doğru oran muhasebe kararı; kart, 28 fatura ve açık siparişler kullanıcı onayıyla düzeltilecek.
- **Commit:** servis `8ebc3cd` (kurulu), modül `7c4f50e` (Sentez'in ret sebebini döner; kurulmadı)

### 8. 03'ün e-arşivi 143182'de tıkalı; "Ev" adlı cariler; gönderim sırası
- **Bulgu:** 00334816 (#68056) tek başına denendi, Sentez "Öncelikle e-Arşiv dosyasını oluşturmalısınız. Fatura No: MOD2026000143182" dedi. 03'te 143181'e kadar hepsi gitti, 143182 ve sonrasından hiçbiri gitmedi. 143182 kargolu bir Shopify faturası; kargo satırında KDV 1,18 (`KR01` kartı). Oran kararı kullanıcıda.
- **"Ev" carisi:** Shopify adresindeki `company` kutusu unvan sanılıyordu. `ShopifySaglayici` artık okumuyor. Canlıda cari 3162967 "EV" → "Ebru Bayrak" (`INT-2026122800026`). Cari 3161856 "Ev" (#68034, Serpil Çetin, fatura 00334815) henüz düzeltilmedi.
- **Gönderim işi:** baştaki 50 bozuk fatura her turu durduruyordu; gidemeyen artık sona alınır, tanımsız KDV oranlı fatura gönderilmeyip uyarıda sayılır.
- **Silinen fişler:** 67940, 68032, 68099 fişleri Sentez ekranından elle silinmiş (`Log_Transaction`, OperationType 3, kullanıcı Etc-16); Shopify'da hâlâ ödenmiş görünüyorlardı.
- **Doğrulama:** .NET 1.101 test geçti.
- **Commit:** `674d266`, `f71ec6d`

### 9. 03 e-arşiv tıkanmasının asıl sebebi: numara çakışması
- **Bulgu (kullanıcı hatayı gördü):** Sentez e-arşiv oluştururken `EInvoiceNo` boşsa "yılın en büyük EInvoiceNo'su + 1" verip `DocumentNo`'ya yazar (143181 + 1 = 143182). Numaralar fatura kesilirken `sp_WM_SiparisFaturala` ile önceden verildiği için 143182 zaten 00334699'da; `UX_Erp_Invoice_Company_DocumentNo` kaydı reddeder. Bölüm yukarıdaki "KDV 1,18 yüzünden" açıklamasını düzeltir: 1,18 yanlış bir orandır ama ötekileri durduran bu çakışmadır.
- **Yapılan (canlı, kullanıcı istedi):** yalnız 00334814 (RecId 1364353) için `EInvoiceNo = 143269`, yani kendi `DocumentNo` sırası. Geri alma: `EInvoiceNo = NULL`.
- **Öneri:** gönderimden önce bekleyen her faturada `EInvoiceNo` = `DocumentNo`'nun son 9 hanesi; onay bekliyor.

### 10. Kargo satırı kartsız ve KDV'siz
- **Neden:** kullanıcı 00334814'ü elle düzeltti (kargo satırında kart ve KDV yok, 74,90) ve "ben nasıl girmişsem öyle olacak" dedi.
- **Ne yapıldı:** `KargoMasrafi` kart ve KDV taşımaz; satır "Kargo" açıklamasıyla, ödenen bedelle yazılır. Sipariş özeti değişti, faturalanmamış kargolu fişler sonraki aktarımda bir kez güncellenir.
- **Doğrulama:** .NET 1.101 test geçti. **Kurulmadı:** VPN koptu.
- **Kalan:** kurulum; bekleyen kargolu 03 faturalarının satırını aynı biçime çevirmek; `EInvoiceNo` çakışması.
- **Commit:** `fe160fe`

### 11. 03'ün bekleyen faturaları ve siparişleri düzeltildi (canlı, kullanıcı onayıyla)
- **Yapılan:** 26.12 12:00 sonrası 122 sipariş ve 109 kargolu faturada kargo satırı kartsız, KDV'siz, "Kargo" açıklamalı; net + KDV tek tutar (74,90). Genel toplam değişmedi. Bekleyen 03 faturalarına `EInvoiceNo` = `DocumentNo` sırası; kargolularda `UD_IsCalculated = 0` (yeniden hesaplanır, cari fişi düzelir). İşlem tek transaction, toplam 0,02'den fazla oynarsa geri alınır.
- **Yedek:** `scratchpad/html/yedek-kargo-20261229.json` (153 fatura, 122 sipariş; tüm kolonlar), betik `duzelt.py`.
- **Deneme:** 00334699, 00334700, 00334706 gönderildi ve onaylandı.
- **Kontrol:** 2.041 faturanın hepsi sipariş toplamıyla, aktarılan 2.228 siparişin hepsi pazaryeri tutarıyla aynı.
- **"Ev":** 00334815 / MOD2026000143270 otomatik işle 12:10'da "Ev" adıyla gitmiş ve onaylanmış; cari kartı sonradan "Serpil Çetin" yapıldı.
- **Index:** `IX_Erp_Invoice_Company_EInvoiceNo` (120/121, tekil değil; sıra her yıl/seri baştan başlar) — `docs/sql/fatura_einvoiceno_index.sql`.
- **Kod:** `EArsivNumarasi` gönderimden önce boş `EInvoiceNo`'yu doldurur; 04 bu alanı kullanmadığı için dokunulmaz.
- **Commit:** `fe160fe` (kuruldu 13:08), `3c10835`

### 12. Cari adı "Ev" olamaz
- **Neden:** Shopify kaynağı `f71ec6d` ile kapandı; kullanıcı bir daha hiç gelmemesini istedi.
- **Ne yapıldı:** `CariUretici.AdSayilir`: "Ev", "iş", "Bireysel", "." gibi yazılar atlanır, sıradaki ada (müşteri, teslimat) geçilir; hiçbiri ad değilse cari açılmaz, sebebi görünür.
- **Doğrulama:** .NET 1.109 test geçti. 26.12'den beri açılan `INT-` carilerde başka kötü ad yok.
- **Commit:** `1287d1b`

### 13. Mikro ihracat faturalarında KDV muafiyeti eksikti
- **Bulgu:** yeni fatura prosedürü `sp_WM_SiparisFaturala` fatura başlığında `IsTaxExempted`'ı 0 bırakıyor (sipariş ve kalemlerde 1). Saatlik SQL Agent işi "Mikro FaturaM" 301/ISTISNA'yı yalnız `IsTaxExempted = 1` olana yazdığı için kod da boş kaldı; Sentez "KDV olmadığı için istisna kodu seçilmelidir" deyip belgeyi oluşturmadı.
- **Yapılan (canlı):** gönderilmemiş 18 faturaya `IsTaxExempted = 1`, neden 301, tip ISTISNA. Yedek `scratchpad/html/yedek-mikro.json`.
- **Kod:** `EArsivNumarasi.MikroSql` gönderimden önce aynı alanları doldurur. Prosedüre dokunulmadı (mobil ekibin).
- **Açık:** 28-29.12'de gitmiş 31 mikro faturada neden 301 var, `IsTaxExempted` 0; dokunulmadı.
- **03 sonucu:** 153 fatura gitti.
- **Doğrulama:** .NET 1.110 test geçti.
- **Commit:** `ff05305`

### 14. "Mikro FaturaM" işi kapatıldı, yaptığı iş fatura prosedürüne taşındı (canlı, kullanıcı istedi)
- **Ne yapıldı:** `sp_WM_SiparisFaturala`: sipariş `IsTaxExempted = 1` ve KDV 0 ise fatura, irsaliye ve ürün satırlarında `IsTaxExempted = 1`, faturada `ISTISNA` / `301`. SQL Agent işi "Mikro FaturaM" `enabled = 0` (silinmedi).
- **Doğrulama:** geri alınan işlemde bir mikro, bir normal kargolu sipariş faturalandı; normal faturada değişiklik yok.
- **Geri alma:** eski metin `scratchpad/html/sp_WM_SiparisFaturala-yedek-20261229.sql` ya da depodaki dosyadan @Muaf satırlarını çıkarmak; iş için `sp_update_job @enabled = 1`.
- **Dikkat:** prosedürün sahibi mobil ekip; kendi kopyalarından yeniden yüklerlerse değişiklik kaybolur. O durumda `ff05305` gönderimden önce yine tamamlar.
- **Ders:** prosedür metni `sqlcmd` çıktısından okununca "ı", "ş" bozuluyor; varbinary olarak okunmalı.
- **Commit:** `1d84271` — `docs/sql/sp_WM_SiparisFaturala.sql`

### 15. Aynı Trendyol siparişine iki fatura (11993122811)
- **Bulgu:** VME2026000332134 (fiş 00592476, sipariş fişi 00589757) ve VME2026000332135 (00592477, 00589762), ikisi 459,21 TL ve onaylı. Trendyol 12:30'da siparişi paket no 0 ile, 13:00'te 4486567762 ile verdi; paket no anahtar olduğu için iki sipariş sayıldı. 26.12'den beri tek örnek.
- **Ne yapıldı:** `TrendyolSaglayici.PaketiVar`: paket no 0/boş olan sipariş alınmaz.
- **Açık:** fazla olan VME2026000332134'ün iptali kullanıcı/muhasebe kararı; dokunulmadı.
- **E-arşiv durumu (23:20):** 28-29.12 faturalarının tamamı onaylı; yalnız elle girilmiş, hesaplanmamış 3 fatura (04, 00592297-299) bekliyor. Prosedürden kesilen 9 yeni mikro faturada muafiyet doğru geldi.
- **Commit:** `3cdf046`

