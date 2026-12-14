# FredericMaliyet — 2026-12-14

## Bağlam
Yeni pano 13 Aralık'ta `main`'e alındı (`82c36b8`). Kullanıcı, Eylül 2026'nın muhasebe dosyasıyla kıyaslanıp kıyaslanmadığını sordu.

## Yapılanlar

### 1. Eylül 2026: yeni program ile muhasebe dosyası
- **Neden:** Önceki kıyaslar Ekim genel gider ve Kasım işçilikti; Eylül yeni sürümle denenmemişti.
- **Ne yapıldı:** Eylül yeni hesap koduyla üretildi, `Overheads Report-NEW-30092026.xlsx` (muhasebe) ve `Overheads Report-APP-30092026.xlsx` (eski program) ile bölüm, iş emri ve satır bazında karşılaştırıldı.
- **Sonuç:**
  - Genel toplam aynı: 87.669.683,65 TL.
  - Eski program ile yeni program: hesap ve iş emri sayfaları aynı.
  - Muhasebede 85 iş emri yok. Çıkış farkı 2.843 adet: Finishing 2.571, Dikim Fashion 227, Yıkama 45. Ortak iş emirlerinin adetleri aynı.
  - 730'da 6.051,86 TL muhasebede ortak, programda doğrudan bölüme yazılı (Kesim 5.836,64, Yıkama 215,21). Hesaplar (10 Aralık fark raporuna göre): 730.05.006, 730.05.008, 730.05.009.
- **Commit:** Kod değişikliği yok.

### 2. Yeni paket: FredericMaliyet-20261214.zip
- **Neden:** Kullanıcı paket istedi; dal değişiminden sonra kaynak tarihleri eski exe'den yeni göründüğü için `main` (`82c36b8`) üzerinden yeniden çıkarıldı.
- **Komut:** `dotnet publish FredericMaliyet/FredericMaliyet.csproj -p:PublishProfile=FolderProfile -p:PublishDir=<geçici klasör>/`, sonra exe + `Microsoft.Data.SqlClient.SNI.dll` zip'lendi.
- **Sonuç:** 50/50 test. Zip'ten çıkan exe ilk açılışta 10 sn içinde kapanmış bulundu (aynı anda kullanıcının açık penceresi de kapanmıştı; elle kapatılmış olabilir, doğrulanmadı). Sonraki 8 açılışın 8'i sorunsuz, Windows'ta çökme kaydı yok.
- **Yer:** `FredericMaliyet/bin/Release/net9.0-windows/publish/win-x64/FredericMaliyet-20261214.zip` (.NET 9 Desktop Runtime gerekir).

### 3. Doküman: Eylül 2026 gerçek hesap ve muhasebeyle fark
- **Neden:** Kullanıcı 9. ayın adım adım hesabını, muhasebeyle farkları ve olası nedenleri gerçek değerlerle programın içinde istedi.
- **Ne yapıldı:** Doküman menüsüne "5. Eylül 2026 hesabı" ve "6. Muhasebeyle fark" sekmeleri. Rakamlar `Cost/SeptemberExample.cs` içinde sabit, sonuçlar oradan hesaplanıyor; `SeptemberExampleTests` hem programın hem muhasebenin sonucunu sınıyor.
- **Bulgu 1, 85 iş emri (asıl fark):** Muhasebede olmayan 85 iş emrinin hepsinde Finishing çıkışı Eylül'den önce başlamış (önceki aylar toplamı en az 71 adet). Muhasebede olan 361'in hiçbirinde 20 adedi geçmiyor. Aynı ayrım `3-Overheads Report-NEW-30062025.xlsx` (Haziran 2025) dosyasında da istisnasız: yok 54/54, var 324/324. 10 Aralık'taki "ayırt edici alan yok" notu bununla aşıldı: ayrım iş emri alanında değil, üretim geçmişinde.
  - Sakınca: 92342'nin 1.100 parçasından 936'sı Eylül'de çıkmış ama muhasebede maliyet almıyor. 85 iş emrine programda 527.669,92 TL düşüyor.
