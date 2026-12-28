# sentezservis — 2026-12-28

## Bağlam
Depo personeli için el terminali (WarehouseMobil) kullanıcıları açılacaktı. 9 kişilik liste geldi.

## Yapılanlar

### 1. Depo kullanıcıları (Meta_User, SentezCore2026)
- **Neden:** Terminal giriş listesi `SentezRepo.users()` ile Meta_User'dan gelir: IsDeleted=0, IsUserRole=0, InUse=1, Password dolu.
- **Kontrol:** Ahmet Adalar (Dep-2, RecId 12) ve Selin Akın (Etc-16, RecId 106) zaten vardı. Kullanıcı kararı: ikisi olduğu gibi kalsın.
- **Ne yapıldı:** 7 kullanıcı Dep-1 (RecId 11) satırı şablon alınarak INSERT...SELECT ile açıldı. RoleId=7, InUse=1, PwdChangeAfterUse=1, InsertedBy=1.
  Geçici şifre `1234`; karma = MD5(UTF-16LE(şifre)) büyük harf hex (WarehouseMobil `Crypto.sentezHash` ile aynı).
  - 112 Dep-7 Melek İŞLER, 113 Dep-8 Medine MELİKOĞLU, 114 Dep-9 Nazife SUNCAR, 115 Dep-10 Şevval KESKİN,
    116 Dep-11 Büşra YILDIZ, 117 Dep-12 Resul AYDIN, 118 Dep-13 Ümran UĞURLU
- **Not:** Meta_UserRight/Access/GroupItem/Roles'de Dep-1 için kayıt yok; yetki Meta_User.RoleId'den.
- **Doğrulama:** Terminal sorgusunun filtresiyle 7'si de listede çıktı.
- **Bağlantı:** 100.78.229.48 üzerinden sa girişi reddedildi (18456); VPN ile 192.168.1.3 çalıştı.

### 2. Otomatik çek + aktar, otomatik PTT, mikro süzgeci, Hepsiburada kimliği
- **Neden:** Eski entegrasyon 26.12 08:44'te durdu; aktarım elle olduğu için 27.12 siparişleri Sentez'e girmemişti. Kullanıcı isteği.
- **`pazaryeri-otomatik`** (`*/30`): son 14 günü çeker, ardından `pazaryeri-aktarim` adımlarını çalıştırır. Elle aktarımla çakışınca ikincisi bekler (`SemaphoreSlim`).
- **`ptt-kargo-otomatik`** (`15,45`): açık, adresi tam **Shopify** siparişleri. Canlıda PTT numarası yalnız Shopify'da kullanılmıştı. Eksik alan, kısa telefon, PTT reddi, iptal/iade/kargolanmış, ödeme bekleyen, 3 saatten eski pazaryeri bilgisi atlanır; üst üste 3 hatada durur.
- **Hepsiburada:** firma da olsa cariye `11111111111`, vergi dairesi boş (`CariUretici.KimlikYazilmaz`); belge e-arşiv. Eski carilere dokunulmadı.
- **Planlama:** `mikro=evet|hayir` süzgeci, "Mikro" etiketi. Kontrol: Trendyol'da mikro olup Sentez'e geçmiş 301 siparişin hepsi `IsMicro=1`, KDV istisnalı.
- **İlk tur (JOB-137321):** 138 fiş; PTT (JOB-137325) 81 numara, 35 atlandı; mükerrer fiş/numara 0.
- **Commit:** `a784038`

### 3. Trendyol çekimi en yeni siparişleri düşürüyordu
- **Neden:** Sayfa tavanı 100×100 = 10.000; 04'te 14 günde 13.617 kayıt vardı, liste eskiden yeniye sıralı. 27.12'den hiç sipariş gelmedi.
- **Ne yapıldı:** Çekim günlük pencerelere bölünür (`TrendyolSaglayici.SiparisAraligi`), tavan pencere başına. Commit `66c4ee3`.
- **Karar (kullanıcı):** Otomatik turda Trendyol'un yenileri son 24 saat (dünden beri), 14 günün yalnız iptal ve iadeleri. Emniyet: gece 03:00 turu ve 12 saatten uzun aradan sonraki ilk tur 14 günü tam çeker (`PazaryeriOtomatikJob.TamCekim`). Commit `c2ec02b`.

