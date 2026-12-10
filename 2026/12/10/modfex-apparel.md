# modfex-apparel — 2026-12-10

## Bağlam
Kullanıcı: Sentez hariç bütün uygulamaların kılavuz resimleri TR/EN/AR olarak Doküman Merkezi'ne; IKManager için ayrıntılı kılavuz; ardından "Arapça sorunlarını da düzelt". Web resimleri için kullanıcı "yerelde örnek veriyle" seçti (canlı sistem kullanılmadı). Ayrıca sabah: Selvedge APK Huawei MediaPad T5'e kuruldu (USB hata ayıklama açtırıldı, `adb install -r`, 1.0.6).

## Yapılanlar

### 1. Site: resimlerin dil sürümü
- **Ne:** `Dokuman/site/olustur.py` `md_html(..., dil)`: `kilavuz/<grup>/img/<dil>/<ad>` varsa o dilde `img/<U-no>.<dil>.png` gösterilir, yoksa TR. Numara (U####) üç dilde aynı.
- **Commit:** Dokuman `8933253`.

### 2. Masaüstü/mobil EN/AR ekranları (alt ajanlar)
- Her repodaki `*.Tests/EkranGoruntusuTestleri.cs` artık `MODFEX_TEST_DIL=tr|en|ar` okur.
- Üretim: `MODFEX_TEST_DIL=ar MODFEX_TEST_CIKTI=<dir> dotnet test <X>.Tests --filter EkranGoruntusu` → aynı adla `Dokuman/kilavuz/{depo,uretim}/img/{en,ar}/`.
- Commit'ler: malkabul 7dee5e4, sevkiyat 310083f, sevkiyatmobil cc72b1e, kesimhane a097655, bantsayim e6e70a6, bantdurumekrani c2490c9, paketleme dc43609, tezgahekrani be1091f.

### 3. Web kılavuzlarına resim (yerelde, LocalDB `(localdb)\MSSQLLocalDB`, sahte Meta_User)
- Portal (TR/EN/AR), Sentez Servis (19, yalnız TR — dil seçimi yok), Selvedge web (14, TR/EN — AR yok), tablet tablet-1..6 EN, Servis Planlama (11×3), Onay Merkezi (10×3), Kamera (9, TR), FortiMac (7, TR), FortiLog (5, TR), Kontrol Panosu (TR/EN/AR + EN/AR çevirisi ilk kez).
- Yeniden çekim betikleri: sentezservis `docs/dokuman-ekran/` (b1c57a4, 5846b13), selvedge `doc/kilavuz-ornek-veri/` (1d1549f), IKManager `docs/kilavuz-ornek/`.
- Metin düzeltmeleri: Kontrol Panosu (9 sekme, sorumlu sütunu yok), Portal tablosuna Kontrol Panosu + FortiGate Logları, Servis Planlama "+ Yeni durak", FortiLog giriş hata metinleri koddakiyle aynı.

### 4. IKManager kılavuzu ayrıntılı (52 resim × 3 dil)
- PDKS eşleştir/gönder/cihaz eşitle, saatlik izin, telafi (md.121), zaman bankası, güvenlik, şoför takibi, yaka kartı, maaş/prim bordrosu, şirket yöntemi, SSS.
- IKManager 6458d26 (Güvenlik menüsü ikinci "İNSAN KAYNAKLARI" grubu açıyordu → düzeltildi + betikler), 1c3c58a.

### 5. Arapça (RTL) düzeltmeleri
- Avalonia 12 Unicode izolasyon karakterlerini (LRI/FSI/PDI) uygulamıyor; çalışan: LRM. `Ceviri.Ltr()` (yalnız AR, Arapça harf içermeyen metni `LRM…LRM RLM` sarar), `Bicimle` AR'de değerleri otomatik sarar; tema `TextBlock.sayi` LTR + yeni `ltr` sınıfı; marka paneli `FlowDirection=LeftToRight`; `Ceviri.GeriOku` (AR'de →); bantsayim 1K/2K → çeviri (EN 1Q/2Q, AR 1ج/2ج). Testler `SagdanSolaTestleri.cs` (TextLayout ile karakter konumu ölçer).
- Commit'ler: malkabul e1abd8f, sevkiyat c8e1646, sevkiyatmobil 573e208, kesimhane 67f1d08, bantsayim dea9ad3, bantdurumekrani 09d0c20, paketleme ebf8688, tezgahekrani 61f9ae2, depo 7eda4cd, ik d052aa7.
- ServisPlanlama: diyaloglar max-width 95vw, kişi penceresi 600px, `.alt` flex-wrap (04379aa); durak "1. Ad" RTL'de FSI/PDI + `<bdi>` (b1f1c19).