- **Bulgu 2, üç fiş satırı:** 730.05.009 / cc 30 / 30.09 / 4.776,09; 730.05.006 / cc 30 / 03.09 / 1.060,57 (aynı gün iki eş satırdan biri); 730.05.006 / cc 50 / 30.09 / 215,22. Muhasebe ortak gidere almış. Ayrıca 150 TL (cc 40) 730.05.008 yerine 009'da, sonuca etkisi yok.
- **İspat:** Program hesabından 85 iş emri çıkarılıp üç satır ortak gidere alınınca 361 iş emrinin hepsi muhasebeyle aynı (en büyük fark 0,0044 TL).
- **Yöntem:** `Erp_WorkOrderProduction` iş emri × süreç × ay toplamları (InOut 2 ve 0, ayrıca 6 + InOutType 1 = çıkış; ProcessCode 60 = Finishing); `Erp_GLReceiptItem` satırları. Yalnız okuma.
- **Doğrulama:** 63/63 test; paketten çıkan exe'de 8 doküman sekmesi açıldı.
- **Paket:** `FredericMaliyet/bin/Release/net9.0-windows/publish/win-x64/FredericMaliyet-20261214-eylul.zip`
- **Commit:** `1a5ba72`, `5ca7901` (sekme başlıkları kısaltıldı: 5. Eylül 2026, 6. Muhasebe farkı)

### 4. "Doküman güncellenmemiş" bildirimi
- **Neden:** Yeni sürüm geçici klasöre yayınlanıp yalnızca `FredericMaliyet-20261214-eylul.zip` içine konmuştu; `publish/win-x64/FredericMaliyet.exe` 13 Aralık sürümü olarak kalmıştı.
- **Ne yapıldı:** Zip'teki exe klasöre kopyalandı (hash aynı), çalıştırıldı, 8 doküman sekmesi görüldü. Kod değişikliği yok, `5ca7901` zaten GitLab'da.
- **Ders:** Paket çıkarınca klasördeki exe de güncellenmeli. Yeni sekmeler yalnızca `-eylul` zip'inde; `20261210`, `20261213` ve `20261214` zip'leri eski.

### 5. Dokümana iş emrine dağıtım ve ayrıntılı tablolar
- **Neden:** Kullanıcı daha ayrıntılı anlatım, özellikle paranın iş emirlerine nasıl aktarıldığını istedi.
- **Ne yapıldı:** Yeni "6. İş emirleri" sekmesi (`UI/DocumentOrders.cs`): 94722'nin gün gün hareketi, adet × birim, elektriğin iş emrine kadar izlenmesi, 38 kalemlik tam döküm, bölümden geriye kontrol, aylara yayılan iş emri (92342), yöntemin sınırları. 5. sekmeye bütün 720 kayıtları, masraf yeri → bölüm eşlemesi, ortak giderin kaynağı ve bütün 730 kalemleri eklendi. Sekmeler 9 oldu.
- **Veri:** `Cost/eylul-2026.tsv` (212 fiş toplamı + 4 iş emrinin 44 üretim satırı), programın 14.12 sabahı canlı Sentez'den ürettiği Eylül Excel'inden alındı; o sırada Sentez sunucusuna ulaşılamıyordu. `SeptemberExample.Report` bunları programın kendi hesabından geçirir.

### 6. Rakama basınca hesap dökümü
- **Neden:** Kullanıcı tabloda bir rakama basınca nereden, ne kadardan, ne kadarının alındığını görmek istedi.
- **Ne yapıldı:** `UI/Breakdown.cs` (mantık), `UI/BreakdownWindow.cs` (pencere, Geri, satırdan alt listeye inme), `UI/BreakdownExcel.cs` (dökümü Excel'e). Özet, Bölümler, İş Emirleri tablolarında. 720 eşleme kuralları `OverheadReport.Rules720` listesine alındı: toplam ve döküm aynı kuralı kullanır.
- **Kural:** Listenin toplamı = basılan rakam.
- **Doğrulama:** 75/75 test; gerçek Ekim verisinde 13.587 hücrenin hepsi tuttu; ekran dışı pencerede hücre tıklaması 6 farklı tabloda denendi, 5 tam tur art arda hatasız (ilk turun çıktısı yarıda kalmıştı, çökme kaydı yok, tekrarlamadı).
- **Kapsam dışı:** Giderler (ham kayıt), İşçilik ve Personel tabloları. İşçilik dökümü kişi ücretlerini gösterir, karar gerekir.
- **Commit:** `51afa19`
- **Paket:** `publish/win-x64/FredericMaliyet-SON.zip`; klasördeki exe de aynı sürüm.

## Kararlar
- Gerçek Eylül bölüm toplamları kullanıcı isteğiyle koda ve exe'ye girdi; kişi ücreti yok.
- Hesap kuralı değiştirilmedi: muhasebe onayı bekleniyor.

## Açık kalanlar / sonraki adım
- Muhasebeye: (1) Finishing çıkışı önceki ay başlamış iş emirleri bilerek mi çıkarılıyor, adet sınırı ne (20 ile 71 arası bir yer)? (2) 92342 gibi büyük kısmı bu ay biten işler de çıkarılmalı mı? (3) Üç fiş satırı neden ortak gidere yazıldı?
- Kural onaylanırsa programa eklenecek.
