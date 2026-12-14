# generic — 2026-12-14

> Repo herkese açık: telefon numarası, SIP/IP adresi, e-posta ve hesap kimlikleri bilerek yazılmadı.

## Bağlam
Ev telefonu (operatör VoIP hattı) üzerine WhatsApp Cloud API kurmak; ayrıca hattı PC'den SIP ile denemek.

## Yapılanlar

### 1. Modemden VoIP durumu ve PC'den SIP denemesi
- **Neden:** Hattın PC'den kullanılıp kullanılamayacağını görmek.
- **Ne yapıldı:** Zyxel EX3501-T0 arayüzünde VoIP Durumu, Telefon, Yerel Erişim, Uzaktan Erişim ve Uzaktan Yönetim sayfaları okundu. Ayar değiştirilmedi. SIP sunucusuna PC'den ping, TCP 5060/5061 ve kimliksiz UDP `OPTIONS` denendi.
- **Sonuç / doğrulama:** Hat modemde kayıtlı. SSH/Telnet portları kapalı, arayüzde SSH seçeneği yok. SIP sunucusu PC'den cevap vermedi; ses hizmeti ayrı VLAN'da (46).

### 2. Meta uygulaması
- **Neden:** WhatsApp Cloud API için geliştirici uygulaması gerekiyor.
- **Ne yapıldı:** Geliştirici kaydını ve son "Create app" onayını kullanıcı yaptı; form Claude ile dolduruldu. Uygulama: `Uzman Adres Mesaj`, kullanım durumu: "Connect with customers through WhatsApp".
- **Sonuç / doğrulama:** Uygulama panosu açılıyor, durumu "Yayınlanmamış". WhatsApp Yöneticisi'nde açılan hesapta kayıtlı numara yok.

### 3. Ev numarasını ekleme denemesi
- **Neden:** API'nin ev numarası üzerinden çalışması isteniyor.
- **Ne yapıldı:** WhatsApp Yöneticisi > Telefon Numarası Ekle; görünen ad "Uzman Adres", kategori "Profesyonel Hizmetler" ile numara girildi.
- **Sonuç / doğrulama:** Eklenemedi. Meta hatası #2388103: numara başka bir WhatsApp hesabında kullanımda, hesaplar arası taşıma desteklenmiyor. Doğrulama araması yapılmadı. İşletmedeki ikinci WhatsApp hesabında ("Uzman Adres - Vuo") çevrimdışı bir 0850 numarası var; ev numarası orada değil.

### 4. Numaranın kayıtlı olduğu yer bulundu
- **Neden:** Numara "başka hesapta kullanımda" hatası verdi.
- **Ne yapıldı:** Kullanıcının açtığı ekrandan Meta Business ayarları okundu (değişiklik yok).
- **Sonuç / doğrulama:** Numara "Uzmanadres" portföyünde, durumu "Bağlandı", sınır 250 müşteri/24 saat, ortak olarak Manychat tam erişimli. Aynı portföyde WhatsApp kullanım durumu kurulu, yayınlanmamış "WS" uygulaması var.

## Kararlar
- WhatsApp doğrulaması için SIP gerekmiyor; kod sesli aramayla alınacak.
- Hat PC'den kullanılacaksa öneri: FXO girişli SIP adaptörü (ör. Grandstream HT813).

## Açık kalanlar / sonraki adım
- Manychat kullanılıyor mu, karar verilecek. Öneri: numarayı silmeden mevcut "WS" uygulaması üzerinden kullanmak.
- Ödeme yöntemi, webhook, ilk mesaj testi, uygulamayı yayınlama, işletme doğrulaması.