### 6. Yayın
- Dokuman `abfc21e` (resimler + kılavuzlar), sonra AR resim yenileme commit'i. `olustur.py` → 51 sayfa, U 289 resim; `yayinla.ps1` öncesi dosya sayısı karşılaştırıldı (270 → 877), sonra 877/877. http://10.250.1.1:8095 200.

## Kararlar
- Sayı biçimi her dilde Türkçe (bilerek) — değiştirilmedi.
- Onay Merkezi'nin `UD_CuttingApprove` metni ("Onay: …") DB metni; çevrilmedi.

## Açık kalanlar
- Değişen masaüstü/mobil uygulamalar ve ServisPlanlama yeniden paketlenip kurulmadı (Arapça düzeltmeler kullanıcıda görünmez).
- IKManager: şirket bordro yönteminde sözleşmede "sigorta ücreti" boşsa sigorta 0 hesaplanıyor (form "boş = hesaplanır" diyor) — düzeltilmedi.
- onaymerkezi `db/0001_onaymerkezi.sql` başlık yorumu `(Erp_*/Meta_*)` sqlcmd'de hata; YZ varsayılan adres hâlâ 192.168.0.2:8180.
- sentezservis `src/SentezServis.Host/appsettings.json` git'te ve canlı şifre içeriyor — kullanıcıya bildirildi.
- Selvedge'de Arapça yok; Kamera/FortiMac/FortiLog/Sentez Servis tek dil.
- LocalDB'de *_Dokuman veritabanları bırakıldı (yeniden çekim için).

## Ek: Bant sonu (bantsayim) telefon tasarımı

- **Neden:** Kullanıcı "bant sonu ekranlarının mobildeki tasarımlarını ayarla". 412 px genişlikte: üst bar taşıyordu, sipariş başlığı harf harf kırılıyordu, "İŞ EMRİ SEÇ" başlığın üstüne biniyordu, sekme ve tablolar kesiliyordu; giriş kartı (Width=460) ekrandan taşıyordu.
- **Ne yapıldı (bantsayim `5fc14a5`):**
  - `Ortak/Kabuk/KabukView.axaml(.cs)`: sevkiyatmobil'deki "dar" düzen (<560 px: alt başlık/ayraç/kullanıcı gizli, küçük dil düğmeleri) taşındı; dar'da sayfa başlığına sol boşluk.
  - `Ekranlar/OkutmaView`: `DarEsik=600`, SizeChanged → `dar` sınıfı; başlık düğmeleri WrapPanel `UstDugmeler` dar'da Grid.Row=1 (yerel değer stilin önüne geçtiği için Grid.Column ve Govde Margin stile taşındı); sekmeler `Auto,*` + sarılan TextBlock; son box ve son okutma satırlarında `Grid.genis` / `Grid.dar` iki düzen.
  - `Ortak/Giris/GirisView`: kart `MaxWidth=460` + Stretch.
  - `BantKabulListeView` başlık WrapPanel; `YonetimView` bant özeti sütunları `*,56,48,56,56,48`, hat adı kırpılır; box tablosu yatay ScrollViewer (MinWidth 720).
  - Test: `bantsayim-tel-*.png` (412×900) telefon çizimleri kalıcı.
- **Doğrulama:** TR/AR telefon ve masaüstü çizimlerine bakıldı; 72 test geçti.
- **Doküman (`1d494d8`):** bantsayim resimleri TR/EN/AR yenilendi, kılavuza `bantsayim-20-okutma-telefon.png`; site yayınlandı (880 dosya).
- **Açık:** APK yeniden derlenip cihazlara kurulmadı. Ortak'taki dar kabuk diğer uygulamalara (kesimhane, paketleme…) taşınmadı.

- **Ek (doküman):** Bant sonu kılavuzuna "Telefonda" bölümü + 7 telefon ekranı (bantsayim-20..26, TR/EN/AR), Dokuman `a2c726d`, site yayınlandı (898 dosya). Kullanıcı tercihi: ekran değişince doküman resimleri de güncellenir (hafızaya yazıldı).
