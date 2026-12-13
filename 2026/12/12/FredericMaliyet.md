# FredericMaliyet — 2026-12-12

## Bağlam
Kullanıcı: "son kontrolde sorun var mıydı, Excel çıkart dediğimizde sorun çıkıyordu." 10 Aralık'ta yayınlanan exe
GUI ile denenmemişti. Bu tur yalnızca teşhis; kod değişmedi, webproject'e commit yok.

## Yapılanlar

### 1. Yayınlanan exe ile uçtan uca Excel testi
- **Neden:** Hata metni kayıtlı değildi; tahmin yerine yeniden üretmek.
- **Ne yapıldı:** PowerShell UI Automation ile `bin/Release/net9.0-windows/publish/win-x64/FredericMaliyet.exe` sürüldü
  (Home → ekran → ay seç → Excell → kaydet). Çıktılar openpyxl ile kontrol edildi.
- **Sonuç:**
  - 700'ler Ekim/Kasım/Aralık 2026: dosya oluşuyor, hatalı hücre yok. Ekim ve Kasım kontrol farkı 0.
  - 700'ler, hedef dosya başka programda açıkken: `IOException`, program kapanıyor (`700Ler.xaml.cs:297`, try/catch yok).
  - İşçilik, Hesapla'ya basmadan Excell: 60 sn içinde kaydet penceresi gelmedi, mesaj yok. `btnExport_ClickAsync` await edilmiyor
    (`MainWindow.xaml.cs`), muhtemelen hata yutuluyor; istisnanın kendisi görülmedi.
  - İşçilik, Hesapla: `SqlException`, program kapandı. Bu makineden 10.10.10.200:1433 (Fashion) kapalı; 192.168.1.22 ve
    172.16.1.2 açık. Bu yüzden Hesapla sonrası İşçilik Excel'i test edilemedi.
  - Veri: ReceiptType=130 sarf fişlerinin GrandTotal toplamı Kasım (360 fiş) ve Aralık (135 fiş) için 0; Ekim 1.185.912,26.
  - Aralık (ay açık): 720 işçilik yok, satır 2 kontrol -16.250,55.
- **Yan etki:** Test sırasında repodaki `FredericMaliyet/export.xlsx` üzerine yazıldı; `git restore` ile geri alındı.

## Açık kalanlar / sonraki adım
- Onay gelirse: iki Excell ve iki Hesapla butonuna hata yakalama + anlaşılır mesaj, yeni exe.
- Kasım sarf fişleri neden 0 tutarlı: muhasebeye sorulacak (fiyatlandırma/maliyetlendirme çalışmamış olabilir).
- İşçilik ekranı 10.10.10.200'e erişen bir makinede denenecek.

---

## Ek (2026-12-13): testler tekrarlandı, İşçilik Excel'i de doğrulandı
- **Neden:** Kullanıcı tekrar denenmesini istedi. 10.10.10.200:1433 artık açık.
- **Sonuç (Kasım 2026, aynı 10 Aralık exe'si):**
  - 700'ler: sorunsuz, 2,88 MB.
  - İşçilik Hesapla + Excell: **çalışıyor**. Hesapla 214 sn ve 312 sn (iki tur), kaydet penceresi 73 sn ve 257 sn sonra geldi,
    yazma ~18 sn. Çıktı 106,6 MB, 13 sayfa; ilk üç sayfa 564.123'er satır. Hata hücresi yok. RAM ~2,5 GB.
  - Hesap ve export arayüz iş parçacığında çalışıyor; pencere bu sürede "Yanıt vermiyor".
  - Yazma sırasında program kapatılırsa 0 baytlık dosya kalıyor (ilk turda test betiği erken kapattığı için görüldü).
- Rakamların doğruluğu kontrol edilmedi; yalnızca dosyanın bütünlüğü ve satır sayıları.

### Açık kalanlar (güncel)
- Onay gelirse: hata yakalama + mesaj, "hesaplanıyor" göstergesi / arka planda çalışma, yeni exe.
- Kasım sarf fişlerinin 0 tutarı muhasebeye sorulacak.
