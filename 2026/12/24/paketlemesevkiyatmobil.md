# paketlemesevkiyatmobil — 2026-12-24

## Bağlam
İstek: `paketlemevesevkiyat` (WPF) uygulamasının sevk ve sayım işlemleri için ayrı repoda, Android 14, "en hızlı" mobil uygulama.
Frederic için, sunucu 192.168.1.22 / SentezLive. Kullanıcı "başlayalım" dedi; varsayım: lazer okuyuculu terminal, kesilebilen Wi-Fi.

## Yapılanlar

### 1. Repo
- `X:\Gitlab\fredericTr\paketlemesevkiyatmobil`, <https://gitlab.com/fredericTr/paketlemesevkiyatmobil> (push ile oluştu).

### 2. Çekirdek
- **Dosyalar:** `cekirdek/{Modeller,Barkod,OturumDurumu,Gonderici}.kt`, `veri/SentezJdbc.kt`
- Okutma mantığı masaüstüyle ortak prosedürlerde (`UZM_Sevkiyat_BoxRead`, `UZM_Sevkiyat_Sayim_BoxRead`); bağlantı jTDS ile doğrudan.
- Karar cihazdaki listeden anında; gönderim arka planda sırayla. Cevabı alınamayan okutma `kontrol()` ile sunucuda aranır, sonra tekrar edilir.
  Yarım kalan çağrı için `sp_getapplock` (PSM_<terminal>), yeni fişte gönderim öncesi son fiş no (taban) kullanılır.
- -99 dört kez denenir. `Erp_InventoryReceipt_IX0` tekil indeks olduğu için iki terminal aynı fiş numarasını alamaz.
  -99'da prosedürün döndürdüğü fiş no geri alınmış kayda ait, kullanılmaz.
- **Commit:** çekirdek ve testler ilk kod commit'i; ekranlar `452d653`; düzeltmeler `a3c1228`.

### 3. Ekranlar
- `ekran/{Giris,Menu,Baslat,Okutma,Ayarlar}Activity.kt`, `OkutmaModeli.kt`, `veri/KuyrukSqlite.kt` (WAL, synchronous=full), `okuyucu/Okuyucu.kt`.
- SQL şifresi Android Keystore ile şifreli saklanır; APK'da ve repoda şifre yok.

### 4. Test
- Docker SQL Server 2022, uydurma veri: `bash test-db/kur.sh`; `PSM_TEST_DB=1 ./gradlew :app:testDebugUnitTest` → 22 test geçti.
- Android 14 emülatör (720x1280): sevk, sayım, palet, Sil, aynı koli, yanlış koli, klavye tipi okuyucu, tamamlama.
  Ağ kapalıyken 3 okutma + uygulamayı zorla kapatma → açılınca gönderildi, kayıp ve çift kayıt yok.
- Hız (release, emülatör, 7.000 kolilik order): cevap ortanca 15 ms, en uzun 39 ms.
- Canlıda yalnız okuma (`CanliOkumaTest`): giriş, listeler ve özetler doğru; 6.948 kolilik order listesi ~1,3 sn. Canlıda okutma yapılmadı.
- Bulunup düzeltilenler: okuyucunun Enter'ı odaktaki düğmeye basıyordu (Çıkış); üst üste okutmada pencereler yığılıyordu; ekran klavyesi listeyi kapatıyordu.

### 5. Paket
- `X:\Gitlab\fredericTr\paketlemesevkiyatmobil-0.1.0-2026-12-24-a3c1228.apk` (2,5 MB, bu makinenin debug anahtarıyla imzalı).

## Kararlar
- Saf Kotlin + klasik View. Şirket 1 sabit (masaüstü ve prosedürler de öyle). Yeni sevkiyat bağlantı ister, yeni sayım istemez.
- Kısıtlı SQL kullanıcısı `uzm_sevk_mobil` canlıda **açılmadı**: kullanıcı net onay vermedi, `sa` şifresini iletti. Script: `sql/01_mobil_kullanici.sql`.

## Açık kalanlar / sonraki adım
- Gerçek cihazda kurulum ve okuyucu denemesi; canlıda ilk sevk/sayım denemesi.
- Terminallerde `sa` yerine kısıtlı kullanıcı.
- Kalıcı imza anahtarı (debug anahtarı kaybolursa güncelleme için kaldır-kur gerekir).
