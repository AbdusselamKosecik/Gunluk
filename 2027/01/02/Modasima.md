# Modasima — 2027-01-02

## Bağlam
2027 verisi `SentezLive2027`'de (192.168.1.3) toplanıyor. Soru: şimdiye kadar ne aktarıldı? Aktarım betikleri: `2026/12/30/generic.md`.

## Yapılanlar

### 1. SentezLive2027 ↔ SentezCore2026 durum kontrolü (salt okunur)
- **Neden:** Kalan işi belirlemek.
- **Ne yapıldı:** `sys.partitions` satır sayıları iki veritabanında karşılaştırıldı; `CompanyId` olan tablolarda 2026 tarafı 2/5/7 + genel ile sınırlandı. Bağlantı `sql/depo-yeri/calistir.py` yöntemiyle. Yalnız SELECT; içerik karşılaştırması bu turda yapılmadı.
- **Aktarılmış, sayısı tutan:** 3 şirket, parametre 3.178, vergi 17, ödeme planı 19, indirim 22, varyant tipi 13, özel alan tanımı 162 / liste değeri 196, birim seti 13 / birim 59, banka 48, sektör 124, ülke/il/ilçe/mahalle, vergi dairesi 1.446, GTİP 32.289. Üç "0" deposu ve 5.361 depo yeri (3 x 1.787).
- **Boş:** stok kartı (7.898), varyant, barkod, fiyat listesi, cari (967.550), adres, hesap planı (4.332), hizmet, masraf, banka/kasa, personel, bütün fiş, stok ve bakiye tabloları.
- **Kısmen:** depo 3/37, varyant kartı 3/38, varyant kalemi 10/2.961, kullanıcı 1/102, proses 19/88, rota 1/25 (proses/rota/ödeme kartı bilerek aktarılmadı).
- **Bulgu:** 1-2 Ocak 2027 tarihli siparişler `SentezCore2026`'ya yazılıyor: 01: 2, 03: 85, 04: 457 = 544 (son giriş 02.01 03:01). Oradaki şirketlerin dönemi 31.12.2026'da bitiyor. 2027 tarihli stok fişi, fatura, cari ve muhasebe fişi yok.
- **Bulgu:** Yıl parametresi (grup 32/1) 2027'de hâlâ 2026.

## Açık kalanlar / sonraki adım
- Kart aktarım sırası: hesap planı → (Erp_TaxIA, Erp_Discount.GLAccountId) → grup/marka/sezon/varyant kartları → stok + varyant + barkod + fiyat → cari + adres → banka/kasa/hizmet/masraf → devirler.
- Carilerin hepsi mi, yalnız bakiyeli/hareketli olanlar mı: kullanıcı kararı.
- SentezCore2026'daki 2027 tarihli siparişlerin taşınması ve servisin hedefinin değiştirilmesi: kullanıcı kararı.