### 4. Ana ekran: sipariş akışı (`/akis`, `docs/siparis-akisi.md`)
- **İstek:** Şelale rapor: çekilen, planlanan, okutulan, kalan; pazaryeri ve personele göre. Girişten sonra açılan sayfa oldu.
- **Karar:** Terminal ara okutmayı Sentez'e yazmadığı için okutulan = irsaliyesi kesilmiş / kapanmış sipariş; okutan = irsaliyenin `InsertedBy`'ı; planlanan = `DeletedBy`.
- **Commit:** `5c01806`, `a0c1f4f`. Test: .NET 1056, web 133, tsc temiz.
- **Tuzak:** Çalışan bash betiğinin üstüne yazılmaz (kurulum betiği düzenlenirken eskisi koşuyordu; iptal edilip yeniden kuruldu). Kurulum betiği artık çalışan işin bitmesini bekliyor.

### 5. PTT kargoda 01 şirketi yok
- **Karar (kullanıcı):** 01 PTT kapsamı dışında. `PttKargoServisi.HaricSirket`; ekranda listelenmez, otomatik/elle numara alamaz. O ana kadar 01'e numara verilmemişti (83'ü de 03).

### 6. Planlamada yalnız depo kullanıcıları + yükleniyor göstergesi
- **Karar (kullanıcı):** Yalnız kodu `Dep-` olanlar listelenir ve atanabilir (`PlanlamaSql.AktifKullanici`). Önce `Ter-` de vardı, kullanıcı isteğiyle çıkarıldı. 12 kişi. Adı aynı olanların yanına kod yazılır (Dep-1 ve Dep-6 Hüseyin YILMAZ).
- Liste yüklenirken gösterge; geç gelen eski yanıt yeni filtrenin listesini ezmez.
- **Commit:** `4bffb68`, `1fd2265`. Test: .NET 1057, web 134.

### 7. Boyner kargo numarası boş kalıyordu
- **Neden:** Boyner siparişleri PTT ekranına düşüyordu. Biz `cargoTrackingNumber` (KP…) bekliyorduk; o ancak kargoya verilince geliyor. Eski `X:\Test\BoynerModule` (`BoynerTransferPM.cs`) `packageNumber`'ı hem `UD_KargoTakipNumarası`'na hem `ud_takipno`'ya yazıyor. Canlıda eski 132 fişin 132'si böyle.
- **Ne yapıldı:** `SiparisAktarimDeposu.KargoTakipSql`, `SentezSiparisYazici.TakipKolonlari`; Boyner PTT listesinden ve numara üretiminden çıktı (`PttKargoServisi.HaricKaynak`).
- **Açık:** Eski modül fişi yazınca Boyner'e `PUT /shipment-packages/{id}/status/Picking` da gönderiyordu; biz göndermiyoruz. Dışarıya yazma olduğu için kullanıcı onayı bekliyor. `BoynerSaglayici.DurumGonderAsync` farklı yol/yöntem (POST `orders/{paket}/status`) kullanıyor, düzeltilmeli.
- **Commit:** `18743a7` ve sonraki. Test: .NET 1061.

### 8. "Aktarılmayan" 16 bin kayıt
- **Neden:** Canlıya 26.12 öğleden sonra geçildi; 1-14 Aralık siparişlerinin fişini eski entegrasyon yazmıştı, defterde işaretli değildi. Gerçekten Sentez'de olmayan 14 sipariş.
- **Ne yapıldı:** 3-4 Aralık Shopify fişleri `ECMOrderNo`'da sipariş numarası taşıyor; eşleştirme ona da bakıyor. Commit `51dc3cb`.

