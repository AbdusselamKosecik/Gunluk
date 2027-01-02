# sentezservis — 2027-01-02

## Bağlam
Kullanıcı: (1) 2026'da olup 2027'de olmayan tabloları boş olarak `SentezLive2027`'ye ekle; (2) son bir haftanın kapanmamış e-ticaret siparişlerini bizim sistemden 2027'ye aktar (cariler otomatik açılsın). Her şey 2027 verisiyle çalışacak.

## Yapılanlar

### 1. Eksik tablolar
- 2026'daki tablolar `sys.columns` ve `sys.key_constraints` okunarak yeniden oluşturuldu (tipler dahil Sentez'in `Udt*` tipleri, IDENTITY, DEFAULT, PK). Script: scratchpad `ddl.py` → `eksik_tablolar_2027.sql`; tek transaction'da uygulandı (`run27.py`).
- 56 tablo eklendi (`sysdiagrams` hariç): UZM_ExternalXRef, Stg_TrendyolSiparis, Hrm_*, Rpt_*, WM_*, zz_* vb. 2027 şimdi 507 tablo.
- Eksik **sütunlar** eklenmedi (ToRecId, UZM_E_ReceiptCheckOK, PreparedType, ...); kodda yalnız UZM_E_ReceiptCheckOK geçiyor, o da TrendyolFatura yardımcı projesinde yedekli.

### 2. Sipariş devri hazırlığı (SentezServices defteri)
- Bulgular: 2027 harf duyarsız (Turkish_CI_AS), 2026 duyarlı (CS). 2027'de 127 cari, 915 stok; 847 açık siparişin 404 ürününün 402'si 2027'de var. Şirket RecId'leri farklı (2027: 01=1, 03=2, 04=3).
- `pazaryeri-otomatik` zamanlaması `aktif=0` yapıldı. `trendyol-fatura-gonder` gun=3'e geri alındı.
- Yedek: `SentezServices.dbo.pazaryeri_siparis_aktarimlari_yedek_20270102`, `pazaryeri_carileri_yedek_20270102`.
- Hedef küme: defterde SentezCore2026'ya yazılmış, 26.12.2026 ve sonrası, kapanmamış/iptalsiz/silinmemiş, ECMOrderNo dolu sipariş = 847 (01: 8, 03: 134, 04: 705).
  - Bunların cari satırı `bekliyor`'a çekildi (erp_rec_id NULL, cari_kodu korunur) → 847; sipariş satırı silindi → 847.
  - Diğer bütün cari satırları `atlandi` + erp_rec_id NULL (3.405); sipariş satırları `disaridan=1`, erp_rec_id NULL, hedef SentezLive2027 (29.645). Sebep: `BaskaHedefeAitAsync` koruması başka veritabanına ait kimlik görünce aktarımı durdurur; disaridan=1 satırlar ne yazılır ne cari üretir.

### 3. Durdu: 2027 hesap planı farklı
- Ayarlardaki ödeme aracısı / muhasebe kodları (120.01.xxx) 2027'de yok; 2027'de 120.10.001.xx biçimi var. Ad eşleşmesiyle bulunanlar: D-MARKET → 120.10.001.02, DSM GRUP (Trendyol) → 120.10.001.01 (03, 04), Boyner → 120.10.001.03 (03, 04), Amazon → 120.10.001.05 (04). Bulunamayanlar: 01'de DSM/Boyner/iyzi/AliExpress/Modasima E-Ticaret vb., 03 VIUMOD, 04 Viuma BV/Porterist/Bayden.
- Bağlantılar henüz SentezCore2026'da; servis yeniden başlatılmadı.

## Geri dönüş (2026'ya devam etmek gerekirse)
```sql
DELETE FROM dbo.pazaryeri_siparis_aktarimlari; SET IDENTITY_INSERT ... -- ya da tabloları yedekten TRUNCATE+INSERT
UPDATE dbo.zamanlamalar SET aktif=1 WHERE is_anahtari='pazaryeri-otomatik';
```

## Açık kalanlar
- Kullanıcıdan 2027 cari/muhasebe kodu eşlemesi bekleniyor; sonra appsettings Erp/Entegrasyon/Mahsup/FisAktarim → SentezLive2027, restart, `pazaryeri-otomatik` gun=8 ile açılacak.
- Bu arada yeni siparişler Sentez'e aktarılmıyor (staging'e çekilmeye de otomatik iş kapalı olduğu için çekilmiyor).
