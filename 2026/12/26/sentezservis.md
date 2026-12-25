# sentezservis — 2026-12-26

## Bağlam
25.12 gecesinin devamı. İstek: 03 Hepsiburada ödeme carisi düzeltilsin, bekleyen 8 sipariş aktarılsın, programa Sentez kullanıcı bilgisiyle girilsin.

## Yapılanlar

### 1. 03/Hepsiburada ödeme carisi
- `pazaryeri_hesaplari.ek` → `OdemeAracisiCariHesapKodu`: `120.01.013` → `120.01.001` (canlıdaki fişler bunu kullanıyor).
- 25.12 siparişleri yeniden aktarıldı: 8 fiş `SentezCore2026Test`'e yazıldı.

### 2. Sentez bilgileriyle giriş (`docs/sentez-girisi.md`)
- **Nasıl:** Parola canlı `Meta_User`'dan salt okunur doğrulanır; Sentez özeti = UTF-16LE metnin tuzsuz MD5'i. Bağ `kullanicilar.sentez_kodu` (göç 029).
- **Karar:** Yetki Sentez'den gelmez. Yeni kullanıcı pasif eklenir, yönetici aktifleştirir; site internete açık ve depo terminalleri ortak parola kullanıyor. Yerel parola yedek kalır. Kaydı olmayan adlarda da 5 deneme / 15 dk sınırı var.
- **Veri:** ercihan→Yon-1, sibel.tasdelen→Muh-1, busra→URT-16, yagmur→Muh-21, naciye→Muh-20 bağlandı. `Sentez` hesabı izleyen olarak açıldı. `ahmet` bağlanmadı (Dep-2 Ahmet ADALAR olduğu kesin değil).
- **Doğrulama:** .NET 984, web 120 test; canlıda örnek hesapla yanlış parola, yetki bekliyor ve başarılı giriş denendi.
- **Commit:** `10350ff`, sunucuya kuruldu.

### 3. Sentez rolü 01 = yönetici
- **Karar (kullanıcı):** Sentez'de `01` (adı "Yönetici") rolündeki kullanıcı burada yönetici olur, onay beklemez. Şu an yalnız `Sentez` hesabı bu rolde.
- Rol Sentez'de alınırsa buradaki yetki kendiliğinden düşmez. Test 988. Commit: "Giris: Sentez rolu 01 olan kullanici yonetici".

### 4. Aktarımın ayrıntısı canlı akışta
- **İstek:** "2094 sipariş yazılacak" satırından sonrası görünmüyordu.
- **Ne yapıldı:** `PazaryeriSiparisAktarJob` ve `PazaryeriCariAktarJob` her kayıt için `[sıra/toplam] şirket pazaryeri sipariş: sonuç` satırı basar. Çalıştırma ayrıntısı ilk 200 değil bütün log satırlarını yükler.
- **Commit:** `48a52ab` (web derlemesi kırıktı), `410b0d7` düzeltti. Kurulum, süren aktarım bitince yapılacak şekilde bekletildi.

## Açık kalanlar
- `ahmet` hesabının Sentez kodu; `Sentez` hesabının zayıf parolası.