### 9. Kurulum ve canlı doğrulama (`f11df11`, 04:50)
- JOB-137349 (1-14 Aralık, Sentez'e yazan adımlar kapalı): 16.321 sipariş "Sentez'de zaten vardı" işaretlendi; 1 Aralık'tan beri aktarılmayan 20 kaldı.
- JOB-137350 (Boyner): 20 fiş güncellendi. Planlamada 12 `Dep-` kullanıcısı, PTT ekranında yalnız 03/Shopify (57).
- Sunucuda silinmeyi bekleyen klasörler: `yeni-18743a7`, `yeni-f11df11`.

### 10. Boyner'e "hazırlanıyor" bilgisi
- **Karar (kullanıcı):** Fişi yazılan sipariş Boyner'de `Picking` yapılır; eski `BoynerModule` gibi. Madde 7'deki açık konu kapandı.
- **Ne yapıldı:** `BoynerHazirlaniyorJob` (`boyner-hazirlaniyor`, `10,40 * * * *`), `BoynerSaglayici.HazirlaniyorYolu` (gövdesiz `PUT suppliers/{satici}/shipment-packages/{paket}/status/Picking`). Yalnız `Created` ve fişi yazılmış paket; ilk paketin durumu geri okunur, değişmezse ya da ret gelirse tur durur.
- **Sonuç:** Önce tek sipariş (JOB-137358), sonra 18 (JOB-137360). Yeniden çekimde 19'u da `Picking` (03: 2, 04: 17).
- **Commit:** `d43899e`, canlıda 05:10. Test: .NET 1063. Silinecek artık klasörlere `yeni-d43899e` eklendi.

### 11. Hepsiburada'nın yeni siparişleri gelmiyordu (4677480966)
- **Neden:** `packages/merchantid` (açık paketler) çok günlük aralıkta yeni paketleri sessizce atlıyor. 14 günlük otomatik çekim 26.12 akşamından beri 03 ve 04'ün yeni siparişlerini getirmedi; hata da vermedi. Tek gün sorulunca geldi: 03'te 16 (öncesinde elle çekimle 3), 04'te 15.
- **Ne yapıldı:** `HepsiburadaSaglayici.Gunler`: bütün listeler gün gün sorulur (eski modül de öyle yapıyordu). Eksikler elle gün gün çekilip aktarıldı.
- **Commit:** `bb1a4c0`. Test: .NET 1064.

### 12. Shopify #68022 neden Sakarya geldi
- Shopify kaydında il Sakarya, ilçe "Lütfen Seçin"; açık adreste Samsun. İlçe bulunamayınca Shopify'ın ili yazılmış. Aralık'ta bir örnek daha: #67518. **Öneri (onay bekliyor):** ilçe "Lütfen Seçin" ise ile güvenilmesin.

### 13. Hepsiburada mükerrer fişleri kapatıldı
- **Neden:** Hepsiburada siparişi yeniden paketleyince paket numarası değişti; fişi eski numarayla yazılıp sevk edilmiş siparişe ikinci fiş açtık (00338589 = 00338107, 00338590 = 00338110; ürün, adet, tutar aynı).
- **Ne yapıldı:** İki fiş kullanıcı isteğiyle canlı Sentez'de kapatıldı (`IsClosed=1` başlık + kalem, `ClosedExplanation='Mükerrer: … ile sevk edildi'`; `SET QUOTED_IDENTIFIER ON` gerekiyor). `SentezdeOlanlarAdimi.YenidenPaketlenen` ikinci fişi engeller.
- **Karar (kullanıcı):** Belge no alanında paket numarası kalır (eski 259 fişte de öyle); sipariş no `MarketPlaceOrderNo` ve `CustomerOrderNo`'da.
- 11. maddedeki düzeltme canlıda (10:39): 34 siparişin fişi yazıldı.

### 14. Kapatılan siparişler raporu (`/kapatilan-siparisler`, `docs/kapatilan-siparisler.md`)
- **İstek:** Fatura tarihine göre kim kaç sipariş / kaç adet kapattı; pazaryeri ve şirkete göre; detaylı.
- **Ne yapıldı:** `KapatilanSiparis/*`, `KapatilanSiparisUclari`, `KapatilanSiparisSayfasi`. Kişi, pazaryeri, şirket, gün kırılımı; çapraz tablolar; sipariş detayı; 9 sayfalı Excel. Kapatan = irsaliyenin `InsertedBy`'ı.
- **Doğrulama:** 1-27 Aralık 27.869 sipariş, 28.018 fatura, 48.436 adet; bağımsız sayımla aynı. Tuzak: ERP harf büyüklüğünü ayırıyor, `LIKE '%shopify%'` `www.Shopify.com`'u bulmaz.

### 15. Oturum işin ortasında kapanıyordu
- **Neden:** Süre girişten itibaren sabit 8 saatti, kullanım uzatmıyordu.
- **Ne yapıldı:** 8 saat son işlemden sayılır, en çok 7 gün (`KimlikServisi.OturumUzatSql`, `AzamiOturumGunu`); çerez de 7 gün.
- **Commit:** `407eae3`. Test: .NET 1070, web 136.

### 16. Faturası kesilen Shopify siparişi otomatik "gönderildi" yapılır
- **Neden:** Her gün Sentez'in PTT ekranından elle yapılıyordu (`ShopifyCommonService.UpdateTrackingNo`).
- **Ne yapıldı:** `ShopifyKargolandiJob` (`shopify-kargolandi`, `20,50 * * * *`): faturası kesilmiş, takip numaralı, iadesiz sipariş; `POST fulfillments.json`, takip no + `https://gonderitakip.ptt.gov.tr/`, `notify_customer=false` (eskiyle aynı). İlk siparişin durumu geri okunur; üst üste 3 hatada durur.
- **Bulgu:** Parası iade edilmiş #67794 (fiş 00338594) bugün 13:20'de faturalanmış (fatura 00334746); kullanıcıya bildirildi.
- **Commit:** `d223312`. Test: .NET 1076.

### 17. PTT iptali ve iade edilen Shopify siparişleri
- **PTT:** İptal edilen siparişin PTT kaydı `barkodVeriSil` ile silinir (alanlar eski `PttCargoService.OrderCancel` ile aynı: barcode, dosyaAdi, musteriId, sifre). `ptt-kargo-otomatik` işinin sonunda çalışır; fişi kapanmış siparişe dokunmaz. İlk adaylar 5 sipariş.
- **İade (kullanıcı onayı):** Shopify `refunded/` ve `voided/` iptal gibi işlenir, fişi iptal edilir, planlamadan düşer (`SiparisAktarimDeposu.GonderilmedenIadeSql`).
- **Commit:** `6f5a6f7`. Test: .NET 1077.

### 18. Sipariş izleme raporu (`/siparis-izleme`)
- **Neden:** Kullanıcı her siparişin pazaryeri, Sentez, fatura, e-arşiv, iptal ve iade bilgisini tek satırda, ayrıca Detay düğmesiyle istedi.
- **Ne yapıldı:** `src/SentezServis.Core/SiparisIzleme/*`, `SiparisIzlemeUclari.cs`, `SiparisIzlemeSayfasi.tsx`, `SiparisIzlemeModal.tsx`, Excel; alanların kaynağı `docs/siparis-izleme.md`. Yalnız okur.
- **Kararlar:** İade faturası `ReceiptType=2` ve `DocumentNo` = "i" + asıl e-arşiv no ile bağlanır. Fatura saati `ReceiptTime`'dan okunur (`InsertedAt` terminal faturalarında saatsiz). Deftere işlenmemiş fiş okuma anında Sentez'de aranır; Aralık başındaki Hepsiburada fişlerinde `ECMOrderNo` iç kimliktir, sipariş numarasıyla bulunur. E-arşiv iptali Sentez'de tutulmuyor, CRS'e canlı sorulur.
- **Commit:** `a347c8a`, `cb2b24b`, `bbe67c1`, `96710f6`
- **Sonuç:** Canlıya kuruldu; .NET 1086, web 138 test geçti; liste, arama, detay, CRS sorgusu ve Excel canlıda denendi. CRS'te iptal edilmiş belge örneği görülmedi, iptal gösterimi gerçek kayıtla doğrulanmadı.

## Açık kalanlar
- Kullanıcılar ilk girişte 1234'ü değiştirmeli.

### 2. Erp_Invoice (CompanyId, DocumentNo) unique index analizi (sadece okuma)
- Mevcut unique: PK RecId, `Erp_Invoice_IX0` (CompanyId, ReceiptType, ReceiptNo). DocumentNo'da hiç index yok.
- 725.057 fatura; 4 boş DocumentNo; 186 tekrar eden grup (~420 satır), hiçbiri iptal değil.
- Alış (1,2,3,22): tekrarlar farklı carilerde → tedarikçi belge no, doğal. Unique olacaksa (CompanyId, CurrentAccountId, DocumentNo).
- Satış (120,121,126): gerçek hata. Örn. şrk 03 MOD2026000095802..: 12.06 (InsertedBy 48) ve 15.06 (InsertedBy 51) iki farklı cariye aynı e-fatura no.
- Öneri: önce tekrarlar düzeltilir, sonra filtreli unique index (ReceiptType>=100, DocumentNo dolu). Kullanıcı kararı bekleniyor.
