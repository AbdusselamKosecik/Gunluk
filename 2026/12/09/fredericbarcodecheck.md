# fredericbarcodecheck — 2026-12-09

## Bağlam
WPF barkod okutma uygulaması (`fredericbarcodecheck/`, .NET 9 WPF, SQL Server, kendi mini-Dapper'ı `Depper.cs`).
`BarcodeRead` ekranında solda büyük personel buton listesi vardı, operasyonlar buton listesiydi; her okutma
seçili personele yazılıyordu. Talep:
1. Soldaki personeller kalkacak.
2. Operasyonlar combobox olacak.
3. Seçili operasyonda bugün toplam kaç Normal / kaç Tamir okutulduğu görünecek.
4. Bugün tüm personellerin sağlam/tamir istatistiği ekranda olacak.
5. Hatalarda (Tamir) personel istenecek; aktif personel ekranın üstünde görünecek, değiştirilebilecek;
   değiştirilene kadar tamirlerde aynı kişi kalacak; normal okutunca seçim otomatik temizlenecek.

## Yapılanlar

### 1. BarcodeRead ekranının yeniden düzenlenmesi
- **Neden:** Yukarıdaki talep. Normal ürünler personelsiz sayılır, sadece hatalı (tamir) ürün kimden geldiği kaydedilir.
- **Kullanıcı kararları (sorulup netleşti):**
  - Normal okutma **personelsiz** kaydedilir → `UserId = 0` (kolon NOT NULL olduğu için NULL değil 0).
  - Tamir tetikleyici **mevcut TAMİR checkbox'ı** olarak kaldı.
- **Ne yapıldı:**
  - XAML: 5 satırlı grid — (0) turuncu "AKTİF PERSONEL (Tamir)" bar: isim + editable `CmbEmployees` + TEMİZLE,
    (1) `CmbProcesses` + TAMİR / KONTROL / SİLME MODU / GEÇMİŞ, (2) yeşil NORMAL ve kırmızı TAMİR sayaç kutuları,
    (3) barkod girişi, (4) sol: operasyondaki bugünkü son 20 okutma, sağ: personel istatistiği. KONTROL sonuç paneli
    satır 4'ün üstünde overlay.
  - Kod: `_activeEmployee`, `_pendingRepairBarcode`. TAMİR işaretliyken personel yoksa barkod bekletilir, combobox
    açılır; personel seçilince bekleyen barkod kaydedilir. Normal okutma başarılı olunca `SetActiveEmployee(null)`.
  - Silme modu artık personel istemiyor (zaten barkod+operasyon ile siliyordu).
  - `RefreshStats()`: operasyon toplamı `SUM(CASE WHEN ISNULL(IsRepair,0)=0 ...)` ile tek sorgu; personel istatistiği
    bugün **tüm operasyonlar**, `GROUP BY UserId`, `UserId=0` satırı "(Personelsiz)" olarak en altta.
  - Yeni modeller: `CountStatModel`, `EmployeeStatModel`. `EmployeeModel.ToString()` → editable combobox metni için.
  - Fokus geri alma `Dispatcher.BeginInvoke(DispatcherPriority.Input, ...)` ile — combobox dropdown kapanırken fokusu
    çalabildiği için; barkod okuyucu klavye gibi yazdığından fokus kritik.
- **Dokunulan dosyalar:** `fredericbarcodecheck/BarcodeRead.xaml`, `fredericbarcodecheck/BarcodeRead.xaml.cs`
- **Komutlar:**
  ```bash
  cd fredericbarcodecheck && dotnet build -nologo -v q
  ```
- **Sonuç / doğrulama:** Build başarılı, 0 hata. DB'ye karşı canlı test yapılmadı (ortamda SQL bağlantısı yok).
- **Commit:** `96934ad` — Barkod ekrani: personel listesi kaldirildi, operasyon combobox, gunluk istatistikler

## Kararlar
- Normal okutma `UserId = 0`. Personel istatistiğinde "sağlam" sütunu bu yüzden çoğunlukla "(Personelsiz)" satırında birikir.
- Personel istatistiği operasyondan bağımsız (madde 4'te operasyon belirtilmediği için).
- Tamir okutmaları arka arkaya aynı personele gider; TAMİR kutusu normal okutmada otomatik kalkmaz.

## Açık kalanlar / sonraki adım
- Sahada test: tamir → personel isteme → bekleyen barkodun kaydı; normal okutmada seçimin temizlenmesi.
- `BarcodeHistory` UserId=0 kayıtları "Bilinmiyor" gösteriyor; istenirse "(Personelsiz)" yapılabilir.
- `BarcodeHistory` barkod aramasında SQL string birleştirme var (injection) — parametreye çevrilmeli.

### 2. Paketleme (Release publish + zip)
- **Neden:** Yeni ekranın sahadaki makinelere dağıtımı.
- **Ne yapıldı:** Mevcut `Properties/PublishProfiles/FolderProfile.pubxml` kullanıldı (Release, win-x64,
  framework-dependent: hedefte **.NET 9 Desktop Runtime** gerekli, single-file değil). Çıktı zip'lendi.
- **Komutlar:**
  ```bash
  cd fredericbarcodecheck
  rm -rf bin/Release/net9.0-windows/publish/win-x64
  dotnet publish -p:PublishProfile=FolderProfile
  ```
  ```powershell
  Compress-Archive -Path bin\Release\net9.0-windows\publish\win-x64\* -DestinationPath bin\Release\fredericbarcodecheck-2026-12-09-win-x64.zip -Force
  ```
- **Sonuç:** `bin\Release\fredericbarcodecheck-2026-12-09-win-x64.zip` (~827 KB; exe, dll, sni.dll, Newtonsoft, SqlClient).
  Zip git'te değil (bin ignore). Bağlantı ayarı hedefte `Belgeler\Frederic\parameter.json`'dan okunur, pakette yok.
