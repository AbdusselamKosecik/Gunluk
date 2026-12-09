# bantdurumekrani — 2026-12-09

## Bağlam
Dün bant hedefi saatlik (`UZM_ProductLines.SaatlikHedef`) olarak tabletten girilebilir yapılmıştı. Kullanıcı: hedef **günlük** girilsin, anlık hedef = günlük × geçen çalışma dakikası / toplam çalışma dakikası; vardiya ve molalar IKManager'daki tarihli GUNDUZ döneminden; tatil Tatil/HaftaTatili'den; geçmiş tutulsun.

## Yapılanlar

### 1. Anlık hedef hesabı (TvHesap)
- **Ne yapıldı:** `BantVardiyasi(Baslangic, Bitis, Molalar, IsGunu)`, `CalisilanDakika`, `ToplamDakika`, `AnlikHedef(gunlukHedef, v, an)` (null hedef/vardiya → null; iş günü değil → 0; `MidpointRounding.AwayFromZero`), `IsGunuMu(gun, haftaTatili, tatilVar)` (.NET DayOfWeek rakamları, 0=pazar), `BantVardiyaKodu = "GUNDUZ"`. Eski takvim/saatlik hedef kodu silindi.
- **Test değerleri:** toplam 505; 07:00→0, 10:00→30, 10:10→30, 13:15→62, 16:40→100.
- **Commit:** `6364458` — Bant hedefi: günlük hedef ve vardiya molalarından anlık hedef

### 2. Veri kaynağı ve hedef girişi
- **Ne yapıldı:** `HedefSql` = bant başına bugün geçerli en son `UZM_BantHedef` satırı; `VardiyaSql` = `IKManager.dbo.VardiyaDonem/Vardiya/VardiyaDonemMola/Tatil` üç parçalı adlarla, **ana toplu okumadan önce**, kendi try/catch'iyle (hata → hedef "—", günlüğe bir kez uyarı). `HedefYazAsync` → `MERGE dbo.UZM_BantHedef WITH (HOLDLOCK)` (BantId + bugün) → UPDATE/INSERT; boş kutu = bugünden itibaren hedef yok (NULL). Ekran metinleri TR/EN/AR "Bant günlük hedefleri", "adet / gün". `TvPanoVerisi.Vardiya` eklendi.
- **İnceleme bulgusu (düzeltildi):** vardiya ilk sürümde ana okuyucu açıkken aynı bağlantıda okunuyordu (MARS yok) → hep sessizce null olurdu. Sıra değiştirildi; DB testi `OkuAsync(...).Vardiya != null` doğruluyor.
- **Doğrulama:** 22 test geçti; `MODFEX_DB_TEST=1` canlı salt-okuma 11/11.
- **Commit:** `d601a05`, `7b75a85`, `199d085`

### 3. APK
- `dotnet publish BantDurumEkrani.Android -c Release -f net10.0-android -o <scratchpad>/apk` → `dagitim/bantdurumekrani-2026-12-09.apk` (71 MB, git'e girmez). Tablete kurulum kullanıcıda. Eski APK yeni tabloya yazamaz.

## Kararlar
- Tüm bantlar GUNDUZ vardiyası; ilk dönem 2000-01-01'den geçerli.
- `UZM_ProductLines.SaatlikHedef` artık okunmaz; kolon yerinde bırakıldı.

## Açık kalanlar
- APK tabletlere kurulacak, günlük hedefler girilecek.
- `superset/README.md` eski UZM_Ayar/UZM_Calendars hedefini anlatıyor.
