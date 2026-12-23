# fredericpiecework — 2026-12-23

## Bağlam
PFD (boyasız) ürünler dikim çıkışa kadar PFD kalıyor, müşteri rengi yıkamada belli oluyor. İstek: Yıkama Giriş'te renk seçilsin,
okutulan her parça iş emrinde ve müşteri siparişinde yeni renge geçsin, sonraki adımlar PFD barkoduyla devam etsin (~100 orderde 1).

## Yapılanlar

### 1. Yıkama girişinde renk değiştirme
- **Neden:** Yukarıdaki istek. Yavaşlık sorun değil dendiği için rengi değişen parçalar LiteDB'ye uğramadan doğrudan SQL'e yazılır.
- **Ne yapıldı:**
  - Renk kodu tam `PFD` olan orderin ilk okutmasında soru → renk listesi → onay. Ekranda "OKUTULAN RENK" ve "Renk Değiştir"; yeni orderde silinir.
  - Onayda: eksik `Erp_InventoryVariant` bedenleri, 2. `Erp_WorkOrderItem` (`SpecialCode='PFD-RENK'`) ve `Erp_WorkOrderItemVariant` (0 adet) açılır; tekrar çağrılabilir.
  - Her okutmada tek transaction + iş emri bazlı `sp_getapplock`: hareket yeni kaleme; iş emri adedi PFD −1 / yeni +1; siparişte en eski açık PFD satırından −1,
    aynı siparişte açılan yeni satıra (`SpecialCode='PFD:<kaynak RecId>'`, `WorkOrderReceiptItemId`=2. kalem) +1. Tutarlar orantılı taşınır, sipariş toplamı değişmez.
  - Sevk edilmiş adet, kapalı/iptal satır ve fazla üretim siparişe dokunmaz. Silme hepsini geri alır; parça ilerlemişse girişi silinemez.
  - Sonraki adımlar: seri + beden ile renk kalemindeki kayıt bulunur (`AyniParca`). 2K/3K'da yeni rengin barkodu yoksa kayıt yapılmaz, barkod tanımlayın uyarısı çıkar.
  - Grid renk başına satır, depo aktarımı kalem başına fiş, order listesi tek satır, günlük rapor renkleri toplar.
  - Yolda düzeltilen eski hatalar: aynı order yeniden yüklenince grid adetleri katlanıyordu; depo aktarımı hatasında rollback'ten sonra commit çağrılıyordu.
- **Dokunulan dosyalar:** yeni `RenkDegisimi.cs` (tüm SQL), `RenkSecimi.cs`, `Form1.Renk.cs`; değişen `Form1.cs`, `LiteDbProcess.cs`, `VariantDetail.cs`, `VariantGridDetail.cs`, `OnayForm.cs`, `OrderList.cs`
- **Komutlar:**
  ```bash
  rm -rf bin/Release/net6.0-windows/publish/win-x64
  dotnet publish FredericPieceWork.csproj -p:PublishProfile=FolderProfile
  # Compress-Archive publish\win-x64\* -> X:/Gitlab/fredericTr/fredericpiecework-paket-2026-12-23-214dec6.zip  (SeriTakip.exe dahil değil)
  ```
- **Sonuç / doğrulama:** DLL'in kendisi SentezLive'da transaction + ROLLBACK ile denendi: çok sipariş satırı, 25 okut/25 sil, iki renk, 2 tur tamir, fazla üretim, siparişsiz.
  Hepsi geçti, DB'de iz kalmadı (yalnız identity numaraları atlar). Grid 12 orderde eski kodla birebir aynı. Okutma başına ~1 sn (VPN'den).
  Denenmedi: gerçek barkod okuyucuyla uçtan uca akış, depo aktarımı ve 2K kolisi (commit gerektiriyor).
- **Commit:** `214dec6` — PFD orderlerde yikama girisinde renk degistirme

## Kararlar
- En eski sipariş satırından düşülür; fazla üretim siparişi değiştirmez; renk değişince önceki okutmalar olduğu gibi kalır.
- Kısmen sevk edilmiş PFD satırında yalnız sevk edilmemiş adet kullanılır.

## Açık kalanlar / sonraki adım
2. kalemden etkilenen kardeş programlar (kod okuması, düzeltilmedi):
- **paketlemevesevkiyat** `BarcodeScreenViewModel.cs:387,401,415` ve `BarcodeScreen2ViewModel.cs:340,354`: `FirstOrDefault` ile tek kalem alıyor, yeni renk paketlenemez; `:367` adedi 0'a inen PFD satırını "tamamlanmış" sayar.
- **muftelif/SentezPlaning** `UretimPlanService.cs:1343`: OrderNo|Style tekrarı → adet ezilir, yeni orderde sonraki çekim hata verir.
- **seritakip** `SeriTakipForm.cs:47-49`: PFD varyantıyla aradığı için yıkama/finish geçmişi görünmez.
- **kesimhane** `OrderDetailViewModel.cs:834,862`: yanlış kalemi açabilir.
- **warehouse** `InvoicesApiController.cs:188,273,401`: barkod açılmadan UPC boş çıkar.
- Rapor farkları: webproject maliyet (`MaliyetController.cs:287`), sevkiyatmonitor, firedericproduct, muftelif ParcaIscilik raporları.
- İlk canlı deneme tek bir PFD orderde yapılmalı; tüm yıkama/finish PC'leri birlikte güncellenmeli.
