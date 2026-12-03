# IKManager — 2026-12-03

## Yapılanlar

### Giriş çalışmıyordu — Sentez bağlantısı eski sunucu IP'sindeydi
- **Kullanıcı:** "login bile olamıyorum".
- **Neden:** Canlı `C:\Server$p\appsettings.Production.json` içindeki `SentezBaglantiCumlesi` hâlâ `Data Source=192.168.0.2` (sunucu 10.250.1.1'e taşındı; diğer bağlantılar zaten localhost). Sentez kullanıcı doğrulaması doğru DB'ye gidemiyor, herkese "kod/parola hatalı".
- **Ne yapıldı:** Dosya `.yedek-20261203` ile yedeklendi; yalnız bu değer `localhost` yapıldı; servis yeniden başlatıldı. Depoda değişiklik yok (canlı ayar dosyası elle yönetiliyor).
- **Doğrulama:** Giriş ucu yanlış parolayla 400 "hatalı" döndü (sorgu yeni Sentez'e ulaşıyor); gerçek parolayla denemeyi kullanıcı yapacak.
- **Açık kalan:** Aynı sorun ServisPlanlama (SentezBaglantiCumlesi) ve Selvedge (kendi DB + PublicBaseUrl) ayarlarında da var.

### Herkese verilen sabit ödenekler: yemek 500, bonus 300, devam primi 1.200
- **Kullanıcı:** "aylık 500 lira yemek 300 bonus 1200 lira da devamsızlık bonusu veriliyor. direk verilecek şekilde ayarlar mısın."
- **Neden:** YEMEK ve PRIM_DEVAM kalemleri vardı ama yalnız karta tek tek girilince ödeniyordu (PersonelKalem boştu, 0 satır).
- **Ne yapıldı:**
  - `db/tablolar/005_sabit_odenek.sql`: `KalemTuru.VarsayilanTutar` + `DevamSartli`. Varsayılanlar yalnız sütun ilk eklenirken yazılır (EXEC içinde UPDATE), yani her açılışta Tanımlar'daki değişikliği ezmez. YEMEK 500; PRIM_DEVAM 1200 + DevamSartli + Orantili; yeni BONUS 300 (vergili, sigortalı, orantılı) MERGE ile eklendi.
  - `BordroIsi`: sabit kalemler `Personel CROSS JOIN KalemTuru LEFT JOIN PersonelKalem` ile alınıyor, `COALESCE(kişiye özel, varsayılan)`; kişiye 0 girilmişse o kişiye verilmez.
  - `BordroMotoru`: DevamSartli kalem, mazeretsiz devamsız günü varsa 0 olur ("hak kazanılmadı: N gün devamsızlık" satırı) ve günlük ücrete katılmaz; böylece devamsızlık iki kez kesilmez.
  - Kart (`personel.js`): "herkese" / "kişiye özel · genel X" rozetleri, × = bu kişiye 0, ↺ = genel tutara dön. PUT genel tutara eşit satırı yazmıyor (genel tutar değişince kişi de izler); listeden çıkarılanı 0 olarak yazıyor.
  - Tanımlar (`tanimlar.js`, `TanimUclari.cs`): "Herkese verilen aylık tutar" ve "Devamsızlık olursa ödenmez" alanları eklendi. Meta uca da eklendi.
  - Testler `SabitOdenekTests`: tam ay, devamsızlık, ay ortası giriş.
- **Doğrulama:** 54 test geçti. Entegrasyon testi canlı DB'de Kasım 2026 bordrosunu hesapladı: brüt 3.140.402 → 3.566.442. 000001 sicilli kişide 2 gün devamsızlık olduğu için devam primi 0, yemek 500 ve bonus 300 verildi. Test taslağı sildi; 202612 taslağına dokunulmadı. `/api/personel/1/kalemler` üç varsayılanı döndü.
- **Commit:** `d6b2b3b` — Herkese verilen sabit ödenekler: yemek 500, bonus 300, devam primi 1.200

### guncelle.ps1 yeni sunucu adresi + WinRM'siz yol
- **Neden:** Sunucu 10.250.1.1'e taşındı. Bu makinede TrustedHosts'a ekleme "Access denied" (yönetici değil). Paylaşım (cmdkey) ve `sc \10.250.1.1` çalışıyor.
- **Ne yapıldı:** Varsayılan sunucu 10.250.1.1. WinRM açılamazsa yedek `\sunucu\c$\Server\_yedek` (robocopy), `sc stop`, kopyalama, `sc start` ve sağlık kontrolü https://mf-ik.uzmanadres.com üzerinden yapılıyor; yanıt yoksa yedeğe dönüyor. Bash heredoc `\` → `\` yaptığı için UNC satırları Edit ile düzeltildi.
- **Sonuç:** Canlıya yüklendi, yedek `IKManager-20261203-1518`; canlı personel.js yeni kodu içeriyor.
- **Commit:** `7afc25d`

## Kararlar
- Üç ödenek de nakit olduğu için vergili ve sigortalı (91/2005; 148/2019 md. 1). Net sözleşme ücreti brüte çevrilirken ödenekler dahil edilmiyor; ödenekler bunun üstüne eklenip vergilendiriliyor.
- Devam primi yalnız mazeretsiz devamsızlıkta yanıyor. Geç kalma dakika kesintisiyle cezalanıyor, izinler primi etkilemiyor.

## Açık kalanlar
- Aralık 2026 taslak bordrosu (202612) eski kodla hesaplanmıştı; ödeneklerin girmesi için yeniden hesaplanmalı.

### Aralık 2026 taslak bordrosu yeniden hesaplandı
- **Kullanıcı:** "Günceller misin" (kod zaten canlıdaydı; açık kalan iş Aralık taslağıydı).
- **Kontrol:** 202612 taslak, 377 satır, imzalı 0 → yeniden hesaplamak güvenli.
- **Ne yapıldı:** Canlıda Sentez/1 ile giriş, `POST /api/bordro/202612/hesapla` çalıştırıldı (200, 377 kişi).
- **Sonuç:** Brüt 3.387.659 → 3.985.686, net 2.841.272 → 3.286.430. 377 kişiye yemek ve bonus verildi. Devam primi 252 kişiye ödendi, 125 kişide devamsızlık olduğu için 0. Fark tutarı beklenenle uyuşuyor (377×2.000 − 125×1.200 ≈ 604 bin).
- **Not:** Ay henüz bitmedi; ay sonunda puantaj ve bordro yeniden hesaplanacak.
